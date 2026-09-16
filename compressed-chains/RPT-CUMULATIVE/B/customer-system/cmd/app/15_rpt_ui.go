package main

import "net/http"

func init() { registrations = append(registrations, registerRPTUI) }

// B keeps a navigable shell so a browser can observe that RPT is not yet
// implemented at this cumulative stage; it does not add report API routes.
func registerRPTUI(_ *state, mux *http.ServeMux) {
	mux.HandleFunc("/reports", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodGet {
			requireMethod(w, r, http.MethodGet)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		_, _ = w.Write([]byte(`<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Reports | City311</title></head><body><h1>Report catalogue</h1><p role="status">Reports are not available at this chain stage.</p></body></html>`))
	})
}
