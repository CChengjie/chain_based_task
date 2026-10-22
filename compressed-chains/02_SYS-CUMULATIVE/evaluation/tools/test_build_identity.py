import importlib.util
from pathlib import Path
import unittest

path=Path(__file__).resolve().parents[1]/'runtime/build_identity.py'
spec=importlib.util.spec_from_file_location('build_identity',path)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class BuildIdentityTests(unittest.TestCase):
    def test_default_really_omits_the_build_argument(self):
        command=module.build_command(Path('/candidate'),'owned-image',None)
        self.assertNotIn('--build-arg',command)
        self.assertEqual(command[-1],'/candidate')

    def test_override_is_a_literal_docker_argument(self):
        command=module.build_command(Path('/candidate'),'owned-image','selected-version')
        self.assertEqual(command[command.index('--build-arg')+1],'BUILD_VERSION=selected-version')

    def test_identity_is_not_a_substring_of_an_incorrect_version(self):
        self.assertTrue(module.contains_identity('Build version: city311-development\n','city311-development'))
        self.assertTrue(module.contains_identity('{"version":"city311-development"}\n','city311-development'))
        self.assertFalse(module.contains_identity('city311-development-incorrect\n','city311-development'))


if __name__=='__main__':unittest.main()
