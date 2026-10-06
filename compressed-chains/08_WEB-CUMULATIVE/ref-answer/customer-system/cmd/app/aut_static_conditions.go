package main

import "fmt"

// Constant expressions have a knowable type before a workflow is stored.
// Expressions reading event/record context remain subject to runtime checks;
// an absent example value must never be used to reject an otherwise valid write.
func autStaticValue(raw any) (any, string, bool) {
 text, ok := raw.(string)
 if !ok { return nil,"TYPE_MISMATCH",true }
 parser := autExprParser{text:text,ctx:map[string]any{}}
 value,reason := parser.expression()
 parser.space()
 if parser.at!=len(text) { return nil,"TYPE_MISMATCH",!parser.dynamic }
 return value,reason,!parser.dynamic
}

func autStaticConditionError(conditions []map[string]any) string {
 for i,condition:=range conditions {
  base:=fmt.Sprintf("/conditions/%d",i)
  operator,_:=condition["operator"].(string)
  if operator=="IS_SET" || operator=="IS_NOT_SET" { continue }
  left,reason,leftKnown:=autStaticValue(condition["left"])
  if leftKnown && reason=="TYPE_MISMATCH" { return base+"/left" }
  if !leftKnown || left==nil || reason!="" { continue }
  if operator=="IN" {
   values,ok:=condition["right"].([]any);if !ok { continue }
   for j,expression:=range values {
    right,reason,known:=autStaticValue(expression)
    if known && reason=="TYPE_MISMATCH" { return fmt.Sprintf("%s/right/%d",base,j) }
    if known && right!=nil && reason=="" {
     _,failure:=autCondition(map[string]any{"left":condition["left"],"operator":"EQ","right":expression},map[string]any{})
     if failure=="TYPE_MISMATCH" { return fmt.Sprintf("%s/right/%d",base,j) }
    }
   }
   continue
  }
  right,reason,rightKnown:=autStaticValue(condition["right"])
  if rightKnown && reason=="TYPE_MISMATCH" { return base+"/right" }
  if !rightKnown || right==nil || reason!="" { continue }
  if _,failure:=autCondition(condition,map[string]any{});failure=="TYPE_MISMATCH" { return base+"/right" }
 }
 return ""
}
