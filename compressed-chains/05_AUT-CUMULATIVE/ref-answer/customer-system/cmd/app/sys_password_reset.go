package main

import (
	"crypto/sha256"
	"crypto/tls"
	"crypto/x509"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"net"
	"net/http"
	"net/smtp"
	"net/url"
	"os"
	"strings"
	"time"
)

func registerSYSPasswordReset(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/auth/password-reset", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		w.Header().Set("Referrer-Policy", "no-referrer")
		w.Header().Set("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
		_, _ = io.WriteString(w, sysPasswordResetPage)
	})
	// SYS work-order 10.10-10.16: both public paths share non-enumerating,
	// single-use token issuance; only the digest enters durable state.
	request := func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		var input struct {
			Email string `json:"email"`
		}
		_ = json.NewDecoder(io.LimitReader(r.Body, 1<<20)).Decode(&input)
		response := map[string]string{"status": "sent"}
		email := strings.ToLower(strings.TrimSpace(input.Email))
		s.mu.Lock()
		account, exists := s.users[email]
		if !exists || !account.Active {
			s.mu.Unlock()
			jsonResponse(w, http.StatusAccepted, response)
			return
		}
		token, err := newSessionToken()
		if err != nil {
			s.mu.Unlock()
			jsonResponse(w, http.StatusAccepted, response)
			return
		}
		for digest, previous := range s.resetTokens {
			if previous.Email == account.Email {
				delete(s.resetTokens, digest)
			}
		}
		digest := resetTokenDigest(token)
		s.resetTokens[digest] = resetToken{Email: account.Email, ExpiresAt: time.Now().Add(15 * time.Minute)}
		s.saveLocked()
		s.mu.Unlock()
		if err := s.deliverMail(account.Email, "City311 password reset", "Reset your City311 password using this link:\n"+sysPasswordResetLink(token)); err != nil {
			s.mu.Lock()
			delete(s.resetTokens, digest)
			s.saveLocked()
			s.mu.Unlock()
		}
		jsonResponse(w, http.StatusAccepted, response)
	}
	for _, path := range []string{"/api/v1/auth/password-reset/request", "/api/v1/auth/password/reset/request"} {
		mux.HandleFunc(path, request)
	}
	// SYS work-order 10.17-10.21: expiry, one-time use and all-session
	// revocation are checked against the server's current state.
	confirm := func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		var input struct {
			Token       string `json:"token"`
			NewPassword string `json:"new_password"`
		}
		if json.NewDecoder(io.LimitReader(r.Body, 1<<20)).Decode(&input) != nil {
			sysValidationError(w, "body", "INVALID_FORMAT")
			return
		}
		if code := passwordValidationCode(input.NewPassword); code != "" {
			sysValidationError(w, "new_password", code)
			return
		}
		s.mu.Lock()
		digest := resetTokenDigest(input.Token)
		reset, exists := s.resetTokens[digest]
		if !exists || reset.Used || !s.users[reset.Email].Active {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "INVALID_RESET_TOKEN"})
			return
		}
		if !time.Now().Before(reset.ExpiresAt) {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "EXPIRED_RESET_TOKEN"})
			return
		}
		account := s.users[reset.Email]
		hash, err := hashPassword(input.NewPassword)
		if err != nil {
			s.mu.Unlock()
			apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "password unavailable", true)
			return
		}
		account.Password, account.PasswordHash = "", hash
		s.users[account.Email] = account
		reset.Used = true
		s.resetTokens[digest] = reset
		for token, owner := range s.sessions {
			if owner == account.Email {
				delete(s.sessions, token)
				delete(s.sessionTimes, token)
			}
		}
		s.recordLocked(account.Email, account.Email, "password.reset", sysRequestAuditMetadata(w, r, nil))
		s.mu.Unlock()
		_ = s.deliverMail(account.Email, "City311 password changed", "Your City311 password was reset.")
		jsonResponse(w, http.StatusOK, map[string]string{"status": "reset"})
	}
	for _, path := range []string{"/api/v1/auth/password-reset/confirm", "/api/v1/auth/password/reset/confirm"} {
		mux.HandleFunc(path, confirm)
	}
}

func sysPasswordResetLink(token string) string {
	base := strings.TrimRight(os.Getenv("APP_BASE_URL"), "/")
	return base + "/auth/password-reset?token=" + url.QueryEscape(token)
}

const sysPasswordResetPage = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="referrer" content="no-referrer"><title>Reset your City311 password</title><h1>Reset your password</h1><form id="reset"><label>New password <input id="password" type="password" required minlength="12" maxlength="128" autocomplete="new-password"></label><button type="submit">Reset password</button></form><p id="status" role="status"></p><script>
const token = new URLSearchParams(location.search).get('token');
history.replaceState(null, '', location.pathname);
document.getElementById('reset').addEventListener('submit', async event => {
 event.preventDefault();
 const status = document.getElementById('status');
 try {
  const response = await fetch('/api/v1/auth/password-reset/confirm', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({token:token || '',new_password:document.getElementById('password').value})});
  const body = await response.json();
  status.textContent = response.ok ? 'Password reset. You can now sign in.' : (body.error || 'Password reset failed.');
  if (response.ok) document.getElementById('reset').reset();
 } catch (_) { status.textContent = 'Service unavailable. Please try again.'; }
});
</script></html>`

func resetTokenDigest(token string) string {
	sum := sha256.Sum256([]byte(token))
	return hex.EncodeToString(sum[:])
}

func (s *state) deliverMail(to, subject, body string) error {
	if s.sendMail != nil {
		return s.sendMail(to, subject, body)
	}
	return sendCityMail(to, subject, body)
}

func sendCityMail(to, subject, body string) error {
	addr := os.Getenv("MAIL_SMTP_ADDR")
	host, _, err := net.SplitHostPort(addr)
	if err != nil {
		return err
	}
	connection, err := net.DialTimeout("tcp", addr, 5*time.Second)
	if err != nil {
		return err
	}
	_ = connection.SetDeadline(time.Now().Add(10 * time.Second))
	client, err := smtp.NewClient(connection, host)
	if err != nil {
		_ = connection.Close()
		return err
	}
	defer client.Close()
	tlsConfig := &tls.Config{ServerName: host, MinVersion: tls.VersionTLS12}
	if caPath := os.Getenv("SSL_CERT_FILE"); caPath != "" {
		roots, err := x509.SystemCertPool()
		if err != nil {
			return err
		}
		ca, err := os.ReadFile(caPath)
		if err != nil {
			return err
		}
		if !roots.AppendCertsFromPEM(ca) {
			return errors.New("configured SMTP CA file contains no certificates")
		}
		tlsConfig.RootCAs = roots
	}
	if err := client.StartTLS(tlsConfig); err != nil {
		return err
	}
	if err := client.Auth(smtp.PlainAuth("", os.Getenv("MAIL_SMTP_USERNAME"), os.Getenv("MAIL_SMTP_PASSWORD"), host)); err != nil {
		return err
	}
	from := os.Getenv("MAIL_SENDER")
	if err := client.Mail(from); err != nil {
		return err
	}
	if err := client.Rcpt(to); err != nil {
		return err
	}
	writer, err := client.Data()
	if err != nil {
		return err
	}
	_, err = io.WriteString(writer, "From: "+from+"\r\nTo: "+to+"\r\nSubject: "+subject+"\r\n\r\n"+body+"\r\n")
	if closeErr := writer.Close(); err == nil {
		err = closeErr
	}
	return err
}
