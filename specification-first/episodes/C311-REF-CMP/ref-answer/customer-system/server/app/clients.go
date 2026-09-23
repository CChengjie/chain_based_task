package app

// Integration clients: Section 12.
//
// Provisions 12.1 and 12.2 put token issuance and validation at the City's identity provider.
// Provisions 12.5, 12.9 and 12.10 need City311 itself to hold a client's identity, its granted
// scopes and whether it has been revoked, because an identity provider's token says nothing about
// a City311-side revocation. Nothing in the work order says how an integration client comes to be
// registered here, or what revokes one. See REPORT.md finding F-07 and decision log D-17.

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"slices"
	"strings"
	"sync"
	"time"

	"github.com/coreos/go-oidc/v3/oidc"
)

// supportedScopes is the list fixed by provision 12.3.
var supportedScopes = []string{"service_requests.write", "crm.export", "workflow.execute"}

// IntegrationClient is City311's own record of a client the City's identity provider issues tokens
// for. It holds no secret: the secret lives at the identity provider, so provision 2.13 has nothing
// to exclude here.
type IntegrationClient struct {
	ClientID      string    `json:"client_id"`
	DisplayName   string    `json:"display_name"`
	GrantedScopes []string  `json:"granted_scopes"`
	Active        bool      `json:"active"`
	CreatedAt     time.Time `json:"created_at"`
	UpdatedAt     time.Time `json:"updated_at"`
}

const clientSchema = `
CREATE TABLE IF NOT EXISTS integration_client (
	client_id text PRIMARY KEY,
	display_name text NOT NULL,
	granted_scopes jsonb NOT NULL,
	active boolean NOT NULL DEFAULT true,
	created_at timestamptz NOT NULL,
	updated_at timestamptz NOT NULL
);
`

type ClientRegistry struct {
	db       *sql.DB
	config   Config
	logger   *JSONLogger
	mu       sync.RWMutex
	verifier *oidc.IDTokenVerifier
	provider *oidc.Provider
}

func NewClientRegistry(db *sql.DB, config Config, logger *JSONLogger) *ClientRegistry {
	return &ClientRegistry{db: db, config: config, logger: logger}
}

// Prepare creates the registry and provisions the one client the supplied runtime carries.
// Repeating it neither duplicates nor replaces what is there (provision 2.11), and in particular a
// client that has since been revoked is not re-enabled by a restart.
func (registry *ClientRegistry) Prepare(ctx context.Context) error {
	if _, err := registry.db.ExecContext(ctx, clientSchema); err != nil {
		return err
	}
	scopes, err := json.Marshal(supportedScopes)
	if err != nil {
		return err
	}
	// The supplied OIDC_CLIENT_ID is the client the City's identity provider issues integration
	// tokens under (runtime/README.md, "Integration-client tokens"). Taking it as the registered
	// integration client is a guess; the work order names no registration path.
	_, err = registry.db.ExecContext(ctx,
		`INSERT INTO integration_client (client_id, display_name, granted_scopes, active, created_at, updated_at)
		 VALUES ($1, $2, $3, true, now(), now()) ON CONFLICT (client_id) DO NOTHING`,
		registry.config.OIDCClientID, "City311 records office integration", scopes)
	return err
}

// discover resolves the City's identity provider once and keeps the key set. The identity provider
// being unreachable does not end the process (B/current-system.md), so discovery is lazy and a
// failure is reported as a temporarily unavailable dependency rather than a bad token.
func (registry *ClientRegistry) discover(ctx context.Context) (*oidc.IDTokenVerifier, error) {
	registry.mu.RLock()
	verifier := registry.verifier
	registry.mu.RUnlock()
	if verifier != nil {
		return verifier, nil
	}
	provider, err := oidc.NewProvider(ctx, registry.config.OIDCIssuerURL)
	if err != nil {
		return nil, err
	}
	// The audience is checked against the supplied OAUTH_AUDIENCE value below rather than here,
	// because the City's identity provider issues a token whose `aud` is an array carrying both
	// that value and its own `account` audience. See decision log D-18.
	verifier = provider.Verifier(&oidc.Config{SkipClientIDCheck: true})
	registry.mu.Lock()
	registry.provider, registry.verifier = provider, verifier
	registry.mu.Unlock()
	return verifier, nil
}

