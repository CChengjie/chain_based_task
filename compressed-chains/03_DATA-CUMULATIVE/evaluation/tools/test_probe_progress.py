import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'runtime'))
import probe_progress


class Tests(unittest.TestCase):
    def test_heartbeat_reports_only_counts_after_thirty_seconds(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'assertions.jsonl'
            rows=[{'case_id':'one','status':'PASS','applicable':True,'secret':'never-print-payload'},
                  {'case_id':'one','status':'FAIL','applicable':True},
                  {'case_id':'omitted','status':'NOT_EVALUATED','applicable':False}]
            path.write_text(''.join(json.dumps(row)+'\n' for row in rows)+'{"incomplete":')
            stream=io.StringIO()
            wait=Mock(side_effect=[None,StopIteration])
            with self.assertRaises(StopIteration):
                probe_progress.progress('publication-lifecycle',path,clock=Mock(side_effect=[10,40]),wait=wait,stream=stream)
            self.assertEqual([call.args for call in wait.call_args_list],[(30,),(30,)])
            self.assertIn('elapsed 30s',stream.getvalue())
            self.assertIn('assertions 2 across 1 cases',stream.getvalue())
            self.assertNotIn('never-print-payload',stream.getvalue())

    def test_missing_progress_file_does_not_claim_completed_work(self):
        self.assertEqual(probe_progress.completed(Path('/missing/assertions.jsonl')),(0,0))


if __name__=='__main__':unittest.main()
