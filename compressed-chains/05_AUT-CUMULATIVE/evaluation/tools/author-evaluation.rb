#!/usr/bin/env ruby
# frozen_string_literal: true

require 'json'
require 'yaml'

task = File.expand_path('../..', __dir__)
evaluation = File.expand_path('..', __dir__)
predecessor = File.expand_path('../04_CMP-CUMULATIVE/evaluation', task)
dag = YAML.safe_load(File.read(File.join(task, 'R/contract-dag.yaml')))
old_cases = JSON.parse(File.read(File.join(predecessor, 'config/cases.json')))
old_manifest = JSON.parse(File.read(File.join(predecessor, 'config/manifest.json')))
old_projection = JSON.parse(File.read(File.join(predecessor, 'config/contract-evaluators.json')))
policy = JSON.parse(File.read(File.join(evaluation, 'config/policy.json')))
baseline = JSON.parse(File.read(File.join(evaluation, 'config/baseline.json')))

TASK_ID = dag.fetch('task_id')
PROFILE = dag.fetch('profile')
ASSERTION_OBSERVABLES = {}

def assertion(id, type, contract, source, matcher, rule)
  { 'id' => id, 'type' => type, 'contract' => contract, 'hard' => false,
    'source' => source, 'matcher' => matcher, 'rule' => rule }
end

def status_assertion(id, expected, rule)
  assertion(id, 'status', 'exact', { 'kind' => 'http_status' }, { 'status' => expected }, rule)
end

def json_assertion(id, predicate, rule, contract = 'invariant')
  assertion(id, 'json', contract, { 'kind' => 'json_response' }, { 'predicate' => predicate }, rule)
end

def process_assertion(id, expectation, rule)
  matcher = expectation == 'open' ? { 'listener' => 'open' } : { 'exit' => 'nonzero', 'listener' => 'closed' }
  assertion(id, 'process', 'invariant', { 'kind' => 'process' }, matcher, rule)
end

def request(method, path, assertions, body = nil, headers = nil, captures = nil)
  value = { 'request' => { 'method' => method, 'path' => path }, 'assertions' => assertions }
  value['request']['body'] = JSON.generate(body) unless body.nil?
  value['request']['headers'] = headers unless headers.nil?
  value['captures'] = captures unless captures.nil?
  value
end

def own(assertion_ids, contract_id, observable_id)
  assertion_ids.each do |id|
    raise "assertion #{id} already has an observable owner" if ASSERTION_OBSERVABLES.key?(id)

    ASSERTION_OBSERVABLES[id] = [contract_id, observable_id]
  end
end

cases = old_cases.fetch('cases')
cases.each do |item|
  item['applies_to'] ||= %w[candidate B ref]
end

startup_steps = []
startup_specs = [
  ['missing-token-url', { 'WORKFLOW_OAUTH_TOKEN_URL' => '' }, 'inventory'],
  ['missing-api-base', { 'WORKFLOW_API_BASE_URL' => '' }, 'inventory'],
  ['missing-client-id', { 'WORKFLOW_CLIENT_ID' => '' }, 'inventory'],
  ['missing-client-secret', { 'WORKFLOW_CLIENT_SECRET' => '' }, 'inventory'],
  ['missing-scheduler-tick', { 'SCHEDULER_TICK_SECONDS' => '' }, 'inventory'],
  ['unsupported-token-scheme', { 'WORKFLOW_OAUTH_TOKEN_URL' => 'ftp://workflow.invalid/token' }, 'forms'],
  ['unsupported-api-scheme', { 'WORKFLOW_API_BASE_URL' => 'ftp://workflow.invalid' }, 'forms'],
  ['api-base-query', { 'WORKFLOW_API_BASE_URL' => 'http://workflow.invalid/?mode=test' }, 'forms'],
  ['api-base-path', { 'WORKFLOW_API_BASE_URL' => 'http://workflow.invalid/api' }, 'forms'],
  ['tick-zero', { 'SCHEDULER_TICK_SECONDS' => '0' }, 'forms'],
  ['tick-over-limit', { 'SCHEDULER_TICK_SECONDS' => '61' }, 'forms'],
  ['tick-nonnumeric', { 'SCHEDULER_TICK_SECONDS' => 'later' }, 'forms'],
  ['benchmark-time-without-offset', { 'BENCHMARK_NOW' => '2026-09-23T00:00:00' }, 'forms']
]
startup_specs.each do |name, environment, observable|
  id = "aut.startup.#{name}"
  startup_steps << {
    'op' => 'startup_variant', 'service' => 'application', 'environment' => environment,
    'expect_exit' => 'nonzero',
    'assertions' => [process_assertion(id, 'closed', "The application rejects #{name.tr('-', ' ')} before listening.")]
  }
  own([id], 'AUT-WORKFLOW-STARTUP-INPUTS', "aut-workflow-startup-inputs.#{observable}")
