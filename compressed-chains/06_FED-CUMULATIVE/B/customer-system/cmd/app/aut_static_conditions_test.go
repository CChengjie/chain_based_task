package main
import("testing";"bytes";"encoding/json";"net/http";"net/http/httptest";"time")
func TestAUTKnownConditionTypesRejectBeforeStorage(t *testing.T) {
 bad:=[]map[string]any{
  {"left":"1","operator":"LT","right":`"text"`},
  {"left":"true","operator":"GT","right":"false"},
  {"left":`"a"`,"operator":"LTE","right":`"b"`},
  {"left":"1","operator":"EQ","right":"true"},
  {"left":"1","operator":"CONTAINS","right":"2"},
  {"left":"1","operator":"IN","right":[]any{"1",`"text"`}},
  {"left":"lower(1)","operator":"EQ","right":`"1"`},
 }
 for _,condition:=range bad {if field:=autStaticConditionError([]map[string]any{condition});field=="" {t.Errorf("accepted incompatible constant operator %v",condition)}}
 good:=[]map[string]any{
  {"left":"1","operator":"LT","right":"2"},
  {"left":"true","operator":"EQ","right":"false"},
  {"left":`"ab"`,"operator":"CONTAINS","right":`"b"`},
  {"left":"1","operator":"IN","right":[]any{"1","2"}},
  {"left":`instant("2030-01-01T00:00:00Z")`,"operator":"LTE","right":`instant("2030-01-02T00:00:00Z")`},
  {"left":"null","operator":"IS_NOT_SET"},
  {"left":"record.unknown","operator":"EQ","right":"1"},
  {"left":"event.occurred_at","operator":"LT","right":`instant("2030-01-02T00:00:00Z")`},
 }
 for _,condition:=range good {if field:=autStaticConditionError([]map[string]any{condition});field!="" {t.Errorf("rejected valid or runtime-dependent condition %v at %s",condition,field)}}
}
func TestAUTKnownConditionMismatchCreateAndPatchAreAtomic(t *testing.T) {
 s:=autRuntimeTestState(t);s.sessions["session"]="designer@test";s.sessionTimes["session"]=sessionLifetime{CreatedAt:time.Now(),LastUsed:time.Now()}
 mux:=http.NewServeMux();registerAUT(s,mux)
 call:=func(method,path string,value any,etag string)*httptest.ResponseRecorder {
  body,_:=json.Marshal(value);r:=httptest.NewRequest(method,path,bytes.NewReader(body));r.Header.Set("X-Session","session");if etag!="" {r.Header.Set("If-Match",etag)};w:=httptest.NewRecorder();mux.ServeHTTP(w,r);return w
 }
 condition:=map[string]any{"left":"1","operator":"LT","right":`"text"`}
 value:=map[string]any{"handle":"types","name":"Types","run_as":"designer@test","trigger":map[string]any{"event_type":"schedule.due","schedule":map[string]any{"every_seconds":60}},"actions":[]any{map[string]any{"kind":"HTTP_CALL","path":"/effect","body":map[string]any{}}},"conditions":[]any{condition}}
 failed:=call("POST","/api/v1/admin/workflows",value,"")
 if failed.Code!=422 || len(s.workflows)!=0 {t.Fatalf("incompatible create modified storage/status %d",failed.Code)}
 var errorBody map[string]any;json.Unmarshal(failed.Body.Bytes(),&errorBody)
 if errorBody["error"]!="VALIDATION_ERROR" {t.Fatal("wrong type failure envelope")}
 delete(value,"conditions");accepted:=call("POST","/api/v1/admin/workflows",value,"");if accepted.Code!=201 {t.Fatalf("valid create failed %d",accepted.Code)}
 var stored autWorkflow;json.Unmarshal(accepted.Body.Bytes(),&stored);before,_:=json.Marshal(s.workflows[stored.ID])
 patched:=call("PATCH","/api/v1/admin/workflows/"+stored.ID,map[string]any{"conditions":[]any{condition}},`"1"`)
 after,_:=json.Marshal(s.workflows[stored.ID]);if patched.Code!=422 || !bytes.Equal(before,after) {t.Fatal("incompatible patch changed workflow/version")}
}
