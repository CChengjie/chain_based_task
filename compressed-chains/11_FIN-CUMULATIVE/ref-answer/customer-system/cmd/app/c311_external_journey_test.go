package main

import (
	"bufio"
	"crypto/rand"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/base64"
	"encoding/json"
	"encoding/pem"
	"io"
	"math/big"
	"net"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"reflect"
	"strings"
	"testing"
	"time"
)

func TestC311ConfirmationActualSMTPDurableAcceptanceAndReplay(t *testing.T) {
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
				parts := strings.Fields(strings.TrimSpace(line))
				if len(parts) != 3 {
					reply("535 invalid authentication")
					continue
				}
				decoded, err := base64.StdEncoding.DecodeString(parts[2])
				if err != nil || string(decoded) != "\x00user\x00password" {
					reply("535 invalid credentials")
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
	s, m := c311Harness(t)
	w := c311Call(m, "POST", "/api/v1/portal/service-requests", c311Valid, "owner", "smtp-confirmation", 0)
	if w.Code != 201 {
		t.Fatal(w.Code, w.Body)
	}
	p := c311Decode(t, w)
	id := p["request_id"].(string)
	number := p["request_number"].(string)
	deliveryKey := "city311-confirmation:" + id
	select {
	case msg := <-messages:
		if !strings.Contains(msg, "X-City311-Delivery-Key: "+deliveryKey) || !strings.Contains(msg, "To: resident@example.test") || !strings.Contains(msg, base64.StdEncoding.EncodeToString([]byte("Your request number is "+number+"."))) {
			t.Fatal("SMTP actual message differs", msg)
		}
	case err := <-errors:
		t.Fatal(err)
	case <-time.After(5 * time.Second):
		t.Fatal("SMTP confirmation not received")
	}
	deadline := time.Now().Add(2 * time.Second)
	var d sysMailDelivery
	for time.Now().Before(deadline) {
		s.mu.Lock()
		store := s.sysMailStoreLocked()
		d = store.Deliveries[store.Keys[deliveryKey]]
		s.mu.Unlock()
		if d.State == "ACCEPTED" {
			break
		}
		time.Sleep(10 * time.Millisecond)
	}
	if d.State != "ACCEPTED" || d.Attempts != 1 || d.Key != deliveryKey {
		t.Fatal("actual SMTP acceptance not durable", d)
	}
	replay := c311Call(m, "POST", "/api/v1/portal/service-requests", c311Valid, "owner", "smtp-confirmation", 0)
	if replay.Code != 200 || !reflect.DeepEqual(p, c311Decode(t, replay)) {
		t.Fatal("replay differs")
	}
	s.mu.Lock()
	store := s.sysMailStoreLocked()
	s.mu.Unlock()
	if len(store.Deliveries) != 1 || store.Deliveries[d.ID].Attempts != 1 {
		t.Fatal("replay generated another mail")
	}
	restored := &state{dataPath: s.dataPath}
	restored.load()
	saved := restored.sysMailStoreLocked().Deliveries[d.ID]
	if saved.State != "ACCEPTED" || saved.Key != deliveryKey {
		t.Fatal("restart lost SMTP delivery", saved)
	}
}
func TestC311MappingProposalRequiresExplicitConfirmation(t *testing.T) {
	calls := 0
	provider := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		calls++
		if r.URL.Path != "/internal/integrations/mapping/geocode" || r.Header.Get("Authorization") != "Bearer server-only" {
			t.Error("invalid actual consumer")
		}
		jsonResponse(w, 200, map[string]any{"address": "100 Example Street, Buffalo, NY 14201", "latitude": 42.9001, "longitude": -78.8801, "precision_digits": 4, "provider": "BENCHMARK_MAP"})
	}))
	defer provider.Close()
	t.Setenv("MAP_BASE_URL", provider.URL)
	t.Setenv("MAP_API_TOKEN", "server-only")
	s, m := c311Harness(t)
	registerC311Integrations(s, m)
	before, _ := json.Marshal(s.records)
	proposal := c311Call(m, "POST", "/api/v1/geocode", `{"address":"100 Example Street"}`, "", "", 0)
	after, _ := json.Marshal(s.records)
	if proposal.Code != 200 || string(before) != string(after) || calls != 1 {
		t.Fatal("mapping proposal mutated durable request", proposal.Code)
	}
	location := c311Decode(t, proposal)
	body := map[string]any{}
	_ = json.Unmarshal([]byte(c311Valid), &body)
	body["service_type"] = "POTHOLE"
	body["location"] = location
	encoded, _ := json.Marshal(body)
	confirmed := c311Call(m, "POST", "/api/v1/portal/service-requests", string(encoded), "owner", "confirmed-map", 0)
	if confirmed.Code != 201 {
		t.Fatal(confirmed.Code, confirmed.Body)
	}
	rec := c311Decode(t, confirmed)
	if !reflect.DeepEqual(rec["location"], location) || calls != 1 {
		t.Fatal("explicit confirmation did not preserve proposal")
	}
	restored := &state{dataPath: s.dataPath}
	restored.load()
	saved, ok := c311RequestLocked(restored, rec["request_id"].(string))
	if !ok || !reflect.DeepEqual(c311Projection(saved)["location"], location) {
		t.Fatal("confirmed coords not durable")
	}
}