type bearerClaims struct {
	Issuer    string   `json:"iss"`
	Audience  audience `json:"aud"`
	Subject   string   `json:"sub"`
	ClientID  string   `json:"client_id"`
	AuthParty string   `json:"azp"`
	Scope     string   `json:"scope"`
	ExpiresAt int64    `json:"exp"`
}

// audience reads the `aud` claim, which is a string or an array of strings.
type audience []string

func (value *audience) UnmarshalJSON(data []byte) error {
	var single string
	if err := json.Unmarshal(data, &single); err == nil {
		*value = audience{single}
		return nil
	}
	var many []string
	if err := json.Unmarshal(data, &many); err != nil {
		return err
	}
	*value = many
	return nil
}

// bearerPrincipal validates a bearer token and resolves the integration client behind it.
// Provision 12.2: issuer, audience, signature and expiry are all checked before the operation runs,
// which here means before the pipeline reaches authorisation or the handler.
func (server *service) bearerPrincipal(request *http.Request) (*Principal, *httpFailure) {
	header := strings.TrimSpace(request.Header.Get("Authorization"))
	if header == "" {
		return nil, failureUnauthenticated()
	}
	scheme, raw, found := strings.Cut(header, " ")
	if !found || !strings.EqualFold(scheme, "Bearer") || strings.TrimSpace(raw) == "" {
		return nil, failureUnauthenticated()
	}
	raw = strings.TrimSpace(raw)

	verifier, err := server.clients.discover(request.Context())
	if err != nil {
		server.logger.Event("warn", "identity", "discovery_failed", map[string]any{"error_type": errorType(err)})
		return nil, &httpFailure{Status: http.StatusServiceUnavailable, Value: "TEMPORARILY_UNAVAILABLE",
			Message: "The City's identity provider is unavailable."}
	}

	verified, err := verifier.Verify(request.Context(), raw)
	if err != nil {
		// Provision 12.6 separates an expired token from an otherwise invalid one. The library
		// reports expiry in its message; the token's own `exp` is read back to decide rather than
		// matching on text.
		if tokenExpired(raw) {
			return nil, &httpFailure{Status: http.StatusUnauthorized, Value: "INVALID_TOKEN",
				Message: "The bearer token has expired."}
		}
		return nil, &httpFailure{Status: http.StatusUnauthorized, Value: "INVALID_TOKEN",
			Message: "The bearer token could not be validated."}
	}

	claims := bearerClaims{}
	if err := verified.Claims(&claims); err != nil {
		return nil, &httpFailure{Status: http.StatusUnauthorized, Value: "INVALID_TOKEN",
			Message: "The bearer token could not be read."}
	}
	if !slices.Contains(claims.Audience, server.config.OAuthAudience) {
		return nil, &httpFailure{Status: http.StatusUnauthorized, Value: "INVALID_TOKEN",
			Message: "The bearer token was not issued for this audience."}
	}

	clientID := claims.ClientID
	if clientID == "" {
		clientID = claims.AuthParty
	}
	client, err := server.clients.Get(request.Context(), clientID)
	if err != nil || client == nil || !client.Active {
		// Provisions 12.5 and 12.9: an unregistered or revoked client fails here, and because the
		// registry is read on every request, a revocation affects the very next one.
		return nil, &httpFailure{Status: http.StatusUnauthorized, Value: "INVALID_CLIENT",
			Message: "The integration client is not permitted to call City311."}
	}

	// Provision 12.10: the client's authority is its granted scopes and nothing else. The token's
	// scope string is intersected with both the supported scopes of provision 12.3 and the scopes
	// City311 has granted the client, so a scope the identity provider issues but the City has not
	// granted carries no authority.
	held := []string{}
	for _, scope := range strings.Fields(claims.Scope) {
		if slices.Contains(supportedScopes, scope) && slices.Contains(client.GrantedScopes, scope) {
			held = append(held, scope)
		}
	}
	return &Principal{Client: client, Scopes: held, Mode: authBearer}, nil
}

