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

// Exercise the delivered page against the real session, security, report,
// persistence and CSV handlers; response interception is only for six UI states.
func TestRPTBrowserSaveReloadRunExportAndStates(t *testing.T) {
	module := os.Getenv("PLAYWRIGHT_MODULE_PATH")
	if module == "" {
		t.Skip("set PLAYWRIGHT_MODULE_PATH to run the real browser regression")
	}
	node := os.Getenv("NODE_BINARY")
	if node == "" {
		node = "node"
	}
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["ui@example.test"] = user{ID: "rpt-ui-actor", Email: "ui@example.test", DisplayName: "Real UI person", ActorType: "staff", Active: true}
	s.roles["ui@example.test"] = map[string]bool{"platform_administrator": true}
	s.sessions["rpt-ui-session"] = "ui@example.test"
	s.sessionTimes["rpt-ui-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerRPTUI(s, mux)
	registerRPTContract(s, mux)
	registerSYSSession(s, mux)
	server := httptest.NewServer(dataRequestSecurity(s, mux))
	defer server.Close()
	script := filepath.Join(t.TempDir(), "browser.cjs")
	if e := os.WriteFile(script, []byte(rptBrowserRegression), 0600); e != nil {
		t.Fatal(e)
	}
	command := exec.Command(node, script, server.URL)
	output, e := command.CombinedOutput()
	if e != nil {
		t.Fatalf("real browser regression: %v\n%s", e, output)
	}
	if !strings.Contains(string(output), "RPT_BROWSER_PASS") {
		t.Fatalf("missing receipt: %s", output)
	}
}

const rptBrowserRegression = `const fs=require('fs');const{chromium}=require(process.env.PLAYWRIGHT_MODULE_PATH);
(async()=>{const browser=await chromium.launch({headless:true,...(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE}:{})});try{const base=process.argv[2],context=await browser.newContext({extraHTTPHeaders:{'X-Session':'rpt-ui-session'}}),page=await context.newPage();await page.goto(base+'/reports');await page.locator('#report-fields input[value="email"]').waitFor();await page.locator('#save-report').click();await page.locator('#saved-report').waitFor();const saved=await page.locator('#saved-report').innerText();const response=await context.request.get(base+'/api/v1/staff/reports');const body=await response.json();if(body.items.length!==1||!saved.includes(body.items[0].id))throw new Error('UI save did not commit a real report');const id=body.items[0].id;await page.reload();await page.locator('#report-select option[value="'+id+'"]').waitFor({state:'attached'});await page.locator('#run-report').click();await page.locator('#report-results table').waitFor();if(!(await page.locator('#report-results').innerText()).includes('ui@example.test'))throw new Error('report did not render real scoped rows');const[download]=await Promise.all([page.waitForEvent('download'),page.locator('#export-report').click()]);const file=await download.path();if(!fs.readFileSync(file,'utf8').includes('ui@example.test'))throw new Error('download was not a real CSV artifact');for(const state of ['loading','empty','validation','denied','failed','completed']){await page.unrouteAll({behavior:'wait'});await page.route(base+'/api/v1/staff/reports/'+id+'/run',async route=>{if(state==='loading')await new Promise(r=>setTimeout(r,700));await route.fulfill({status:state==='validation'?422:state==='denied'?403:state==='failed'?503:200,contentType:'application/json',body:JSON.stringify({items:state==='empty'?[]:[{id:'observed-response-row'}]})})});await page.locator('#run-report').click();await page.locator('#report-status[data-state="'+state+'"]').waitFor();if(!(await page.locator('#report-status').innerText()).toLowerCase().includes(state==='completed'?'completed':state))throw new Error('state message collapsed: '+state);if(state==='loading')await page.locator('#report-status[data-state="completed"]').waitFor()}console.log('RPT_BROWSER_PASS: real save/reload/run/CSV and six states');}finally{await browser.close()}})().catch(error=>{console.error(error);process.exitCode=1});`
