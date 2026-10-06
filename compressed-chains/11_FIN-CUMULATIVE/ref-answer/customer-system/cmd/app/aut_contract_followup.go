package main

import (
 "fmt"
 "strings"
)

// Representation/syntax errors take their specialised code (AUT 8.17).
func autConditionValidationError(conditions []map[string]any) (string,string) {
 field:=autConditionDefinitions(conditions)
 if field=="" {return "",""}
 for i,c:=range conditions {
  base:=fmt.Sprintf("/conditions/%d",i)
  if field==base+"/left" {return field,"INVALID_FORMAT"}
  if strings.HasPrefix(field,base+"/right/") {return field,"INVALID_FORMAT"}
  if field==base+"/right" {
   op,_:=c["operator"].(string)
   if op!="IN"&&op!="IS_SET"&&op!="IS_NOT_SET"&&!autExpressionSyntax(c["right"]) {return field,"INVALID_FORMAT"}
  }
 }
 return field,"INVALID_VALUE"
}

// Status is a live projection of the namespace/module catalogue; stale stored
// status cannot hide a removed module or prevent its sole disabling exception.
func autTriggerProjectionLocked(s *state,item autWorkflow) autWorkflow {
 item.TriggerStatus="RESOLVED"
 if item.Trigger.EventType!="schedule.due" {
  if _,exists:=autModuleLocked(s,item.Trigger.Namespace,item.Trigger.Module);!exists {item.TriggerStatus="UNRESOLVABLE"}
 }
 return item
}
