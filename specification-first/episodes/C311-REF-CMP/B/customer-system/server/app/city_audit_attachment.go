package app

import (
	"bytes"
	"encoding/base64"
	"encoding/csv"
	"encoding/json"
	"fmt"
	"io"
	"mime/multipart"
	"net/http"
	"path/filepath"
	"slices"
	"strconv"
	"strings"
	"time"
)

func inScope(actor *Account, event AuditEvent) bool {
	if hasRole(actor, "platform_administrator") {
		return true
	}
	if event.ActorID == actor.ID {
		return true
	}
	departmentMatch := false
	for _, department := range actor.DepartmentCodes {
		if slices.Contains(event.DepartmentCodes, department) {
			departmentMatch = true
			break
		}
	}
	if !departmentMatch {
		return false
	}
	if len(event.DistrictCodes) == 0 {
		return true
	}
	for _, district := range actor.DistrictCodes {
		if slices.Contains(event.DistrictCodes, district) {
			return true
		}
	}
	return false
}

func auditFilters(request *http.Request) map[string]string {
	result := map[string]string{}
	for _, key := range []string{"entity_type", "event_type", "actor_id", "from", "to"} {
		if value := request.URL.Query().Get(key); value != "" {
			result[key] = value
		}
	}
	return result
}

func filteredAudit(state *CityState, actor *Account, filters map[string]string) []AuditEvent {
	items := []AuditEvent{}
	for _, event := range state.Audit {
		if !inScope(actor, event) {
			continue
		}
		if value := filters["entity_type"]; value != "" && event.EntityType != value {
			continue
		}
		if value := filters["event_type"]; value != "" && event.EventType != value {
			continue
		}
		if value := filters["actor_id"]; value != "" && event.ActorID != value {
			continue
		}
		if value := filters["from"]; value != "" && event.OccurredAt < value {
			continue
		}
		if value := filters["to"]; value != "" && event.OccurredAt > value {
			continue
		}
		items = append(items, event)
	}
	slices.Reverse(items)
	return items
}

func (server *service) auditRead(writer http.ResponseWriter, request *http.Request) {
	actor, ok := server.requireRole(writer, request, "service_agent", "supervisor", "department_manager", "platform_administrator")
	if !ok {
		return
	}
	pageSize := 50
	if raw := request.URL.Query().Get("page_size"); raw != "" {
		value, err := strconv.Atoi(raw)
		if err != nil || value < 1 || value > 100 {
			writeValidationError(writer, fieldError{Field: "/page_size", Code: "INVALID_VALUE"})
			return
		}
		pageSize = value
	}
	offset := 0
	if token := request.URL.Query().Get("page_token"); token != "" {
		decoded, err := base64.RawURLEncoding.DecodeString(token)
		if err != nil {
			writeValidationError(writer, fieldError{Field: "/page_token", Code: "INVALID_VALUE"})
			return
		}
		offset, _ = strconv.Atoi(string(decoded))
	}
	filters := auditFilters(request)
	all := []AuditEvent{}
	_ = server.city.Read(request.Context(), func(state *CityState) error { all = filteredAudit(state, actor, filters); return nil })
	if offset > len(all) {
		offset = len(all)
	}
	end := offset + pageSize
	if end > len(all) {
		end = len(all)
	}
	var next any
	if end < len(all) {
		next = base64.RawURLEncoding.EncodeToString([]byte(strconv.Itoa(end)))
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": all[offset:end], "next_page_token": next, "total_count": len(all), "applied_filters": filters, "sort": []string{"occurred_at:desc"}})
}

func csvBytes(header []string, rows [][]string) []byte {
	buffer := &bytes.Buffer{}
	writer := csv.NewWriter(buffer)
	writer.UseCRLF = true
	_ = writer.Write(header)
	_ = writer.WriteAll(rows)
	writer.Flush()
	return buffer.Bytes()
}

func canonicalMap(value map[string]any) string {
	if value == nil {
		return "{}"
	}
	payload, _ := json.Marshal(value)
	return string(payload)
}

func (server *service) auditExport(writer http.ResponseWriter, request *http.Request) {
	actor, ok := server.requireRole(writer, request, "department_manager", "platform_administrator")
	if !ok {
		return
	}
	filters := auditFilters(request)
	events := []AuditEvent{}
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		events = filteredAudit(state, actor, filters)
		state.addAudit(actor, "export", "audit-events", "audit.exported", requestIDFrom(request), map[string]any{}, map[string]any{}, map[string]any{"export_kind": "audit-events", "applied_filters": filters, "row_count": len(events)})
		return nil
	})
	rows := make([][]string, 0, len(events))
	for _, event := range events {
		rows = append(rows, []string{event.EventID, event.EntityType, event.EntityID, event.EventType, event.ActorType, event.ActorID, event.OccurredAt, event.SourceChannel, canonicalMap(event.BeforeValues), canonicalMap(event.AfterValues), event.CorrelationID})
	}
	writer.Header().Set("Content-Type", "text/csv; charset=utf-8")
	writer.WriteHeader(http.StatusOK)
	_, _ = writer.Write(csvBytes([]string{"event_id", "entity_type", "entity_id", "event_type", "actor_type", "actor_id", "occurred_at", "source_channel", "before_values", "after_values", "correlation_id"}, rows))
}

