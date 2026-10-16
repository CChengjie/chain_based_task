// The evaluator's gate delays exec until the passive observer is listening.
// It does not change the application's arguments, clock or signal handling.
package main

import (
 "fmt"
 "os"
 "os/exec"
 "syscall"
 "time"
)
func main() {
 if len(os.Args)<2 { fmt.Fprintln(os.Stderr,"missing application argv");os.Exit(125) }
 deadline:=time.Now().Add(90*time.Second)
 for {
  if _,err:=os.Stat("/evaluation-gate/open");err==nil{break}
  if time.Now().After(deadline){fmt.Fprintln(os.Stderr,"passive observer gate timed out");os.Exit(125)}
  time.Sleep(50*time.Millisecond)
 }
 path,err:=exec.LookPath(os.Args[1]);if err!=nil{fmt.Fprintln(os.Stderr,"application entrypoint could not be resolved");os.Exit(125)}
 if err=syscall.Exec(path,os.Args[1:],os.Environ());err!=nil{fmt.Fprintln(os.Stderr,"application exec failed");os.Exit(125)}
}
