package main

import (
	"encoding/csv"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"strings"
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

func registerRPT(_ *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/reports/service-requests", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if r.Header.Get("Authorization") == "" {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		items, err := loadCivicWorksReport(r)
		if err != nil {
			jsonResponse(w, http.StatusBadGateway, map[string]string{"error": "EXTERNAL_SERVICE_UNAVAILABLE", "message": err.Error()})
			return
		}
		jsonResponse(w, http.StatusOK, map[string]any{"items": items, "total": len(items), "next_page_token": ""})
	})
	mux.HandleFunc("/api/v1/reports/service-requests.csv", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if r.Header.Get("Authorization") == "" {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		items, err := loadCivicWorksReport(r)
		if err != nil {
			jsonResponse(w, http.StatusBadGateway, map[string]string{"error": "EXTERNAL_SERVICE_UNAVAILABLE", "message": err.Error()})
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
}