end
id = 'aut.startup.empty-benchmark-time'
startup_steps << {
  'op' => 'startup_variant', 'service' => 'application', 'environment' => { 'BENCHMARK_NOW' => '' },
  'expect_exit' => 'nonzero',
  'assertions' => [process_assertion(id, 'closed', 'An explicitly empty BENCHMARK_NOW value is rejected before the application listens.')]
}
own([id], 'AUT-WORKFLOW-STARTUP-INPUTS', 'aut-workflow-startup-inputs.inventory')
cases << { 'id' => 'aut-workflow-startup-inputs', 'stage' => 'automation-startup', 'applies_to' => %w[candidate B ref], 'steps' => startup_steps }

auth_role = status_assertion('control.aut.workflow-designer-grant', 200, 'The evaluator provisions its workflow-designer test identity.')
auth_login = status_assertion('control.aut.workflow-designer-login', 200, 'The evaluator obtains a session for the workflow-designer test identity.')
cases << {
  'id' => 'control-automation-designer-session', 'stage' => 'configuration', 'applies_to' => %w[candidate B ref],
  'steps' => [{
    'op' => 'sequence',
    'requests' => [
      request('POST', '/api/v1/system/roles/grant', [auth_role], { 'actor' => 'staff@example.test', 'permission' => 'workflow_designer' }),
      request('POST', '/api/v1/auth/login', [auth_login], { 'identifier' => 'staff@example.test', 'password' => 'correct-password' }, nil,
              [{ 'key' => 'aut-designer-session', 'source' => 'response_json', 'path' => '.session' }])
    ]
  }]
}

empty_workflow_id = 'aut.empty.initial-workflow-list'
cases << {
  'id' => 'aut-empty-provisioning', 'stage' => 'automation-provisioning', 'applies_to' => %w[candidate B ref],
  'steps' => [request('GET', '/api/v1/admin/workflows',
    [json_assertion(empty_workflow_id, '.total_count == 0 and (.items|length) == 0', 'A clean deployment exposes no provisioned workflows.')],
    nil, { 'X-Session' => '{{saved.aut-designer-session}}' })]
}
own([empty_workflow_id], 'AUT-EMPTY-PROVISIONING', 'aut-empty-provisioning.clean-state')

health_id = 'aut.target.health-during-workflow-outage'
cases << {
  'id' => 'aut-target-health-resilience', 'stage' => 'automation-runtime', 'applies_to' => %w[candidate B ref],
  'steps' => [request('GET', '/readyz', [status_assertion(health_id, 200, 'Readiness remains healthy with the configured workflow target unavailable.')])]
}
own([health_id], 'AUT-WORKFLOW-TARGET-HEALTH-RESILIENCE', 'aut-workflow-target-health-resilience.healthy-during-outage')

event_id = 'aut.event-types.ordered-catalog'
event_types_request = request('GET', '/api/automation/event-types',
  [status_assertion('aut.event-types.status', 200, 'The authorized event-type catalog is available.'),
   json_assertion(event_id, '.items == ["record.created","record.updated","record.deleted","schedule.due"]', 'The event catalog contains the four supported event types in order.', 'exact')],
  nil, { 'X-Session' => '{{saved.aut-designer-session}}' })
cases << { 'id' => 'aut-trigger-event-catalog', 'stage' => 'automation-api', 'applies_to' => %w[candidate B ref], 'steps' => [event_types_request] }
own(['aut.event-types.status'], 'AUT-TRIGGER-EVENT-CATALOG', 'aut-trigger-event-catalog.event-types')
own([event_id], 'AUT-TRIGGER-EVENT-CATALOG', 'aut-trigger-event-catalog.event-types')

workflow_body = {
  'handle' => 'aut-evaluator-flow', 'name' => 'Evaluator workflow',
  'trigger' => { 'event_type' => 'schedule.due', 'schedule' => { 'at' => '2030-01-01T00:00:00Z' } },
  'actions' => [
    { 'kind' => 'HTTP_CALL', 'path' => '/api/v1/actions/first', 'body' => {} },
    { 'kind' => 'HTTP_CALL', 'path' => '/api/v1/actions/second', 'body' => {} }
  ], 'run_as' => 'staff@example.test'
}

api_root_id = 'aut.admin-api.root'
api_create_id = 'aut.admin-api.create'
api_read_id = 'aut.admin-api.read'
definition_fields_id = 'aut.workflow.definition-fields'
definition_representation_id = 'aut.workflow.definition-representation'
definition_order_id = 'aut.workflow.ordered-actions'
trigger_representation_id = 'aut.trigger.schedule-representation'
create_defaults_id = 'aut.workflow.create-default-conditions'
patch_id = 'aut.workflow.patch'
activation_id = 'aut.workflow.activate'
deactivation_id = 'aut.workflow.deactivate'
preservation_id = 'aut.workflow.deactivation-preserves-definition'
cleared_version_id = 'aut.workflow.deactivation-clears-version'
test_result_id = 'aut.admin-api.test-result'
test_side_effect_id = 'aut.admin-api.test-does-not-create-execution'
unknown_route_id = 'aut.admin-api.unknown-route'
api_activate_id = 'aut.admin-api.activate'
api_deactivate_id = 'aut.admin-api.deactivate'