func (server *service) contactExport(writer http.ResponseWriter, request *http.Request) {
	actor, ok := server.requireRole(writer, request, "department_manager", "platform_administrator")
	if !ok {
		return
	}
	rows := [][]string{}
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		for _, account := range state.Accounts {
			if account.ActorType == "constituent" && !account.EmailOptOut {
				rows = append(rows, []string{account.Email, account.DisplayName, account.ContactCategory, account.PreferredLanguage})
			}
		}
		slices.SortFunc(rows, func(a, b []string) int { return strings.Compare(a[0], b[0]) })
		state.addAudit(actor, "export", "contact-emails", "contacts.exported", requestIDFrom(request), map[string]any{}, map[string]any{}, map[string]any{"export_kind": "contact-emails", "row_count": len(rows)})
		return nil
	})
	writer.Header().Set("Content-Type", "text/csv; charset=utf-8")
	writer.WriteHeader(http.StatusOK)
	_, _ = writer.Write(csvBytes([]string{"email", "display_name", "contact_category", "preferred_language"}, rows))
}

var allowedMedia = map[string]bool{"image/jpeg": true, "image/png": true, "application/pdf": true, "text/plain": true, "application/vnd.openxmlformats-officedocument.wordprocessingml.document": true}

func oneFile(request *http.Request) (multipart.File, *multipart.FileHeader, error) {
	reader, err := request.MultipartReader()
	if err != nil {
		return nil, nil, err
	}
	var file multipart.File
	var header *multipart.FileHeader
	for {
		part, err := reader.NextPart()
		if err == io.EOF {
			break
		}
		if err != nil {
			return nil, nil, err
		}
		if part.FileName() == "" {
			part.Close()
			continue
		}
		if file != nil {
			part.Close()
			file.Close()
			return nil, nil, fmt.Errorf("more than one file")
		}
		data, err := io.ReadAll(io.LimitReader(part, (10<<20)+1))
		part.Close()
		if err != nil {
			return nil, nil, err
		}
		file = &memoryFile{Reader: *bytes.NewReader(data)}
		header = &multipart.FileHeader{Filename: part.FileName(), Header: part.Header, Size: int64(len(data))}
	}
	if file == nil {
		return nil, nil, fmt.Errorf("no file")
	}
	return file, header, nil
}

type memoryFile struct{ bytes.Reader }

func (file *memoryFile) Close() error { return nil }

func (server *service) attachmentStage(writer http.ResponseWriter, request *http.Request) {
	account, _ := server.accountForRequest(request)
	file, header, err := oneFile(request)
	if err != nil {
		writeValidationError(writer, fieldError{Field: "/file", Code: "REQUIRED"})
		return
	}
	defer file.Close()
	data, _ := io.ReadAll(file)
	filename := filepath.Base(strings.ReplaceAll(header.Filename, "\\", "/"))
	mediaType := strings.TrimSpace(strings.Split(header.Header.Get("Content-Type"), ";")[0])
	field := ""
	if len(data) > 10<<20 {
		field = "/file/size"
	} else if !allowedMedia[mediaType] {
		field = "/file/media_type"
	} else if length := len([]rune(filename)); length < 1 || length > 120 || filename == "." {
		field = "/file/filename"
	}
	if field != "" {
		writeValidationError(writer, fieldError{Field: field, Code: "INVALID_VALUE"})
		return
	}
	id, token, expires := randomToken("att_"), randomToken("atn_"), time.Now().UTC().Add(time.Hour)
	owner := ""
	if account != nil {
		owner = account.ID
	}
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		state.Attachments[id] = &Attachment{ID: id, Token: token, OwnerID: owner, Filename: filename, MediaType: mediaType, Body: base64.StdEncoding.EncodeToString(data), ExpiresAt: expires.Format(time.RFC3339)}
		state.addAudit(account, "attachment", id, "attachment.staged", requestIDFrom(request), map[string]any{}, map[string]any{"filename": filename, "media_type": mediaType, "size": len(data)}, nil)
		return nil
	})
	writeJSON(writer, http.StatusCreated, map[string]any{"attachment_token": token, "attachment_id": id, "filename": filename, "media_type": mediaType, "size": len(data), "expires_at": expires.Format(time.RFC3339)})
}

func (server *service) attachmentRead(writer http.ResponseWriter, request *http.Request) {
	account, _, ok := server.requireAccount(writer, request)
	if !ok {
		return
	}
	id := request.PathValue("attachment_id")
	var item *Attachment
	_ = server.city.Read(request.Context(), func(state *CityState) error { item = state.Attachments[id]; return nil })
	if item == nil {
		server.notFound(writer, "The attachment was not found.")
		return
	}
	if item.OwnerID == "" {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	if item.OwnerID != account.ID || !account.Active {
		writeAuthError(writer, http.StatusForbidden)
		return
	}
	writeJSON(writer, http.StatusOK, map[string]any{"content_type": item.MediaType, "content_disposition": `attachment; filename="` + strings.ReplaceAll(item.Filename, `"`, "") + `"`, "body": item.Body, "body_encoding": "base64"})
}
