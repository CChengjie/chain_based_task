package main

import (
	"bufio"
	"crypto/sha256"
	"crypto/subtle"
	"crypto/tls"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net"
	"net/http"
	"net/mail"
	"net/textproto"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"time"
)

type c311SMTPObservation struct {
	DeliveryKey string `json:"delivery_key"`
	BodySHA256  string `json:"body_sha256"`
	Code        int    `json:"smtp_code"`
	AcceptedAt  string `json:"accepted_at,omitempty"`
}
type c311SMTPFault struct {
	mu                            sync.Mutex
	code                          int
	accepted                      map[string]string
	observations                  []c311SMTPObservation
	username, password, stateFile string
	certificate                   tls.Certificate
}
type c311SMTPPersisted struct {
	Code         int                   `json:"code"`
	Accepted     map[string]string     `json:"accepted"`
	Observations []c311SMTPObservation `json:"observations"`
}

func registerC311SMTPFault(mux *http.ServeMux) error {
	address := os.Getenv("C311_SMTP_FAULT_ADDR")
	if address == "" {
		return nil
	}
	certificate, err := tls.LoadX509KeyPair(os.Getenv("C311_SMTP_FAULT_CERT_FILE"), os.Getenv("C311_SMTP_FAULT_KEY_FILE"))
	if err != nil {
		return fmt.Errorf("SMTP fault certificate unavailable: %w", err)
	}
	username, password := os.Getenv("C311_SMTP_FAULT_USERNAME"), os.Getenv("C311_SMTP_FAULT_PASSWORD")
	if username == "" || password == "" {
		return fmt.Errorf("SMTP fault consumer credentials required")
	}
	f := &c311SMTPFault{code: 250, accepted: map[string]string{}, username: username, password: password, certificate: certificate, stateFile: os.Getenv("C311_SMTP_FAULT_STATE_FILE")}
	if f.stateFile != "" {
		raw, e := os.ReadFile(f.stateFile)
		if e == nil {
			var p c311SMTPPersisted
			if json.Unmarshal(raw, &p) != nil || !c311SMTPAllowed(p.Code) {
				return fmt.Errorf("invalid SMTP fault persisted state")
			}
			f.code = p.Code
			f.observations = p.Observations
			if p.Accepted != nil {
				f.accepted = p.Accepted
			}
		} else if !os.IsNotExist(e) {
			return e
		}
	}
	listener, err := net.Listen("tcp", address)
	if err != nil {
		return err
	}
	f.registerControl(mux)
	go f.serve(listener)
	return nil
}
func c311SMTPAllowed(code int) bool {
	return code == 250 || code == 421 || code == 451 || code == 550 || code == 553
}
func (f *c311SMTPFault) registerControl(mux *http.ServeMux) {
	mux.HandleFunc("/__fixture/v1/c311/smtp-fault", func(w http.ResponseWriter, r *http.Request) {
		if !requireControl(w, r) {
			return
		}
		if !requireMethod(w, r, "POST") {
			return
		}
		var body struct {
			Code int `json:"code"`
		}
		d := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1024))
		d.DisallowUnknownFields()
		if d.Decode(&body) != nil || !c311SMTPAllowed(body.Code) {
			errorOut(w, 422, "VALIDATION_ERROR", "supported SMTP code required", false)
			return
		}
		f.mu.Lock()
		old := f.code
		f.code = body.Code
		err := f.saveLocked()
		if err != nil {
			f.code = old
		}
		f.mu.Unlock()
		if err != nil {
			errorOut(w, 503, "TEMPORARILY_UNAVAILABLE", "fault persistence unavailable", true)
			return
		}
		jsonOut(w, 200, map[string]string{"status": "configured"})
	})
	mux.HandleFunc("/__fixture/v1/c311/smtp-observations", func(w http.ResponseWriter, r *http.Request) {
		if !requireControl(w, r) || !requireMethod(w, r, "GET") {
			return
		}
		f.mu.Lock()
		rows := append([]c311SMTPObservation{}, f.observations...)
		f.mu.Unlock()
		jsonOut(w, 200, map[string]any{"items": rows})
	})
}
func (f *c311SMTPFault) saveLocked() error {
	if f.stateFile == "" {
		return nil
	}
	raw, err := json.Marshal(c311SMTPPersisted{f.code, f.accepted, f.observations})
	if err != nil {
		return err
	}
	if err = os.MkdirAll(filepath.Dir(f.stateFile), 0700); err != nil {
		return err
	}
	tmp, err := os.CreateTemp(filepath.Dir(f.stateFile), "smtp-fault-*.tmp")
	if err != nil {
		return err
	}
	name := tmp.Name()
	defer os.Remove(name)
	if err = tmp.Chmod(0600); err == nil {
		_, err = tmp.Write(raw)
	}
	if err == nil {
		err = tmp.Sync()
	}
	closeErr := tmp.Close()
	if err == nil {
		err = closeErr
	}
	if err != nil {
		return err
	}
	return os.Rename(name, f.stateFile)
}
func (f *c311SMTPFault) serve(listener net.Listener) {
	for {
		conn, err := listener.Accept()
		if err != nil {
			return
		}
		go f.conversation(conn)
	}
}
func (f *c311SMTPFault) conversation(conn net.Conn) {
	defer conn.Close()
	_ = conn.SetDeadline(time.Now().Add(15 * time.Second))
	reader := bufio.NewReader(io.LimitReader(conn, 4*1024*1024))
	reply := func(s string) error { _, e := io.WriteString(conn, s+"\r\n"); return e }
	_ = reply("220 city311 SMTP protocol fixture")
	secure, authed, from, recipient := false, false, false, false
	for {
		line, err := reader.ReadString('\n')
		if err != nil || len(line) > 8192 {
			return
		}
		command := strings.ToUpper(strings.TrimSpace(line))
		switch {
		case strings.HasPrefix(command, "EHLO "):
			if !secure {
				_ = reply("250-city311\r\n250 STARTTLS")
			} else {
				_ = reply("250-city311\r\n250 AUTH PLAIN")
			}
		case command == "STARTTLS":
			if secure {
				_ = reply("503 TLS already active")
				continue
			}
			_ = reply("220 begin TLS")
			tlsConn := tls.Server(conn, &tls.Config{Certificates: []tls.Certificate{f.certificate}, MinVersion: tls.VersionTLS12})
			if tlsConn.Handshake() != nil {
				return
			}
			conn = tlsConn
			reader = bufio.NewReader(io.LimitReader(conn, 4*1024*1024))
			secure = true
			authed = false
		case strings.HasPrefix(command, "AUTH PLAIN"):
			if !secure {
				_ = reply("538 encryption required")
				continue
			}
			parts := strings.Fields(strings.TrimSpace(line))
			var encoded string
			if len(parts) == 2 {
				_ = reply("334 ")
				auth, e := reader.ReadString('\n')
				if e != nil {
					return
				}
				encoded = strings.TrimSpace(auth)
			} else if len(parts) == 3 {
				encoded = parts[2]
			} else {
				_ = reply("501 invalid AUTH")
				continue
			}
			decoded, e := base64.StdEncoding.DecodeString(encoded)
			fields := strings.Split(string(decoded), "\x00")
			valid := e == nil && len(fields) == 3
			if valid {
				valid = (fields[0] == "" || fields[0] == f.username) && subtle.ConstantTimeCompare([]byte(fields[1]), []byte(f.username)) == 1 && subtle.ConstantTimeCompare([]byte(fields[2]), []byte(f.password)) == 1
			}
			if !valid {
				_ = reply("535 authentication failed")
				continue
			}
			authed = true
			_ = reply("235 authenticated")
		case strings.HasPrefix(command, "MAIL FROM:"):
			if !authed {
				_ = reply("530 authentication required")
				continue
			}
			from = true
			recipient = false
			_ = reply("250 sender accepted")
		case strings.HasPrefix(command, "RCPT TO:"):
			if !authed || !from {
				_ = reply("503 sender required")
				continue
			}
			recipient = true
			_ = reply("250 recipient accepted")
		case command == "DATA":
			if !authed || !from || !recipient {
				_ = reply("503 envelope required")
				continue
			}
			_ = reply("354 end with dot")
			dot := textproto.NewReader(reader).DotReader()
			body, e := io.ReadAll(io.LimitReader(dot, 1024*1024+1))
			if e != nil || len(body) > 1024*1024 {
				_ = reply("552 message too large")
				return
			}
			code := f.finish(body)
			_ = reply(fmt.Sprintf("%d %s", code, c311SMTPDescription(code)))
			from = false
			recipient = false
			if code == 421 {
				return
			}
		case command == "RSET":
			from = false
			recipient = false
			_ = reply("250 reset")
		case command == "NOOP":
			_ = reply("250 ok")
		case command == "QUIT":
			_ = reply("221 closing")
			return
		default:
			_ = reply("500 unsupported command")
		}
	}
}
func c311SMTPDescription(code int) string {
	switch code {
	case 250:
		return "message accepted"
	case 421:
		return "service temporarily unavailable"
	case 451:
		return "local processing temporarily unavailable"
	case 550:
		return "mailbox unavailable"
	case 553:
		return "mailbox name rejected"
	case 554:
		return "delivery key content conflict"
	default:
		return "temporary persistence failure"
	}
}
func (f *c311SMTPFault) finish(body []byte) int {
	message, err := mail.ReadMessage(strings.NewReader(string(body)))
	if err != nil {
		return 553
	}
	key := message.Header.Get("X-City311-Delivery-Key")
	if key == "" || len(key) > 200 {
		return 553
	}
	sum := sha256.Sum256(body)
	fingerprint := hex.EncodeToString(sum[:])
	f.mu.Lock()
	defer f.mu.Unlock()
	code := f.code
	if previous, ok := f.accepted[key]; ok {
		if previous != fingerprint {
			return 554
		}
		return 250
	}
	row := c311SMTPObservation{DeliveryKey: key, BodySHA256: fingerprint, Code: code}
	if code == 250 {
		row.AcceptedAt = time.Now().UTC().Format(time.RFC3339Nano)
		f.accepted[key] = fingerprint
	}
	f.observations = append(f.observations, row)
	if f.saveLocked() != nil {
		f.observations = f.observations[:len(f.observations)-1]
		if code == 250 {
			delete(f.accepted, key)
		}
		return 451
	}
	return code
}