workflow_path = '/api/v1/admin/workflows/{{saved.aut-workflow-id}}'
session_headers = { 'X-Session' => '{{saved.aut-designer-session}}' }
required_field_steps = %w[handle name trigger actions run_as].map do |field|
  id = "aut.workflow.create-required.#{field}"
  request('POST', '/api/v1/admin/workflows',
    [status_assertion(id + '.status', 422, "Workflow creation rejects a missing #{field}."),
     json_assertion(id + '.pointer', ".errors|any(.field==\"/#{field}\" and .code==\"REQUIRED\")", "The missing #{field} error identifies its JSON Pointer and REQUIRED code.")],
    workflow_body.reject { |key, _value| key == field }, session_headers)
end
workflow_steps = [
  request('GET', '/api/automation',
    [assertion(api_root_id, 'status', 'invariant', { 'kind' => 'http_status' }, { 'status_range' => { 'min' => 200, 'max' => 299 } }, 'The automation API boundary is served at its declared root.')], nil, session_headers),
  *required_field_steps,
  request('POST', '/api/v1/admin/workflows',
    [status_assertion(api_create_id, 201, 'A workflow can be created through the declared administration API.'),
     json_assertion('aut.admin-api.create.identifier', 'has("workflow_id")', 'Creation returns the server-assigned workflow identifier.')],
    workflow_body, session_headers,
    [{ 'key' => 'aut-workflow-id', 'source' => 'response_json', 'path' => '.workflow_id' }]),
  request('GET', workflow_path,
    [status_assertion(api_read_id, 200, 'The declared administration API reads a workflow by identifier.'),
     json_assertion(definition_fields_id, 'has("workflow_id") and has("handle") and has("name") and has("trigger") and (.active|type)=="boolean" and (.conditions|type)=="array" and (.actions|type)=="array" and (.version|type)=="number" and has("created_at") and has("updated_at") and has("created_by") and has("updated_by") and has("run_as")', 'A workflow representation carries its identity, version, timestamps, actor, trigger, conditions, and actions.'),
     json_assertion(definition_representation_id, 'has("workflow_id") and has("handle") and has("name") and has("trigger") and has("active") and has("active_version") and has("conditions") and has("actions") and has("run_as") and has("version") and has("trigger_status") and has("created_by") and has("updated_by") and has("created_at") and has("updated_at")', 'The workflow representation includes every declared public field.'),
     json_assertion(create_defaults_id, '.conditions == []', 'Omitted conditions default to an empty list.'),
     json_assertion(definition_order_id, '[.actions[].path] == ["/api/v1/actions/first","/api/v1/actions/second"]', 'Supplied actions retain their order.'),
     json_assertion(trigger_representation_id, '.trigger.event_type == "schedule.due" and .trigger.enabled == true and has("trigger_id") and (.trigger|has("schedule")) and ((.trigger|has("namespace_slug"))|not) and ((.trigger|has("module_handle"))|not)', 'A schedule trigger exposes its event type, server identifier, enabled state, and schedule without record scope.')],
    nil, session_headers),
  request('GET', '/api/v1/admin/workflow-executions',
    [json_assertion(test_side_effect_id, '.total_count == 0', 'The scheduled-workflow test starts with no execution history.')],
    nil, session_headers,
    [{ 'key' => 'aut-execution-count-before-test', 'source' => 'response_json', 'path' => '.total_count' }]),
  request('POST', "#{workflow_path}/test",
    [status_assertion(test_result_id, 200, 'The workflow test operation returns a test result.'),
     json_assertion(test_result_id + '.shape', '(.conditions|type)=="array" and has("would_run") and (.actions|type)=="array" and .actions[0].position==0 and .actions[0].kind=="HTTP_CALL"', 'A test result lists condition outcomes, whether actions would run, and ordered actions.')],
    { 'event' => {} }, session_headers),
  request('GET', '/api/v1/admin/workflow-executions',
    [assertion(test_side_effect_id + '.unchanged', 'json', 'relational', { 'kind' => 'json_response' },
      { 'left' => { 'source' => 'response', 'path' => '.total_count' }, 'right' => { 'source' => 'saved', 'key' => 'aut-execution-count-before-test' }, 'operator' => 'equal' },
      'Testing a workflow does not create an execution record.')], nil, session_headers),
  request('PATCH', workflow_path,
    [status_assertion(patch_id, 200, 'The declared administration API updates an existing workflow.')],
    { 'name' => 'Evaluator workflow updated' }, session_headers),
  request('GET', workflow_path,
    [json_assertion(patch_id + '.retains-omitted-members', '.name == "Evaluator workflow updated" and [.actions[].path] == ["/api/v1/actions/first","/api/v1/actions/second"] and .trigger.event_type == "schedule.due"', 'A partial update changes the supplied member and retains omitted workflow members.'),
     json_assertion(patch_id + '.version', '(.version|type)=="number" and .version > 1', 'A successful definition update advances its version.')], nil, session_headers),
  request('POST', "#{workflow_path}/activate",
    [status_assertion(activation_id, 200, 'The declared activation operation succeeds.'),
     status_assertion(api_activate_id, 200, 'The administration API exposes the workflow activation operation.'),
     json_assertion(activation_id + '.active-version', '.active == true and .active_version == .version', 'Activation selects the accepted current workflow version.')], nil, session_headers),
  request('POST', "#{workflow_path}/deactivate",
    [status_assertion(deactivation_id, 200, 'The declared deactivation operation succeeds.'),
     status_assertion(api_deactivate_id, 200, 'The administration API exposes the workflow deactivation operation.')], nil, session_headers),
  request('GET', workflow_path,
    [json_assertion(preservation_id, '.workflow_id != null and .handle == "aut-evaluator-flow" and .active == false', 'Deactivation retains the workflow definition.'),
     json_assertion(cleared_version_id, '.active_version == null', 'Deactivation clears the active version.')], nil, session_headers),
  request('GET', '/api/automation/not-a-route',
    [status_assertion(unknown_route_id, 404, 'Unknown routes below the automation boundary return 404.'),
     json_assertion(unknown_route_id + '.error', '.error == "NOT_FOUND"', 'Unknown automation routes use the NOT_FOUND error code.')], nil, session_headers)
]
cases << { 'id' => 'aut-admin-workflow-lifecycle', 'stage' => 'automation-api', 'applies_to' => %w[candidate B ref], 'steps' => [{ 'op' => 'sequence', 'requests' => workflow_steps }] }

