package app

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"database/sql"
	"embed"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"strings"
	"sync"
	"time"

	"golang.org/x/crypto/bcrypt"
)

//go:embed sysdata/*.json
var sysData embed.FS

type Account struct {
	ID                string `json:"id"`
	ActorType         string `json:"actor_type"`
	LoginIdentifier   string `json:"login_identifier,omitempty"`
	Email             string `json:"email"`
	DisplayName       string `json:"display_name"`
	PreferredLanguage string `json:"preferred_language"`
	Active            bool   `json:"active"`
	CreatedAt         string `json:"created_at"`
	// UpdatedAt is added by work order DATA. Provision 4.14 requires a server-maintained update
	// instant on every persisted record, and annex provision 3.1 fixes `updated_at` as a field of
	// the accounts export with provision 3.3 comparing `updated_since` against it. The accepted
	// system stored no such value, so an account provisioned before this delivery reports its
	// creation instant until it is next changed. See REPORT.md finding F-09.
	UpdatedAt       string   `json:"updated_at,omitempty"`
	PasswordHash    string   `json:"password_hash"`
	Roles           []string `json:"roles"`
	DepartmentCodes []string `json:"department_codes"`
	DistrictCodes   []string `json:"district_codes"`
	ContactCategory string   `json:"contact_category,omitempty"`
	EmailOptOut     bool     `json:"email_opt_out,omitempty"`
	Imported        bool     `json:"imported,omitempty"`
}

type Session struct {
	AccountID string `json:"account_id"`
	CreatedAt string `json:"created_at"`
	LastSeen  string `json:"last_seen"`
}

type ExpiringToken struct {
	AccountID string         `json:"account_id,omitempty"`
	Provider  string         `json:"provider,omitempty"`
	Subject   string         `json:"subject,omitempty"`
	Claims    map[string]any `json:"claims,omitempty"`
	ExpiresAt string         `json:"expires_at"`
}

type AdminRecord struct {
	Kind      string           `json:"kind"`
	Key       *string          `json:"key"`
	Draft     any              `json:"draft"`
	Published any              `json:"published"`
	Version   int              `json:"version"`
	UpdatedAt string           `json:"updated_at"`
	History   []PublishedState `json:"history"`
}

type PublishedState struct {
	Version     int    `json:"version"`
	PublishedAt string `json:"published_at"`
	PublishedBy string `json:"published_by"`
	State       any    `json:"state"`
}

type AuditEvent struct {
	EventID         string         `json:"event_id"`
	EntityType      string         `json:"entity_type"`
	EntityID        string         `json:"entity_id"`
	EventType       string         `json:"event_type"`
	ActorType       string         `json:"actor_type"`
	ActorID         string         `json:"actor_id,omitempty"`
	OccurredAt      string         `json:"occurred_at"`
	SourceChannel   string         `json:"source_channel"`
	BeforeValues    map[string]any `json:"before_values"`
	AfterValues     map[string]any `json:"after_values"`
	CorrelationID   string         `json:"correlation_id"`
	DepartmentCodes []string       `json:"department_codes,omitempty"`
	DistrictCodes   []string       `json:"district_codes,omitempty"`
	Metadata        map[string]any `json:"metadata,omitempty"`
}

type Integration struct {
	ID               string         `json:"integration_id"`
	Kind             string         `json:"kind"`
	ConnectionStatus string         `json:"connection_status"`
	Configuration    map[string]any `json:"configuration"`
}

type Delivery struct {
	ID              string   `json:"delivery_id"`
	DeliveryKey     string   `json:"delivery_key"`
	ActorID         string   `json:"actor_id"`
	CorrelationID   string   `json:"correlation_id"`
	RequestHash     string   `json:"request_hash"`
	Recipients      []string `json:"recipients"`
	Subject         string   `json:"subject"`
	TextBody        string   `json:"text_body"`
	HTMLBody        *string  `json:"html_body"`
	TemplateKey     *string  `json:"template_key"`
	State           string   `json:"delivery_state"`
	Attempts        int      `json:"attempts"`
	TerminalOutcome string   `json:"terminal_outcome,omitempty"`
}

type Attachment struct {
	ID        string `json:"attachment_id"`
	Token     string `json:"attachment_token"`
	OwnerID   string `json:"owner_id,omitempty"`
	Filename  string `json:"filename"`
	MediaType string `json:"media_type"`
	Body      string `json:"body"`
	ExpiresAt string `json:"expires_at"`
}

