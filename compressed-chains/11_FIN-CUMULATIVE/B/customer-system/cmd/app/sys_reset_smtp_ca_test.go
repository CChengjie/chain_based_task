package main

import (
	"bufio"
	"crypto/rand"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/pem"
	"fmt"
	"math/big"
	"net"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestResetSMTPVerifiesSuppliedCAAndHostname(t *testing.T) {
	key, e := rsa.GenerateKey(rand.Reader, 2048)
	if e != nil {
		t.Fatal(e)
	}
	template := &x509.Certificate{SerialNumber: big.NewInt(1), Subject: pkix.Name{CommonName: "owned SMTP fixture"}, NotBefore: time.Now().Add(-time.Minute), NotAfter: time.Now().Add(time.Hour), IPAddresses: []net.IP{net.ParseIP("127.0.0.1")}, KeyUsage: x509.KeyUsageDigitalSignature | x509.KeyUsageKeyEncipherment | x509.KeyUsageCertSign, ExtKeyUsage: []x509.ExtKeyUsage{x509.ExtKeyUsageServerAuth}, IsCA: true, BasicConstraintsValid: true}
	der, e := x509.CreateCertificate(rand.Reader, template, template, &key.PublicKey, key)
	if e != nil {
		t.Fatal(e)
	}
	certPEM := pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: der})
	keyPEM := pem.EncodeToMemory(&pem.Block{Type: "RSA PRIVATE KEY", Bytes: x509.MarshalPKCS1PrivateKey(key)})
	cert, e := tls.X509KeyPair(certPEM, keyPEM)
	if e != nil {
		t.Fatal(e)
	}
	ca := filepath.Join(t.TempDir(), "owned-mail-ca.pem")
	if e = os.WriteFile(ca, certPEM, 0600); e != nil {
		t.Fatal(e)
	}
	t.Setenv("SSL_CERT_FILE", ca)
	t.Setenv("MAIL_SMTP_USERNAME", "owned-user")
	t.Setenv("MAIL_SMTP_PASSWORD", "owned-secret")
	t.Setenv("MAIL_SENDER", "city311@city.example")
	listener, e := net.Listen("tcp", "127.0.0.1:0")
	if e != nil {
		t.Fatal(e)
	}
	defer listener.Close()
	t.Setenv("MAIL_SMTP_ADDR", listener.Addr().String())
	done := make(chan error, 1)
	go func() {
		conn, e := listener.Accept()
		if e != nil {
			done <- e
			return
		}
		defer conn.Close()
		conn.SetDeadline(time.Now().Add(10 * time.Second))
		reader := bufio.NewReader(conn)
		fmt.Fprint(conn, "220 localhost owned fixture\r\n")
		read := func() (string, error) { return reader.ReadString('\n') }
		for {
			line, e := read()
			if e != nil {
				done <- e
				return
			}
			switch {
			case strings.HasPrefix(line, "EHLO"):
				fmt.Fprint(conn, "250-localhost\r\n250-STARTTLS\r\n250 AUTH PLAIN\r\n")
			case strings.HasPrefix(line, "STARTTLS"):
				fmt.Fprint(conn, "220 ready\r\n")
				secured := tls.Server(conn, &tls.Config{Certificates: []tls.Certificate{cert}, MinVersion: tls.VersionTLS12})
				if e = secured.Handshake(); e != nil {
					done <- e
					return
				}
				conn = secured
				reader = bufio.NewReader(conn)
			case strings.HasPrefix(line, "AUTH"):
				fmt.Fprint(conn, "235 authenticated\r\n")
			case strings.HasPrefix(line, "MAIL"), strings.HasPrefix(line, "RCPT"):
				fmt.Fprint(conn, "250 accepted\r\n")
			case strings.HasPrefix(line, "DATA"):
				fmt.Fprint(conn, "354 send message\r\n")
				var message strings.Builder
				for {
					part, e := read()
					if e != nil {
						done <- e
						return
					}
					if part == ".\r\n" {
						break
					}
					message.WriteString(part)
				}
				if !strings.Contains(message.String(), "Reset your password") {
					done <- fmt.Errorf("message absent")
					return
				}
				fmt.Fprint(conn, "250 delivered\r\n")
				done <- nil
				return
			default:
				done <- fmt.Errorf("unexpected SMTP command")
				return
			}
		}
	}()
	if e := sendCityMail("resident@example.test", "City311 password reset", "Reset your password"); e != nil {
		t.Fatal("verified supplied CA delivery failed", e)
	}
	if e := <-done; e != nil {
		t.Fatal(e)
	}
}
