package app

// Gateway protections: Section 9, and the authentication and authorisation stages of provision 8.2.

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"net/http"
	"net/url"
	"slices"
	"strconv"
	"strings"
	"sync"
	"time"
)

const csrfCookie = "city311_csrf"
const csrfHeader = "X-CSRF-Token"

// authenticate establishes the caller for a route. Provisions 12.7 and 12.8 keep the two credential
// kinds apart: a session route ignores a bearer token and a bearer route ignores a session cookie,
// and neither substitutes for the other.
func (server *service) authenticate(request *http.Request, route *Route) (*Principal, *httpFailure) {
	switch route.Auth {
	case authPublic:
		// A public route still resolves a session where one is present, because the accepted
		// system's public routes vary by the signed-in actor's preferred language.
		account, token := server.sessionPrincipal(request)
		return &Principal{Account: account, Session: token, Mode: authPublic}, nil

	case authSession:
		if strings.TrimSpace(request.Header.Get("Authorization")) != "" {
			// Provision 12.8: a bearer token is not accepted in place of a session. The token is
			// not consulted at all, so a caller cannot reach a session operation with one.
			return nil, failureUnauthenticated()
		}
		account, token := server.sessionPrincipal(request)
		if account == nil {
			return nil, failureUnauthenticated()
		}
		return &Principal{Account: account, Session: token, Mode: authSession}, nil

	case authBearer:
		if _, err := request.Cookie(sessionCookie); err == nil {
			// Provision 12.7: a session cookie is not accepted in place of a token. The cookie's
			// presence is not itself a failure; the absence of a token is.
			if strings.TrimSpace(request.Header.Get("Authorization")) == "" {
				return nil, failureUnauthenticated()
			}
		}
		return server.bearerPrincipal(request)

	case authSignature:
		// The signature is checked by the sink handler, which needs the exact body
		// (provision 11.4). The gateway admits the request unauthenticated (provision 11.1).
		return &Principal{Mode: authSignature}, nil

	case authBasic:
		return &Principal{Mode: authBasic}, nil
	}
	return &Principal{Mode: authPublic}, nil
}

// authorise is the authorisation stage. Authority is decided here, on the server, when the
// operation is attempted (provision 2.16), and it is decided from the route's declaration so that
// one table governs both the enforcement and the route listing of provision 9.10.
func (server *service) authorise(route *Route, principal *Principal) *httpFailure {
	if len(route.Scopes) > 0 {
		if principal.Client == nil {
			return failureUnauthenticated()
		}
		for _, scope := range route.Scopes {
			if !principal.hasScope(scope) {
				// Provision 12.4.
				return &httpFailure{Status: http.StatusForbidden, Value: "INSUFFICIENT_SCOPE",
					Message: "The token does not carry the scope this operation requires."}
			}
		}
	}
	if len(route.Roles) > 0 {
		if principal.Account == nil {
			return failureUnauthenticated()
		}
		if !hasRole(principal.Account, route.Roles...) {
			return failureForbidden()
		}
	}
	return nil
}

// ---------------------------------------------------------------------------
// Cross-site request forgery: provisions 9.1 and 9.2.

// csrfToken derives a per-session token. A double-submit token is used: the value is carried in a
// cookie and repeated in a header, and it is bound to the session so a token minted for one session
// is not valid for another.
//
// The work order requires the token (provision 9.1) and fixes what happens without it
// (provision 9.2) but does not say how a caller obtains one, what it is called, or which operations
// count as browser operations. The public token operation and route declarations below expose the
// accepted system's chosen double-submit boundary.
func (server *service) csrfToken(session string) string {
	mac := hmac.New(sha256.New, []byte(server.config.SessionSecret))
	mac.Write([]byte("city311-csrf\x00" + session))
	return base64.RawURLEncoding.EncodeToString(mac.Sum(nil)[:24])
}

// localOriginProtected lists the no-session local operations governed by provision 9.19.
var localOriginProtected = map[string]bool{
	"POST /api/v1/session":                     true,
	"POST /api/v1/accounts":                    true,
	"POST /api/v1/auth/password-reset/request": true,
	"POST /api/v1/auth/password-reset/confirm": true,
	"POST /api/v1/auth/account-link/confirm":   true,
	"POST /api/v1/auth/account-link/decline":   true,
}

func (server *service) checkCSRF(request *http.Request, route *Route, principal *Principal) *httpFailure {
	if !route.StateChanging {
		return nil
	}
	key := route.Method + " " + route.Path
	// Bearer and signature calls do not carry an ambient browser session (provisions 9.20 and 11.1).
	if route.Auth == authBearer || route.Auth == authSignature {
		return nil
	}
	if principal.Session == "" {
		if localOriginProtected[key] && request.Header.Get("Origin") != server.allowedOrigin() {
			return failureForbidden()
		}
		// Protocol callbacks are governed by OIDC state or SAML request correlation (9.21).
		return nil
	}
	presented := request.Header.Get(csrfHeader)
	cookie, err := request.Cookie(csrfCookie)
	expected := server.csrfToken(principal.Session)
	if presented == "" || err != nil || cookie.Value == "" ||
		!hmac.Equal([]byte(presented), []byte(expected)) ||
		!hmac.Equal([]byte(cookie.Value), []byte(expected)) {
		// Provision 9.2 sends this to the outcome in provision 2.17, which is 401 UNAUTHENTICATED
		// rather than the 403 a failed authorisation would give.
		return failureUnauthenticated()
	}
	return nil
}

