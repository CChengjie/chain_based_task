"""Compare observed JSON responses with a bounded OpenAPI 3 schema adapter.

This is not a general OpenAPI validator. Unsupported formats, references or
constraints produce an observation gap. No candidate URL or code is executed.
"""
import json
import math
import re
import urllib.parse

ANNOTATIONS = {'title', 'description', 'default', 'example', 'examples', 'deprecated', '$schema'}
CONSTRAINTS = {'type', 'nullable', 'enum', 'const', 'properties', 'required', 'additionalProperties',
               'items', 'allOf', 'anyOf', 'oneOf', '$ref'}
DIALECTS = {'https://json-schema.org/draft/2020-12/schema', 'https://spec.openapis.org/oas/3.1/dialect/base'}


def gap(message):
    from data_probe import ProbeGap
    raise ProbeGap('documentation representation adapter: ' + message)


def local_ref(value, document):
    if not isinstance(value, str) or not value.startswith('#/'):
        gap('only local JSON Pointer references are supported')
    result = document
    for part in value[2:].split('/'):
        key = part.replace('~1', '/').replace('~0', '~')
        if not isinstance(result, dict) or key not in result:
            gap('local schema reference cannot be resolved')
        result = result[key]
    return result


def same_json(left, right):
    # Python equates True with 1, while JSON Schema does not.
    if type(left) is bool or type(right) is bool:
        return type(left) is type(right) and left == right
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(same_json(left[key], right[key]) for key in left)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(same_json(a, b) for a, b in zip(left, right))
    return left == right


def matches(schema, value, document, depth=0):
    if depth > 48:
        gap('schema nesting or recursion exceeds the bounded adapter')
    if type(schema) is bool:
        return schema
    if not isinstance(schema, dict):
        gap('schema is not a supported object or Boolean')
    if '$schema' in schema and schema['$schema'] not in DIALECTS:
        gap('schema dialect is outside the reviewed subset')
    if 'nullable' in schema and str(document.get('openapi', '3.0.3')).startswith('3.1.'):
        gap('OpenAPI 3.1 nullable extension is outside the reviewed subset')
    if any(key not in ANNOTATIONS | CONSTRAINTS and not key.startswith('x-') for key in schema):
        gap('schema uses a constraint outside the reviewed subset')
    if '$ref' in schema:
        if set(schema) - {'$ref'} - ANNOTATIONS:
            gap('reference siblings require a version-specific adapter')
        return matches(local_ref(schema['$ref'], document), value, document, depth + 1)
    for name in ('allOf', 'anyOf', 'oneOf'):
        if name in schema:
            children = schema[name]
            if not isinstance(children, list) or not children:
                gap('schema alternatives must be a nonempty array')
            results = [matches(child, value, document, depth + 1) for child in children]
            if not (all(results) if name == 'allOf' else any(results) if name == 'anyOf' else sum(results) == 1):
                return False
    if 'enum' in schema:
        if not isinstance(schema['enum'], list):
            gap('enum must be an array')
        if not any(same_json(value, allowed) for allowed in schema['enum']):
            return False
    if 'const' in schema and not same_json(value, schema['const']):
        return False
    types = schema.get('type')
    if types is not None:
        types = types if isinstance(types, list) else [types]
        predicates = {
            'null': value is None, 'object': isinstance(value, dict), 'array': isinstance(value, list),
            'string': isinstance(value, str), 'boolean': type(value) is bool,
            'number': type(value) is int or type(value) is float and math.isfinite(value),
            'integer': type(value) is int or type(value) is float and math.isfinite(value) and value.is_integer(),
        }
        if not types or any(not isinstance(kind, str) or kind not in predicates for kind in types):
            gap('unsupported schema type')
        nullable = value is None and schema.get('nullable') is True
        if not nullable and not any(predicates[kind] for kind in types):
            return False
    if isinstance(value, dict):
        properties, required = schema.get('properties', {}), schema.get('required', [])
        if not isinstance(properties, dict) or not isinstance(required, list) or not all(isinstance(key, str) for key in required):
            gap('object properties or required members are malformed')
        if any(key not in value for key in required):
            return False
        for key, child in value.items():
            definition = properties.get(key, schema.get('additionalProperties', True))
            if not matches(definition, child, document, depth + 1):
                return False
    if isinstance(value, list) and 'items' in schema:
        if not all(matches(schema['items'], child, document, depth + 1) for child in value):
            return False
    return True


