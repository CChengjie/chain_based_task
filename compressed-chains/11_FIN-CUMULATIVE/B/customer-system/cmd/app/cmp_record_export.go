package main

import (
	"encoding/json"
	"net/http"
	"sort"
	"time"
)

// FED 4.7: this is a download artifact, not a record-list alias. Materialize
// its snapshot under the same lock used to read live requester permissions.
func handleCMPRecordExport(s *state, w http.ResponseWriter, r *http.Request, namespaceID, moduleID string) {
	if r.Method != http.MethodGet {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "record export requires GET", false)
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	actor := cmpActorLocked(s, r)
	namespace, hasNamespace := s.namespaces[namespaceID]
	module, hasModule := s.modules[moduleID]
	if !hasNamespace || !namespace.Enabled || !hasModule || module.NamespaceID != namespaceID {
		apiErrorCMP(w, 404, "NOT_FOUND", "module not found", false)
		return
	}
	if !cmpPermissionAllowedLocked(s, actor, module, "read", nil) {
		apiErrorCMP(w, 403, "FORBIDDEN", "record permission required", false)
		return
	}
	items := []cmpRecord{}
	ids := []string{}
	for id, record := range s.records[moduleID] {
		if cmpPermissionAllowedLocked(s, actor, module, "read", &record) {
			ids = append(ids, id)
		}
	}
	sort.Strings(ids)
	for _, id := range ids {
		record := s.records[moduleID][id]
		record.Values = cmpActiveValues(module, record.Values)
		items = append(items, record)
	}
	generated := time.Now().UTC().Format(time.RFC3339Nano)
	snapshot := map[string]any{"format": "city311-compose-record-export/1", "namespace_id": namespaceID, "module_id": moduleID, "generated_at": generated, "items": items}
	payload, err := json.Marshal(snapshot)
	if err == nil { // FED 2.5: use the inherited credential/body exclusion policy.
		payload, err = json.Marshal(sysAuditExcludeBodiesAndCredentials(sysExportSafeValues(string(payload))))
	}
	if err != nil {
		apiErrorCMP(w, 500, "INTERNAL_ERROR", "export generation unavailable", true)
		return
	}
	s.recordLocked(actor, moduleID, "export.completed", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "export", "after_values": sysAuditSnapshot(map[string]any{"export_kind": "compose_records", "namespace_id": namespaceID, "module_id": moduleID, "row_count": len(items), "generated_at": generated})}))
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.Header().Set("Content-Disposition", `attachment; filename="compose-records.json"`)
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(http.StatusOK)
	_, _ = w.Write(append(payload, '\n'))
}
