#!/usr/bin/env python3
"""Private runtime credentials and raw product HTTP observations.

Only the evaluator-selected origin is observed. Issuance exceptions bind an
exact JSON pointer in one response; they never exempt a whole response or log.
"""
import argparse
import base64
import csv
import fcntl
import hashlib
from http.cookies import SimpleCookie
import io
import json
import os
from pathlib import Path
import re
import sys
import uuid
import urllib.parse
import urllib.request
import urllib.response

SECRET_KEY = re.compile(r'(^|_)(password|secret|credential|token|api_key|code_verifier|password_hash|assertion)$|^SAMLResponse$', re.I)
ROTATION_KEYS = {'credential', 'secret', 'client_secret', 'password', 'token', 'api_key'}
RUNTIME_SECRETS = ('DATABASE_URL', 'POSTGRES_PASSWORD', 'METRICS_USERNAME', 'METRICS_PASSWORD',
                   'HTTP_METRICS_USERNAME', 'HTTP_METRICS_PASSWORD', 'SEED_STAFF_PASSWORD',
                   'SESSION_SECRET', 'MAIL_SMTP_USERNAME', 'MAIL_SMTP_PASSWORD', 'OIDC_CLIENT_SECRET', 'GATEWAY_SINK_SECRET')
_installed = False
PUBLIC_CURSOR_KEYS = {'page_token', 'next_page_token'}


def secret_key(key):
    normalized = key.lower().replace('-', '_')
    return normalized not in PUBLIC_CURSOR_KEYS and (bool(SECRET_KEY.search(normalized)) or
        normalized in {name.lower() for name in RUNTIME_SECRETS} or
        normalized in {'authorization', 'proxy_authorization', 'cookie', 'session', 'session_id', 'city311_session'})


def match_mode(value):
    # Short or repeated boundary-test values are not unique sentinels. They
    # remain checked at credential fields/headers, never arbitrary substrings.
    return 'literal' if len(value) >= 12 and len(set(value)) >= 5 and not re.fullmatch(r'(.{1,4})\1+', value, re.S) else 'sensitive_json'


def credential_header_values(name, value):
    normalized = name.lower().replace('_', '-')
    if normalized in ('authorization', 'proxy-authorization'):
        return value.strip().split(None, 1)[-1:]
    if normalized in ('cookie', 'set-cookie'):
        cookies = SimpleCookie()
        try:
            cookies.load(value)
        except Exception:
            return []
        return [cookie.value for key, cookie in cookies.items() if secret_key(key)]
    return [value] if secret_key(normalized) else []


# Decode common JSON/Prometheus string escapes without treating arbitrary short
# business values as sentinels. Objects retain all pairs until observation ends.
JSON_TOKEN = re.compile(r'"(?:[^"\\\x00-\x1f]|\\["\\/bfnrt]|\\u[0-9a-fA-F]{4})*"|[\[{]')


class JsonPairs(list):
    pass


def json_strings(raw):
    text = raw.decode('utf-8', errors='replace') if isinstance(raw, bytes) else raw
    for token in JSON_TOKEN.finditer(text):
        if token[0].startswith('"'):
            try:
                yield token.start(), token.end(), json.loads(token[0])
            except ValueError:
                pass


def json_documents(raw):
    text = raw.decode('utf-8', errors='replace') if isinstance(raw, bytes) else raw
    decoder = json.JSONDecoder(object_pairs_hook=JsonPairs)
    position = 0
    while True:
        token = JSON_TOKEN.search(text, position)
        if token is None:
            return
        position = token.end()
        if token[0].startswith('"'):
            continue
        try:
            body, end = decoder.raw_decode(text, token.start())
        except ValueError:
            continue
        yield token.start(), end, body
        position = end


def document_fields(body, pointer='', key=''):
    if isinstance(body, JsonPairs):
        for name, value in body:
            escaped = name.replace('~', '~0').replace('/', '~1')
            yield from document_fields(value, pointer+'/'+escaped, name)
    elif isinstance(body, list):
        if len(body) == 2 and all(isinstance(item, str) for item in body):
            yield pointer+'/1', body[0], body[1]
        for index, value in enumerate(body):
            yield from document_fields(value, pointer+'/'+str(index), str(index))
    elif isinstance(body, str):
        yield pointer, key, body


def document_keys(body):
    if isinstance(body, JsonPairs):
        for key, value in body:
            yield key
            yield from document_keys(value)
    elif isinstance(body, list):
        for value in body:
            yield from document_keys(value)


