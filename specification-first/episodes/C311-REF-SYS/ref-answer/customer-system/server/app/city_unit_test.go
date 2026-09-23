package app

import (
	"bytes"
	"strings"
	"testing"

	"golang.org/x/crypto/bcrypt"
)

func TestPasswordMaterialSupportsAllowedUnicodeLength(t *testing.T) {
	password := strings.Repeat("界", 125) + "A1!"
	if code := validPassword(password); code != "" {
		t.Fatalf("valid 128-character password rejected: %s", code)
	}
	hash, err := bcrypt.GenerateFromPassword(passwordMaterial(password), bcrypt.DefaultCost)
	if err != nil {
		t.Fatal(err)
	}
	if err := bcrypt.CompareHashAndPassword(hash, passwordMaterial(password)); err != nil {
		t.Fatal(err)
	}
}

func TestFederatedConstituentCannotImportStaffRole(t *testing.T) {
	claims := federatedClaims{Subject: "subject", Email: "person@example.test", DisplayName: "Person", ActorType: "constituent", Roles: []string{"platform_administrator"}}
	if normaliseFederatedClaims(&claims) {
		t.Fatal("constituent assertion with a staff role was accepted")
	}
	claims.Roles = []string{"constituent"}
	if !normaliseFederatedClaims(&claims) {
		t.Fatal("valid constituent assertion was rejected")
	}
}

func TestCSVUsesCRLFAndQuotesFields(t *testing.T) {
	payload := csvBytes([]string{"one", "two"}, [][]string{{"plain", "comma,value"}})
	if bytes.Contains(payload, []byte("\n")) && bytes.Contains(bytes.ReplaceAll(payload, []byte("\r\n"), nil), []byte("\n")) {
		t.Fatal("CSV contained a bare line feed")
	}
	if !bytes.Contains(payload, []byte(`"comma,value"`)) {
		t.Fatal("CSV field was not quoted")
	}
}

func TestHTMLSanitisationRetainsTextAndSafeMarkup(t *testing.T) {
	clean := sanitizeHTML(`<p onclick="bad()">Hello<script>alert(1)</script><a href="javascript:bad()">world</a></p>`)
	if clean != "<p>Helloalert(1)<a>world</a></p>" {
		t.Fatalf("unexpected sanitised HTML: %s", clean)
	}
}

func TestLocalLoginIdentifierIsDistinctFromVerifiedEmail(t *testing.T) {
	account := &Account{ID: "account-1", LoginIdentifier: "resident.user", Email: "resident@example.test"}
	state := &CityState{
		Accounts:   map[string]*Account{account.ID: account},
		LoginIndex: map[string]string{account.LoginIdentifier: account.ID},
		EmailIndex: map[string]string{account.Email: account.ID},
	}
	for _, value := range []string{"resident.user", "RESIDENT.USER", "resident@example.test"} {
		if got := state.accountByLoginIdentifier(value); got != account {
			t.Fatalf("sign-in identifier %q did not resolve the account", value)
		}
	}
	if got := state.accountByLoginIdentifier("unknown"); got != nil {
		t.Fatal("unknown login identifier resolved an account")
	}
}

func TestLocalLoginIdentifierFormat(t *testing.T) {
	for _, value := range []string{"abc", "resident.user", "resident_user-2"} {
		if !loginIdentifierPattern.MatchString(value) {
			t.Fatalf("valid login identifier rejected: %q", value)
		}
	}
	for _, value := range []string{"ab", "resident@example.test", "contains space", strings.Repeat("a", 65)} {
		if loginIdentifierPattern.MatchString(value) {
			t.Fatalf("invalid login identifier accepted: %q", value)
		}
	}
}