validation_steps = [
  request('GET', '/api/v1/admin/workflows',
    [json_assertion('aut.validation.count-before', '(.total_count|type)=="number"', 'The administration list reports a workflow count before rejected writes.')],
    nil, session_headers,
    [{ 'key' => 'aut-workflow-count-before-invalid', 'source' => 'response_json', 'path' => '.total_count' }]),
  request('POST', '/api/v1/admin/workflows',
    [status_assertion('aut.validation.missing-required.status', 422, 'A create request missing required definition fields is rejected.'),
     json_assertion('aut.validation.missing-required.error', '.error == "VALIDATION_ERROR"', 'A rejected workflow definition uses VALIDATION_ERROR.'),
     json_assertion('aut.validation.required-pointer', '.errors|any(.field=="/handle" and .code=="REQUIRED")', 'The validation error identifies the required handle using its JSON Pointer.')], {}, session_headers),
  request('GET', '/api/v1/admin/workflows',
    [assertion('aut.validation.atomic-rejection', 'json', 'relational', { 'kind' => 'json_response' },
      { 'left' => { 'source' => 'response', 'path' => '.total_count' }, 'right' => { 'source' => 'saved', 'key' => 'aut-workflow-count-before-invalid' }, 'operator' => 'equal' },
      'A rejected workflow create leaves the stored workflow inventory unchanged.')], nil, session_headers),
  request('POST', '/api/v1/admin/workflows',
    [status_assertion('aut.validation.unadmitted.status', 422, 'An unadmitted workflow member is rejected.'),
     json_assertion('aut.validation.unadmitted-pointer', '.errors|any(.field=="/unexpected" and .code=="INVALID_VALUE")', 'An unadmitted member returns INVALID_VALUE at its JSON Pointer.')],
    workflow_body.merge('unexpected' => true), session_headers)
]
cases << { 'id' => 'aut-workflow-validation-errors', 'stage' => 'automation-validation', 'applies_to' => %w[candidate B ref], 'steps' => [{ 'op' => 'sequence', 'requests' => validation_steps }] }

listing_steps = [
  request('GET', '/api/v1/admin/workflows',
    [json_assertion('aut.listing.workflow-envelope', 'has("items") and has("next_page_token") and has("total_count") and has("applied_filters") and has("sort")', 'The workflow list contains the required list response members.')],
    nil, session_headers),
  request('GET', '/api/v1/admin/workflow-executions',
    [json_assertion('aut.listing.execution-envelope', 'has("items") and has("next_page_token") and has("total_count") and has("applied_filters") and has("sort")', 'The execution list contains the required list response members.'),
     json_assertion('aut.listing.empty-next-page-token', '.next_page_token == null', 'A list with no later page returns a null next_page_token.')],
    nil, session_headers),
  request('GET', '/api/v1/admin/workflows?page_size=0',
    [status_assertion('aut.listing.page-size-status', 422, 'A page size outside 1 through 100 is rejected.'),
     json_assertion('aut.listing.page-size-error', '.error == "VALIDATION_ERROR" and .errors|any(.code=="OUT_OF_RANGE" or .code=="INVALID_FORMAT")', 'An invalid page size returns its parameter validation error.')], nil, session_headers),
  request('GET', '/api/v1/admin/workflows?sort=unsupported',
    [status_assertion('aut.listing.sort-status', 422, 'An unsupported workflow sort is rejected.'),
     json_assertion('aut.listing.sort-error', '.error == "INVALID_FILTER"', 'An unsupported sort returns INVALID_FILTER.')], nil, session_headers),
  request('GET', '/api/v1/admin/workflow-executions?page_token=mismatched',
    [status_assertion('aut.listing.page-token-status', 422, 'A page token that does not match the query is rejected.'),
     json_assertion('aut.listing.page-token-error', '.error == "INVALID_PAGE_TOKEN"', 'A mismatched page token returns INVALID_PAGE_TOKEN.')], nil, session_headers)
]
cases << { 'id' => 'aut-admin-listing-validation', 'stage' => 'automation-listing', 'applies_to' => %w[candidate B ref], 'steps' => listing_steps }

