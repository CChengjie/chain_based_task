package main

import (
	"bufio"
	"crypto/rand"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/pem"
	"io"
	"math/big"
	"net"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestSYSMailActualAuthenticatedSTARTTLS(t *testing.T) {
	key, _ := rsa.GenerateKey(rand.Reader, 2048)
	template := &x509.Certificate{SerialNumber: big.NewInt(1), Subject: pkix.Name{CommonName: "localhost"}, NotBefore: time.Now().Add(-time.Minute), NotAfter: time.Now().Add(time.Hour), KeyUsage: x509.KeyUsageDigitalSignature | x509.KeyUsageCertSign, ExtKeyUsage: []x509.ExtKeyUsage{x509.ExtKeyUsageServerAuth}, IsCA: true, BasicConstraintsValid: true, IPAddresses: []net.IP{net.ParseIP("127.0.0.1")}}
	der, _ := x509.CreateCertificate(rand.Reader, template, template, &key.PublicKey, key)
	certPEM := pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: der})
	keyPEM := pem.EncodeToMemory(&pem.Block{Type: "RSA PRIVATE KEY", Bytes: x509.MarshalPKCS1PrivateKey(key)})
	cert, _ := tls.X509KeyPair(certPEM, keyPEM)
	ca := filepath.Join(t.TempDir(), "ca.pem")
	_ = os.WriteFile(ca, certPEM, 0600)
	t.Setenv("SSL_CERT_FILE", ca)
	listener, e := net.Listen("tcp", "127.0.0.1:0")
	if e != nil {
		t.Fatal(e)
	}
	defer listener.Close()
	t.Setenv("MAIL_SMTP_ADDR", listener.Addr().String())
	t.Setenv("MAIL_SMTP_USERNAME", "user")
	t.Setenv("MAIL_SMTP_PASSWORD", "password")
	messages := make(chan string, 1)
	errors := make(chan error, 1)
	go func() {
		conn, e := listener.Accept()
		if e != nil {
			errors <- e
			return
		}
		defer conn.Close()
		_ = conn.SetDeadline(time.Now().Add(5 * time.Second))
		reader := bufio.NewReader(conn)
		reply := func(v string) { _, _ = io.WriteString(conn, v+"\r\n") }
		reply("220 localhost SMTP")
		secure := false
		authed := false
		for {
			line, e := reader.ReadString('\n')
			if e != nil {
				errors <- e
				return
			}
			command := strings.ToUpper(strings.TrimSpace(line))
			switch {
			case strings.HasPrefix(command, "EHLO"):
				reply("250-localhost")
				if !secure {
					reply("250 STARTTLS")
				} else {
					reply("250 AUTH PLAIN")
				}
			case command == "STARTTLS":
				reply("220 TLS ready")
				tlsConn := tls.Server(conn, &tls.Config{Certificates: []tls.Certificate{cert}, MinVersion: tls.VersionTLS12})
				if e = tlsConn.Handshake(); e != nil {
					errors <- e
					return
				}
				conn = tlsConn
				reader = bufio.NewReader(conn)
				secure = true
			case strings.HasPrefix(command, "AUTH PLAIN"):
				if !secure {
					reply("538 TLS required")
					continue
				}
				authed = true
				reply("235 authenticated")
			case strings.HasPrefix(command, "MAIL FROM"), strings.HasPrefix(command, "RCPT TO"):
				if !authed {
					reply("530 authentication required")
				} else {
					reply("250 accepted")
				}
			case command == "DATA":
				if !authed {
					reply("530 authentication required")
					continue
				}
				reply("354 data")
				var body strings.Builder
				for {
					line, e := reader.ReadString('\n')
					if e != nil {
						errors <- e
						return
					}
					if line == ".\r\n" {
						break
					}
					body.WriteString(line)
				}
				reply("250 accepted")
				messages <- body.String()
				return
			default:
				reply("500 invalid")
			}
		}
	}()
	h := "<p>safe</p>"
	e = sendSysMessage(sysMailMessage{Sender: "city@example.test", Recipients: []string{"resident@example.test"}, Subject: "Hi", Text: "real text", HTML: &h}, "stable-key")
	if e != nil {
		t.Fatal(e)
	}
	select {
	case msg := <-messages:
		if !strings.Contains(msg, "X-City311-Delivery-Key: stable-key") || !strings.Contains(msg, "multipart/alternative") || !strings.Contains(msg, "cmVhbCB0ZXh0") {
			t.Fatal(msg)
		}
	case e := <-errors:
		t.Fatal(e)
	case <-time.After(time.Second):
		t.Fatal("SMTP did not receive message")
	}
}
