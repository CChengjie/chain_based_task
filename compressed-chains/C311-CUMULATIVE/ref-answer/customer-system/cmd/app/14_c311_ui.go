package main

import "net/http"

func init() { registrations = append(registrations, registerC311UI) }

// registerC311UI provides the public request submit/status journey. It uses
// the same customer API as non-browser clients so the browser is an observable
// acceptance surface rather than a mock-only page.
func registerC311UI(_ *state, mux *http.ServeMux) {
	const page = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>City311 Service Requests</title><style>body{font:16px system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#202124}section{border:1px solid #dadce0;padding:1rem;margin:1rem 0;border-radius:6px}label{display:block;margin:.55rem 0}input,textarea,button{font:inherit;padding:.45rem;width:100%;box-sizing:border-box}button{cursor:pointer;margin-top:.5rem}#result{white-space:pre-wrap;background:#f6f8fa;padding:.75rem;min-height:2rem}</style></head><body data-c311-page="home"><h1 data-c311-branding>City311 Service Requests</h1><section><h2>Submit a request</h2><form id="submit"><label>Service type <input id="c311-service-type" required value="POTHOLE"></label><label>Summary <input id="c311-summary" required value="Road repair"></label><label>Description <textarea id="c311-description" required>Observed damage</textarea></label><label>Requester name <input id="c311-requester-name" required value="Resident"></label><label>Requester email <input id="c311-requester-email" type="email" required value="resident@example.test"></label><label><input id="c311-consent" type="checkbox" required> I consent to contact</label><button data-c311-action="submit-request">Submit request</button></form></section><section><h2>Check status</h2><form id="lookup"><label>Request number <input id="c311-status-request-number" required></label><label>Email <input id="c311-status-email" type="email" required value="resident@example.test"></label><button data-c311-action="lookup-status">Look up status</button></form></section><output id="result" data-c311-status-result role="status" aria-live="polite"></output><script>const out=document.querySelector('#result');const show=async r=>{let b={};try{b=await r.json()}catch{}out.dataset.c311StatusValue=b.status||'';out.textContent='HTTP '+r.status+'\\n'+JSON.stringify(b);return b};document.querySelector('#submit').onsubmit=async e=>{e.preventDefault();const b=Object.fromEntries(new FormData(e.target));b.consent=document.querySelector('#c311-consent').checked;const r=await fetch('/api/v1/service-requests',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer browser-fixture'},body:JSON.stringify(b)});const j=await show(r);if(j.request_number)document.querySelector('#c311-status-request-number').value=j.request_number};document.querySelector('#lookup').onsubmit=async e=>{e.preventDefault();const n=document.querySelector('#c311-status-request-number').value;await show(await fetch('/api/v1/service-requests/'+encodeURIComponent(n),{headers:{'Authorization':'Bearer browser-fixture'}}))}</script></body></html>`
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		_, _ = w.Write([]byte(page))
	})
}
