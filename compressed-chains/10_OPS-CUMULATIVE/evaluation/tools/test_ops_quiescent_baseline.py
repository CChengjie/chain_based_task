import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'runtime'))
from ops_quiescent_baseline import quiescent_snapshot,FixtureBlocked

class Clock:
 def __init__(self):self.now=0
 def time(self):return self.now
 def sleep(self,seconds):self.now+=seconds

class Quiescence(unittest.TestCase):
 def test_pending_event_is_consumed_normally_then_three_seconds_stable(self):
  clock=Clock();future={'queues':[{'due_at':'2099-01-01T00:00:00Z'}],'reminders':[{'due_at':'2099-01-01T00:00:00Z'}]};timeouts=[]
  def fetch(timeout):
   timeouts.append(timeout);return {'business':{**future,'values':{'aut.event.private-id':'pending'} if clock.now<1 else {}}}
  state,observation=quiescent_snapshot(fetch,clock=clock.time,pause=clock.sleep)
  self.assertGreaterEqual(clock.now,4);self.assertEqual(state['business']['queues'],future['queues']);self.assertEqual(state['business']['reminders'],future['reminders']);self.assertGreaterEqual(observation['stable_seconds'],3);self.assertTrue(all(0<x<=2 for x in timeouts));self.assertFalse(observation['state_modified_by_observer'])
 def test_pending_event_never_empty_blocks_at_budget(self):
  clock=Clock()
  with self.assertRaises(FixtureBlocked):quiescent_snapshot(lambda timeout:{'business':{'values':{'aut.event.private-id':'pending'}}},budget=2,clock=clock.time,pause=clock.sleep)
  self.assertEqual(clock.now,2)
 def test_empty_inbox_but_changing_business_never_awards_stability(self):
  clock=Clock()
  with self.assertRaises(FixtureBlocked):quiescent_snapshot(lambda timeout:{'business':{'values':{},'counter':clock.now}},budget=2,clock=clock.time,pause=clock.sleep)
  self.assertEqual(clock.now,2)
 def test_two_identical_samples_do_not_bypass_three_seconds(self):
  clock=Clock();calls=[]
  def fetch(timeout):calls.append(clock.now);return {'business':{'values':{}}}
  _,observation=quiescent_snapshot(fetch,clock=clock.time,pause=clock.sleep)
  self.assertGreaterEqual(clock.now,3);self.assertGreaterEqual(len(calls),13)

if __name__=='__main__':unittest.main()
