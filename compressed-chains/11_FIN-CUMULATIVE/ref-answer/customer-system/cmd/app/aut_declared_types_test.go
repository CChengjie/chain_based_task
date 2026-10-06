package main

import (
 "testing"
 "bytes"
 "encoding/json"
 "net/http"
 "net/http/httptest"
 "time"
)

func TestAUTDeclaredTypesDoNotEvaluatePlaceholderValues(t *testing.T) {
 source:=cmpModule{Fields:[]map[string]any{{"handle":"text","type":"TEXT","active":true},{"handle":"fraction","type":"DECIMAL","active":true},{"handle":"flag","type":"BOOLEAN","active":true},{"handle":"instant","type":"DATETIME","active":true},{"handle":"inactive","type":"TEXT","active":false}}}
 cases:=[]struct{target,expr string;allowed bool}{
  {"DATETIME","instant(record.text)",true},{"DATETIME",`instant("invalid literal date")`,true},{"DATETIME","add_seconds(record.instant, record.fraction)",true},
  {"TEXT","lower(record.text)",true},{"TEXT",`coalesce(record.text, "fallback")`,true},{"INTEGER","record.fraction",true},{"INTEGER","record.fraction - 0.5",true},
  {"TEXT",`concat(record.fraction, record.instant, null)`,true},{"INTEGER","null",true},{"TEXT","null + record.text",true},
  {"INTEGER","record.text",false},{"TEXT","record.fraction",false},{"DATETIME",`"2030-01-01T00:00:00Z"`,false},{"DATETIME","instant(record.flag)",false},
  {"TEXT",`coalesce(record.text, 1)`,false},{"TEXT","record.text - record.text",false},{"INTEGER","record.fraction + record.text",false},{"TEXT","record.inactive",false},{"TEXT","record.missing",false},
 }
 for _,tc:=range cases {if actual:=autActionTypeCompatible(source,map[string]any{"type":tc.target},tc.expr);actual!=tc.allowed {t.Errorf("%s -> %s allowed=%v got=%v",tc.expr,tc.target,tc.allowed,actual)}}
 // Dynamic invalid datetime text fails only during actual evaluation.
 if _,reason:=autExpression("instant(record.text)",map[string]any{"record.text":"invalid runtime date"});reason!="INVALID_INSTANT" {t.Fatalf("runtime invalid date %s",reason)}
}

func TestAUTDynamicDeclaredTypeHTTPAndActualValueFailure(t *testing.T) {
 s:=autRuntimeTestState(t);s.sessions["session"]="designer@test";s.sessionTimes["session"]=sessionLifetime{CreatedAt:time.Now(),LastUsed:time.Now()}
 s.namespaces["n"]=cmpNamespace{ID:"n",Slug:"ns",Enabled:true}
 s.modules["m"]=cmpModule{ID:"m",NamespaceID:"n",Handle:"source",Fields:[]map[string]any{{"handle":"text","type":"TEXT","active":true},{"handle":"date","type":"DATETIME","active":true},{"handle":"number","type":"INTEGER","active":true},{"handle":"fraction","type":"DECIMAL","active":true}}}
 mux:=http.NewServeMux();registerAUT(s,mux)
 tests:=[]struct{handle,field,expr string;status int}{{"dynamic-instant","date","instant(record.text)",201},{"dynamic-number","number","record.fraction",201},{"incompatible-instant","date","instant(record.number)",422}}
 for _,tc:=range tests {
  body:=map[string]any{"handle":tc.handle,"name":tc.handle,"run_as":"designer@test","trigger":map[string]any{"event_type":"record.created","namespace":"ns","module":"source"},"actions":[]any{map[string]any{"kind":"SET_FIELD","field":tc.field,"value":tc.expr}}};raw,_:=json.Marshal(body)
  r:=httptest.NewRequest("POST","/api/v1/admin/workflows",bytes.NewReader(raw));r.Header.Set("X-Session","session");w:=httptest.NewRecorder();mux.ServeHTTP(w,r)
  if w.Code!=tc.status {t.Fatalf("%s %d %s",tc.handle,w.Code,w.Body)}
 }
 if len(s.workflows)!=2 {t.Fatal("incompatible definition written")}
 s.records["m"]=map[string]cmpRecord{"r":{ID:"r",ModuleID:"m",NamespaceID:"n",Version:1,Values:map[string]any{"text":"unchanged"}}}
 item:=autWorkflow{RunAs:"designer@test",Trigger:autTrigger{Namespace:"ns",Module:"source"}}
 outcome:=autRecordAction(s,item,"execution",0,map[string]any{"kind":"SET_FIELD","field":"date","value":"instant(record.text)"},map[string]any{"event.resource_id":"r","record.text":"invalid actual date"})
 if outcome.Outcome!="FAILED"||outcome.Reason==nil||*outcome.Reason!="INVALID_INSTANT"||s.records["m"]["r"].Version!=1||s.records["m"]["r"].Values["text"]!="unchanged" {t.Fatalf("runtime failure must be atomic %+v",outcome)}
}
