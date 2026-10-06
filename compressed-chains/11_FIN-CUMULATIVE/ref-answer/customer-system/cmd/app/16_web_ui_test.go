package main

import (
	"net/http"
	"net/http/httptest"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestWEBRoutingAndAuthenticatedShell(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["viewer"] = user{Email: "viewer", ActorType: "constituent", Active: true}
	s.sessions["viewer-session"] = "viewer"
	s.sessionTimes["viewer-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	m := http.NewServeMux()
	registerWEB(s, m)
	for _, test := range []struct {
		path, token string
		status      int
		fragment    string
	}{{"/", "", 200, "Public navigation"}, {"/admin/branding", "viewer-session", 403, "Access denied"}, {"/unknown-resource", "", 404, "Not found"}, {"/account", "viewer-session", 200, "profile-form"}, {"/api/not-real", "", 404, "Not found"}} {
		r := httptest.NewRequest("GET", test.path, nil)
		if test.token != "" {
			r.Header.Set("X-Session", test.token)
		}
		w := httptest.NewRecorder()
		m.ServeHTTP(w, r)
		if w.Code != test.status || !strings.Contains(w.Body.String(), test.fragment) {
			t.Fatalf("%s HTTP%d missing %s", test.path, w.Code, test.fragment)
		}
	}
}
func TestWEBRealBrowserJourneys(t *testing.T) {
	if os.Getenv("PLAYWRIGHT_MODULE_PATH") == "" {
		t.Skip("set PLAYWRIGHT_MODULE_PATH for actual Chromium journeys")
	}
	t.Setenv("SEED_STAFF_PASSWORD", "Web-Fixture-Password-2026!")
	t.Setenv("SESSION_SECRET", "Web-Fixture-Session-Secret-2026")
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.provisionCityDirectory()
	m := http.NewServeMux()
	for _, f := range features() {
		f(s, m)
	}
	h := httptest.NewServer(requestID(dataRequestSecurity(s, m)))
	defer h.Close()
	t.Setenv("APP_BASE_URL", h.URL)
	script := filepath.Join(t.TempDir(), "web.cjs")
	if e := os.WriteFile(script, []byte(webBrowserRegression), 0600); e != nil {
		t.Fatal(e)
	}
	node := os.Getenv("NODE_BINARY")
	if node == "" {
		node = "node"
	}
	c := exec.Command(node, script, h.URL)
	c.Env = os.Environ()
	out, e := c.CombinedOutput()
	t.Log(string(out))
	if e != nil {
		t.Fatal(e)
	}
}

const webBrowserRegression = `const{chromium}=require(process.env.PLAYWRIGHT_MODULE_PATH);(async()=>{const browser=await chromium.launch({headless:true,...(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE}:{})});try{const c=await browser.newContext(),p=await c.newPage(),base=process.argv[2];for(const width of[360,767,768,1023,1024,1920]){await p.setViewportSize({width,height:900});await p.goto(base+'/');if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))throw Error('overflow '+width)}await p.route('**/api/v1/public/content/HOME?language=*',async route=>{const en=route.request().url().endsWith('=EN');if(en)await new Promise(r=>setTimeout(r,300));await route.fulfill({status:200,contentType:'application/json',body:JSON.stringify({content:en?'Older English response':'Nuevo contenido español'})})});await p.goto(base+'/');await p.locator('[name=language]').selectOption('ES');await p.locator('#public-content-ready[data-state=completed][data-language=ES]').waitFor();await new Promise(r=>setTimeout(r,400));if(await p.locator('#public-home-content').innerText()!=='Nuevo contenido español')throw Error('older locale response replaced current content');await p.unrouteAll({behavior:'wait'});await p.goto(base+'/login');await p.locator('#sign-in').click();await p.locator('#validation-summary').waitFor();await p.locator('[name=login_identifier]').fill('platform.admin');await p.locator('[name=password]').fill(process.env.SEED_STAFF_PASSWORD);await Promise.all([p.waitForURL('**/staff'),p.locator('#sign-in').click()]);await p.goto(base+'/account');await p.locator('#account-ready').waitFor();const saved=await p.locator('#saved-display-name').innerText();await p.locator('[name=display_name]').fill('Real WEB saved value');await p.locator('#save-profile').click();await p.waitForFunction(()=>document.querySelector('#saved-display-name').textContent==='Real WEB saved value');await p.reload();await p.locator('#account-ready').waitFor();if(await p.locator('[name=display_name]').inputValue()!=='Real WEB saved value')throw Error('saved state lost');await p.locator('[name=display_name]').fill('Unsaved text');p.once('dialog',d=>d.dismiss());await p.getByRole('link',{name:'Requests',exact:true}).click();if(await p.locator('[name=display_name]').inputValue()!=='Unsaved text')throw Error('cancel lost edits');await p.locator('#context-help').click();for(let i=0;i<15;i++){await p.keyboard.press('Tab');if(!await p.locator('#help-dialog').evaluate(e=>e.contains(document.activeElement)))throw Error('modal escaped')}await p.locator('#close-help').click();if(!await p.locator('#context-help').evaluate(e=>e===document.activeElement))throw Error('help focus lost');await p.locator('[name=display_name]').fill(saved);await p.locator('#save-profile').click();await p.waitForFunction(()=>document.querySelector('#web-status').textContent.includes('saved'));await p.goto(base+'/submit');await p.locator('[name=service_type]').selectOption('POTHOLE');await p.locator('[name=requester_name]').fill('Resident');await p.locator('[name=requester_email]').fill('resident@example.test');await p.locator('[name=address]').fill('100 Main Street');await p.locator('[name=latitude]').fill('40.7128');await p.locator('[name=longitude]').fill('-74.0060');await p.locator('[name=summary]').fill('Road repair needed');await p.locator('[name=description]').fill('There is a damaged road surface');await p.locator('#save-request-draft').click();await p.waitForFunction(()=>document.querySelector('#web-status').textContent==='Draft saved.');await p.reload();await p.waitForFunction(()=>document.querySelector('#web-status').textContent==='Draft restored.');if(await p.locator('[name=summary]').inputValue()!=='Road repair needed')throw Error('draft lost');await p.locator('#service-form button[type=submit]').click();await p.waitForFunction(()=>document.querySelector('#submitted-request').textContent.includes('Request submitted:'));const number=(await p.locator('#submitted-request').innerText()).replace('Request submitted: ','');const r=await c.request.get(base+'/api/v1/portal/service-requests'),b=await r.json();if(!b.items?.some(x=>x.request_number===number))throw Error('no canonical server request');await p.goto(base+'/status');await p.locator('[name=request_number]').fill(number);await p.locator('[name=email]').fill('wrong@example.test');await p.locator('#lookup-form button').click();await p.waitForFunction(()=>document.querySelector('#web-status').textContent.includes('Not found'));await p.locator('[name=email]').fill('resident@example.test');await p.locator('#lookup-form button').click();await p.waitForFunction(()=>document.querySelector('#lookup-result').textContent.includes('SUBMITTED'));await p.goto(base+'/requests');await p.locator('#live-records-ready').waitFor();if(!(await p.locator('#live-records').innerText()).includes(number))throw Error('my requests missing');console.log('WEB_BROWSER_PASS: six widths, public login, save/reload, unsaved cancel, modal focus and real request');}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});`

func TestWEBAndInheritedCMPBrowserRoutes(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	mux := http.NewServeMux()
	for _, f := range features() {
		f(s, mux)
	}
	registerCMPUI(s, mux)
	for _, row := range []struct{ path, marker string }{{"/", "Public navigation"}, {"/compose-workspace", "data-cmp-page"}, {"/admin/custom-fields", "field-form"}, {"/reports", "report-builder"}} {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest("GET", row.path, nil))
		if w.Code != 200 || !strings.Contains(w.Body.String(), row.marker) {
			t.Fatalf("%s missing retained browser surface HTTP%d", row.path, w.Code)
		}
	}
}
