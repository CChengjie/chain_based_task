import importlib.util,json,tempfile,unittest
from pathlib import Path
from datetime import datetime,timezone
root=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('clock',root/'runtime/compose_clock.py');clock=importlib.util.module_from_spec(spec);spec.loader.exec_module(clock)
class ClockPrecision(unittest.TestCase):
 def test_real_nanosecond_highwater_rounds_up(self):
  self.assertEqual(clock.instant('2026-10-05T06:50:11.123456789Z'),datetime(2026,10,5,6,50,11,123457,tzinfo=timezone.utc))
 def test_ceil_carries_calendar_boundary(self):
  self.assertEqual(clock.instant('2026-12-31T23:59:59.999999999Z'),datetime(2027,1,1,tzinfo=timezone.utc))
 def test_exact_projection_and_explicit_offset(self):
  self.assertEqual(clock.instant('2026-10-05T14:50:11.123456000+08:00'),datetime(2026,10,5,6,50,11,123456,tzinfo=timezone.utc));self.assertEqual(clock.instant('2026-10-05T06:50:11.1Z').microsecond,100000)
 def test_advance_from_persisted_anchor_stays_strictly_forward(self):
  with tempfile.TemporaryDirectory() as d:
   work=Path(d);p=work/'compose.json';original='2026-10-05T06:50:11.123456789Z';p.write_text(json.dumps({'services':{'application':{'environment':{'BENCHMARK_NOW':original}}}}));receipt=clock.advance(p,'application',original,100,work,now_monotonic=100.25);self.assertEqual(receipt['value'],'2026-10-05T06:50:13.373457Z');self.assertGreater(clock.instant(receipt['value']),clock.instant(original))
 def test_invalid_inputs_remain_product_visible(self):
  for invalid in ('2026-10-05T06:50:11','2026-13-05T06:50:11.123456789Z','2026-10-05T06:50:11.123456789+24:00'):
   with self.assertRaises(ValueError):clock.instant(invalid)
  with tempfile.TemporaryDirectory() as d:
   work=Path(d);p=work/'compose.json';p.write_text('{"services":{"application":{"environment":{"BENCHMARK_NOW":"not-valid"}}}}');raw=p.read_bytes();self.assertEqual(clock.advance(p,'application','2026-10-05T06:50:11Z',100,work,now_monotonic=101)['status'],'unchanged');self.assertEqual(p.read_bytes(),raw)
if __name__=='__main__':unittest.main()