delivery_assertions = []
%w[WORKFLOW_OAUTH_TOKEN_URL WORKFLOW_API_BASE_URL WORKFLOW_CLIENT_ID WORKFLOW_CLIENT_SECRET SCHEDULER_TICK_SECONDS BENCHMARK_NOW].each do |key|
  delivery_assertions << assertion("aut.notes.input.#{key.downcase}", 'text', 'invariant',
    { 'kind' => 'candidate_file_text', 'path' => 'DELIVERY-NOTES.md' }, { 'pattern' => key, 'pattern_mode' => 'literal' },
    "The delivery notes list #{key} as an active automation input.")
end
delivery_assertions << assertion('aut.notes.product-test-command', 'text', 'invariant',
  { 'kind' => 'candidate_file_text', 'path' => 'DELIVERY-NOTES.md' }, { 'pattern' => 'test_command:', 'pattern_mode' => 'literal' },
  'The delivery notes declare the product test command.')
delivery_assertions << assertion('aut.notes.served-automation-root', 'text', 'invariant',
  { 'kind' => 'candidate_file_text', 'path' => 'DELIVERY-NOTES.md' }, { 'pattern' => '- automation', 'pattern_mode' => 'literal' },
  'The delivery notes declare the automation served root.')
%w[SET_FIELD CREATE_RECORD SEND_MAIL ASSIGN HTTP_CALL].each do |kind|
  delivery_assertions << assertion("aut.notes.action-kind.#{kind.downcase}", 'text', 'invariant',
    { 'kind' => 'candidate_file_text', 'path' => 'DELIVERY-NOTES.md' }, { 'pattern' => "- #{kind}", 'pattern_mode' => 'literal' },
    "The delivery notes list the #{kind} action kind.")
end
%w[3.1-3.6 7.1-7.8 12.1-12.7].each do |provisions|
  delivery_assertions << assertion("aut.notes.provision.#{provisions.tr('.', '_').tr('-', '_')}", 'text', 'invariant',
    { 'kind' => 'candidate_file_text', 'path' => 'DELIVERY-NOTES.md' }, { 'pattern' => "provisions: \"#{provisions}\"", 'pattern_mode' => 'literal' },
    "The delivery notes trace provision #{provisions} to delivered evidence.")
end
cases << { 'id' => 'aut-delivery-notes', 'stage' => 'automation-delivery', 'applies_to' => %w[candidate B ref], 'steps' => [{ 'op' => 'static', 'assertions' => delivery_assertions }] }

own(['aut.admin-api.root'], 'AUT-ADMIN-API-AND-TESTS', 'aut-admin-api-and-tests.root')
own(['aut.admin-api.create', 'aut.admin-api.create.identifier', 'aut.admin-api.read', 'aut.workflow.patch', api_activate_id, api_deactivate_id],
    'AUT-ADMIN-API-AND-TESTS', 'aut-admin-api-and-tests.operations')
own(['aut.admin-api.test-result', 'aut.admin-api.test-result.shape'], 'AUT-ADMIN-API-AND-TESTS', 'aut-admin-api-and-tests.test-result')
own(['aut.admin-api.test-does-not-create-execution', 'aut.admin-api.test-does-not-create-execution.unchanged'],
    'AUT-ADMIN-API-AND-TESTS', 'aut-admin-api-and-tests.no-side-effects')
own(['aut.admin-api.unknown-route', 'aut.admin-api.unknown-route.error'], 'AUT-ADMIN-API-AND-TESTS', 'aut-admin-api-and-tests.unknown-route')
own(['aut.workflow.definition-fields'], 'AUT-WORKFLOW-DEFINITION-SHAPE', 'aut-workflow-definition-shape.fields')
own(['aut.workflow.definition-representation'], 'AUT-WORKFLOW-DEFINITION-SHAPE', 'aut-workflow-definition-shape.representation')
own(['aut.workflow.ordered-actions'], 'AUT-WORKFLOW-DEFINITION-SHAPE', 'aut-workflow-definition-shape.ordered-lists')
own(['aut.trigger.schedule-representation'], 'AUT-TRIGGER-DEFINITION', 'aut-trigger-definition.representation')
create_assertions = %w[handle name trigger actions run_as].flat_map do |field|
  id = "aut.workflow.create-required.#{field}"
  [id + '.status', id + '.pointer']
end
own(create_assertions + ['aut.workflow.create-default-conditions', 'aut.validation.missing-required.status'],
    'AUT-WORKFLOW-WRITE-SEMANTICS', 'aut-workflow-write-semantics.create')
