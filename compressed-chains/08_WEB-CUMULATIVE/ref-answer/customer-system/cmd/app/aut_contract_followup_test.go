package main

import (
 "bytes"
 "encoding/json"
 "fmt"
 "net/http"
 "net/http/httptest"
 "testing"
 "time"
)

func TestAUTContractFollowupHTTP(t *testing.T) {
 s:=autRuntimeTestState(t);s.sessions["session"]="designer@test";s.sessionTimes["session"]=sessionLifetime{CreatedAt:time.Now(),LastUsed:time.Now()}
 s.namespaces["n"]=cmpNamespace{ID:"n",Slug:"ns",Enabled:true}
 s.modules["m"]=cmpModule{ID:"m",NamespaceID:"n",Handle:"source",Fields:[]map[string]any{{"handle":"text","type":"TEXT","active":true}}}
 mux:=http.NewServeMux();registerAUT(s,mux)
 call:=func(method,path string,body any,version int)*httptest.ResponseRecorder {
  raw,_:=json.Marshal(body);r:=httptest.NewRequest(method,path,bytes.NewReader(raw));r.Header.Set("X-Session","session");if version>0 {r.Header.Set("If-Match",fmt.Sprintf(`"%d"`,version))};w:=httptest.NewRecorder();mux.ServeHTTP(w,r);return w
 }
 workflow:=func(handle string,trigger map[string]any)map[string]any{return map[string]any{"handle":handle,"name":"Valid","run_as":"designer@test","trigger":trigger,"actions":[]any{map[string]any{"kind":"HTTP_CALL","path":"/accepted","body":map[string]any{}}}}}
 schedule:=map[string]any{"event_type":"schedule.due","schedule":map[string]any{"every_seconds":60}}
 checkError:=func(w *httptest.ResponseRecorder,field,code string){t.Helper();var reply struct{Errors []struct{Field,Code string}};json.Unmarshal(w.Body.Bytes(),&reply);if w.Code!=422||len(reply.Errors)!=1||reply.Errors[0].Field!=field||reply.Errors[0].Code!=code {t.Fatalf("expected %s %s: %d %s",field,code,w.Code,w.Body)}}
 for i,left:=range []any{1,true,map[string]any{},[]any{},nil} {
  body:=workflow(fmt.Sprintf("expr%d",i),schedule);body["conditions"]=[]any{map[string]any{"left":left,"operator":"EQ","right":"1"}}
  checkError(call("POST","/api/v1/admin/workflows",body,0),"/conditions/0/left","INVALID_FORMAT")
 }
 body:=workflow("empty",schedule);body["name"]="";checkError(call("POST","/api/v1/admin/workflows",body,0),"/name","INVALID_VALUE")
 for _,event:=range []string{"schedule.due","record.deleted"} {for _,kind:=range []string{"SET_FIELD","ASSIGN"} {
  body:=workflow("forbidden",map[string]any{"event_type":event,"namespace":"missing","module":"missing","schedule":map[string]any{"every_seconds":60}});body["actions"]=[]any{map[string]any{"kind":kind,"field":"text","value":`"x"`}}
  checkError(call("POST","/api/v1/admin/workflows",body,0),"/actions/0","INVALID_VALUE")
 }}
 if len(s.workflows)!=0 {t.Fatal("rejected requests changed workflow state")}
 body=workflow("record",map[string]any{"event_type":"record.created","namespace":"ns","module":"source"});w:=call("POST","/api/v1/admin/workflows",body,0)
 if w.Code!=201 {t.Fatalf("create %d %s",w.Code,w.Body)};var item autWorkflow;json.Unmarshal(w.Body.Bytes(),&item);path:="/api/v1/admin/workflows/"+item.ID
 event:=map[string]any{"change_kind":"DELETED","resource_id":"r","record":map[string]any{}}
 checkError(call("POST",path+"/test",map[string]any{"event":event},0),"/event/change_kind","INVALID_VALUE")
 event["change_kind"]="CREATED";checkError(call("POST",path+"/test",map[string]any{"event":event,"extra":true},0),"/extra","INVALID_VALUE")
 delete(s.modules,"m")
 w=call("GET",path,nil,0);json.Unmarshal(w.Body.Bytes(),&item);if w.Code!=200||item.TriggerStatus!="UNRESOLVABLE" {t.Fatalf("stale status %d %s",w.Code,w.Body)}
 checkError(call("PATCH",path,map[string]any{"name":"Must not persist"},1),"/trigger/module","INVALID_VALUE")
 w=call("PATCH",path,map[string]any{"trigger":map[string]any{"event_type":"record.created","namespace":"ns","module":"source","enabled":false}},1)
 if w.Code!=200 {t.Fatalf("sole disabling exception %d %s",w.Code,w.Body)};json.Unmarshal(w.Body.Bytes(),&item)
 if item.Trigger.Enabled||item.Version!=2||item.Name!="Valid"||item.TriggerStatus!="UNRESOLVABLE" {t.Fatalf("wrong disabling state %+v",item)}
}