// issueCSRFToken serves the token to a signed-in caller. Provision 9.1 needs the caller to be able
// to obtain one; nothing in the work order says how, so this operation exists.
func (server *service) issueCSRFToken(writer http.ResponseWriter, request *http.Request) {
	principal := principalFrom(request)
	token := server.csrfToken(principal.Session)
	http.SetCookie(writer, &http.Cookie{
		Name: csrfCookie, Value: token, Path: "/", HttpOnly: false,
		SameSite: http.SameSiteLaxMode, Secure: strings.HasPrefix(server.config.APPBaseURL, "https://"),
	})
	writeJSON(writer, http.StatusOK, map[string]any{"csrf_token": token, "header": csrfHeader})
}

// ---------------------------------------------------------------------------
// Cross-origin: provisions 9.3 to 9.5.

// allowedOrigin is the origin of the supplied APP_BASE_URL value and no other (provision 9.4).
func (server *service) allowedOrigin() string {
	parsed, err := url.Parse(server.config.APPBaseURL)
	if err != nil {
		return ""
	}
	return parsed.Scheme + "://" + parsed.Host
}

// applyCORS adds the cross-origin headers, and adds them only for the admitted origin. A request
// from any other origin receives no permissive header at all (provision 9.5).
func (server *service) applyCORS(writer http.ResponseWriter, request *http.Request) {
	origin := request.Header.Get("Origin")
	if origin == "" {
		return
	}
	writer.Header().Add("Vary", "Origin")
	if origin != server.allowedOrigin() {
		return
	}
	writer.Header().Set("Access-Control-Allow-Origin", origin)
	writer.Header().Set("Access-Control-Allow-Credentials", "true")
}

func (server *service) writePreflight(writer http.ResponseWriter, request *http.Request) {
	origin := request.Header.Get("Origin")
	writer.Header().Add("Vary", "Origin")
	if origin != "" && origin == server.allowedOrigin() {
		writer.Header().Set("Access-Control-Allow-Origin", origin)
		writer.Header().Set("Access-Control-Allow-Credentials", "true")
		writer.Header().Set("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
		writer.Header().Set("Access-Control-Allow-Headers", "Content-Type, If-Match, Authorization, X-Request-Id, "+csrfHeader)
		writer.Header().Set("Access-Control-Max-Age", "600")
	}
	// The preflight is answered whether or not the origin is admitted (provision 9.3); what
	// differs is whether it carries a permissive header (provision 9.5).
	writer.WriteHeader(http.StatusNoContent)
}

// ---------------------------------------------------------------------------
// Rate limiting: provisions 9.6 to 9.9, at the rate provision 18.7 takes from provision 13.11.

const publishedRatePerMinute = 60

type rateLimiter struct {
	mu      sync.Mutex
	windows map[string][]time.Time
	limit   int
}

func newRateLimiter(limit int) *rateLimiter {
	return &rateLimiter{windows: map[string][]time.Time{}, limit: limit}
}

// allow reports whether the caller is within its rate, and how long until a slot frees.
func (limiter *rateLimiter) allow(key string) (bool, int) {
	limiter.mu.Lock()
	defer limiter.mu.Unlock()
	now := time.Now()
	cutoff := now.Add(-time.Minute)
	kept := limiter.windows[key][:0]
	for _, instant := range limiter.windows[key] {
		if instant.After(cutoff) {
			kept = append(kept, instant)
		}
	}
	limiter.windows[key] = kept
	if len(kept) >= limiter.limit {
		// Provision 9.8 wants whole seconds, and never zero, or the caller would retry at once.
		wait := int(kept[0].Add(time.Minute).Sub(now).Seconds()) + 1
		if wait < 1 {
			wait = 1
		}
		return false, wait
	}
	limiter.windows[key] = append(limiter.windows[key], now)
	return true, 0
}

func (server *service) checkRate(writer http.ResponseWriter, route *Route, principal *Principal) *httpFailure {
	if !route.RateLimited {
		return nil
	}
	// Provision 9.6 sets the rate for each integration client, so the key is the client and a
	// caller that is not an integration client is not rate limited by it.
	if principal.Client == nil {
		return nil
	}
	allowed, wait := server.limiter.allow(principal.Client.ClientID)
	if allowed {
		return nil
	}
	return &httpFailure{
		Status:  http.StatusTooManyRequests,
		Value:   "RATE_LIMITED",
		Message: "The published request rate for this integration client has been exceeded.",
		Headers: map[string]string{"Retry-After": strconv.Itoa(wait)},
	}
}

// ---------------------------------------------------------------------------
// The route listing: provisions 9.10 and 9.11.

func (server *service) routeListing(writer http.ResponseWriter, request *http.Request) {
	routes := server.gateway.Routes()
	items := make([]map[string]any, 0, len(routes))
	for _, route := range routes {
		// Provision 9.11: the listing carries the declaration and never a value. No credential or
		// signing secret is held on a Route, so there is none to leak here.
		item := map[string]any{
			"method":              route.Method,
			"path":                route.Path,
			"boundary_key":        route.Root,
			"authentication_mode": string(route.Auth),
			"rate_limited":        route.RateLimited,
		}
		if len(route.Roles) > 0 {
			item["required_roles"] = route.Roles
		}
		if len(route.Scopes) > 0 {
			item["required_scopes"] = route.Scopes
		}
		items = append(items, item)
	}
	writeJSON(writer, http.StatusOK, map[string]any{
		"items":           items,
		"next_page_token": nil,
		"total_count":     len(items),
		"applied_filters": []any{},
		"sort":            []string{"path", "method"},
	})
}

func hexHMAC(key, message []byte) string {
	mac := hmac.New(sha256.New, key)
	mac.Write(message)
	return hex.EncodeToString(mac.Sum(nil))
}

func sortedCopy(values []string) []string {
	copied := slices.Clone(values)
	slices.Sort(copied)
	return copied
}
