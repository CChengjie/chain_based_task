package main

// CMP 5.15-5.18: inspect all committed values before replacing the schema.
func cmpStoredFieldsCompatibleLocked(s *state, old cmpModule, fields []map[string]any) bool {
	next := map[string]map[string]any{}
	for _, f := range fields {
		h, _ := f["handle"].(string)
		next[h] = f
	}
	for _, f := range old.Fields {
		h, _ := f["handle"].(string)
		n, exists := next[h]
		for _, rec := range s.records[old.ID] {
			value, present := rec.Values[h]
			if !present || value == nil {
				continue
			}
			if list, ok := value.([]any); ok && len(list) == 0 {
				continue
			}
			if !exists {
				return false
			}
			if f["type"] != n["type"] {
				active := map[string]any{}
				for k, v := range n {
					active[k] = v
				}
				active["active"] = true
				if len(cmpFieldErrors(cmpModule{Fields: []map[string]any{active}}, map[string]any{h: value}, nil)) > 0 {
					return false
				}
			}
		}
	}
	return true
}
