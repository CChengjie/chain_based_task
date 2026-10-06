import pathlib,sys,json,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'runtime'))
from ops_safe_stage_diff import safe_diff

class SafeStageDiff(unittest.TestCase):
 def test_dynamic_keys_ids_and_raw_values_are_not_saved(self):
  before={'business':{'users':{'private-user-id':{'email':'private-before@example.invalid'}}}}
  after={'business':{'users':{'private-user-id':{'email':'private-after@example.invalid'}}}}
  result=safe_diff(before,after);text=json.dumps(result)
  self.assertFalse(result['equal']);self.assertEqual(result['total_changes'],1)
  for value in ['private-user-id','private-before@example.invalid','private-after@example.invalid']:self.assertNotIn(value,text)
  self.assertIn('sha256',text);self.assertIn('email',text)
 def test_list_insertion_is_an_addition_without_false_existing_row_changes(self):
  result=safe_diff({'queues':[{'id':'old-private','status':'queued'}]},{'queues':[{'id':'new-private','status':'queued'},{'id':'old-private','status':'queued'}]})
  self.assertEqual(result['total_changes'],1);self.assertEqual(result['changes'][0]['change'],'row_added')
 def test_encoded_json_diff_and_bounded_report_preserve_counts(self):
  result=safe_diff({'values':{'sys.mail.deliveries':'[{"id":"mail-private","status":"queued"}]'}},{'values':{'sys.mail.deliveries':'[{"id":"mail-private","status":"sent"}]'}})
  self.assertFalse(result['equal']);self.assertNotIn('mail-private',json.dumps(result));self.assertNotIn('queued',json.dumps(result));self.assertNotIn('sent',json.dumps(result))
  large=safe_diff({}, {str(i):'private-'+str(i) for i in range(20)},max_changes=3)
  self.assertEqual(large['total_changes'],20);self.assertEqual(len(large['changes']),3);self.assertEqual(large['omitted_change_paths'],17)

if __name__=='__main__':unittest.main()