type OIDCFlow struct {
	Verifier  string `json:"verifier"`
	Nonce     string `json:"nonce"`
	ExpiresAt string `json:"expires_at"`
}

type CityState struct {
	Departments     map[string]string        `json:"departments"`
	Districts       map[string]string        `json:"districts"`
	Accounts        map[string]*Account      `json:"accounts"`
	LoginIndex      map[string]string        `json:"login_index"`
	EmailIndex      map[string]string        `json:"email_index"`
	Sessions        map[string]Session       `json:"sessions"`
	ResetTokens     map[string]ExpiringToken `json:"reset_tokens"`
	LinkTokens      map[string]ExpiringToken `json:"link_tokens"`
	Federated       map[string]string        `json:"federated"`
	OIDCFlows       map[string]OIDCFlow      `json:"oidc_flows"`
	SAMLFlows       map[string]string        `json:"saml_flows"`
	Records         map[string]*AdminRecord  `json:"records"`
	Audit           []AuditEvent             `json:"audit"`
	Integrations    map[string]*Integration  `json:"integrations"`
	Deliveries      map[string]*Delivery     `json:"deliveries"`
	Idempotency     map[string]string        `json:"idempotency"`
	Attachments     map[string]*Attachment   `json:"attachments"`
	IdentityVersion int                      `json:"identity_version"`
	IdentityConfig  IdentityConfig           `json:"identity_config"`
}

type IdentityConfig struct {
	OIDCEnabled  bool     `json:"oidc_enabled"`
	SAMLEnabled  bool     `json:"saml_enabled"`
	AllowedRoles []string `json:"allowed_roles"`
}

func defaultIdentityConfig() IdentityConfig {
	return IdentityConfig{OIDCEnabled: true, SAMLEnabled: true, AllowedRoles: append([]string(nil), staffFederatedRoles...)}
}

type CityStore struct {
	db *sql.DB
	mu sync.Mutex
}

func NewCityStore(db *sql.DB) *CityStore { return &CityStore{db: db} }

func (store *CityStore) Prepare(ctx context.Context, seedPassword string) error {
	if _, err := store.db.ExecContext(ctx, `CREATE TABLE IF NOT EXISTS city311_state (
		singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
		state jsonb NOT NULL,
		updated_at timestamptz NOT NULL DEFAULT now()
	)`); err != nil {
		return err
	}
	var exists bool
	if err := store.db.QueryRowContext(ctx, `SELECT EXISTS (SELECT 1 FROM city311_state WHERE singleton)`).Scan(&exists); err != nil {
		return err
	}
	if exists {
		return nil
	}
	state, err := initialCityState(seedPassword)
	if err != nil {
		return err
	}
	payload, err := json.Marshal(state)
	if err != nil {
		return err
	}
	_, err = store.db.ExecContext(ctx, `INSERT INTO city311_state (singleton, state) VALUES (true, $1) ON CONFLICT DO NOTHING`, payload)
	return err
}

func (store *CityStore) Read(ctx context.Context, read func(*CityState) error) error {
	store.mu.Lock()
	defer store.mu.Unlock()
	state, err := store.load(ctx, store.db)
	if err != nil {
		return err
	}
	return read(state)
}

func (store *CityStore) Update(ctx context.Context, update func(*CityState) error) error {
	store.mu.Lock()
	defer store.mu.Unlock()
	tx, err := store.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	state, err := store.load(ctx, tx)
	if err != nil {
		return err
	}
	if err := update(state); err != nil {
		return err
	}
	payload, err := json.Marshal(state)
	if err != nil {
		return err
	}
	if _, err := tx.ExecContext(ctx, `UPDATE city311_state SET state=$1, updated_at=now() WHERE singleton`, payload); err != nil {
		return err
	}
	return tx.Commit()
}

type queryer interface {
	QueryRowContext(context.Context, string, ...any) *sql.Row
}

func (store *CityStore) load(ctx context.Context, q queryer) (*CityState, error) {
	var payload []byte
	if err := q.QueryRowContext(ctx, `SELECT state FROM city311_state WHERE singleton`).Scan(&payload); err != nil {
		return nil, err
	}
	state := &CityState{}
	if err := json.Unmarshal(payload, state); err != nil {
		return nil, err
	}
	if state.IdentityConfig.AllowedRoles == nil {
		state.IdentityConfig = defaultIdentityConfig()
	}
	return state, nil
}

