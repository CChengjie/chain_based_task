package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"os"
)

// Bind the CSRF token to the session without persisting a second credential.
func sessionCSRF(token string) string {
	if token == "" {
		return ""
	}
	mac := hmac.New(sha256.New, []byte(os.Getenv("SESSION_SECRET")))
	mac.Write([]byte("csrf:" + token))
	return hex.EncodeToString(mac.Sum(nil))
}
