package main

import "strings"

// Infer types from syntax and module declarations, never from dummy record
// values. A nullable reference keeps its declared type; runtime resolves nulls.
type autDeclaredTypeParser struct {
 text string
 at int
 fields map[string]string
}
func (p *autDeclaredTypeParser) space(){for p.at<len(p.text)&&strings.ContainsRune(" \t\r\n",rune(p.text[p.at])) {p.at++}}
func (p *autDeclaredTypeParser) expression()(string,bool) {
 left,ok:=p.operand();if !ok {return "",false}
 for {p.space();if p.at==len(p.text)||(p.text[p.at]!='+'&&p.text[p.at]!='-') {return left,true};op:=p.text[p.at];p.at++;right,ok:=p.operand();if !ok{return "",false}
  if left=="null" {left=right;continue};if right=="null" {continue}
  if left!=right||(left!="number"&&(left!="string"||op!='+')) {return "",false}
 }
}
func (p *autDeclaredTypeParser) operand()(string,bool) {
 p.space();if p.at==len(p.text){return "",false}
 ch:=p.text[p.at]
 if ch=='(' {p.at++;kind,ok:=p.expression();p.space();if !ok||p.at==len(p.text)||p.text[p.at]!=')' {return "",false};p.at++;return kind,true}
 if ch=='"' {p.at++;for p.at<len(p.text){ch=p.text[p.at];p.at++;if ch=='"'{return "string",true};if ch=='\\' {p.at++}};return "",false}
 if ch=='-'||(ch>='0'&&ch<='9') {p.at++;for p.at<len(p.text) {ch=p.text[p.at];if !(ch=='.'||ch>='0'&&ch<='9'){break};p.at++};return "number",true}
 start:=p.at;for p.at<len(p.text){ch=p.text[p.at];if !(ch>='a'&&ch<='z'||ch>='A'&&ch<='Z'||ch>='0'&&ch<='9'||ch=='_'||ch=='.'){break};p.at++}
 name:=p.text[start:p.at];p.space()
 if p.at<len(p.text)&&p.text[p.at]=='(' {
  p.at++;args:=[]string{};p.space()
  if p.at<len(p.text)&&p.text[p.at]!=')' {for {kind,ok:=p.expression();if !ok{return "",false};args=append(args,kind);p.space();if p.at==len(p.text){return "",false};if p.text[p.at]==')'{break};if p.text[p.at]!=','{return "",false};p.at++}}
  if p.at==len(p.text)||p.text[p.at]!=')'{return "",false};p.at++
  typed:=func(index int,kind string)bool{return index<len(args)&&(args[index]==kind||args[index]=="null")}
  switch name {
  case "concat":return "string",len(args)>0
  case "lower","upper":return "string",len(args)==1&&typed(0,"string")
  case "instant":return "instant",len(args)==1&&typed(0,"string")
  case "add_seconds":return "instant",len(args)==2&&typed(0,"instant")&&typed(1,"number")
  case "coalesce":if len(args)!=2{return "",false};if args[0]=="null" {return args[1],true};if args[1]=="null"||args[0]==args[1]{return args[0],true};return "",false
  }
  return "",false
 }
 switch name {case "true","false":return "boolean",true;case "null":return "null",true;case "now","event.occurred_at":return "instant",true;case "event.actor","event.resource_type","event.resource_id","event.change_kind":return "string",true}
 kind,exists:=p.fields[name];return kind,exists
}
func autActionTypeCompatible(source cmpModule,target map[string]any,expression any)bool {
 text,ok:=expression.(string);if !ok||!autExpressionSyntax(expression) {return false}
 fields:=map[string]string{}
 for _,field:=range source.Fields {
  if field["active"]==false||field["type"]=="FILE"||field["multi"]==true||field["multi_value"]==true||field["multi_valued"]==true {continue}
  handle,_:=field["handle"].(string);kind:=autFieldExpressionType(field["type"]);if kind!="" {fields["record."+handle]=kind}
 }
 p:=autDeclaredTypeParser{text:text,fields:fields};kind,ok:=p.expression();p.space()
 if !ok||p.at!=len(text){return false}
 return kind=="null"||kind==autFieldExpressionType(target["type"])
}
func autFieldExpressionType(fieldType any)string {
 switch fieldType {case "INTEGER","DECIMAL":return "number";case "BOOLEAN":return "boolean";case "DATE","DATETIME":return "instant";case "TEXT","STRING","EMAIL","URL","SELECT","USER","RECORD":return "string"}
 return ""
}
func autScheduleValidationCode(trigger autTrigger,field string)string {
 if field=="/trigger/schedule/every_seconds" {if seconds,ok:=trigger.Schedule["every_seconds"].(float64);ok&&(seconds<60||seconds>3155760000){return "OUT_OF_RANGE"}}
 return "INVALID_VALUE"
}
