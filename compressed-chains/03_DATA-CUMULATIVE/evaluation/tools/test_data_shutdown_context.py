import importlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'tools'))


class ShutdownContextTests(unittest.TestCase):
    def test_owned_city_fixture_path_is_serialized_for_subprocess(self):
        module=importlib.import_module('calibrate_shutdown')
        receipt={'status':'pass','checks':[]}
        def execute(args,**kwargs):
            context=json.loads(Path(args[args.index('--context-json')+1]).read_text())
            self.assertEqual(context['fixture_root'],'/tmp/owned-city-fixture')
            self.assertEqual(context['env'],{'APP_BASE_URL':'http://127.0.0.1:40000'})
            return type('Completed',(),{'stdout':json.dumps(receipt)})()
        with patch.object(module.subprocess,'run',side_effect=execute):
            result=module.execute_probe('http://127.0.0.1:40000',{
                'fixture_root':Path('/tmp/owned-city-fixture'),'env':{'APP_BASE_URL':'http://127.0.0.1:40000'}})
        self.assertEqual(result,receipt)


if __name__=='__main__':unittest.main()
