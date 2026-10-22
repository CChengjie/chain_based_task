"""Probe regressions use alternate permitted wire shapes, not product storage."""
import copy
from datetime import datetime, timezone
import importlib.util
import json
import re
from pathlib import Path
import sys
import unittest
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch
RUNTIME=Path(__file__).resolve().parents[1]/'runtime'
sys.path.insert(0,str(RUNTIME))
import publication_matrix as module


class Fixture:
    def __init__(self, fault=None):
        self.fault=fault;self.calls=[];self.preferences={};self.records={};self.history={};self.now=1791968400.0
        help_keys,_,catalogue=module.load_spec()
        brand={''.join([x if i==0 else x.title() for i,x in enumerate(field.split('_'))]): field for field in module.BRAND_FIELDS}
        brand['fontFamily']='Inter'
        for kind,key,state,published in [('BRANDING',None,brand,False)]+[('CONTENT',k,{'translations':{lang:{'text':k+' '+lang} for lang in ('EN','ES','VI')}},False) for k in module.CONTENT_KEYS]+[('HELP',k,{'translations':{lang:{'text':text} for lang,text in catalogue['help'][context].items()}},True) for k,context in help_keys.items()]:
            path,_=module.Matrix.paths(kind,key)
            self.records[path]={'kind':kind,'key':key,'draft':copy.deepcopy(state),'published':copy.deepcopy(state) if published else None,'version':1,'updated_at':'2026-10-14T00:00:00+00:00'}
            self.history[path]=[{'version':1,'publishedAt':'2026-10-14T00:00:00+00:00','publisher':{'id':'system'},'state':copy.deepcopy(state)}] if published else []

    def client(self,base):
        fixture=self
        class Client:
            def __init__(self):self.actor=None;self.jar=[]
            def request(self,path,method='GET',body=None,headers=None):
                fixture.now += .01
                status,value=fixture.respond(self,path,method,body,headers or {})
                fixture.now += .001
                return status,copy.deepcopy(value),{},'digest'
        return Client()

    def sleep(self, seconds):
        self.now += seconds

    def stamp(self):
        return datetime.fromtimestamp(self.now, timezone.utc).isoformat()

    def respond(self,client,path,method,body,headers):
        self.calls.append((method,path))
        parsed=urlsplit(path);path=parsed.path;query=parse_qs(parsed.query)
        if path=='/api/v1/session':client.actor=body['login_identifier'];return 200,{'actor_id':client.actor}
        if path=='/api/v1/account/profile':
            if method=='PATCH':self.preferences[client.actor]=body['preferred_language']
            return 200,{'preferred_language':self.preferences.get(client.actor,'EN')}
        if path.startswith('/api/v1/public/'):
            record=self.records.get(path.replace('/public/','/admin/'))
            if not record or record['published'] is None:return 404,{'error':'NOT_FOUND','message':'No publication','retryable':False}
            if record['kind']=='BRANDING':return 200,{'state':record['published']}
            language=query.get('language',[''])[0]
            if language not in ('EN','ES','VI'):
                language='ES' if 'city311_language=ES' in headers.get('Cookie','') else self.preferences.get(client.actor,'EN')
            states=module.language_map(record['published']);used=language if module.text_value(states.get(language,'')) else 'EN'
            return 200,{'text':module.text_value(states[used]),'language':language,'content_language':used}
        if client.actor!='platform.admin':
            if self.fault=='denied-patch-applies-body' and method=='PATCH' and path=='/api/v1/admin/content/TERMS':
                self.records[path]['draft']=copy.deepcopy(body['draft'])
            return 403,{'error':'FORBIDDEN','message':'','retryable':True}
        if path=='/api/v1/admin/content':
            records=[v for v in self.records.values() if v['kind']=='CONTENT']
            if self.fault=='duplicate-content':records[-1]=records[0]
            return 200,records
        operation=''
        if path.rsplit('/',1)[-1] in ('preview','publish','rollback','versions'):
            path,operation=path.rsplit('/',1)
        record=self.records[path]
        if operation=='versions':
            history = list(reversed(self.history[path]))
            if self.fault=='old-history-omitted' and len(history)>2:
                history = history[:-1]
            if self.fault=='history-aliases':
                history=[{'version': r['version'], 'published_time': r['publishedAt'], 'account': r['publisher'], 'published_state': r['state']} for r in history]
            if self.fault=='old-payload-omitted' and len(history)>2:
                history=copy.deepcopy(history)
                history[-1]['state']=None
            if self.fault in ('old-history-actor','old-history-time') and len(history)>2:
                history=copy.deepcopy(history)
                if self.fault=='old-history-actor':history[-1]['publisher']={'id':'wrong-publisher'}
                else:history[-1]['publishedAt']='2001-01-01T00:00:00+00:00'
            if self.fault=='history-equivalent-time':
                history=copy.deepcopy(history)
                for row in history:row['publishedAt']=row['publishedAt'].replace('+00:00','Z')
            return 200,{'versions':history}
        if not operation and method=='GET':return 200,record
        if operation=='preview':return 200,{'kind':record['kind'],'key':record['key'],'preview_version':record['version']+1,'state':record['draft'],'generated_at':self.stamp()}
        expected=headers.get('If-Match')
        if self.fault=='conflict-patch-applies-body' and method=='PATCH' and path=='/api/v1/admin/content/TERMS' and expected!=json.dumps(str(record['version'])):
            record['draft']=copy.deepcopy(body['draft'])
        if not expected or (self.fault!='malformed-version-conflict' and not re.fullmatch(r'"[0-9]+"',expected)):
            return 428,{'error':'EXPECTED_VERSION_REQUIRED'}
        if expected!=json.dumps(str(record['version'])):return 409,{'error':'VERSION_CONFLICT','current_version':record['version']}
        if not operation:
            draft=body['draft']
            if record['kind']=='BRANDING' and draft['fontFamily'] not in module.FONTS:return 422,{'error':'VALIDATION_ERROR'}
            record['draft']=copy.deepcopy(draft)
            if self.fault=='patch-metadata-version':record['version']+=1
            if self.fault=='draft-leak':record['published']=copy.deepcopy(draft)
        else:
            if operation=='rollback':
                if len(self.history[path])<2:return 422,{'error':'VALIDATION_ERROR'}
                record['published']=copy.deepcopy(self.history[path][-2]['state'])
            else:record['published']=copy.deepcopy(record['draft'])
            record['version']+=1
            self.history[path].append({'version':record['version'],'publishedAt':self.stamp(),'publisher':{'id':client.actor},'state':copy.deepcopy(record['published'])})
        if not (self.fault=='publish-time-omitted' and operation=='publish') and not (self.fault=='rollback-time-omitted' and operation=='rollback'):
            record['updated_at']=self.stamp()
        return (204,None) if self.fault=='write-204' else (200,record)


