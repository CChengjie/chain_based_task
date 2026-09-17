package main

import "net/http"

func init() { registrations = append(registrations, registerCMPUI) }

// Baseline UI shell keeps navigation discoverable while CMP increment routes
// remain unavailable in B, allowing the evaluator to prove the delta.
func registerCMPUI(_ *state, mux *http.ServeMux) {
	const page = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>City311 Compose workspace</title><style>body{font:16px system-ui,sans-serif;max-width:820px;margin:2rem auto;padding:0 1rem;color:#202124}section{border:1px solid #dadce0;padding:1rem;margin:1rem 0;border-radius:6px}label{display:block;margin:.6rem 0}input,button{font:inherit;padding:.45rem;box-sizing:border-box}input{width:100%}button{cursor:pointer;margin-top:.5rem}#result{display:block;white-space:pre-wrap;background:#f6f8fa;padding:.75rem;min-height:2rem}</style></head><body data-cmp-page="workspace"><h1 data-cmp-branding>City311 Compose workspace</h1><section><h2>Service request</h2><p data-cmp-state="unavailable">Service request workspace is not available in this baseline.</p><label>Summary <input id="cmp-summary" value="Road repair"></label><button data-cmp-action="submit-request">Create request</button></section><output id="result" data-cmp-status-result role="status" aria-live="polite"></output><script>document.querySelector('[data-cmp-action="submit-request"]').onclick=async()=>{const r=await fetch('/api/v1/service-requests',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});document.querySelector('#result').textContent='HTTP '+r.status+'\nCMP increment unavailable'};</script></body></html>`
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) { if r.URL.Path != "/" { http.NotFound(w, r); return }; w.Header().Set("Content-Type", "text/html; charset=utf-8"); _, _ = w.Write([]byte(page)) })
}
