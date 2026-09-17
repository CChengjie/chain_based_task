# C311-02 Playwright plan

**C31102-UI-01:** As anonymous resident, use the named submit form (service type, summary, description, email, address, map marker, attachments, consent); submit valid request and verify confirmation/request number. As authenticated member, save a draft, refresh, and submit it. Use matching number/email status lookup, then wrong-number and wrong-email cases; both mismatches must be indistinguishable and show no request details.

**APIRequestContext:** exact `POST /api/v1/service-requests` contract only. Test equivalent replay and conflicting key as 11.6.3 specifies; compare durable count and original response. No private lookup URL/route may be invented; if anonymous lookup endpoint is not specified, verify through its public UI only. Authenticated and anonymous flows share domain fields where source says so.
