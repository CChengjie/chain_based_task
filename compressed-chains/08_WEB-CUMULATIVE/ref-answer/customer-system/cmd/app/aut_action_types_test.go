package main

import (
 "bytes"
 "encoding/json"
 "net/http"
 "net/http/httptest"
 "testing"
 "time"
)

func TestAUTTypedActionWritesAtomic(t *testing.T) {
 s:=sysTestState(t);s.ensureState()
 s.users["designer@test"]=user{Email:"designer@test",Active:true,ActorType:"staff"}
 s.roles["designer@test"]=map[string]bool{"workflow_designer":true}
 s.sessions["session"]="designer@test";s.sessionTimes["session"]=sessionLifetime{CreatedAt:time.Now(),LastUsed:time.Now()}
 s.namespaces["n"]=cmpNamespace{ID:"n",Slug:"ns",Enabled:true}
 source:=cmpModule{ID:"m",NamespaceID:"n",Handle:"source",Fields:[]map[string]any{{"handle":"text","type":"TEXT","active":true},{"handle":"number","type":"INTEGER","active":true},{"handle":"fraction","type":"DECIMAL","active":true},{"handle":"flag","type":"BOOLEAN","active":true},{"handle":"file","type":"FILE","active":true},{"handle":"many","type":"TEXT","multi":true,"active":true},{"handle":"inactive","type":"TEXT","active":false}}}
 s.modules["m"]=source
 mux:=http.NewServeMux();registerAUT(s,mux)
 call:=func(method,path string,body any,match string)*httptest.ResponseRecorder {
  raw,_:=json.Marshal(body);r:=httptest.NewRequest(method,path,bytes.NewReader(raw));r.Header.Set("X-Session","session");r.Header.Set("If-Match",match);w:=httptest.NewRecorder();mux.ServeHTTP(w,r);return w
 }
 makeWorkflow:=func(action map[string]any) map[string]any {return map[string]any{"handle":"typed","name":"Typed","run_as":"designer@test","trigger":map[string]any{"event_type":"record.created","namespace":"ns","module":"source"},"actions":[]any{action}}}
 valid:=makeWorkflow(map[string]any{"kind":"SET_FIELD","field":"text","value":"record.text"})
 w:=call("POST","/api/v1/admin/workflows",valid,"");if w.Code!=201 {t.Fatalf("valid %d %s",w.Code,w.Body)}
 var stored autWorkflow;json.Unmarshal(w.Body.Bytes(),&stored)
 tests:=[]struct{name,field,value,pointer string}{
  {"constant-type","number","\"x\"","/value"},{"dynamic-type","number","record.text","/value"},{"dynamic-boolean","text","record.flag","/value"},{"file","file","\"x\"","/field"},{"multiple","many","\"x\"","/field"},
 }
 for _,tc:=range tests {t.Run(tc.name,func(t *testing.T){
  body:=makeWorkflow(map[string]any{"kind":"SET_FIELD","field":tc.field,"value":tc.value});body["handle"]="rejected"
  for _,method:=range []string{"POST","PATCH"} {
   path,match:="/api/v1/admin/workflows","";if method=="PATCH" {path+="/"+stored.ID;match=`"1"`}
   w:=call(method,path,body,match);if w.Code!=422 {t.Fatalf("%s %d %s",method,w.Code,w.Body)}
   var reply struct{Errors []struct{Field,Code string}};json.Unmarshal(w.Body.Bytes(),&reply)
   if len(reply.Errors)!=1||reply.Errors[0].Field!="/actions/0"+tc.pointer||reply.Errors[0].Code!="INVALID_VALUE" {t.Fatalf("%s",w.Body)}
   if len(s.workflows)!=1||s.workflows[stored.ID].Version!=1||s.workflows[stored.ID].Handle!="typed" {t.Fatal("partial workflow write")}
  }
 })}
 for _,tc:=range []struct{field,expr string}{{"number","1"},{"number","record.number + 1"},{"text","concat(record.number, \" x\")"},{"flag","true"}} {
  var target map[string]any;for _,field:=range source.Fields {if field["handle"]==tc.field {target=field}}
  if !autActionTypeCompatible(source,target,tc.expr) {t.Errorf("valid expression %s for %s",tc.expr,tc.field)}
 }
 // AUT dryrun errors distinguish inactive from unknown/multiple/file fields.
 for _,tc:=range []struct{field,code string}{{"inactive","INACTIVE_VALUE"},{"unknown","INVALID_VALUE"},{"many","INVALID_VALUE"},{"file","INVALID_VALUE"}} {
  w:=call("POST","/api/v1/admin/workflows/"+stored.ID+"/test",map[string]any{"event":map[string]any{"change_kind":"CREATED","resource_id":"r","record":map[string]any{tc.field:"x"}}},"")
  if w.Code!=422 {t.Fatalf("dryrun %s %d %s",tc.field,w.Code,w.Body)}
  var reply struct{Errors []struct{Field,Code string}};json.Unmarshal(w.Body.Bytes(),&reply)
  if len(reply.Errors)!=1||reply.Errors[0].Code!=tc.code {t.Fatalf("dryrun %s: %s",tc.field,w.Body)}
 }
}

