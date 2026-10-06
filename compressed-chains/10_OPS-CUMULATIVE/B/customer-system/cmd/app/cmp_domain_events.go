package main

import "encoding/json"

func cmpRecordDomainMetadataLocked(s *state, m cmpModule, record cmpRecord, kind string) {
	version := record.Version
	if kind == "DELETED" {
		version++
	}
	raw, _ := json.Marshal(map[string]any{"namespace_id": m.NamespaceID, "module_id": m.ID, "version": version})
	s.values["cmp.record.domain.metadata."+record.ID] = string(raw)
}
func cmpDomainEventDetailsLocked(s *state, event *dataDomainEvent) {
	if event.ResourceType != "record" {
		return
	}
	var metadata struct {
		Namespace string `json:"namespace_id"`
		Module    string `json:"module_id"`
		Version   int    `json:"version"`
	}
	if json.Unmarshal([]byte(s.values["cmp.record.domain.metadata."+event.ResourceID]), &metadata) == nil {
		event.NamespaceID = metadata.Namespace
		event.ModuleID = metadata.Module
		event.Version = metadata.Version
	}
}
