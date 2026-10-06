package main

import "sort"

// Reports read the accepted Compose record, and recheck City authority on each
// run/export. The empty actor is used only by the authenticated legacy export
// client path; registered scoped clients filter these rows against live authority.
// There is no copied reporting table or separate City report engine.
func rptCityRequestRowsLocked(s *state, actor string) []map[string]any {
	rows := []map[string]any{}
	columns := rptColumns("service-requests")
	for moduleID, records := range s.records {
		module, ok := s.modules[moduleID]
		if !ok || module.Handle != "service_requests" || s.namespaces[module.NamespaceID].Slug != "city311-domain" {
			continue
		}
		for _, record := range records {
			if actor != "" && !c311VisibleLocked(s, actor, record) {
				continue
			}
			row := map[string]any{}
			for _, field := range columns {
				if value, exists := record.Values[field]; exists {
					row[field] = value
				}
			}
			row["id"], row["request_id"] = record.ID, record.ID
			row["created_at"], row["updated_at"] = record.CreatedAt, record.UpdatedAt
			rows = append(rows, row)
		}
	}
	sort.Slice(rows, func(i, j int) bool { return rows[i]["id"].(string) < rows[j]["id"].(string) })
	return rows
}
