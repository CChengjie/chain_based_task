#!/usr/bin/env python3
"""Use the actual AUT Go clock helpers in separate real processes."""
import importlib.util,json,os,subprocess,tempfile,time,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HELPER=Path(__file__).with_name('compose_clock.py')
spec=importlib.util.spec_from_file_location('clock',HELPER);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
GO_TEST='package main\nimport("fmt";"os";"os/signal";"syscall";"testing";"time")\nfunc TestAUTClockFixtureProcess(t *testing.T) {\n if os.Getenv("AUT_CLOCK_FIXTURE_PROCESS")!="1" { t.Skip("standalone process fixture") }\n s:=&state{dataPath:os.Getenv("AUT_CLOCK_FIXTURE_DATA"),values:map[string]string{}}\n if invalid:=autStartupClockPreflight(s);invalid!="" { fmt.Println("CONFIG_INVALID_BENCHMARK_NOW");os.Exit(2) }\n if os.Getenv("AUT_CLOCK_FIXTURE_PROBE_ONLY")=="1" { return }\n signals:=make(chan os.Signal,1);signal.Notify(signals,syscall.SIGTERM)\n ticker:=time.NewTicker(100*time.Millisecond);defer ticker.Stop()\n var shutdown <-chan time.Time\n fmt.Println("READY")\n for {select {\n case <-ticker.C:if err:=autRecordClockLocked(s);err!=nil {t.Fatal(err)}\n case <-signals:signals=nil;shutdown=time.After(4*time.Second)\n case <-shutdown:return\n }}\n}\n'

def main():
 with tempfile.TemporaryDirectory() as directory:
  root=Path(directory);f=root/'compose.json';base='2030-01-01T00:00:00Z'
  source=ROOT/'compressed-chains/06_FED-CUMULATIVE/ref-answer/customer-system'
  product=root/'product';product.mkdir()
  for name in ['go.mod','go.sum']:shutil.copy2(source/name,product/name)
  shutil.copytree(source/'cmd',product/'cmd')
  (product/'cmd/app/aut_clock_fixture_process_test.go').write_text(GO_TEST)
  BINARY=root/'clock-fixture.test'
  compiled=subprocess.run(['go','test','-c','-o',str(BINARY),'./cmd/app'],cwd=product,capture_output=True,text=True,timeout=90)
  if compiled.returncode:raise RuntimeError('actual product clock probe did not compile: '+compiled.stderr)
  data=root/'data';data.mkdir()
  f.write_text(json.dumps({'services':{'application':{'environment':{'BENCHMARK_NOW':base}}}}))
  env={**os.environ,'AUT_CLOCK_FIXTURE_PROCESS':'1','AUT_CLOCK_FIXTURE_DATA':str(data),'BENCHMARK_NOW':base}
  origin=M.shared_monotonic()
  old=subprocess.Popen([str(BINARY),'-test.run=^TestAUTClockFixtureProcess$','-test.v'],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  try:
   for line in old.stdout:
    if line.strip()=='READY':break
   else:raise AssertionError('real Go clock process did not become ready')
   time.sleep(.2)
   prematurely=M.advance(f,'application',base,origin,root)['value']
   old.terminate();old.communicate(timeout=7)
   if old.returncode!=0:raise AssertionError('old process did not complete graceful late writes')
   probe_env={**env,'BENCHMARK_NOW':prematurely,'AUT_CLOCK_FIXTURE_PROBE_ONLY':'1'}
   rejected=subprocess.run([str(BINARY),'-test.run=^TestAUTClockFixtureProcess$','-test.v'],env=probe_env,capture_output=True,text=True,timeout=3)
   if rejected.returncode!=2 or 'CONFIG_INVALID_BENCHMARK_NOW' not in rejected.stdout:raise AssertionError('expected real persisted clock rollback was not reproduced')
   after_stop=M.advance(f,'application',base,origin,root)['value']
   accepted=subprocess.run([str(BINARY),'-test.run=^TestAUTClockFixtureProcess$','-test.v'],env={**probe_env,'BENCHMARK_NOW':after_stop},capture_output=True,text=True,timeout=3)
   if accepted.returncode!=0:raise AssertionError('advance after old process termination still rejected clock')
   print(json.dumps({'actual_product_clock_helpers':True,'old_process_late_shutdown_seconds':4,'advance_before_stop_exit':rejected.returncode,'advance_after_stop_exit':accepted.returncode,'passed':True}))
  finally:
   if old.poll() is None:old.kill();old.communicate(timeout=3)
if __name__=='__main__':main()
