package main

import "net/http"

// registerAUTUI exposes the user-facing workflow surface used by the AUT
// acceptance scenarios. The UI deliberately talks to the same HTTP contract
// as API clients, keeping browser and API behavior aligned.
func init() { registrations = append(registrations, registerAUTUI) }

func registerAUTUI(_ *state, mux *http.ServeMux) {
	const page = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Automation workflows</title>
<style>body{font:16px system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#202124}section{border:1px solid #dadce0;padding:1rem;margin:1rem 0;border-radius:6px}label{display:block;margin:.5rem 0}input,select,button{font:inherit;padding:.45rem}button{margin:.25rem .25rem .25rem 0;cursor:pointer}#result{white-space:pre-wrap;background:#f6f8fa;padding:.75rem;min-height:2rem}</style></head>
<body><h1>Automation workflows</h1>
<section aria-labelledby="create-heading"><h2 id="create-heading">Create workflow</h2>
<form id="create-form"><label>Workflow ID <input id="workflow-id" required value="ui-workflow"></label><label>Trigger <input id="workflow-trigger" required value="service-request.created"></label><button type="submit">Create</button></form></section>
<section aria-labelledby="actions-heading"><h2 id="actions-heading">Workflow actions</h2>
<p>Selected workflow: <strong id="selected-id">ui-workflow</strong></p><button id="activate">Activate</button><button id="trigger">Trigger</button><button id="status">Refresh status</button></section>
<section aria-labelledby="reminder-heading"><h2 id="reminder-heading">Schedule reminder</h2><form id="reminder-form"><label>Reminder ID <input id="reminder-id" required value="ui-reminder"></label><label>Channel <select id="channel"><option>IN_APP</option><option>EMAIL</option></select></label><label>Due at <input id="due-at" required value="2026-09-16T07:00:00Z"></label><button type="submit">Schedule</button></form></section>
<output id="result" role="status" aria-live="polite"></output>
<script>
const $=id=>document.getElementById(id), result=$('result'); let selected=$('workflow-id').value;
function show(status,body){result.textContent='HTTP '+status+'\\n'+JSON.stringify(body);}
async function call(path,method='POST',body){const r=await fetch(path,{method,headers:{'Content-Type':'application/json'},body:body&&JSON.stringify(body)});let j={};try{j=await r.json()}catch{}show(r.status,j);return r}
$('workflow-id').addEventListener('input',e=>{selected=e.target.value;$('selected-id').textContent=selected});
$('create-form').addEventListener('submit',e=>{e.preventDefault();selected=$('workflow-id').value;$('selected-id').textContent=selected;call('/api/v1/automation/workflows','POST',{id:selected,trigger:$('workflow-trigger').value})});
$('activate').onclick=()=>call('/api/v1/automation/workflows/'+encodeURIComponent(selected)+'/activate');
$('trigger').onclick=()=>call('/api/v1/automation/workflows/'+encodeURIComponent(selected)+'/trigger');
$('status').onclick=()=>call('/api/v1/automation/workflows/'+encodeURIComponent(selected),'GET');
$('reminder-form').addEventListener('submit',e=>{e.preventDefault();call('/api/v1/automation/reminders','POST',{id:$('reminder-id').value,due_at:$('due-at').value,channel:$('channel').value})});
</script></body></html>`
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		_, _ = w.Write([]byte(page))
	})
}
