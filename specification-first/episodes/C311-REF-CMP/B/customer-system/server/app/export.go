package app

// The export API: Section 13, with the field sets fixed by annex Sections 2 and 3.

import (
	"context"
	"encoding/json"
	"net/http"
	"slices"
	"sort"
	"strings"
	"time"
)

// exportEntities is provision 13.2: exactly these two in this delivery. Provision 13.3 answers 404
// for anything else, which is what annex provision 1.2 means by an entity the City has not received.
var exportEntities = []string{"accounts", "audit-events"}

// exportRow is one item, held as an ordered set of members so the field set of the annex is the
// thing the code walks rather than a struct the annex happens to match.
type exportRow struct {
	id     string
	sortAt time.Time
	values map[string]any
}

// auditEventRow builds one `audit-events` item. Annex provision 2.1 fixes exactly these eleven
// fields; nothing else is returned, and in particular the department and district codes the accepted
// system also stores on an audit event are not, because the annex's field set is exhaustive.
func auditEventRow(event AuditEvent) exportRow {
	var actorID any
	if event.ActorID != "" {
		actorID = event.ActorID
	}
	before := event.BeforeValues
	if before == nil {
		before = map[string]any{}
	}
	after := event.AfterValues
	if after == nil {
		after = map[string]any{}
	}
	return exportRow{
		id:     event.EventID,
		sortAt: parseTime(event.OccurredAt),
		values: map[string]any{
			"event_id":       event.EventID,
			"entity_type":    event.EntityType,
			"entity_id":      event.EntityID,
			"event_type":     event.EventType,
			"actor_type":     event.ActorType,
			"actor_id":       actorID,
			"occurred_at":    rfc3339Z(event.OccurredAt),
			"source_channel": event.SourceChannel,
			"correlation_id": event.CorrelationID,
			"before_values":  before,
			"after_values":   after,
		},
	}
}

// accountRow builds one `accounts` item per annex provision 3.1.
//
// Two fields the annex fixes have no counterpart in the accepted system's account record:
//   - `updated_at`: the record carries a creation instant only. Provision 4.14 requires an update
//     instant on every persisted record from this delivery on, so one is maintained here and an
//     account that has never been changed since reports its creation instant.
//   - `roles` for a resident: the accepted system stores the single role `constituent`, which is not
//     one of the five staff roles B/current-system.md lists.
//
// See REPORT.md findings F-09 and F-10.
func accountRow(account *Account) exportRow {
	var contactCategory any
	var optOut any
	if account.ActorType == "constituent" {
		contactCategory = account.ContactCategory
		optOut = account.EmailOptOut
	}
	departments := account.DepartmentCodes
	if departments == nil {
		departments = []string{}
	}
	districts := account.DistrictCodes
	if districts == nil {
		districts = []string{}
	}
	roles := account.Roles
	if roles == nil {
		roles = []string{}
	}
	updated := account.UpdatedAt
	if updated == "" {
		updated = account.CreatedAt
	}
	return exportRow{
		id:     account.ID,
		sortAt: parseTime(updated),
		values: map[string]any{
			"account_id":         account.ID,
			"actor_type":         account.ActorType,
			"login_identifier":   account.LoginIdentifier,
			"email":              account.Email,
			"display_name":       account.DisplayName,
			"preferred_language": account.PreferredLanguage,
			"active":             account.Active,
			"roles":              roles,
			"department_codes":   departments,
			"district_codes":     districts,
			"contact_category":   contactCategory,
			"email_opt_out":      optOut,
			"created_at":         rfc3339Z(account.CreatedAt),
			"updated_at":         rfc3339Z(updated),
		},
	}
	// Annex provision 3.4 holds by construction: the password hash is not among the members above.
}

// rfc3339Z renders an instant with a Z offset, which annex provisions 2.1 and 3.1 both require.
func rfc3339Z(value string) string {
	parsed, err := time.Parse(time.RFC3339, value)
	if err != nil {
		return value
	}
	return parsed.UTC().Format("2006-01-02T15:04:05Z")
}