def collapsed_document(body):
    if isinstance(body, JsonPairs):
        return {key: collapsed_document(value) for key, value in body}
    if isinstance(body, list):
        return [collapsed_document(value) for value in body]
    return body


def documentation_metadata(body):
    """Locations describing an operation, not sources of new credentials.

    This only controls discovery. Known credentials are still scanned and
    redacted everywhere, including these locations. Ambiguous/duplicate objects
    are not trusted as declarations.
    """
    def object_fields(value):
        if isinstance(value, JsonPairs):
            return dict(value) if len({name for name, _ in value}) == len(value) else {}
        return value if isinstance(value, dict) else {}

    operations = object_fields(body).get('operations')
    if not isinstance(operations, list):
        return set()
    metadata = set()
    for index, operation in enumerate(operations):
        operation = object_fields(operation)
        request, response = object_fields(operation.get('request')), object_fields(operation.get('response'))
        if (operation.get('method') not in ('GET', 'HEAD', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS')
                or not isinstance(operation.get('path'), str) or not operation['path'].startswith('/')
                or not isinstance(operation.get('authentication_mode'), str) or not request or not response
                or not isinstance(operation.get('status_codes'), list)):
            continue
        prefix = '/operations/'+str(index)
        authorization = operation.get('authorization')
        if (isinstance(authorization, str)
                and not re.match(r'(?i)^\s*(?:Basic|Bearer|Digest|Negotiate)\s+\S+', authorization)):
            metadata.add(prefix+'/authorization')
        for side, representation in (('request', request), ('response', response)):
            for key, value in object_fields(representation.get('fields')).items():
                if isinstance(value, str) and value in {'string', 'integer', 'number', 'boolean', 'object', 'array', 'null'}:
                    metadata.add(prefix+'/'+side+'/fields/'+key.replace('~', '~0').replace('/', '~1'))
            headers = representation.get('headers')
            if (isinstance(headers, list) and all(isinstance(name, str)
                    and re.fullmatch(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+", name) for name in headers)):
                metadata.update(prefix+'/'+side+'/headers/'+str(i) for i in range(len(headers)))
    return metadata


def sensitive_json_values(raw):
    return {value for _, _, body in json_documents(raw)
            for _, key, field in document_fields(body)
            for value in credential_header_values(key, field)}


def pointer_key(pointer):
    return pointer.rsplit('/', 1)[-1].replace('~1', '/').replace('~0', '~')


def form_lines(text):
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        raw = line.rstrip('\r\n')
        if '=' not in raw or not re.fullmatch(r'[A-Za-z0-9_.~*+%&=\-]+', raw) or re.search(r'%(?![0-9a-fA-F]{2})', raw):
            continue
        try:
            pairs = urllib.parse.parse_qsl(raw, keep_blank_values=True, strict_parsing=True, errors='strict')
        except (ValueError, UnicodeDecodeError):
            continue
        yield number, pairs


def csv_records(text):
    try:
        rows = list(csv.reader(io.StringIO(text, newline=''), strict=True))
    except csv.Error:
        return []
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        return []
    if len(rows[0]) == 1 and not (text.startswith('"') or (len(rows) > 1 and secret_key(rows[0][0]))):
        return []
    return rows


def representation_fields(text):
    # One standard decoding layer only. Short credentials still require an
    # explicit form key or CSV column name; ordinary cells are not sentinels.
    for number, pairs in form_lines(text):
        for index, (key, value) in enumerate(pairs):
            yield 'form-line:'+str(number)+':field:'+str(index), key, value
    rows = csv_records(text)
    for number, row in enumerate(rows):
        for column, value in enumerate(row):
            yield 'csv-row:'+str(number+1)+':column:'+str(column+1), rows[0][column] if number else '', value


def origin(url):
    parsed = urllib.parse.urlsplit(url)
    return parsed.scheme.lower(), parsed.hostname, parsed.port or (443 if parsed.scheme == 'https' else 80)


def private_write(path, content):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(content)


def leaves(value, pointer=''):
    if isinstance(value, dict):
        for key, child in value.items():
            escaped = key.replace('~', '~0').replace('/', '~1')
            yield from leaves(child, pointer+'/'+escaped)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from leaves(child, pointer+'/'+str(index))
    else:
        yield pointer, value


def parsed_json(raw):
    duplicates = []
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                duplicates.append(key)
            result[key] = value
        return result
    try:
        return json.loads(raw, object_pairs_hook=pairs), bool(duplicates)
    except (ValueError, UnicodeDecodeError):
        return None, False


def header_items(headers):
    return list(headers.items()) if hasattr(headers, 'items') else list(headers or [])


def header_secrets(headers):
    for name, value in header_items(headers):
        if name.lower() in ('authorization', 'proxy-authorization'):
            for credential in credential_header_values(name, value):
                yield 'authorization', credential
        elif name.lower() == 'cookie':
            cookies = SimpleCookie()
            try:
                cookies.load(value)
            except Exception:
                continue
            for key, cookie in cookies.items():
                if key == 'city311_session':
                    yield 'session_cookie', cookie.value


def load_registry(root):
    path = Path(root)/'secrets.jsonl'
    entries = [json.loads(line) for line in path.read_text().splitlines() if line] if path.exists() else []
    return [{**item, 'match': match_mode(item['value'])} for item in entries
            if item['kind'].split('.', 1)[-1].lower() not in PUBLIC_CURSOR_KEYS]


def record_http(root, base_url, method, url, request_body, request_headers,
                status, response_body, response_headers, case_id=None, source_file=None, source_headers_file=None):
    if origin(url) != origin(base_url):
        return None
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    root.chmod(0o700)
    lock_fd = os.open(root/'registry.lock', os.O_RDWR | os.O_CREAT, 0o600)
    with os.fdopen(lock_fd, 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        records = load_registry(root)
        known = {record['value'] for record in records}
        source_key = str(Path(source_file).resolve()) if source_file else None
        outputs_path = root/'outputs.jsonl'
        outputs = [json.loads(line) for line in outputs_path.read_text().splitlines() if line] if source_key and outputs_path.exists() else []
        if source_key and any(item.get('source_file') == source_key for item in outputs):
            return None
        additions = []
        def register(kind, value):
            if not isinstance(value, str) or not value or value in known:
                return False
            known.add(value)
            additions.append({'kind': kind, 'value': value, 'sha256': hashlib.sha256(value.encode()).hexdigest(),
                              'match': match_mode(value)})
            return True
        for name in RUNTIME_SECRETS:
            register('runtime.'+name, os.environ.get(name))
        request_value, _ = parsed_json(request_body or b'')
        request_fields = [(key, value) for _, _, document in json_documents(request_body or b'')
                          for _, key, value in document_fields(document)]
        content_type = next((value for key, value in header_items(request_headers) if key.lower() == 'content-type'), '')
        if request_value is None and request_body and 'application/x-www-form-urlencoded' in content_type:
            try:
                request_fields.extend((key, value) for key, values in urllib.parse.parse_qs(request_body.decode()).items() for value in values)
            except UnicodeDecodeError:
                pass
        for key, field in request_fields:
            for value in credential_header_values(key, field):
                register('request.'+key, value)
                if key == 'SAMLResponse' and len(value) < 1024*1024:
                    try:
                        register('request.identity_assertion_xml', base64.b64decode(value, validate=True).decode('utf-8'))
                    except (ValueError, UnicodeDecodeError):
                        pass
        for key, values in urllib.parse.parse_qs(urllib.parse.urlsplit(url).query).items():
            if secret_key(key) or key == 'code':
                for value in values:
                    register('query.'+key, value)
        for kind, value in header_secrets(request_headers):
            register(kind, value)
        body, duplicate_keys = parsed_json(response_body)
        path = urllib.parse.urlsplit(url).path
        documentation = method == 'GET' and path == '/api/docs' and status == 200
        metadata = documentation_metadata(body) if documentation and not duplicate_keys else set()
        exceptions = []
        for pointer, value in leaves(body):
            key = pointer_key(pointer)
            if pointer in metadata or not secret_key(key) or not isinstance(value, str):
                continue
            fresh = False
            for credential in credential_header_values(key, value):
                registered = register('response.'+key, credential)
                fresh = fresh or (registered and credential == value)
            provision = None
            if status == 200 and (method, path) in (('GET', '/api/v1/auth/oidc/callback'), ('POST', '/api/v1/auth/saml/callback')) and isinstance(body, dict) and body.get('link_pending') is True and pointer == '/link_token':
                provision = '11.25(b)'
            elif status == 201 and method == 'POST' and path == '/api/v1/portal/attachments' and pointer == '/attachment_token':
                provision = '17.8'
            elif 200 <= status < 300 and method == 'POST' and re.fullmatch(r'/api/v1/admin/integrations/[^/]+/rotate', path) and key in ROTATION_KEYS:
                provision = '12.11'
            # DATA 9.15 intentionally exposes the current session's CSRF token
            # on every authenticated session read. This is not one-time issuance.
            csrf_read = (status == 200 and method == 'GET' and path == '/api/v1/session'
                         and isinstance(body, dict) and bool(body.get('actor_id')) and pointer == '/csrf_token')
            if csrf_read:
                provision = 'DATA 9.15'
            if provision and (fresh or csrf_read) and not duplicate_keys:
                exceptions.append({'pointer': pointer, 'sha256': hashlib.sha256(value.encode()).hexdigest(), 'provision': provision})
        if len(exceptions) > 1:
            exceptions = []
        # Register overwritten duplicate members and JSON streams too. They
        # cannot receive a single-response issuance exception.
        for _, _, document in json_documents(response_body):
            metadata = documentation_metadata(document) if documentation else set()
            for pointer, key, field in document_fields(document):
                if pointer in metadata:
                    continue
                for value in credential_header_values(key, field):
                    register('response.'+key, value)
        # Session transport is expressly implemented by the cookie provisions.
        # Only the cookie value in Set-Cookie is allowed; body copies still fail.
        header_exceptions = []
        for index, (name, value) in enumerate(header_items(response_headers)):
            if name.lower() != 'set-cookie':
                continue
            cookies = SimpleCookie()
            try:
                cookies.load(value)
            except Exception:
                continue
            if 'city311_session' in cookies and cookies['city311_session'].value:
                token = cookies['city311_session'].value
                register('session_cookie', token)
                header_exceptions.append({'index': index, 'value': token, 'provision': '9.12'})
        uid = uuid.uuid4().hex
        body_path = root/(uid+'.body')
        private_write(body_path, response_body)
        item = {'path': str(body_path), 'source': 'product_response', 'case_id': case_id,
                'method': method, 'url': url, 'status': status, 'exceptions': exceptions,
                'headers': header_items(response_headers), 'header_exceptions': header_exceptions,
                'source_file': source_key, 'source_headers_file':str(Path(source_headers_file).resolve()) if source_headers_file else None,
                'duplicate_json_keys': duplicate_keys}
        for target, items in ((root/'secrets.jsonl', additions), (outputs_path, [item])):
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            with os.fdopen(fd, 'a') as stream:
                for value in items:
                    stream.write(json.dumps(value, ensure_ascii=False)+'\n')
        return item


class ObservationHandler(urllib.request.BaseHandler):
    handler_order = 499  # Capture before cookie/redirect/error response handlers.

    def http_response(self, request, response):
        root = os.environ.get('C311_SECRET_REGISTRY_DIR')
        base = os.environ.get('C311_PRODUCT_BASE_URL')
        if not root or not base or origin(request.full_url) != origin(base):
            return response
        raw = response.read()
        headers, url, status = response.headers, response.url, response.code
        try:
            record_http(root, base, request.get_method(), request.full_url, request.data,
                        request.header_items(), status, raw, headers,
                        os.environ.get('C311_CASE_ID'))
        finally:
            response.close()
        replacement = urllib.response.addinfourl(io.BytesIO(raw), headers, url, status)
        replacement.msg = getattr(response, 'msg', None)
        return replacement

    https_response = http_response


def install_http_observer():
    global _installed
    if _installed:
        return
    original = urllib.request.build_opener
    def build_opener(*handlers):
        return original(*handlers, ObservationHandler())
    urllib.request.build_opener = build_opener
    _installed = True


def redact_entries(value, entries):
    literal = {item['value'] for item in entries if item['match'] == 'literal'}
    short = {item['value'] for item in entries if item['match'] == 'sensitive_json'}
    marker = '[REDACTED_RUNTIME_SECRET]'
    def replace_literals(text):
        for secret in sorted(literal, key=len, reverse=True):text=text.replace(secret,marker)
        return text
    def scrub_header(name, text):
        normalized=name.lower().replace('_', '-')
        if normalized in ('authorization','proxy-authorization'):
            header=re.match(r'^(\s*\S+\s+)(\S.*?)\s*$',text,re.S)
            if header and header[2] in short:text=header[1]+marker
            elif text.strip() in short:text=marker
        elif normalized in ('cookie','set-cookie'):
            cookies=SimpleCookie()
            try:cookies.load(text)
            except Exception:pass
            for key,cookie in cookies.items():
                if secret_key(key) and cookie.value in short:
                    text=text.replace(key+'='+cookie.coded_value,key+'='+marker)
        elif secret_key(name) and text in short:
            text=marker
        return replace_literals(text)
    def scrub_representation(text):
        forms = dict(form_lines(text))
        lines = []
        for number, line in enumerate(text.splitlines(keepends=True), 1):
            if number in forms:
                pairs = forms[number]
                cleaned = [(replace_literals(key), scrub_header(key, field)) for key, field in pairs]
                if cleaned != pairs:
                    ending = line[len(line.rstrip('\r\n')):]
                    line = urllib.parse.urlencode(cleaned)+ending
            lines.append(line)
        text = ''.join(lines)
        rows = csv_records(text)
        if rows:
            cleaned = [[scrub_header(rows[0][column] if number else '', field)
                        for column, field in enumerate(row)] for number, row in enumerate(rows)]
            if cleaned != rows:
                stream = io.StringIO(newline='')
                csv.writer(stream, lineterminator='\r\n' if '\r\n' in text else '\n').writerows(cleaned)
                text = stream.getvalue()
        return text
    def scrub(item, key=''):
        if isinstance(item,dict):return {replace_literals(name):scrub(child,name) for name,child in item.items()}
        if isinstance(item,list):
            if len(item)==2 and all(isinstance(child,str) for child in item) and credential_header_values(*item):
                return [item[0],scrub_header(*item)]
            return [scrub(child,key) for child in item]
        if isinstance(item,str):
            if item in short and secret_key(key):return marker
            return scrub_header(key,scrub_representation(item))
        return item
    def scrub_text(text):
        text = scrub_representation(text)
        lines = []
        for line in text.splitlines(keepends=True):
            header = re.match(r'^([A-Za-z0-9_-]+):[ \t]*(.*?)(\r?\n)?$', line)
            if header and credential_header_values(header[1], header[2]):
                line = header[1]+': '+scrub_header(header[1], header[2])+(header[3] or '')
            parts, position = [], 0
            for start, end, decoded in json_strings(line):
                cleaned = replace_literals(decoded)
                parts.extend((line[position:start], json.dumps(cleaned, ensure_ascii=False) if cleaned != decoded else line[start:end]))
                position = end
            parts.append(line[position:])
            lines.append(replace_literals(''.join(parts)))
        return ''.join(lines)
    body, _ = parsed_json(value)
    if body is not None:
        return json.dumps(scrub(body), ensure_ascii=False)
    parts, position = [], 0
    for start, end, document in json_documents(value):
        parts.extend((scrub_text(value[position:start]), json.dumps(scrub(collapsed_document(document)), ensure_ascii=False)))
        position = end
    parts.append(scrub_text(value[position:]))
    return ''.join(parts)


def redact(value, root=None):
    root = root or os.environ.get('C311_SECRET_REGISTRY_DIR')
    return redact_entries(value,load_registry(root)) if root else value


def read_headers(path):
    if not path:
        return []
    return [(line.split(':', 1)[0], line.split(':', 1)[1].strip())
            for line in path.read_text().splitlines() if ':' in line and not line.startswith(('HTTP/', ' '))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    operations=parser.add_subparsers(dest='operation',required=True)
    record=operations.add_parser('record-http')
    record.add_argument('--registry', type=Path, required=True)
    record.add_argument('--base-url', required=True)
    record.add_argument('--method', required=True)
    record.add_argument('--url', required=True)
    record.add_argument('--status', type=int, required=True)
    record.add_argument('--request-body-file', type=Path)
    record.add_argument('--request-headers-file', type=Path)
    record.add_argument('--response-file', type=Path, required=True)
    record.add_argument('--response-headers-file', type=Path)
    record.add_argument('--case-id')
    scrub=operations.add_parser('redact')
    scrub.add_argument('--registry', type=Path, required=True)
    args = parser.parse_args()
    if args.operation=='redact':
        sys.stdout.write(redact(sys.stdin.read(),args.registry))
        return
    record_http(args.registry, args.base_url, args.method.upper(), args.url,
                args.request_body_file.read_bytes() if args.request_body_file else None,
                read_headers(args.request_headers_file), args.status, args.response_file.read_bytes(),
                read_headers(args.response_headers_file), args.case_id, str(args.response_file),
                str(args.response_headers_file) if args.response_headers_file else None)


if __name__ == '__main__':
    main()