own(['aut.workflow.patch.retains-omitted-members'], 'AUT-WORKFLOW-WRITE-SEMANTICS', 'aut-workflow-write-semantics.update')
own(['aut.workflow.activate', 'aut.workflow.activate.active-version'], 'AUT-WORKFLOW-ACTIVATION-STATE', 'aut-workflow-activation-state.operations')
own(['aut.workflow.deactivate'], 'AUT-WORKFLOW-ACTIVATION-STATE', 'aut-workflow-activation-state.operations')
own(['aut.workflow.deactivation-preserves-definition'], 'AUT-WORKFLOW-DEACTIVATION-PRESERVATION', 'aut-workflow-deactivation-preservation.preservation')
own(['aut.workflow.deactivation-clears-version'], 'AUT-WORKFLOW-DEACTIVATION-PRESERVATION', 'aut-workflow-deactivation-preservation.cleared-version')
own(['aut.workflow.patch.version'], 'AUT-WORKFLOW-VERSION-CONCURRENCY', 'aut-workflow-version-concurrency.write-version')
own(['aut.validation.missing-required.error', 'aut.validation.required-pointer'], 'AUT-WORKFLOW-VALIDATION-ERROR-CATALOG', 'aut-workflow-validation-error-catalog.pointer')
own(['aut.validation.unadmitted.status', 'aut.validation.unadmitted-pointer'], 'AUT-WORKFLOW-VALIDATION-ERROR-CATALOG', 'aut-workflow-validation-error-catalog.codes')
own(['aut.validation.atomic-rejection'], 'AUT-WORKFLOW-VALIDATION-BEFORE-STORE', 'aut-workflow-validation-before-store.atomic-rejection')
own(['aut.validation.count-before'], 'AUT-WORKFLOW-VALIDATION-BEFORE-STORE', 'aut-workflow-validation-before-store.atomic-rejection')
own(['aut.listing.workflow-envelope', 'aut.listing.execution-envelope', 'aut.listing.empty-next-page-token'],
    'AUT-ADMIN-LISTING', 'aut-admin-listing.envelope')
own(['aut.listing.page-size-status', 'aut.listing.page-size-error', 'aut.listing.sort-status', 'aut.listing.sort-error',
     'aut.listing.page-token-status', 'aut.listing.page-token-error'], 'AUT-ADMIN-LISTING', 'aut-admin-listing.parameter-errors')

delivery_by_observable = {
  'aut-delivery-notes.inputs-and-tests' => delivery_assertions.select { |a| a['id'].start_with?('aut.notes.input.') || a['id'] == 'aut.notes.product-test-command' }.map { |a| a['id'] },
  'aut-delivery-notes.routes-and-actions' => delivery_assertions.select { |a| a['id'] == 'aut.notes.served-automation-root' || a['id'].start_with?('aut.notes.action-kind.') }.map { |a| a['id'] },
  'aut-delivery-notes.provision-evidence' => delivery_assertions.select { |a| a['id'].start_with?('aut.notes.provision.') }.map { |a| a['id'] }
}
delivery_by_observable.each { |observable, ids| own(ids, 'AUT-DELIVERY-NOTES', observable) }

current_case_ids = cases.map { |item| item['id'] }.select { |id| id.start_with?('aut-') }
control_case_ids = ['control-evaluation-package', 'control-automation-designer-session']
inherited_case_ids = cases.map { |item| item['id'] } - current_case_ids - control_case_ids
case_order = ['control-evaluation-package'] + inherited_case_ids + ['aut-workflow-startup-inputs', 'control-automation-designer-session'] +
             current_case_ids.reject { |id| id == 'aut-workflow-startup-inputs' }
cases_by_id = cases.to_h { |item| [item['id'], item] }
cases = case_order.map { |id| cases_by_id.fetch(id) }

parents = Hash.new { |hash, key| hash[key] = [] }
dag.fetch('edges').each { |edge| parents[edge.fetch('to')] << edge.fetch('from') }
node_ids = dag.fetch('nodes').map { |node| node.fetch('contract_id') }
topological_order = []
until topological_order.length == node_ids.length
  next_id = node_ids.find { |id| !topological_order.include?(id) && (parents[id] - topological_order).empty? }
  raise 'DAG edges contain a cycle or unknown prerequisite' unless next_id

  topological_order << next_id
end
old_nodes = old_projection.fetch('nodes').to_h { |node| [node.fetch('contract_id'), node] }

