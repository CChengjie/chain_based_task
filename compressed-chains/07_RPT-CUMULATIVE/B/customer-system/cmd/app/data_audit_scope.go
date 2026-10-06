package main

// SYS 7.1,7.7-7.11 and 15.9-15.11: evaluate live role and scope membership
// for every audit read. An absent scope does not prove deployment-wide access.
func dataAuditVisibleLocked(s *state, actor string, event auditEvent) bool {
	account := s.users[actor]
	if account.ActorType == "platform_administrator" || s.permitted(actor, "platform_administrator") {
		return true
	}
	department := event.Metadata["department_code"]
	district := event.Metadata["district_code"]
	// Historical self-attributed events with no record scope remain inspectable
	// by their authorised actor. Explicitly out-of-scope metadata never bypasses
	// scope checks merely because the caller originally caused the event.
	if event.Actor == actor && department == "" {
		return true
	}
	departments := account.DepartmentCodes
	if len(departments) == 0 && account.Department != "" {
		departments = []string{account.Department}
	}
	contains := func(values []string, want string) bool {
		if want == "" {
			return false
		}
		for _, value := range values {
			if value == want {
				return true
			}
		}
		return false
	}
	if !contains(departments, department) {
		return false
	}
	if s.permitted(actor, "department_manager") {
		return true
	}
	if !s.permitted(actor, "service_agent") && !s.permitted(actor, "supervisor") {
		return event.Actor == actor
	}
	if event.Actor == actor && district == "" {
		return true
	}
	return contains(account.DistrictCodes, district)
}
