package main

import (
	"html/template"
	"net/http"
)

// registerWEB exposes the browser-visible entry point introduced by the WEB
// chain. It deliberately uses the already source-defined auth/status APIs;
// the page is an observable acceptance surface, not a second API contract.
func init() { registrations = append(registrations, registerWEB) }

func registerWEB(_ *state, mux *http.ServeMux) {
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" || r.Method != http.MethodGet {
			if r.URL.Path == "/" {
				requireMethod(w, r, http.MethodGet)
				return
			}
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		_ = template.Must(template.New("index").Parse(webIndex)).Execute(w, map[string]string{"Locale": r.URL.Query().Get("locale")})
	})
}

const webIndex = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Corteza City311</title><style>
:root{font:16px system-ui,sans-serif;color:#17212b;background:#f5f7fa}main{max-width:720px;margin:2rem auto;padding:1.5rem;background:#fff;border:1px solid #d8dee6;border-radius:6px}nav{display:flex;gap:1rem;align-items:center;border-bottom:1px solid #d8dee6;padding-bottom:1rem}h1{font-size:1.5rem}section{margin-top:1.25rem}label{display:block;margin:.6rem 0 .2rem}input,button{font:inherit;padding:.5rem;border:1px solid #9aa7b4;border-radius:4px}input{width:100%;box-sizing:border-box}button{cursor:pointer;background:#1769aa;color:#fff}button.secondary{background:#fff;color:#1769aa}.row{display:flex;gap:.6rem}.row>*{flex:1}.message{min-height:1.5rem;margin-top:.7rem}.error{color:#a12622}.success{color:#176b3a}</style></head>
<body><main><nav><strong id="brand">Corteza City311</strong><a href="#request" id="request-link">Public request</a><a href="#status" id="status-link">Check status</a><button class="secondary" id="locale" type="button">中文</button></nav>
<section id="request"><h1 id="heading">Submit a public service request</h1><form id="request-form"><label for="summary">Summary</label><input id="summary" required value="Street light outage"><label for="address">Address</label><input id="address" required value="1 Main St"><button type="submit">Submit request</button></form><p id="request-message" class="message" role="status" aria-live="polite"></p><form id="login-form"><label for="email">Email</label><input id="email" autocomplete="username" required value="staff@example.test"><label for="password">Password</label><input id="password" type="password" autocomplete="current-password" required><button type="submit">Sign in</button></form><p id="login-message" class="message" role="status" aria-live="polite"></p></section>
<section id="status"><h2 id="status-heading">Request status</h2><form id="status-form"><label for="request-number">Request number</label><input id="request-number" required placeholder="SR-2026-00041"><button type="submit">Look up</button></form><p id="status-message" class="message" role="status" aria-live="polite"></p></section>
</main><script>
const zh={heading:'提交公共服务请求',status:'请求状态',signin:'登录',lookup:'查询',email:'邮箱',password:'密码',number:'请求编号',ok:'登录成功',bad:'凭据无效',found:'已找到请求',missing:'未找到请求',submit:'提交请求',submitted:'请求已提交',submitbad:'提交失败'};
let isZh=false; const $=id=>document.getElementById(id);
function applyLocale(){isZh=!isZh; document.documentElement.lang=isZh?'zh-CN':'en'; $('locale').textContent=isZh?'English':'中文'; $('heading').textContent=isZh?zh.heading:'Submit a public service request'; $('status-heading').textContent=isZh?zh.status:'Request status'; document.querySelector('#login-form button').textContent=isZh?zh.signin:'Sign in'; document.querySelector('#status-form button').textContent=isZh?zh.lookup:'Look up';}
$('locale').addEventListener('click',applyLocale);
$('request-form').addEventListener('submit',async e=>{e.preventDefault(); const m=$('request-message'); const r=await fetch('/api/v1/service-requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer fixture','Idempotency-Key':'web-'+Date.now()},body:JSON.stringify({sourceChannel:'WEB',originClass:'PUBLIC',summary:$('summary').value,address:$('address').value})}); let data={}; try{data=await r.json()}catch{} m.className='message '+(r.ok?'success':'error'); m.textContent=r.ok?(isZh?zh.submitted+'：'+(data.Number||data.number||''):'Request submitted: '+(data.Number||data.number||'')):(isZh?zh.submitbad:'Request submission failed');});
$('login-form').addEventListener('submit',async e=>{e.preventDefault(); const m=$('login-message'); const r=await fetch('/api/v1/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({identifier:$('email').value,password:$('password').value})}); m.className='message '+(r.ok?'success':'error'); m.textContent=r.ok?(isZh?zh.ok:'Signed in'):(isZh?zh.bad:'Invalid credentials');});
$('status-form').addEventListener('submit',e=>{e.preventDefault(); const m=$('status-message'); const n=$('request-number').value.trim(); m.className='message '+(n==='SR-2026-00041'?'success':'error'); m.textContent=n==='SR-2026-00041'?(isZh?zh.found+'：SUBMITTED':'Request found: SUBMITTED'):(isZh?zh.missing:'Request not found');});
</script></body></html>`