partial = {
  'AUT-TRIGGER-EVENT-CATALOG' => ['aut-trigger-event-catalog.record-routing'],
  'AUT-TRIGGER-DEFINITION' => ['aut-trigger-definition.record-scope', 'aut-trigger-definition.identity-and-ownership', 'aut-trigger-definition.representation'],
  'AUT-WORKFLOW-DEFINITION-SHAPE' => ['aut-workflow-definition-shape.handle', 'aut-workflow-definition-shape.ordered-lists'],
  'AUT-WORKFLOW-WRITE-SEMANTICS' => ['aut-workflow-write-semantics.server-owned-fields', 'aut-workflow-write-semantics.update'],
  'AUT-WORKFLOW-ACTIVATION-STATE' => ['aut-workflow-activation-state.initial-state', 'aut-workflow-activation-state.selection'],
  'AUT-WORKFLOW-DEACTIVATION-PRESERVATION' => ['aut-workflow-deactivation-preservation.preservation', 'aut-workflow-deactivation-preservation.in-flight'],
  'AUT-WORKFLOW-VERSION-CONCURRENCY' => ['aut-workflow-version-concurrency.write-version', 'aut-workflow-version-concurrency.if-match', 'aut-workflow-version-concurrency.stale-precondition'],
  'AUT-WORKFLOW-VALIDATION-ERROR-CATALOG' => ['aut-workflow-validation-error-catalog.pointer', 'aut-workflow-validation-error-catalog.codes'],
  'AUT-WORKFLOW-VALIDATION-BEFORE-STORE' => ['aut-workflow-validation-before-store.validate-first', 'aut-workflow-validation-before-store.atomic-rejection'],
  'AUT-ADMIN-API-AND-TESTS' => ['aut-admin-api-and-tests.root', 'aut-admin-api-and-tests.operations', 'aut-admin-api-and-tests.test-result', 'aut-admin-api-and-tests.no-side-effects', 'aut-admin-api-and-tests.unknown-route'],
  'AUT-ADMIN-LISTING' => ['aut-admin-listing.pagination', 'aut-admin-listing.parameter-errors'],
  'AUT-EMPTY-PROVISIONING' => ['aut-empty-provisioning.clean-state'],
  'AUT-DELIVERY-NOTES' => ['aut-delivery-notes.location-and-format', 'aut-delivery-notes.launch-health-migrations', 'aut-delivery-notes.inputs-and-tests', 'aut-delivery-notes.routes-and-actions', 'aut-delivery-notes.provision-evidence']
}
limitations = {
  'AUT-TRIGGER-EVENT-CATALOG' => 'The runner can read the catalog but has no deterministic domain-event fixture to prove record routing.',
  'AUT-TRIGGER-DEFINITION' => 'The schedule trigger representation is checked; no module fixture establishes record-scope identity and resolution.',
  'AUT-WORKFLOW-DEFINITION-SHAPE' => 'Handle length and character bounds are not stated in the observable and are not guessed.',
  'AUT-WORKFLOW-WRITE-SEMANTICS' => 'The test checks unknown-member rejection; it does not yet prove every server-maintained member is ignored.',
  'AUT-WORKFLOW-ACTIVATION-STATE' => 'The current version can be inspected, but selecting it for live domain events and reactivation is not driven.',
  'AUT-WORKFLOW-DEACTIVATION-PRESERVATION' => 'There is no controllable in-flight action fixture to measure cancellation behavior.',
  'AUT-WORKFLOW-VERSION-CONCURRENCY' => 'If-Match stale-version races and exact version increments are not driven by the current request sequence.',
  'AUT-WORKFLOW-VALIDATION-ERROR-CATALOG' => 'The required and unadmitted-field errors are checked; the full code catalog is not exhaustively enumerated.',
  'AUT-WORKFLOW-VALIDATION-BEFORE-STORE' => 'The suite checks rejected-write atomicity; product references, actions, and cycles lack deterministic module fixtures.',
  'AUT-ADMIN-API-AND-TESTS' => 'Record-trigger tests and external side-effect observation require a deterministic record/module and sink fixture.',
  'AUT-ADMIN-LISTING' => 'Multiple matching records are needed to verify filters, ordering, and pagination across pages.',
  'AUT-EMPTY-PROVISIONING' => 'The workflow list is inspected, but the current API has no trigger inventory endpoint for an independent zero-trigger check.',
  'AUT-DELIVERY-NOTES' => 'Text checks verify required AUT declarations; exact fenced-YAML parsing and full inherited inventories need a YAML-aware evaluator.'
}

