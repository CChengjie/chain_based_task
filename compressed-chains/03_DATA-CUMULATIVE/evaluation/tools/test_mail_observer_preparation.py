import importlib
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

module=importlib.import_module('sys_mail_probe')


class MailObserverPreparationTests(unittest.TestCase):
    def test_trusted_image_is_built_from_fixed_source_and_logs_are_retained(self):
        with tempfile.TemporaryDirectory() as root:
            log=Path(root)/'observer.prepare.log'
            def execute(args,**kwargs):
                self.assertEqual(args,['docker','build','--tag',module.IMAGE,str(module.HERE/'mail-probe')])
                self.assertEqual(kwargs['timeout'],300)
                kwargs['stdout'].write('controlled dependency preparation\n')
                return subprocess.CompletedProcess(args,0)
            context={'mail_probe_build_log':str(log),'env':{'MAIL_SMTP_PASSWORD':'must-not-be-a-build-argument'}}
            with patch.object(module.subprocess,'run',side_effect=execute):
                module.prepare_observer_image(context)
            self.assertEqual(log.read_text(),'controlled dependency preparation\n')
            self.assertEqual(context['mail_observer_preparation']['status'],'PASS')

    def test_build_failure_is_probe_error_with_retained_build_output(self):
        with tempfile.TemporaryDirectory() as root:
            log=Path(root)/'observer.prepare.log'
            def execute(args,**kwargs):
                kwargs['stdout'].write('fixed image dependency unavailable\n')
                return subprocess.CompletedProcess(args,1)
            context={'mail_probe_build_log':str(log)}
            with patch.object(module.subprocess,'run',side_effect=execute),self.assertRaisesRegex(module.ProbeError,'observer image preparation failed'):
                module.prepare_observer_image(context)
            self.assertIn('dependency unavailable',log.read_text())
            self.assertEqual(context['mail_observer_preparation']['status'],'INFRA_ERROR')
            self.assertEqual(context['mail_observer_preparation']['exit_code'],1)
            self.assertEqual(len(context['mail_observer_preparation']['log_sha256']),64)

    def test_timeout_keeps_a_bounded_preparation_error_and_log(self):
        with tempfile.TemporaryDirectory() as root:
            log=Path(root)/'observer.prepare.log';context={'mail_probe_build_log':str(log)}
            with patch.object(module.subprocess,'run',side_effect=subprocess.TimeoutExpired('fixed-build',300)),self.assertRaisesRegex(module.ProbeError,'timed out'):
                module.prepare_observer_image(context)
            self.assertEqual(context['mail_observer_preparation']['status'],'INFRA_ERROR')
            self.assertEqual(context['mail_observer_preparation']['timeout_seconds'],300)
            self.assertIn('300 seconds',log.read_text())

    def test_observer_prepares_image_before_any_container_operation(self):
        observer=object.__new__(module.ProtocolObserver);observer.context={}
        with patch.object(module,'prepare_observer_image',side_effect=module.ProbeError('preparation unavailable')) as prepare,patch.object(module,'command') as command:
            with self.assertRaises(module.ProbeError):observer.start()
            prepare.assert_called_once_with(observer.context)
            command.assert_not_called()


if __name__=='__main__':unittest.main()
