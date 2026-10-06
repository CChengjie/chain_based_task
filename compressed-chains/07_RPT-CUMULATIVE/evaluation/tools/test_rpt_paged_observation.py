import importlib.util
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('rpt_probe', ROOT / 'runtime/late/fed_rpt/probe.py')
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


class PagedObservation(unittest.TestCase):
    def observe(self, duplicate=False, failed=False):
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append(self.path)
                second = 'page_token=' in self.path
                status = 503 if second and failed else 200
                payload = {'items': [{'event_id': 'AE-1' if not second or duplicate else 'AE-2'}],
                           'next_page_token': None if second else 'opaque-page'}
                data = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as directory:
                binding = Path(directory) / 'binding.json'
                binding.write_text(json.dumps({'roles': {'admin': {'X-Session': 'transport-test'}},
                    'operations': {'audit': {'path': '/audit', 'method': 'GET',
                        'full_pagination': True, 'item_id_field': 'event_id'}}}))
                instance = probe.Probe('http://127.0.0.1:' + str(server.server_port),
                    {'env': {'EVAL_LATE_BINDINGS': str(binding)}})
                response = instance.ok('audit')
                return response, requests, instance.observations
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_real_terminal_pages_and_explicit_identifier(self):
        response, requests, observations = self.observe()
        self.assertEqual([row['id'] for row in response[1]['items']], ['AE-1', 'AE-2'])
        self.assertIsNone(response[1]['next_page_token'])
        self.assertEqual(len(requests), 2)
        self.assertEqual([item['page_index'] for item in observations if 'page_index' in item], [0, 1])
        self.assertTrue(all('?' not in item['path'] for item in observations))

    def test_duplicate_page_cannot_be_success(self):
        with self.assertRaisesRegex(AssertionError, 'duplicate identifier'):
            self.observe(duplicate=True)

    def test_failed_later_page_cannot_publish_partial_success(self):
        with self.assertRaisesRegex(AssertionError, 'HTTP 503'):
            self.observe(failed=True)


if __name__ == '__main__':
    unittest.main()