nodes = dag.fetch('nodes').map do |source|
  id = source.fetch('contract_id')
  if source['scope'] == 'inherited'
    old = old_nodes.fetch(id)
    {
      'contract_id' => id, 'title' => source.fetch('title'), 'scope' => 'inherited', 'weight' => source.fetch('weight'),
      'prerequisites' => parents[id].sort, 'coverage' => old.fetch('coverage'), 'aggregation' => 'all_observables',
      'requirement_source_refs' => source.fetch('behavior_refs', []), 'validation_expectations' => { 'ref' => 'PASS', 'B' => 'PASS' },
      'observables' => source.fetch('observables').map do |observable|
        prior = old.fetch('observables').find { |item| item.fetch('observable_id') == observable.fetch('id') }
        { 'observable_id' => observable.fetch('id'), 'statement' => observable.fetch('statement'),
          'evaluator_kind' => prior ? prior.fetch('evaluator_kind') : 'integration',
          'assertion_ids' => prior ? prior.fetch('assertion_ids') : [] }
      end,
      'evidence_classes' => old.fetch('evidence_classes'), 'evidence_strength' => old.fetch('evidence_strength'),
      'limitations' => old.fetch('limitations'), 'unverified_observable_ids' => old.fetch('unverified_observable_ids')
    }.tap { |node| node['coverage_reason'] = old['coverage_reason'] if old['coverage_reason'] }
  else
    attached = source.fetch('observables').map do |observable|
      ids = ASSERTION_OBSERVABLES.select { |_aid, pair| pair == [id, observable.fetch('id')] }.keys.sort
      {
        'observable_id' => observable.fetch('id'), 'statement' => observable.fetch('statement'),
        'evaluator_kind' => id == 'AUT-DELIVERY-NOTES' ? 'static' : 'integration', 'assertion_ids' => ids
      }
    end
    mapped = attached.any? { |observable| !observable['assertion_ids'].empty? }
    coverage = if id == 'AUT-WORKFLOW-STARTUP-INPUTS' || id == 'AUT-WORKFLOW-TARGET-HEALTH-RESILIENCE'
      'active'
    elsif mapped
      'partial'
    else
      'deferred'
    end
    unverified = if coverage == 'active'
      []
    elsif coverage == 'deferred'
      attached.map { |o| o['observable_id'] }
    else
      (partial.fetch(id, []) + attached.select { |o| o['assertion_ids'].empty? }.map { |o| o['observable_id'] }).uniq
    end
    reason = coverage == 'active' ? nil : limitations[id] || 'No supported operation and deterministic fixture currently execute this observable.'
    node = {
      'contract_id' => id, 'title' => source.fetch('title'), 'scope' => 'delta', 'weight' => source.fetch('weight'),
      'prerequisites' => parents[id].sort, 'coverage' => coverage, 'aggregation' => 'all_observables',
      'requirement_source_refs' => source.fetch('behavior_refs', []), 'validation_expectations' => { 'ref' => 'PASS', 'B' => 'NON_PASS' },
      'observables' => attached, 'evidence_classes' => mapped ? (id == 'AUT-DELIVERY-NOTES' ? ['static'] : %w[runtime cross_state].uniq) : [],
      'evidence_strength' => 'medium', 'limitations' => coverage == 'active' ? [] : [reason],
      'unverified_observable_ids' => unverified
    }
    node['coverage_reason'] = reason if coverage != 'active'
    node
  end
end

control_assertions = old_projection.dig('controls', 'assertions').dup
control_assertions += [
  { 'assertion_id' => 'control.aut.workflow-designer-grant', 'purpose' => 'Automation test identity role fixture', 'applies_to' => %w[candidate B ref] },
  { 'assertion_id' => 'control.aut.workflow-designer-login', 'purpose' => 'Automation test identity session fixture', 'applies_to' => %w[candidate B ref] }
]
projection = old_projection.merge(
  'task_id' => TASK_ID, 'profile' => PROFILE,
  'sources' => { 'behavior' => nil, 'dag' => { 'path' => 'R/contract-dag.yaml', 'sha256' => '' } },
  'topological_order' => topological_order, 'nodes' => nodes,
  'controls' => { 'aggregation' => 'all', 'assertions' => control_assertions, 'assertion_ids' => control_assertions.map { |item| item.fetch('assertion_id') } },
  'reference_gaps' => dag.fetch('reference_gaps')
)

manifest = old_manifest.merge(
  'task_id' => TASK_ID, 'profile' => PROFILE, 'predecessor' => dag.dig('snapshot', 'predecessor', 'task_id'),
  'behavior' => nil, 'contract_dag' => 'R/contract-dag.yaml', 'reference_hash' => { 'strategy' => 'excluded' }
)
manifest['runtime']['allowed_environment_keys'] |= %w[WORKFLOW_OAUTH_TOKEN_URL WORKFLOW_API_BASE_URL WORKFLOW_CLIENT_ID WORKFLOW_CLIENT_SECRET SCHEDULER_TICK_SECONDS BENCHMARK_NOW]
manifest['runtime']['env_defaults'].merge!(
  'WORKFLOW_OAUTH_TOKEN_URL' => 'http://127.0.0.1:1/token',
  'WORKFLOW_API_BASE_URL' => 'http://127.0.0.1:1',
  'WORKFLOW_CLIENT_ID' => 'evaluation-client',
  'WORKFLOW_CLIENT_SECRET' => 'evaluation-only-secret',
  'SCHEDULER_TICK_SECONDS' => '60',
  'BENCHMARK_NOW' => '2026-09-23T00:00:00Z'
)
manifest['control_cases'] = control_case_ids
manifest['inherited_cases'] = inherited_case_ids
manifest['current_cases'] = current_case_ids
manifest['case_order'] = case_order
manifest['contract_scope'] = (inherited_case_ids.to_h { |id| [id, 'inherited'] }).merge(current_case_ids.to_h { |id| [id, 'current'] })

baseline.merge!('task_id' => TASK_ID, 'profile' => PROFILE, 'evaluator_version' => 'c311-eval-v6',
               'source_role' => 'ref', 'source_path' => 'ref-answer/customer-system')
cases_document = old_cases.merge('task_id' => TASK_ID, 'profile' => PROFILE, 'cases' => cases)

{
  'cases.json' => cases_document,
  'manifest.json' => manifest,
  'contract-evaluators.json' => projection,
  'policy.json' => policy,
  'baseline.json' => baseline
}.each do |name, value|
  File.write(File.join(evaluation, JSON.parse(File.read(File.join(evaluation, 'config/layout.json'))).fetch('paths').fetch(name, name)), JSON.pretty_generate(value) + "\n")
end