// collectExport reads every row of an entity. Provisions 13.5 and 13.6: the order is ascending by
// stable identifier, which does not depend on when the export runs, and annex provisions 2.2 and
// 3.2 fix the same order per entity.
func (server *service) collectExport(ctx context.Context, entity string) ([]exportRow, error) {
	rows := []exportRow{}
	err := server.city.Read(ctx, func(state *CityState) error {
		switch entity {
		case "audit-events":
			for _, event := range state.Audit {
				rows = append(rows, auditEventRow(event))
			}
		case "accounts":
			for _, account := range state.Accounts {
				rows = append(rows, accountRow(account))
			}
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	sort.Slice(rows, func(i, j int) bool { return rows[i].id < rows[j].id })
	return rows, nil
}

// exportHandler serves provision 13.1.
func (server *service) exportHandler(writer http.ResponseWriter, request *http.Request) {
	entity := request.PathValue("entity")
	if !slices.Contains(exportEntities, entity) {
		// Provision 13.3.
		writeJSON(writer, http.StatusNotFound, map[string]any{
			"error": "NOT_FOUND", "message": "The requested export entity is not available.", "retryable": false})
		return
	}

	pageSize, sizeError := resolvePageSize(request, server.config.ExportPageSizeDefault)
	if sizeError != nil {
		writeValidationError(writer, *sizeError)
		return
	}

	var since *time.Time
	if raw := request.URL.Query().Get("updated_since"); raw != "" {
		parsed, err := time.Parse(time.RFC3339, raw)
		if err != nil {
			// Provision 13.10 names INVALID_FILTER with a 422 for a malformed updated_since, which
			// is the one place an `errors` array would be expected but provision 13.10 does not ask
			// for one. See decision log D-22.
			writeJSON(writer, http.StatusUnprocessableEntity, map[string]any{
				"error": "INVALID_FILTER", "message": "The updated_since value is not an RFC 3339 instant.",
				"retryable": false})
			return
		}
		instant := parsed.UTC()
		since = &instant
	}

	rows, err := server.collectExport(request.Context(), entity)
	if err != nil {
		writeUnavailable(writer)
		return
	}

	// Provision 13.9, with annex provisions 2.3 and 3.3 fixing which instant is compared per entity:
	// `occurred_at` for audit-events and `updated_at` for accounts. collectExport has already put
	// the relevant instant in sortAt.
	filtered := make([]exportRow, 0, len(rows))
	for _, row := range rows {
		if since != nil && row.sortAt.Before(*since) {
			continue
		}
		filtered = append(filtered, row)
	}

	fingerprint := queryFingerprint("export", entity, request.URL.Query().Get("updated_since"))
	cursor, err := server.tokens.decode(request.URL.Query().Get("page_token"), fingerprint)
	if err != nil {
		// Provision 6.15.
		writeJSON(writer, http.StatusBadRequest, map[string]any{
			"error": "INVALID_PAGE_TOKEN", "message": "The page token is not recognised.", "retryable": false})
		return
	}
	// The first page fixes the snapshot before this request writes its export audit event (13.16).
	// Later pages retain only the signed snapshot membership carried by their token.
	snapshotIDs := []string{}
	if cursor != nil {
		snapshotIDs = cursor.SnapshotIDs
	} else {
		for _, row := range filtered {
			snapshotIDs = append(snapshotIDs, row.id)
		}
	}
	if cursor != nil {
		included := make(map[string]bool, len(snapshotIDs))
		for _, id := range snapshotIDs {
			included[id] = true
		}
		bounded := filtered[:0]
		for _, row := range filtered {
			if included[row.id] {
				bounded = append(bounded, row)
			}
		}
		filtered = bounded
	}

	start := 0
	if cursor != nil {
		start = len(filtered)
		for index, row := range filtered {
			if row.id > cursor.After {
				start = index
				break
			}
		}
	}
	end := start + pageSize
	if end > len(filtered) {
		end = len(filtered)
	}
	page := filtered[start:end]

	items := make([]map[string]any, 0, len(page))
	for _, row := range page {
		items = append(items, row.values)
	}
	// Provision 13.8: null on the final page.
	var next any
	if end < len(filtered) {
		next = server.tokens.encode(&pageCursor{After: page[len(page)-1].id, Fingerprint: fingerprint, SnapshotIDs: snapshotIDs})
	}

	// Provision 13.14: the export writes an audit event recording the client, the entity, the
	// applied filters, the row count, and the instant.
	principal := principalFrom(request)
	clientID := ""
	if principal != nil && principal.Client != nil {
		clientID = principal.Client.ClientID
	}
	applied := map[string]any{}
	if raw := request.URL.Query().Get("updated_since"); raw != "" {
		applied["updated_since"] = raw
	}
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		state.Audit = append(state.Audit, AuditEvent{
			EventID:       randomToken("evt_"),
			EntityType:    "export",
			EntityID:      entity,
			EventType:     "export.served",
			ActorType:     "integration_client",
			ActorID:       clientID,
			OccurredAt:    nowUTC(),
			SourceChannel: "API",
			BeforeValues:  map[string]any{},
			AfterValues:   map[string]any{},
			CorrelationID: requestIDFrom(request),
			Metadata: map[string]any{
				"entity": entity, "applied_filters": applied, "row_count": len(items),
			},
		})
		return nil
	})

	writeJSON(writer, http.StatusOK, map[string]any{
		// Provision 13.7: exactly these three, and no total_count, which provision 6.7 would ask
		// for if the export were also "a list". See decision log D-23.
		"items":           items,
		"next_page_token": next,
		"generated_at":    time.Now().UTC().Format(time.RFC3339),
	})
}

// exportToWriter serves provision 15.1: the same export, written to a stream.
func (server *service) exportToWriter(ctx context.Context, entity string, out interface{ Write([]byte) (int, error) }) error {
	rows, err := server.collectExport(ctx, entity)
	if err != nil {
		return err
	}
	items := make([]map[string]any, 0, len(rows))
	for _, row := range rows {
		items = append(items, row.values)
	}
	encoder := json.NewEncoder(out)
	encoder.SetIndent("", "  ")
	return encoder.Encode(map[string]any{
		"items":           items,
		"next_page_token": nil,
		"generated_at":    time.Now().UTC().Format(time.RFC3339),
	})
}

func exportEntityNames() string { return strings.Join(exportEntities, ", ") }
