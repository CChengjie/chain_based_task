package main

import "net/http"

func init() { registrations = append(registrations, registerAUTUI) }

// The brownfield baseline exposes the shared shell but clearly reports that
// AUT capabilities are not installed yet. This makes the missing increment
// observable in a browser instead of treating a blank 404 as a UI failure.
func registerAUTUI(_ *state, mux *http.ServeMux) {
	const page = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Automation unavailable</title><style>body{font:16px system-ui,sans-serif;max-width:700px;margin:3rem auto;padding:0 1rem}main{border:1px solid #dadce0;border-radius:6px;padding:1.5rem}output{display:block;margin-top:1rem;color:#a33}</style></head><body><main><h1>Automation workflows</h1><p id="capability" role="status">Automation capability is unavailable in this baseline.</p><output id="result"></output></main></body></html>`
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) { if r.URL.Path != "/" { http.NotFound(w,r); return }; w.Header().Set("Content-Type","text/html; charset=utf-8"); _,_ = w.Write([]byte(page)) })
}