func TestAUTSelectedVersionCurrentGateCycleHTTP(t *testing.T) {
 s:=autRuntimeTestState(t);s.sessions["session"]="designer@test";s.sessionTimes["session"]=sessionLifetime{CreatedAt:time.Now(),LastUsed:time.Now()}
 s.namespaces["n"]=cmpNamespace{ID:"n",Slug:"ns",Enabled:true}
 for _,id:=range []string{"source","target"} {s.modules[id]=cmpModule{ID:id,NamespaceID:"n",Handle:id,Fields:[]map[string]any{{"handle":"text","type":"TEXT","active":true}}}}
 mux:=http.NewServeMux();registerAUT(s,mux)
 call:=func(method,path string,body any,version int)*httptest.ResponseRecorder{raw,_:=json.Marshal(body);r:=httptest.NewRequest(method,path,bytes.NewReader(raw));r.Header.Set("X-Session","session");if version>0 {r.Header.Set("If-Match",fmt.Sprintf(`"%d"`,version))};w:=httptest.NewRecorder();mux.ServeHTTP(w,r);return w}
 definition:=func(handle,source,target string,enabled bool)map[string]any {return map[string]any{"handle":handle,"name":handle,"run_as":"designer@test","trigger":map[string]any{"event_type":"record.created","namespace":"ns","module":source,"enabled":enabled},"actions":[]any{map[string]any{"kind":"CREATE_RECORD","namespace":"ns","module":target,"values":map[string]any{"text":`"value"`}}}}}
 w:=call("POST","/api/v1/admin/workflows",definition("a","source","target",false),0);if w.Code!=201 {t.Fatalf("a %d %s",w.Code,w.Body)};var a autWorkflow;json.Unmarshal(w.Body.Bytes(),&a);aPath:="/api/v1/admin/workflows/"+a.ID
 w=call("POST",aPath+"/activate",nil,1);if w.Code!=200 {t.Fatalf("activate a %d %s",w.Code,w.Body)}
 w=call("PATCH",aPath,map[string]any{"trigger":map[string]any{"event_type":"record.created","namespace":"ns","module":"source","enabled":true},"actions":[]any{map[string]any{"kind":"HTTP_CALL","path":"/accepted","body":map[string]any{}}}},2);if w.Code!=200 {t.Fatalf("edit draft a %d %s",w.Code,w.Body)}
 w=call("POST","/api/v1/admin/workflows",definition("b","target","source",true),0);if w.Code!=201 {t.Fatalf("b %d %s",w.Code,w.Body)};var b autWorkflow;json.Unmarshal(w.Body.Bytes(),&b)
 w=call("POST","/api/v1/admin/workflows/"+b.ID+"/activate",nil,1)
 var reply struct{Errors []struct{Field,Code string}};json.Unmarshal(w.Body.Bytes(),&reply)
 if w.Code!=422||len(reply.Errors)!=1||reply.Errors[0].Field!="/actions/0"||reply.Errors[0].Code!="CONFLICT" {t.Fatalf("live selected graph %d %s",w.Code,w.Body)}
 if s.workflows[b.ID].Active||s.workflows[b.ID].Version!=1 {t.Fatal("rejected activation changed state")}
}
