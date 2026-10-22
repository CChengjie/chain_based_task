import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
spec=importlib.util.spec_from_file_location('draft','/tmp/sys_foundation_probe_namespace_draft.py')
draft=importlib.util.module_from_spec(spec);spec.loader.exec_module(draft)
class ListenerDraftTests(unittest.TestCase):
 def test_supplied_listener_address_is_direct_not_host_published_port(self):
  for value,base in ((':8080','http://127.0.0.1:8080'),('0.0.0.0:80','http://127.0.0.1:80'),('[::]:8080','http://[::1]:8080'),('127.0.0.2:8080','http://127.0.0.2:8080')):
   self.assertEqual(draft.NamespaceListener('owned',value).base,base)
  for value in (None,'bad','localhost:0','localhost:65536'):
   with self.assertRaises(draft.ProbeError):draft.NamespaceListener('owned',value)
 def test_timeout_and_any_http_remain_not_refused(self):
  listener=draft.NamespaceListener('owned',':8080');listener.metadata={'namespace_before':'net:[42]'}
  for reason in ('read_timeout','connect_timeout','response_received'):
   listener.execute=Mock(return_value={'refused':False,'reason':reason,'namespace':'net:[42]'})
   self.assertEqual(listener.observe(),(False,reason))
  listener.execute=Mock(return_value={'refused':True,'reason':'connection_refused','namespace':'net:[42]'})
  self.assertEqual(listener.observe(),(True,'connection_refused'))
 def test_changed_or_unreadable_namespace_cannot_pass(self):
  listener=draft.NamespaceListener('owned',':8080');listener.metadata={'namespace_before':'net:[42]'}
  for result in ({'refused':True,'reason':'connection_refused','namespace':'net:[43]'}, {'refused':None,'reason':'observation_error','namespace':'net:[42]'}):
   listener.execute=Mock(return_value=result)
   with self.assertRaises(draft.ProbeError):listener.observe()
 def test_helper_is_started_before_successful_health_and_has_owned_boundaries(self):
  listener=draft.NamespaceListener('owned',':8080')
  listener.execute=Mock(return_value={'status':200,'namespace':'net:[42]'})
  with patch.object(draft.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout='id',stderr='')) as run:
   listener.start();listener.close()
  command=run.call_args_list[0].args[0]
  self.assertEqual(command[command.index('--network')+1],'container:owned')
  self.assertIn('--pull=never',command);self.assertIn('--read-only',command)
  self.assertIn('--cap-drop',command);self.assertNotIn('--mount',command)
  self.assertEqual(run.call_args_list[-1].args[0],['docker','rm','-f',listener.name])
 def test_bad_preflight_cleans_up_without_becoming_refused(self):
  listener=draft.NamespaceListener('owned',':8080');listener.execute=Mock(return_value={'status':503,'namespace':'net:[42]'})
  with patch.object(draft.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout='id',stderr='')) as run:
   with self.assertRaises(draft.ProbeError):listener.start()
  self.assertEqual(run.call_args_list[-1].args[0],['docker','rm','-f',listener.name])
 def test_cleanup_failure_is_probe_error(self):
  listener=draft.NamespaceListener('owned',':8080')
  with patch.object(draft.subprocess,'run',return_value=SimpleNamespace(returncode=1,stdout='',stderr='daemon unavailable')):
   with self.assertRaises(draft.ProbeError):listener.close()
if __name__=='__main__':unittest.main()