// tokenExpired reads the `exp` claim of an unverified token. It is only reached once verification
// has already failed, so it decides which of two failures to report and never admits a token.
func tokenExpired(raw string) bool {
	parts := strings.Split(raw, ".")
	if len(parts) != 3 {
		return false
	}
	payload, err := base64URLDecode(parts[1])
	if err != nil {
		return false
	}
	claims := bearerClaims{}
	if json.Unmarshal(payload, &claims) != nil {
		return false
	}
	return claims.ExpiresAt != 0 && time.Now().Unix() > claims.ExpiresAt
}

func (registry *ClientRegistry) Get(ctx context.Context, clientID string) (*IntegrationClient, error) {
	if clientID == "" {
		return nil, errors.New("clients: no client identifier")
	}
	row := registry.db.QueryRowContext(ctx,
		`SELECT client_id, display_name, granted_scopes, active, created_at, updated_at
		 FROM integration_client WHERE client_id = $1`, clientID)
	client := &IntegrationClient{}
	var scopes []byte
	if err := row.Scan(&client.ClientID, &client.DisplayName, &scopes, &client.Active,
		&client.CreatedAt, &client.UpdatedAt); err != nil {
		if errors.Is(err, sql.ErrNoRows) {
			return nil, nil
		}
		return nil, err
	}
	if err := json.Unmarshal(scopes, &client.GrantedScopes); err != nil {
		return nil, err
	}
	return client, nil
}

func (registry *ClientRegistry) List(ctx context.Context) ([]*IntegrationClient, error) {
	rows, err := registry.db.QueryContext(ctx,
		`SELECT client_id, display_name, granted_scopes, active, created_at, updated_at
		 FROM integration_client ORDER BY client_id`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	clients := []*IntegrationClient{}
	for rows.Next() {
		client := &IntegrationClient{}
		var scopes []byte
		if err := rows.Scan(&client.ClientID, &client.DisplayName, &scopes, &client.Active,
			&client.CreatedAt, &client.UpdatedAt); err != nil {
			return nil, err
		}
		if err := json.Unmarshal(scopes, &client.GrantedScopes); err != nil {
			return nil, err
		}
		clients = append(clients, client)
	}
	return clients, rows.Err()
}

// SetActive revokes or restores a client. Provision 12.9: the registry is consulted on every
// bearer request, so the change affects the client's next request and no cache defers it.
func (registry *ClientRegistry) SetActive(ctx context.Context, clientID string, active bool) (*IntegrationClient, error) {
	result, err := registry.db.ExecContext(ctx,
		`UPDATE integration_client SET active = $2, updated_at = now() WHERE client_id = $1`, clientID, active)
	if err != nil {
		return nil, err
	}
	if affected, _ := result.RowsAffected(); affected == 0 {
		return nil, nil
	}
	return registry.Get(ctx, clientID)
}

func (registry *ClientRegistry) SetScopes(ctx context.Context, clientID string, scopes []string) (*IntegrationClient, error) {
	payload, err := json.Marshal(scopes)
	if err != nil {
		return nil, err
	}
	result, err := registry.db.ExecContext(ctx,
		`UPDATE integration_client SET granted_scopes = $2, updated_at = now() WHERE client_id = $1`, clientID, payload)
	if err != nil {
		return nil, err
	}
	if affected, _ := result.RowsAffected(); affected == 0 {
		return nil, nil
	}
	return registry.Get(ctx, clientID)
}
