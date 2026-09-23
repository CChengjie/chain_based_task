package app

// Paging: provisions 6.10 to 6.15 and 13.4 to 13.8.

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"strconv"
	"strings"
)

// pageCursor is what a page token carries. It is opaque to the caller (provision 6.13): the token
// is a signed, encoded form and its contents are not part of any interface.
//
// The token is bound to the query it came from with a fingerprint, so a token presented against a
// different filter or sort is unrecognised (provision 6.15) rather than silently misapplied.
type pageCursor struct {
	After       string   `json:"a"`
	Fingerprint string   `json:"f"`
	SnapshotIDs []string `json:"s,omitempty"`
}

var errUnrecognisedToken = errors.New("paging: unrecognised page token")

type pageTokens struct{ key []byte }

// newPageTokens keys token signing from the deployment's session secret. A page token is not a
// stored secret under provision 2.14, but signing it is what makes provision 6.15 answerable:
// an unrecognised token is one whose signature does not verify.
func newPageTokens(sessionSecret string) *pageTokens {
	sum := sha256.Sum256([]byte("city311-page-token\x00" + sessionSecret))
	return &pageTokens{key: sum[:]}
}

func (tokens *pageTokens) encode(cursor *pageCursor) any {
	if cursor == nil {
		return nil
	}
	payload, err := json.Marshal(cursor)
	if err != nil {
		return nil
	}
	mac := hmac.New(sha256.New, tokens.key)
	mac.Write(payload)
	signed := append(payload, mac.Sum(nil)[:16]...)
	return base64.RawURLEncoding.EncodeToString(signed)
}

func (tokens *pageTokens) decode(value, fingerprint string) (*pageCursor, error) {
	if value == "" {
		return nil, nil
	}
	raw, err := base64.RawURLEncoding.DecodeString(value)
	if err != nil || len(raw) <= 16 {
		return nil, errUnrecognisedToken
	}
	payload, signature := raw[:len(raw)-16], raw[len(raw)-16:]
	mac := hmac.New(sha256.New, tokens.key)
	mac.Write(payload)
	if !hmac.Equal(signature, mac.Sum(nil)[:16]) {
		return nil, errUnrecognisedToken
	}
	cursor := &pageCursor{}
	if err := json.Unmarshal(payload, cursor); err != nil {
		return nil, errUnrecognisedToken
	}
	if cursor.Fingerprint != fingerprint {
		return nil, errUnrecognisedToken
	}
	return cursor, nil
}

// queryFingerprint binds a page token to the filters, sort and scope it was issued under.
func queryFingerprint(parts ...string) string {
	sum := sha256.Sum256([]byte(strings.Join(parts, "\x00")))
	return base64.RawURLEncoding.EncodeToString(sum[:8])
}

// resolvePageSize applies provisions 6.10, 6.11 and 6.12. An absent page_size takes the supplied
// EXPORT_PAGE_SIZE_DEFAULT value, which provision 6.11 names for every list and not only the
// export of Section 13.
func resolvePageSize(request *http.Request, fallback int) (int, *fieldError) {
	raw := request.URL.Query().Get("page_size")
	if raw == "" {
		return fallback, nil
	}
	value, err := strconv.Atoi(raw)
	if err != nil {
		// Provision 6.12 names OUT_OF_RANGE for a value outside the range. A value that is not a
		// number at all is not "outside that range"; it is reported as INVALID_FORMAT.
		// See decision log D-11.
		return 0, &fieldError{Field: "/page_size", Code: "INVALID_FORMAT"}
	}
	if value < 1 || value > 100 {
		return 0, &fieldError{Field: "/page_size", Code: "OUT_OF_RANGE"}
	}
	return value, nil
}

func filtersForResponse(filters []Filter) []map[string]any {
	applied := make([]map[string]any, 0, len(filters))
	for _, filter := range filters {
		applied = append(applied, map[string]any{"field": filter.Field, "operator": filter.Operator, "value": filter.Value})
	}
	return applied
}

func sortForResponse(keys []SortKey) []string {
	if len(keys) == 0 {
		return []string{"id"}
	}
	rendered := make([]string, 0, len(keys))
	for _, key := range keys {
		rendered = append(rendered, key.String())
	}
	return rendered
}

func fingerprintOf(query ListQuery, extra string) string {
	parts := []string{query.Model, extra}
	for _, filter := range query.Filters {
		parts = append(parts, fmt.Sprintf("%s|%s|%v", filter.Field, filter.Operator, filter.Value))
	}
	parts = append(parts, "sort")
	for _, key := range query.Sort {
		parts = append(parts, key.String())
	}
	return queryFingerprint(parts...)
}
