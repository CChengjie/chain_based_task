package main
import (
 "encoding/json"
 "net/http"
 "net/http/httptest"
 "strings"
 "testing"
 "time"
)
func reviewCall(mux *http.ServeMux,method,path,body,token string)*httptest.ResponseRecorder{
 r:=httptest.NewRequest(method,path,strings.NewReader(body));r.AddCookie(&http.Cookie{Name:"city311_session",Value:token});r.Header.Set("Idempotency-Key","scope-review-message");w:=httptest.NewRecorder();mux.ServeHTTP(w,r);return w
}
func reviewSession(s *state,key string,u user){s.users[key]=u;s.sessions[key]=key;s.sessionTimes[key]=sessionLifetime{CreatedAt:time.Now(),LastUsed:time.Now()}}
func TestReviewMailDirectReadScope(t *testing.T){
 for _,tc:=range []struct{name,dep,district string}{{"different_department","SANITATION","NORTH"},{"different_district","STREETS","SOUTH"}}{t.Run(tc.name,func(t *testing.T){
  t.Setenv("MAIL_SENDER","city@example.test");s:=sysTestState(t)
  reviewSession(s,"sender",user{ID:"sender-id",Email:"sender",Active:true,ActorType:"staff",Roles:[]string{"service_agent"},Departments:[]string{"STREETS"},Districts:[]string{"NORTH"}})
  reviewSession(s,"reader",user{ID:"reader-id",Email:"reader",Active:true,ActorType:"staff",Roles:[]string{"service_agent"},Departments:[]string{tc.dep},Districts:[]string{tc.district}})
  mux:=http.NewServeMux();registerSYSMail(s,mux)
  sent:=reviewCall(mux,"POST","/api/v1/staff/mail",`{"recipients":["private-recipient@example.test"],"subject":"private department mail","text_body":"department body"}`,"sender")
  if sent.Code!=202{t.Fatalf("send failed: %d %s",sent.Code,sent.Body.String())};var item map[string]string;_ = json.Unmarshal(sent.Body.Bytes(),&item)
  got:=reviewCall(mux,"GET","/api/v1/staff/mail/"+item["delivery_id"],"","reader")
  if got.Code!=403{t.Errorf("7.7/7.8/7.10: out-of-scope direct read status=%d want=403 body=%s",got.Code,got.Body.String())}
 })}
}
func TestReviewExistingSessionScopeAndRoles(t *testing.T){
 s:=sysTestState(t);reviewSession(s,"admin",user{ID:"admin-id",Email:"admin",Active:true,ActorType:"staff",Roles:[]string{"platform_administrator"},Departments:[]string{"GENERAL_SERVICES"}})
 reviewSession(s,"reader",user{ID:"reader-id",Email:"reader",Active:true,ActorType:"staff",Roles:[]string{"service_agent","workflow_designer"},Departments:[]string{"STREETS"},Districts:[]string{"NORTH"}})
 s.audit=[]auditEvent{{ID:"scope-event",Departments:[]string{"STREETS"},Districts:[]string{"NORTH"}}};mux:=http.NewServeMux();registerSYSAudit(s,mux);registerSYSAdministration(s,mux)
 get:=func(want int){t.Helper();w:=reviewCall(mux,"GET","/api/v1/staff/audit-events/scope-event","","reader");if w.Code!=want{t.Errorf("read status=%d want=%d body=%s",w.Code,want,w.Body.String())}}
 patch:=func(body string){t.Helper();w:=reviewCall(mux,"PATCH","/api/v1/admin/accounts/reader-id",body,"admin");if w.Code!=200{t.Fatalf("admin patch %d %s",w.Code,w.Body.String())}}
 get(200);patch(`{"district_codes":["SOUTH"]}`);get(403);patch(`{"district_codes":["NORTH"],"department_codes":["SANITATION"]}`);get(403);patch(`{"department_codes":["STREETS"],"roles":["workflow_designer"]}`);get(403);patch(`{"roles":["workflow_designer","service_agent"]}`);get(200);patch(`{"active":false}`);get(401)
}
func TestReviewAttachmentDownloadReauthorizes(t *testing.T){
 s:=sysTestState(t);reviewSession(s,"owner",user{ID:"owner-id",Email:"owner",Active:true,ActorType:"constituent",Roles:[]string{"constituent"}});reviewSession(s,"other",user{ID:"other-id",Email:"other",Active:true,ActorType:"constituent",Roles:[]string{"constituent"}});reviewSession(s,"admin",user{ID:"admin-id",Email:"admin",Active:true,ActorType:"staff",Roles:[]string{"platform_administrator"},Departments:[]string{"GENERAL_SERVICES"}})
 mux:=http.NewServeMux();registerSYS05(s,mux);registerSYSAdministration(s,mux)
 staged:=attachmentCall(mux,attachmentRequest(t,"private.txt","text/plain",[]byte("private bytes"),"owner"));if staged.Code!=201{t.Fatalf("stage %d",staged.Code)};var item map[string]any;_ = json.Unmarshal(staged.Body.Bytes(),&item);path:="/api/v1/attachments/"+item["attachment_id"].(string)
 for _,tc:=range []struct{who string;want int}{{"owner",200},{"other",403},{"admin",403}}{if got:=reviewCall(mux,"GET",path,"",tc.who);got.Code!=tc.want{t.Errorf("download %s status=%d want=%d",tc.who,got.Code,tc.want)}}
 changed:=reviewCall(mux,"PATCH","/api/v1/admin/accounts/owner-id",`{"active":false}`,"admin");if changed.Code!=200{t.Fatalf("deactivate %d",changed.Code)}
 if got:=reviewCall(mux,"GET",path,"","owner");got.Code!=401{t.Errorf("deactivated download status=%d want=401",got.Code)}
}
