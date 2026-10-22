import sys
from pathlib import Path
import unittest
from unittest.mock import patch
from subprocess import CompletedProcess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'runtime'))
import data_cli_listener as observer


class ListenerTests(unittest.TestCase):
    def receipt(self, **changes):
        return {'initial_listeners':0, 'stopped_by_controller':True, 'samples':100,
                'max_sample_gap_seconds':.02, 'listeners':[], **changes}

    def test_observed_http_listener_is_a_failure(self):
        self.assertEqual(observer.classify(self.receipt(listeners=[{'port':8080,'http_status':404}])), 'FAIL')
        self.assertEqual(observer.classify(self.receipt()), 'PASS')

    def test_uncertain_or_incomplete_observation_never_passes(self):
        for changes in ({'listeners':[{'port':8080,'http_status':None}]},
                        {'initial_listeners':1}, {'samples':1},
                        {'stopped_by_controller':False}, {'max_sample_gap_seconds':1}):
            self.assertEqual(observer.classify(self.receipt(**changes)), 'UNSUPPORTED')

    def test_auto_removal_race_requires_confirmed_absence(self):
        removed=CompletedProcess([],1,b'',b'removal of container is already in progress')
        missing=CompletedProcess([],1,b'',b'Error: No such object: data-cli-monitor-test')
        with patch.object(observer.subprocess,'run',side_effect=[removed,missing]):
            self.assertTrue(observer.cleanup_container('data-cli-monitor-test'))
        unavailable=CompletedProcess([],1,b'',b'Cannot connect to Docker daemon')
        with patch.object(observer.subprocess,'run',side_effect=[removed,unavailable]):
            self.assertFalse(observer.cleanup_container('data-cli-monitor-test'))


if __name__ == '__main__':
    unittest.main()