func initialCityState(seedPassword string) (*CityState, error) {
	directoryBytes, err := sysData.ReadFile("sysdata/city-directory.json")
	if err != nil {
		return nil, err
	}
	var directory struct {
		Branding    map[string]any `json:"branding"`
		Departments []struct {
			Code        string `json:"department_code"`
			DisplayName string `json:"display_name"`
		} `json:"departments"`
		Districts []struct {
			Code        string `json:"district_code"`
			DisplayName string `json:"display_name"`
		} `json:"districts"`
		// The member names below carry explicit tags. Without them, encoding/json matches
		// `display_name`, `preferred_language`, `department_codes`, `district_codes` and
		// `contact_category` against nothing, and every provisioned account is stored with those
		// five values empty. Annex provision 2.21 makes `annexes/city-directory.json` the source of
		// this content and provision 13.13 puts four of the five fields in the accounts export, so
		// the values have to arrive. See REPORT.md finding F-01.
		Staff []struct {
			Email             string   `json:"email"`
			LoginIdentifier   string   `json:"login_identifier"`
			DisplayName       string   `json:"display_name"`
			PreferredLanguage string   `json:"preferred_language"`
			Roles             []string `json:"roles"`
			DepartmentCodes   []string `json:"department_codes"`
			DistrictCodes     []string `json:"district_codes"`
		} `json:"staff"`
		Constituents []struct {
			Email             string `json:"email"`
			LoginIdentifier   string `json:"login_identifier"`
			DisplayName       string `json:"display_name"`
			PreferredLanguage string `json:"preferred_language"`
			ContactCategory   string `json:"contact_category"`
			EmailOptOut       bool   `json:"email_opt_out"`
		} `json:"constituents"`
	}
	if err := json.Unmarshal(directoryBytes, &directory); err != nil {
		return nil, err
	}
	catalogueBytes, err := sysData.ReadFile("sysdata/translation-catalogue.json")
	if err != nil {
		return nil, err
	}
	var catalogue struct {
		Help    map[string]map[string]string `json:"help"`
		Content map[string]map[string]string `json:"content"`
	}
	if err := json.Unmarshal(catalogueBytes, &catalogue); err != nil {
		return nil, err
	}
	hash, err := bcrypt.GenerateFromPassword(passwordMaterial(seedPassword), bcrypt.DefaultCost)
	if err != nil {
		return nil, err
	}
	now := time.Now().UTC().Format(time.RFC3339)
	state := &CityState{
		Departments: map[string]string{}, Districts: map[string]string{},
		Accounts: map[string]*Account{}, LoginIndex: map[string]string{}, EmailIndex: map[string]string{}, Sessions: map[string]Session{},
		ResetTokens: map[string]ExpiringToken{}, LinkTokens: map[string]ExpiringToken{}, Federated: map[string]string{}, OIDCFlows: map[string]OIDCFlow{}, SAMLFlows: map[string]string{},
		Records: map[string]*AdminRecord{}, Audit: []AuditEvent{}, Integrations: map[string]*Integration{},
		Deliveries: map[string]*Delivery{}, Idempotency: map[string]string{}, Attachments: map[string]*Attachment{}, IdentityVersion: 1,
		IdentityConfig: defaultIdentityConfig(),
	}
	for _, department := range directory.Departments {
		state.Departments[department.Code] = department.DisplayName
	}
	for _, district := range directory.Districts {
		state.Districts[district.Code] = district.DisplayName
	}
	for _, person := range directory.Staff {
		account := &Account{ID: stableID("account", person.Email), ActorType: "staff", LoginIdentifier: strings.ToLower(person.LoginIdentifier), Email: strings.ToLower(person.Email), DisplayName: person.DisplayName, PreferredLanguage: person.PreferredLanguage, Active: true, CreatedAt: now, UpdatedAt: now, PasswordHash: string(hash), Roles: person.Roles, DepartmentCodes: person.DepartmentCodes, DistrictCodes: person.DistrictCodes}
		state.LoginIndex[account.LoginIdentifier] = account.ID
		state.Accounts[account.ID], state.EmailIndex[account.Email] = account, account.ID
	}
	for _, person := range directory.Constituents {
		account := &Account{ID: stableID("account", person.Email), ActorType: "constituent", LoginIdentifier: strings.ToLower(person.LoginIdentifier), Email: strings.ToLower(person.Email), DisplayName: person.DisplayName, PreferredLanguage: person.PreferredLanguage, Active: true, CreatedAt: now, UpdatedAt: now, PasswordHash: string(hash), Roles: []string{"constituent"}, ContactCategory: person.ContactCategory, EmailOptOut: person.EmailOptOut}
		state.LoginIndex[account.LoginIdentifier] = account.ID
		state.Accounts[account.ID], state.EmailIndex[account.Email] = account, account.ID
	}
	state.Records["BRANDING:"] = &AdminRecord{Kind: "BRANDING", Draft: directory.Branding, Version: 1, UpdatedAt: now, History: []PublishedState{}}
	for key, content := range catalogue.Content {
		copyKey := key
		state.Records["CONTENT:"+key] = &AdminRecord{Kind: "CONTENT", Key: &copyKey, Draft: content, Version: 1, UpdatedAt: now, History: []PublishedState{}}
	}
	for contextKey, content := range catalogue.Help {
		helpKey := helpKeyForContext(contextKey)
		copyKey := helpKey
		state.Records["HELP:"+helpKey] = &AdminRecord{Kind: "HELP", Key: &copyKey, Draft: content, Published: content, Version: 1, UpdatedAt: now, History: []PublishedState{{Version: 1, PublishedAt: now, PublishedBy: "system", State: content}}}
	}
	state.Integrations["mail"] = &Integration{ID: "mail", Kind: "MAIL", ConnectionStatus: "CONFIGURED", Configuration: map[string]any{"transport": "SMTP_STARTTLS"}}
	state.Integrations["identity"] = &Integration{ID: "identity", Kind: "IDENTITY", ConnectionStatus: "CONFIGURED", Configuration: map[string]any{"providers": []string{"oidc", "saml"}}}
	return state, nil
}

