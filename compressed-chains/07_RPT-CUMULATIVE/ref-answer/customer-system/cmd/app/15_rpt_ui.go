package main

import "net/http"

func init() { registrations = append(registrations, registerRPTUI) }

// registerRPTUI is a deliberately small browser surface for the report
// acceptance scenarios. The report data remains served by the documented API.
func registerRPTUI(_ *state, mux *http.ServeMux) {
	mux.HandleFunc("/reports", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodGet {
			requireMethod(w, r, http.MethodGet)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		_, _ = w.Write([]byte(rptPage))
	})
}

const rptPage = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Reports | City311</title><style>
body{font:16px system-ui,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;color:#17212b}
header{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #ccd4dc;padding-bottom:1rem}
button{padding:.55rem .9rem;border:1px solid #455a64;background:#fff;border-radius:4px;cursor:pointer}
button:disabled{cursor:not-allowed;opacity:.55} table{border-collapse:collapse;width:100%;margin-top:1rem}
th,td{border:1px solid #ccd4dc;padding:.6rem;text-align:left} .muted{color:#536471}
</style></head><body><header><h1>Report catalogue</h1><button id="export" type="button">Export CSV</button></header>
<p id="status" class="muted" role="status">Loading reports...</p><table aria-label="Service request reports"><thead><tr><th>Report</th><th>Rows</th></tr></thead><tbody id="rows"></tbody></table>
<script>
const status=document.querySelector('#status'), rows=document.querySelector('#rows'), exportButton=document.querySelector('#export');
async function load(){try{const res=await fetch('/api/v1/reports/service-requests',{headers:{Authorization:'Bearer browser-fixture'}});if(!res.ok)throw new Error('HTTP '+res.status);const data=await res.json();const items=data.items||[];rows.innerHTML='<tr><td>Service requests</td><td>'+items.length+'</td></tr>';status.textContent=items.length?'Reports loaded':'No records match the current scope';}catch(e){status.textContent='Unable to load reports: '+e.message;exportButton.disabled=true;}}
exportButton.addEventListener('click',async()=>{const res=await fetch('/api/v1/reports/service-requests.csv',{headers:{Authorization:'Bearer browser-fixture'}});if(!res.ok){status.textContent='Export failed: HTTP '+res.status;return;}const blob=await res.blob();const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='service-requests.csv';a.click();URL.revokeObjectURL(a.href);status.textContent='CSV export ready';});load();
</script></body></html>`