class Tests(unittest.TestCase):
    def run_matrix(self,fixture,mode):
        with patch.object(module,'Client',fixture.client), patch.object(module.time,'time',lambda: fixture.now), patch.object(module.time,'monotonic',lambda: fixture.now), patch.object(module.time,'sleep',fixture.sleep):
            return module.Matrix('http://fixture',{'env':{'SEED_STAFF_PASSWORD':'test-only'}},mode).run()

    def test_initial_is_read_only_and_adapts_shapes(self):
        fixture=Fixture();before=copy.deepcopy(fixture.records)
        receipt=self.run_matrix(fixture,'initial')
        self.assertEqual(receipt['status'],'PASS',[c for c in receipt['checks'] if c['status']=='FAIL'])
        self.assertEqual(fixture.records,before)
        writes=[(m,p) for m,p in fixture.calls if m!='GET']
        self.assertTrue(all(p.endswith('/rollback') or p=='/api/v1/session' for m,p in writes))

    def test_initial_exact_content_inventory_rejects_duplicate(self):
        receipt=self.run_matrix(Fixture('duplicate-content'),'initial')
        self.assertEqual(receipt['status'],'FAIL')
        self.assertIn('initial.content.exact-keys',[c['id'] for c in receipt['checks'] if c['status']=='FAIL'])

    def test_lifecycle_uses_live_versions_and_alternate_wire_shapes(self):
        fixture=Fixture()
        first=self.run_matrix(fixture,'lifecycle')
        second=self.run_matrix(fixture,'lifecycle')
        self.assertEqual(first['status'],'PASS',[c for c in first['checks'] if c['status']=='FAIL'])
        self.assertEqual(second['status'],'PASS',[c for c in second['checks'] if c['status']=='FAIL'])
        self.assertEqual([c['id'] for c in first['checks']],[c['id'] for c in second['checks']])
        self.assertEqual(len(first['checks']),len({c['id'] for c in first['checks']}))

    def test_patch_metadata_version_is_not_a_published_state_change(self):
        receipt=self.run_matrix(Fixture('patch-metadata-version'),'lifecycle')
        self.assertEqual(receipt['status'],'PASS',[c for c in receipt['checks'] if c['status']=='FAIL'])
        commits=[c for c in receipt['checks'] if c['id'].endswith('.fallback-commit')]
        self.assertEqual(len(commits),13)
        self.assertTrue(all(c['status']=='PASS' for c in commits))

    def test_draft_leak_detected(self):
        receipt=self.run_matrix(Fixture('draft-leak'),'lifecycle')
        self.assertEqual(receipt['status'],'FAIL')
        self.assertTrue(any(c['status']=='FAIL' and c['observable_id']=='sys-publication-draft.13-7' for c in receipt['checks']))

    def test_data_malformed_version_must_not_be_treated_as_stale(self):
        receipt=self.run_matrix(Fixture('malformed-version-conflict'),'lifecycle')
        self.assertEqual(receipt['status'],'FAIL')
        self.assertTrue(any(c['status']=='FAIL' and c['id'].endswith('.unquoted.error') for c in receipt['checks']))

    def test_history_preserves_older_versions_beyond_last_two(self):
        receipt=self.run_matrix(Fixture('old-history-omitted'),'lifecycle')
        self.assertEqual(receipt['status'],'FAIL')
        failures=[c['id'] for c in receipt['checks'] if c['status']=='FAIL']
        self.assertTrue(any(name.endswith('.history-keeps-existing') for name in failures))

    def test_old_history_actor_and_time_are_preserved(self):
        for defect in ('old-history-actor','old-history-time'):
            with self.subTest(defect=defect):
                receipt=self.run_matrix(Fixture(defect),'lifecycle')
                self.assertEqual(receipt['status'],'FAIL')
                self.assertTrue(any(c['status']=='FAIL' and c['id'].endswith('.history-keeps-metadata') for c in receipt['checks']))

    def test_denied_and_conflicting_patch_bodies_cannot_be_applied(self):
        for defect,observable in (('denied-patch-applies-body','sys-publication-admin-authority.13-32'),('conflict-patch-applies-body','sys-publication-concurrency.13-21')):
            with self.subTest(defect=defect):
                receipt=self.run_matrix(Fixture(defect),'lifecycle')
                self.assertEqual(receipt['status'],'FAIL')
                self.assertTrue(any(c['status']=='FAIL' and c['observable_id']==observable and '.content.TERMS.' in c['id'] for c in receipt['checks']))

    def test_compatible_write_status_and_history_fields(self):
        for representation in ('write-204','history-aliases','history-equivalent-time'):
            with self.subTest(representation=representation):
                receipt=self.run_matrix(Fixture(representation),'lifecycle')
                self.assertEqual(receipt['status'],'PASS',[c for c in receipt['checks'] if c['status']=='FAIL'])

    def test_each_mutation_updates_time_and_old_payloads_remain(self):
        for defect in ('publish-time-omitted','rollback-time-omitted','old-payload-omitted'):
            with self.subTest(defect=defect):
                receipt=self.run_matrix(Fixture(defect),'lifecycle')
                self.assertEqual(receipt['status'],'FAIL')
                self.assertTrue(any(c['status']=='FAIL' and c['observable_id'] in ('sys-publication-records.13-5','sys-publication-commit.13-12') for c in receipt['checks']))

    def test_uninterpretable_state_is_probe_gap(self):
        with self.assertRaises(module.ProbeGap):module.text_value({'opaque':'encrypted'})


if __name__=='__main__':unittest.main()
