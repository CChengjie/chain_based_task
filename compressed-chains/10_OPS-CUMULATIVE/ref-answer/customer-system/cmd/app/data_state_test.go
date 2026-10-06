package main

import "testing"

func TestDATAStateSurvivesReload(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	s.serviceRequests["SR-000001"] = serviceRequest{ID: "SR-000001", Summary: "Water leak", Version: 2, Status: "SUBMITTED"}
	s.idempotency["request-key"] = idempotencyRecord{Fingerprint: "body-digest", RequestID: "SR-000001"}
	s.nextRequest = 1
	s.eventVersions["event-1"] = 3
	s.saveLocked()

	reloaded := sysTestState(t)
	reloaded.dataPath = s.dataPath
	reloaded.load()
	if got := reloaded.serviceRequests["SR-000001"]; got.Summary != "Water leak" || got.Version != 2 {
		t.Fatalf("service request lost on restart: %+v", got)
	}
	if got := reloaded.idempotency["request-key"]; got.Fingerprint != "body-digest" || got.RequestID != "SR-000001" {
		t.Fatalf("idempotency record lost on restart: %+v", got)
	}
	if reloaded.nextRequest != 1 || reloaded.eventVersions["event-1"] != 3 {
		t.Fatalf("request sequence/event version lost: next=%d versions=%v", reloaded.nextRequest, reloaded.eventVersions)
	}
}