func TestAUTScheduleRangeCode(t *testing.T) {
 for _,seconds:=range []float64{-1,0,59,3155760001} {
  trigger:=autTrigger{EventType:"schedule.due",Schedule:map[string]any{"every_seconds":seconds}}
  field:=autScheduleError(trigger)
  if field!="/trigger/schedule/every_seconds" || autScheduleValidationCode(trigger,field)!="OUT_OF_RANGE" {t.Errorf("wrong range error %v",seconds)}
 }
 for _,seconds:=range []float64{60,3155760000} {if field:=autScheduleError(autTrigger{EventType:"schedule.due",Schedule:map[string]any{"every_seconds":seconds}});field!="" {t.Errorf("valid boundary %v",seconds)}}
}

func TestAUTPathAndRangeHTTPClassification(t *testing.T) {
 s:=autRuntimeTestState(t)
 s.sessions["session"]="designer@test";s.sessionTimes["session"]=sessionLifetime{CreatedAt:time.Now(),LastUsed:time.Now()}
 mux:=http.NewServeMux();registerAUT(s,mux)
 tests:=[]struct{path,code string}{{"https://remote/a","INVALID_FORMAT"},{"//remote/a","INVALID_FORMAT"},{"/a?x=1","INVALID_FORMAT"},{"/a#x","INVALID_FORMAT"},{"/a\\x","INVALID_FORMAT"},{"/a/./b","INVALID_FORMAT"},{"/a/../b","INVALID_FORMAT"}}
 for _,tc:=range tests {
  body:=map[string]any{"handle":"path","name":"Path","run_as":"designer@test","trigger":map[string]any{"event_type":"schedule.due","schedule":map[string]any{"every_seconds":60}},"actions":[]any{map[string]any{"kind":"HTTP_CALL","path":tc.path,"body":map[string]any{}}}}
  raw,_:=json.Marshal(body);r:=httptest.NewRequest("POST","/api/v1/admin/workflows",bytes.NewReader(raw));r.Header.Set("X-Session","session");w:=httptest.NewRecorder();mux.ServeHTTP(w,r)
  var reply struct{Errors []struct{Field,Code string}};json.Unmarshal(w.Body.Bytes(),&reply)
  if w.Code!=422||len(reply.Errors)!=1||reply.Errors[0].Field!="/actions/0/path"||reply.Errors[0].Code!=tc.code {t.Fatalf("path %q: %d %s",tc.path,w.Code,w.Body)}
 }
 if len(s.workflows)!=0 {t.Fatal("invalid path saved")}
}
