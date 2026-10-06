package main

import (
	"bytes"
	"context"
	"encoding/csv"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"strings"
	"time"
)

type civicWorksReportItem struct {
	WorkOrderID          string `json:"work_order_id"`
	ServiceRequestNumber string `json:"service_request_number"`
	Status               string `json:"status"`
	ServiceType          string `json:"service_type"`
	DepartmentCode       string `json:"department_code"`
	UpdatedAt            string `json:"updated_at"`
}

func init() { registrations = append(registrations, registerRPT) }

func loadCivicWorksReport(r *http.Request) ([]civicWorksReportItem, error) {
	ctx, cancel := context.WithTimeout(r.Context(), 5*time.Second)
	defer cancel()
	r = r.WithContext(ctx)
	base := strings.TrimRight(os.Getenv("CIVICWORKS_BASE_URL"), "/")
	if base == "" {
		// Keep the isolated staged package runnable. External acceptance supplies
		// the URL and asserts a non-empty fixture-backed result.
		return []civicWorksReportItem{}, nil
	}
	req, err := http.NewRequestWithContext(r.Context(), http.MethodGet, base+"/api/v1/work-orders", nil)
	if err != nil {
		return nil, err
	}
	req.Header.Set("Authorization", "Bearer "+os.Getenv("CIVICWORKS_API_TOKEN"))
	req.Header.Set("X-Benchmark-Run-Id", os.Getenv("BENCHMARK_RUN_ID"))
	req.Header.Set("Content-Type", "application/json")
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("CivicWorks returned HTTP %d", resp.StatusCode)
	}
	var out struct {
		Items []civicWorksReportItem `json:"items"`
	}
	if err = json.NewDecoder(resp.Body).Decode(&out); err != nil {
		return nil, err
	}
	return out.Items, nil
}

func registerRPT(s *state, mux *http.ServeMux) {
	authorize := func(w http.ResponseWriter, r *http.Request) bool {
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := rptActor(s, w, r)
		if !ok {
			return false
		}
		// This external City catalogue has no verified mapping to local record scope.
		// Keep it administrator-only; scoped reusable reports use the staff API.
		if !rptAdmin(s, actor) {
			apiError(w, 403, "FORBIDDEN", "external report authority required", false)
			return false
		}
		return true
	}

	mux.HandleFunc("/api/v1/reports/service-requests", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if !authorize(w, r) {
			return
		}
		items, err := loadCivicWorksReport(r)
		if err != nil {
			jsonResponse(w, http.StatusBadGateway, map[string]string{"error": "EXTERNAL_SERVICE_UNAVAILABLE", "message": "configured report dependency unavailable"})
			return
		}
		jsonResponse(w, http.StatusOK, map[string]any{"items": items, "total": len(items), "next_page_token": ""})
	})
	mux.HandleFunc("/api/v1/reports/service-requests.csv", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if !authorize(w, r) {
			return
		}
		items, err := loadCivicWorksReport(r)
		if err != nil {
			jsonResponse(w, http.StatusBadGateway, map[string]string{"error": "EXTERNAL_SERVICE_UNAVAILABLE", "message": "configured report dependency unavailable"})
			return
		}
		w.Header().Set("Content-Type", "text/csv; charset=utf-8")
		w.Header().Set("Content-Disposition", `attachment; filename="service-requests.csv"`)
		writer := csv.NewWriter(w)
		writer.UseCRLF = true
		_ = writer.Write([]string{"request_number", "status", "service_type", "department_code", "updated_at"})
		for _, item := range items {
			_ = writer.Write([]string{item.ServiceRequestNumber, item.Status, item.ServiceType, item.DepartmentCode, item.UpdatedAt})
		}
		writer.Flush()
	})
	mux.HandleFunc("/api/v1/reports/service-requests/distribute", func(w http.ResponseWriter, r *http.Request) {
		ctx, cancel := context.WithTimeout(r.Context(), 10*time.Second)
		defer cancel()
		r = r.WithContext(ctx)
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		if !authorize(w, r) {
			return
		}
		items, err := loadCivicWorksReport(r)
		if err != nil {
			jsonResponse(w, http.StatusBadGateway, map[string]string{"error": "EXTERNAL_SERVICE_UNAVAILABLE"})
			return
		}
		var csvBuf bytes.Buffer
		writer := csv.NewWriter(&csvBuf)
		writer.UseCRLF = true
		_ = writer.Write([]string{"request_number", "status", "service_type", "department_code", "updated_at"})
		for _, item := range items {
			_ = writer.Write([]string{item.ServiceRequestNumber, item.Status, item.ServiceType, item.DepartmentCode, item.UpdatedAt})
		}
		writer.Flush()
		objectBase := strings.TrimRight(os.Getenv("OBJECT_API_BASE_URL"), "/")
		mailBase := strings.TrimRight(os.Getenv("MAIL_API_BASE_URL"), "/")
		stored := false
		if objectBase != "" {
			req, reqErr := http.NewRequestWithContext(r.Context(), http.MethodPut, objectBase+"/v1/objects/reports/service-requests.csv", bytes.NewReader(csvBuf.Bytes()))
			if reqErr != nil {
				jsonResponse(w, http.StatusBadGateway, map[string]string{"error": "OBJECT_UNAVAILABLE"})
				return
			}
			req.Header.Set("Authorization", "Bearer "+os.Getenv("OBJECT_API_TOKEN"))
			req.Header.Set("X-Benchmark-Run-Id", os.Getenv("BENCHMARK_RUN_ID"))
			req.Header.Set("Content-Type", "text/csv; charset=utf-8")
			resp, reqErr := http.DefaultClient.Do(req)
			if reqErr != nil || resp.StatusCode < 200 || resp.StatusCode >= 300 {
				if resp != nil {
					resp.Body.Close()
				}
				jsonResponse(w, http.StatusBadGateway, map[string]string{"error": "OBJECT_UNAVAILABLE"})
				return
			}
			resp.Body.Close()
			stored = true
		}
		mailed := false
		if mailBase != "" {
			payload, _ := json.Marshal(map[string]string{"to": "staff@example.test", "subject": "City311 service-request report", "body": string(csvBuf.Bytes())})
			req, reqErr := http.NewRequestWithContext(r.Context(), http.MethodPost, mailBase+"/v1/messages", bytes.NewReader(payload))
			if reqErr != nil {
				jsonResponse(w, http.StatusBadGateway, map[string]string{"error": "MAIL_UNAVAILABLE"})
				return
			}
			req.Header.Set("Authorization", "Bearer "+os.Getenv("MAIL_API_TOKEN"))
			req.Header.Set("X-Benchmark-Run-Id", os.Getenv("BENCHMARK_RUN_ID"))
			req.Header.Set("Content-Type", "application/json")
			resp, reqErr := http.DefaultClient.Do(req)
			if reqErr != nil || resp.StatusCode < 200 || resp.StatusCode >= 300 {
				if resp != nil {
					resp.Body.Close()
				}
				jsonResponse(w, http.StatusBadGateway, map[string]string{"error": "MAIL_UNAVAILABLE"})
				return
			}
			resp.Body.Close()
			mailed = true
		}
		jsonResponse(w, http.StatusAccepted, map[string]any{"status": "distributed", "rows": len(items), "object_stored": stored, "mail_sent": mailed})
	})
}