def response_matches(document, method, path, response):
    if not isinstance(document, dict) or not re.fullmatch(r'3\.(?:0|1)\.\d+', str(document.get('openapi', ''))):
        gap('response schemas require a supported OpenAPI 3.0 or 3.1 document')
    if 'jsonSchemaDialect' in document and document['jsonSchemaDialect'] not in DIALECTS:
        gap('document schema dialect is outside the reviewed subset')
    paths = document.get('paths')
    if not isinstance(paths, dict):
        gap('OpenAPI paths are unavailable')
    path = urllib.parse.urlsplit(path).path
    candidates = [path] if path in paths else [pattern for pattern in paths
        if re.fullmatch(re.sub(r'\\\{[^}]+\\\}', '[^/]+', re.escape(pattern)), path)]
    if len(candidates) != 1:
        return False
    path_item = paths[candidates[0]]
    if not isinstance(path_item, dict):
        return False
    if '$ref' in path_item:
        gap('referenced path items require a separate adapter')
    operation = path_item.get(method.lower(), {})
    if not isinstance(operation, dict):
        return False
    responses = operation.get('responses', {})
    if not isinstance(responses, dict):
        return False
    status = str(response['status'])
    declared = responses.get(status, responses.get(status[0] + 'XX', responses.get('default')))
    if not isinstance(declared, dict):
        return False
    if '$ref' in declared:
        declared = local_ref(declared['$ref'], document)
    if not isinstance(declared, dict):
        return False
    content = declared.get('content', {})
    if not isinstance(content, dict):
        return False
    if not content:
        return not response['raw']
    normalized = {}
    for key, value in content.items():
        normalized_key = key.lower()
        if normalized_key in normalized and normalized[normalized_key] != value:
            gap('conflicting case-equivalent media declarations')
        normalized[normalized_key] = value
    content = normalized
    media = response['headers'].get('Content-Type', '').split(';', 1)[0].strip().lower()
    representation = content.get(media, content.get(media.split('/')[0] + '/*', content.get('*/*')))
    if representation is None:
        return False
    if media != 'application/json' and not media.endswith('+json'):
        gap('only actual JSON response media is supported')
    if not isinstance(representation, dict) or 'schema' not in representation:
        gap('response has no supported machine-readable schema')
    try:
        def invalid_constant(_):
            raise ValueError('non-JSON numeric constant')
        value = json.loads(response['raw'], parse_constant=invalid_constant)
    except (ValueError, UnicodeDecodeError):
        return False
    return matches(representation['schema'], value, document)


def observe(probe, document, samples):
    """A narrow response agreement assertion, not certification of all branches."""
    from data_probe import ProbeGap
    outcomes, gaps = [], []
    for method, path, response in samples:
        try:
            outcomes.append({'method': method, 'path': path, 'status': response['status'],
                             'matches': response_matches(document, method, path, response)})
        except ProbeGap as error:
            gaps.append(str(error))
    if gaps:
        probe.gap('data-api-documentation.16-3', '; '.join(sorted(set(gaps))))
        # No PASS is emitted for an unsupported representation. The fixed
        # inventory records this observation as UNSUPPORTED.
        return
    probe.check('extra.docs.observed-representations', [], bool(outcomes) and all(row['matches'] for row in outcomes),
                'the actual JSON wire responses match their documented statuses, media and nested schemas', outcomes)
