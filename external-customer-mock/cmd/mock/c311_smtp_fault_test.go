package main

import (
	"crypto/rand"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/json"
	"encoding/pem"
	"fmt"
	"io"
	"math/big"
	"net"
	"net/http"
	"net/http/httptest"
	"net/smtp"
	"net/textproto"
	"os"
	"strings"
	"testing"
	"time"
)

func c311SMTPTestFixture(t *testing.T) (*c311SMTPFault, string, *tls.Config) {
	t.Helper()
	key, e := rsa.GenerateKey(rand.Reader, 2048)
	if e != nil {
		t.Fatal(e)
	}
	template := &x509.Certificate{SerialNumber: big.NewInt(1), Subject: pkix.Name{CommonName: "owned smtp"}, NotBefore: time.Now().Add(-time.Minute), NotAfter: time.Now().Add(time.Hour), IPAddresses: []net.IP{net.ParseIP("127.0.0.1")}, KeyUsage: x509.KeyUsageDigitalSignature | x509.KeyUsageCertSign, ExtKeyUsage: []x509.ExtKeyUsage{x509.ExtKeyUsageServerAuth}, IsCA: true, BasicConstraintsValid: true}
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
	roots := x509.NewCertPool()
	roots.AppendCertsFromPEM(certPEM)
	listener, e := net.Listen("tcp", "127.0.0.1:0")
	if e != nil {
		t.Fatal(e)
	}
	t.Cleanup(func() { listener.Close() })
	f := &c311SMTPFault{code: 250, accepted: map[string]string{}, username: "consumer-user", password: "consumer-secret", certificate: cert, stateFile: t.TempDir() + "/smtp.json"}
	go f.serve(listener)
	return f, listener.Addr().String(), &tls.Config{RootCAs: roots, ServerName: "127.0.0.1", MinVersion: tls.VersionTLS12}
}
func c311SMTPTestSend(addr string, config *tls.Config, key, user, password string) int {
	conn, e := net.DialTimeout("tcp", addr, time.Second)
	if e != nil {
		return 0
	}
	_ = conn.SetDeadline(time.Now().Add(3 * time.Second))
	client, e := smtp.NewClient(conn, "127.0.0.1")
	if e != nil {
		conn.Close()
		return 0
	}
	defer client.Close()
	if e = client.StartTLS(config); e != nil {
		return 0
	}
	if e = client.Auth(smtp.PlainAuth("", user, password, "127.0.0.1")); e != nil {
		if typed, ok := e.(*textproto.Error); ok {
			return typed.Code
		}
		return 0
	}
	if e = client.Mail("noreply@city.example"); e != nil {
		return 0
	}
	if e = client.Rcpt("resident@example.test"); e != nil {
		return 0
	}
	data, e := client.Data()
	if e != nil {
		return 0
	}
	_, e = io.WriteString(data, "From: noreply@city.example\r\nTo: resident@example.test\r\nSubject: Real SMTP fault\r\nX-City311-Delivery-Key: "+key+"\r\n\r\nActual consumer message\r\n")
	if e != nil {
		return 0
	}
	e = data.Close()
	if e == nil {
		return 250
	}
	if typed, ok := e.(*textproto.Error); ok {
		return typed.Code
	}
	return 0
}
func TestC311SMTPFaultActualAuthenticatedNumericResponses(t *testing.T) {
	f, addr, config := c311SMTPTestFixture(t)
	mux := http.NewServeMux()
	f.registerControl(mux)
	for _, code := range []int{421, 451, 550, 553, 250} {
		r := httptest.NewRequest("POST", "/__fixture/v1/c311/smtp-fault", strings.NewReader(fmt.Sprintf(`{"code":%d}`, code)))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("Authorization", "Bearer "+controlToken)
		r.Header.Set("X-Benchmark-Run-Id", runID)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != 200 || strings.Contains(w.Body.String(), "outcome") {
			t.Fatal("arming forged protocol outcome", w.Code, w.Body)
		}
		key := fmt.Sprintf("actual-message-%d", code)
		observed := c311SMTPTestSend(addr, config, key, "consumer-user", "consumer-secret")
		if observed != code {
			t.Fatalf("configured %d actual SMTP %d", code, observed)
		}
	}
	if c311SMTPTestSend(addr, config, "wrong-auth", "consumer-user", controlToken) != 535 {
		t.Fatal("control token accepted as consumer credential")
	}
	f.mu.Lock()
	rows := append([]c311SMTPObservation{}, f.observations...)
	f.mu.Unlock()
	if len(rows) != 5 {
		t.Fatal("did not observe actual DATA results", len(rows))
	}
	if c311SMTPTestSend(addr, config, "actual-message-250", "consumer-user", "consumer-secret") != 250 {
		t.Fatal("accepted stable-key replay failed")
	}
	f.mu.Lock()
	count := len(f.observations)
	f.mu.Unlock()
	if count != 5 {
		t.Fatal("replay produced another acceptance")
	}
	raw, e := os.ReadFile(f.stateFile)
	if e != nil {
		t.Fatal(e)
	}
	var p c311SMTPPersisted
	if json.Unmarshal(raw, &p) != nil || len(p.Accepted) != 1 || len(p.Observations) != 5 {
		t.Fatal("actual protocol outcomes not persisted")
	}
	if strings.Contains(string(raw), "consumer-secret") || strings.Contains(string(raw), "Actual consumer message") {
		t.Fatal("private credentials/body persisted")
	}
}
func TestC311SMTPFaultOwnedControlAndTrustBoundary(t *testing.T) {
	f, addr, config := c311SMTPTestFixture(t)
	mux := http.NewServeMux()
	f.registerControl(mux)
	for _, row := range []struct {
		token, run string
		status     int
	}{{"", runID, 401}, {consumerToken, runID, 401}, {controlToken, "wrong-run", 403}, {controlToken, runID, 200}} {
		r := httptest.NewRequest("POST", "/__fixture/v1/c311/smtp-fault", strings.NewReader(`{"code":451}`))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("Authorization", "Bearer "+row.token)
		r.Header.Set("X-Benchmark-Run-Id", row.run)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != row.status {
			t.Fatal("owned control boundary", w.Code, row.status)
		}
	}
	untrusted := config.Clone()
	untrusted.RootCAs = x509.NewCertPool()
	if c311SMTPTestSend(addr, untrusted, "bad-ca", "consumer-user", "consumer-secret") != 0 {
		t.Fatal("untrusted CA bypass")
	}
	f.mu.Lock()
	count := len(f.observations)
	f.mu.Unlock()
	if count != 0 {
		t.Fatal("unauthorized attempt affected DATA state")
	}
}