func stableID(kind, value string) string {
	sum := sha256.Sum256([]byte(kind + "\x00" + strings.ToLower(value)))
	return kind + "_" + hex.EncodeToString(sum[:12])
}

func passwordMaterial(password string) []byte {
	digest := sha256.Sum256([]byte(password))
	return digest[:]
}

func randomToken(prefix string) string {
	data := make([]byte, 24)
	_, _ = rand.Read(data)
	return prefix + base64.RawURLEncoding.EncodeToString(data)
}

func helpKeyForContext(contextKey string) string {
	for _, item := range helpItems {
		if item.ContextKey == contextKey {
			return item.HelpKey
		}
	}
	return contextKey
}

func nowUTC() string { return time.Now().UTC().Format(time.RFC3339) }

func parseTime(value string) time.Time {
	parsed, _ := time.Parse(time.RFC3339, value)
	return parsed
}

func cloneJSON(value any) any {
	payload, _ := json.Marshal(value)
	var copy any
	_ = json.Unmarshal(payload, &copy)
	return copy
}

func stateKey(kind string, key *string) string {
	if key == nil {
		return kind + ":"
	}
	return kind + ":" + *key
}

func (state *CityState) accountByEmail(email string) *Account {
	return state.Accounts[state.EmailIndex[strings.ToLower(email)]]
}

func (state *CityState) accountByLoginIdentifier(identifier string) *Account {
	return state.Accounts[state.LoginIndex[strings.ToLower(strings.TrimSpace(identifier))]]
}

func (state *CityState) addAudit(account *Account, entityType, entityID, eventType, requestID string, before, after map[string]any, metadata map[string]any) {
	actorType, actorID, departments, districts := "system", "", []string{}, []string{}
	if account != nil {
		actorType, actorID = account.ActorType, account.ID
		departments = append([]string(nil), account.DepartmentCodes...)
		districts = append([]string(nil), account.DistrictCodes...)
	}
	state.Audit = append(state.Audit, AuditEvent{EventID: randomToken("evt_"), EntityType: entityType, EntityID: entityID, EventType: eventType, ActorType: actorType, ActorID: actorID, OccurredAt: nowUTC(), SourceChannel: "API", BeforeValues: before, AfterValues: after, CorrelationID: requestID, DepartmentCodes: departments, DistrictCodes: districts, Metadata: metadata})
}

var errInvalidState = fmt.Errorf("invalid state")

// touch maintains the account's update instant. Provision 4.14 requires the instant to be
// server-maintained, so every change to an account goes through here rather than setting it inline.
func touchAccount(account *Account) {
	if account != nil {
		account.UpdatedAt = nowUTC()
	}
}
