#!/usr/bin/env python3
import argparse,importlib.util,pathlib,sys,tempfile,json,unittest
from unittest.mock import patch
from fractions import Fraction
p=argparse.ArgumentParser(add_help=False);p.add_argument('--runtime');opts,rest=p.parse_known_args();sys.argv=[sys.argv[0]]+rest
R=pathlib.Path(opts.runtime) if opts.runtime else pathlib.Path(__file__).resolve().parents[2]/'runtime';sys.path.insert(0,str(R));import business_clock_fixture as m
class ClockRelation(unittest.TestCase):
 def test_controlled_clock_tracks_launch_elapsed_not_host_date(self):
  env={'State':{'Status':'running','StartedAt':'2026-10-04T06:00:00Z'},'Config':{'Env':['BENCHMARK_NOW=2026-09-23T00:00:00Z']}}
  actual,mode=m.expected_clock(env,m.rfc3339_instant('2026-10-04T06:00:12.123456789Z'));self.assertEqual(actual,m.rfc3339_instant('2026-09-23T00:00:12.123456789Z'));self.assertEqual(mode,'controlled_runtime_benchmark')
 def test_host_adopted_controlled_anchor_uses_effective_runtime_env(self):
  env={'State':{'Status':'running','StartedAt':'2026-10-04T06:00:00Z'},'Config':{'Env':['BENCHMARK_NOW=2026-10-04T06:00:02Z']}}
  self.assertEqual(m.expected_clock(env,m.rfc3339_instant('2026-10-04T06:00:10Z'))[0],m.rfc3339_instant('2026-10-04T06:00:12Z'))
 def test_explicit_empty_uses_host_clock(self):
  wall=m.rfc3339_instant('2026-10-04T06:00:12Z');self.assertEqual(m.expected_clock({'State':{'Status':'running'},'Config':{'Env':['BENCHMARK_NOW=']}},wall),(wall,'host_wall_clock'))
 def test_wrong_date_and_nanosecond_reversal_fail(self):
  base=m.rfc3339_instant('2026-10-04T06:00:12Z');fixture={'schema':'runtime-business-clock-bounds-v1','lower':str(base-5),'upper':str(base+5),'mode':'controlled_runtime_benchmark'}
  self.assertFalse(m.validate({'created_at':'2026-09-23T06:00:12Z'},fixture,['created_at'])['valid'])
  self.assertFalse(m.validate({'started_at':'2026-10-04T06:00:12.123456789Z','ended_at':'2026-10-04T06:00:12.123456788Z'},fixture,['started_at','ended_at'])['valid'])
  self.assertTrue(m.validate({'started_at':'2026-10-04T06:00:12.123456788Z','ended_at':'2026-10-04T06:00:12.123456789Z'},fixture,['started_at','ended_at'])['valid'])
 def test_product_invalid_timestamp_is_fail_not_missing_fixture(self):
  f={'schema':'runtime-business-clock-bounds-v1','lower':'0','upper':'9','mode':'host_wall_clock'}
  self.assertFalse(m.validate({},f,['created_at'])['valid']);self.assertFalse(m.validate({'created_at':'invalid'},f,['created_at'])['valid'])
 def test_snapshot_bounds_only_use_process_observations(self):
  with tempfile.TemporaryDirectory() as tmp,patch.object(m,'observe',side_effect=[(Fraction(100),'controlled_runtime_benchmark','container'),(Fraction(102),'controlled_runtime_benchmark','container')]):
   m.snapshot(pathlib.Path(tmp),'test','before',[],'application');actual=m.snapshot(pathlib.Path(tmp),'test','after',[],'application');self.assertEqual(actual['lower'],'95');self.assertEqual(actual['upper'],'107')
 def test_process_change_or_missing_lower_is_unavailable(self):
  with tempfile.TemporaryDirectory() as tmp,patch.object(m,'observe',side_effect=[(Fraction(100),'host_wall_clock','one'),(Fraction(102),'host_wall_clock','two')]):
   m.snapshot(pathlib.Path(tmp),'test','before',[],'application')
   with self.assertRaisesRegex(ValueError,'changed'):m.snapshot(pathlib.Path(tmp),'test','after',[],'application')
  with tempfile.TemporaryDirectory() as tmp,patch.object(m,'observe',return_value=(Fraction(100),'host_wall_clock','one')):
   with self.assertRaisesRegex(ValueError,'request-start'):m.snapshot(pathlib.Path(tmp),'test','after',[],'application')
if __name__=='__main__':unittest.main()
