package main

// CMP compose-api 2.2-2.4 and module-catalogue 1.4-1.6: the supplied
// application inventory has exactly these identifiers.
func cmpNamespaceApplicationsValid(ids []string) bool {
	seen := map[string]bool{}
	for _, id := range ids {
		if (id != "app_staff" && id != "app_admin") || seen[id] {
			return false
		}
		seen[id] = true
	}
	return true
}
