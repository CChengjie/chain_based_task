import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qsl, urlsplit

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime/foundation/sys-body'))
import external_cases
import service_cases


class AuditObservationTests(unittest.TestCase):
    def export_case(self, count='0', filters=True):
        events=[]
        def response(client, method, path, body=None):
            kind='audit-events' if '/audit-events/' in path else 'contact-emails'
            columns=service_cases.AUDIT_COLUMNS if kind=='audit-events' else service_cases.CONTACT_COLUMNS
            applied=dict(parse_qsl(urlsplit(path).query)) if filters else {}
            events[:]=[{'correlation_id':'request','actor_id':'admin','occurred_at':'2026-10-14T00:00:00Z','after_values':{'export_kind':kind,'row_count':count,'applied_filters':json.dumps(applied)}}]
            return 200, (','.join(columns)+'\r\n').encode(), {'X-Request-Id':'request'}
        with patch.object(service_cases,'_login'), patch.object(service_cases,'_request_with_headers',side_effect=response), patch.object(service_cases,'_audit_items',side_effect=lambda client:events):
            service_cases.run_service_case('SYS-EXPORT-AUDIT-EVIDENCE',{'client':object(),'staff_actor_id':'admin'})

    def test_export_accepts_semantically_identical_scalar_and_filter_values(self):
        self.export_case()

    def test_export_rejects_wrong_count_or_missing_filter(self):
        with self.assertRaises(AssertionError): self.export_case('1')
        with self.assertRaises(AssertionError): self.export_case(filters=False)

    def test_contact_owner_login_retains_runtime_context(self):
        directory=json.loads((service_cases.EPISODE/'annexes/city-directory.json').read_text())
        rows=[{**account,'preferred_language':account.get('preferred_language','EN')} for account in directory['constituents'] if not account['email_opt_out']]
        rows.sort(key=lambda row:row['email'].lower())
        class Client:
            url='http://unused'
        class OwnerReady(Exception):pass
        context={'client':Client(),'env':{'SEED_STAFF_PASSWORD':'fixture-value'},'adapter':'inherited'}
        def login(selected, identifier='platform.admin'):
            if identifier=='rosa.alvarez':
                self.assertIs(selected['env'],context['env'])
                self.assertEqual(selected['adapter'],'inherited')
                self.assertIsNot(selected['client'],context['client'])
                raise OwnerReady()
        with patch.object(service_cases,'_login',side_effect=login), patch.object(service_cases,'_csv_export',return_value=(rows,b'')), patch.object(service_cases,'Client',side_effect=lambda url:Client()):
            with self.assertRaises(OwnerReady):
                service_cases.run_service_case('SYS-CONTACT-EXPORT',context)

    def audit_case(self, leak=False, wrong_identifier=False, fields="long"):
        class Client:
            identifier=''
            def __init__(self,url):self.url=url
            def request(self,method,path,body=None):
                if path=='/api/v1/accounts':
                    Client.identifier=body['login_identifier'];return 202,{}, {'X-Request-Id':'creation'}
                if path=='/api/v1/session':return 200,{'actor_id':'opaque-account'},{}
                if path=='/api/v1/account/password':return 200,{}, {'X-Request-Id':'password'}
                if path=='/api/v1/account/login-identifier':return 200,{}, {'X-Request-Id':'identifier'}
                return 200,{'version':1,'oidc':{'enabled':True}},{}
        def events(client):
            result=[{'correlation_id':family,'entity_id':'opaque-account','event_type':family} for family in ('creation','password','identifier','configuration')]
            result[1]['before_values']={};result[1]['after_values']={} if not leak else {'value':'Audit-Case-2026!'}
            result[2]['before_values']={'login_identifier':Client.identifier}
            result[2]['after_values']={'login_identifier':'wrong' if wrong_identifier else Client.identifier+'.new'}
            if fields == "short":
                result[2]["before"] = result[2].pop("before_values")
                result[2]["after"] = result[2].pop("after_values")
            elif fields == "unknown":
                result[2]["changes"] = {"old": result[2].pop("before_values"), "new": result[2].pop("after_values")}
            return result
        client=Client('http://unused')
        with patch.object(external_cases,'staff',return_value=client), patch.object(external_cases,'request',return_value=(200,{}, {'X-Request-Id':'configuration'})), patch.object(service_cases,'_audit_items',side_effect=events):
            external_cases.audit_event_families({'client':client})

    def test_password_audit_does_not_require_forbidden_secret_values(self):
        self.audit_case()

    def test_identifier_audit_supports_equivalent_api_changed_value_keys(self):
        self.audit_case(fields="short")

    def test_identifier_unknown_changed_values_are_probe_error(self):
        with self.assertRaises(service_cases.AuditProbeError):
            self.audit_case(fields="unknown")

    def test_password_leak_and_wrong_identifier_history_fail(self):
        with self.assertRaises(AssertionError): self.audit_case(leak=True)
        with self.assertRaises(AssertionError): self.audit_case(wrong_identifier=True)


if __name__=='__main__':unittest.main()
