#!/usr/bin/env python3
"""Real noninteractive generation checks against an isolated delivered-tree copy."""
import json,pathlib,shutil,subprocess,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class GeneratedDeliveryValidation(unittest.TestCase):
 def test_damaged_artifact_membership_hash_and_unsafe_path_fail(self):
  with tempfile.TemporaryDirectory(prefix='fin-generation-partitions-') as directory:
   tree=pathlib.Path(directory)/'product';shutil.copytree(ROOT,tree,symlinks=True)
   def check():return subprocess.run([str(tree/'generate'),'--check'],cwd=tree,capture_output=True,timeout=180).returncode
   self.assertEqual(check(),0,'unchanged real delivery must verify')
   client=tree/'generated/client.ts';content=client.read_bytes();client.write_bytes(content+b'// accidental stale artifact\n');self.assertNotEqual(check(),0,'damaged generated client accepted');client.write_bytes(content)
   extra=tree/'unindexed-source.txt';extra.write_text('ordinary added source');self.assertNotEqual(check(),0,'unindexed regular file accepted');extra.unlink()
   manifest=tree/'DELIVERY-MANIFEST.tsv';content=manifest.read_bytes();manifest.write_bytes(content.replace(b'path\tsha256\tclassification',b'path\tclassification\tsha256',1));self.assertNotEqual(check(),0,'wrong exact manifest column order accepted');manifest.write_bytes(content)
   helpfile=tree/'generated/contextual-help-catalogue.json';original=helpfile.read_bytes();helpfile.unlink();outside=pathlib.Path(directory)/'outside.json';outside.write_bytes(original);helpfile.symlink_to(outside);self.assertNotEqual(check(),0,'generated path outside delivery root accepted');helpfile.unlink();helpfile.write_bytes(original)
   self.assertEqual(check(),0,'restored copied delivery must verify')
if __name__=='__main__':unittest.main()
