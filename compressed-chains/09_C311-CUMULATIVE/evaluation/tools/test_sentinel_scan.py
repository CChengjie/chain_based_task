import importlib.util
import tempfile
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('scanner',Path(__file__).resolve().parents[1]/'runtime/sentinel_scan.py')
scanner=importlib.util.module_from_spec(spec);spec.loader.exec_module(scanner)
class ScanTests(unittest.TestCase):
 def test_owned_variant_inputs_are_recorded_without_exposing_values(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);work=root/'work';evidence=root/'evidence';work.mkdir();evidence.mkdir()
   values=['test-db-password','test-db-url','test-metrics-user','test-metrics-password']
   for sequence in (1,2):
    (work/f'startup-variant-{sequence}-owned.json').write_text(' '.join(values))
   result=scanner.scan(work,evidence,values)
   self.assertEqual(result['raw_hit_count'],0);self.assertEqual(len(result['owned_input_hits']),8)
   import json
   for value in values:self.assertNotIn(value,json.dumps(result))
 def test_logs_responses_and_published_inputs_still_fail(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);work=root/'work';evidence=root/'evidence';work.mkdir();evidence.mkdir()
   for name in ('logs-1.out','response-1.raw','request-body-1.bin'):(work/name).write_text('sensitive-value')
   (evidence/'startup-variant-1-owned.json').write_text('sensitive-value')
   nested=work/'requests';nested.mkdir();(nested/'startup-variant-1-owned.json').write_text('sensitive-value')
   result=scanner.scan(work,evidence,['sensitive-value'])
   self.assertEqual(result['raw_hit_count'],5);self.assertEqual(result['owned_input_hits'],[])
if __name__=='__main__':unittest.main()
