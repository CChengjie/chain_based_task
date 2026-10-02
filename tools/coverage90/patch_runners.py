#!/usr/bin/env python3
"""Install common bounded HTTP/fixture mechanics in the existing single entrypoints."""
import re, shutil
from startup_variant_patch import patch_startup_variants
from diagnostic_selection_patch import patch_diagnostic_selection
from runtime_observation_patch import patch_runtime_observation
from diagnostic_aggregation_patch import patch_runner as patch_diagnostic_aggregation
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from evaluation_layout import path as evaluation_path, relative as evaluation_relative
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[1]
es=[ROOT/'compressed-chains'/t/'evaluation' for t in ['03_DATA-CUMULATIVE','04_CMP-CUMULATIVE','05_AUT-CUMULATIVE']]
data=(es[0]/'run.sh').read_text();aut=(es[2]/'run.sh').read_text()
def get(text,name):
    match=re.search(r'^  '+name+r'\(\) \{\n.*?^  \}',text,re.M|re.S)
    assert match,name
    return match.group()
def put(text,name,body):
    if re.search(r'^  '+name+r'\(\)',text,re.M): return re.sub(r'^  '+name+r'\(\) \{\n.*?^  \}',lambda _:body,text,count=1,flags=re.M|re.S)
    return text.replace('  run_case() {',body+'\n\n  run_case() {',1)
http=get(data,'http_request')
if 'poll-predicate-bindings.json' not in http:
    http=http.replace('    last_poll_elapsed=0','''    local poll_bindings="$work_dir/poll-predicate-bindings.json"
    printf '%s\\n' '{}' > "$poll_bindings"
    if [[ "$poll_predicate" == *'{{'* ]]; then
      poll_predicate="$(python3 "$EVAL_ROOT/runtime/predicate_adapter.py" --predicate "$poll_predicate" --saved-dir "$work_dir" --generated "$work_dir/generated-predicate-values.json" --bindings-file "$poll_bindings" 2> "$work_dir/poll-adapter.err")" || { last_error="blocked_by_fixture: poll saved observation unavailable"; return 1; }
    fi
    last_poll_elapsed=0''',1)
    http=http.replace('jq -e "$poll_predicate"','jq -e --slurpfile bindings "$poll_bindings" "$poll_predicate"')
if 'body_from_saved' not in http:
    http=http.replace('    body="$(jq -r \'.request.body // empty\' <<< "$step")"','''    body="$(jq -r '.request.body // empty' <<< "$step")"
    local body_saved_key
    body_saved_key="$(jq -r '.request.body_from_saved // empty' <<< "$step")"
    if [[ -n "$body_saved_key" ]]; then
      [[ "$body_saved_key" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]] || { last_error="invalid saved body key"; return 1; }
      [[ -s "$work_dir/save-$body_saved_key" ]] && jq -e 'type=="object" or type=="array"' "$work_dir/save-$body_saved_key" >/dev/null || { last_error="blocked_by_fixture: saved JSON body unavailable"; return 1; }
      body_file="$work_dir/save-$body_saved_key"
      body=
    fi''',1)
if 'fixture_payload.py' not in http:
    http=http.replace('    local step="$1" cookie_jar cookie_file','    local step="$1" cookie_jar cookie_file body_file=')
    http=http.replace('    [[ -n "$body" ]] && body="$(expand_runtime_value "$body")"', '''    if [[ "$body" == *'{{fixture.base64_over_attachment_limit}}'* ]]; then
      body_file="$work_dir/attachment-oversize-$sequence.json"
      printf '%s' "$body" > "$work_dir/attachment-template.json"
      python3 "$EVAL_ROOT/runtime/fixture_payload.py" --template "$work_dir/attachment-template.json" --output "$body_file" --limit "${ATTACHMENT_MAX_BYTES:-26214400}" || { last_error="blocked_by_fixture: attachment payload generation failed"; return 1; }
      body=
    fi
    [[ -n "$body" ]] && body="$(expand_runtime_value "$body")"''',1)
    http=http.replace('    [[ -n "$body" ]] && set -- "$@" --header \'Content-Type: application/json\' --data "$body"','''    if [[ -n "$body_file" ]]; then set -- "$@" --header 'Content-Type: application/json' --data-binary "@$body_file"; fi
    [[ -n "$body" ]] && set -- "$@" --header 'Content-Type: application/json' --data "$body"''',1)
if 'token_variant' not in http:
    http=http.replace('      token_file="${EVAL_RECORDS_OFFICE_TOKEN_FILE:-}"','''      local token_variant token_env
      token_variant="$(jq -r '.request.token_variant // "valid"' <<< "$step")"
      case "$token_variant" in
        valid) token_env=EVAL_RECORDS_OFFICE_TOKEN_FILE ;;
        expired|wrong_audience|missing_scope|wrong_issuer|invalid_signature|unknown_client) token_env="EVAL_RECORDS_OFFICE_TOKEN_$(printf '%s' "$token_variant" | tr '[:lower:]' '[:upper:]')_FILE" ;;
        *) last_error="invalid bearer fixture variant"; return 1 ;;
      esac
      token_file="$(printenv "$token_env" 2>/dev/null || true)"''')
if 'unsupported fixture origin' not in http: http=http.replace('    url="http://127.0.0.1:$port$path"','''    case "$(jq -r '.request.fixture // "candidate"' <<< "$step")" in
      candidate) url="http://127.0.0.1:$port$path" ;;
      workflow) [[ -n "${workflow_fixture_port:-}" ]] || { last_error="blocked_by_fixture: workflow observer unavailable"; return 1; }; url="http://127.0.0.1:$workflow_fixture_port$path" ;;
      *) last_error="unsupported fixture origin"; return 1 ;;
    esac''')
readiness=get(aut,'request_fixture_ready')
readiness=readiness.replace("'.required_captures[]?'", "'[(.required_captures[]?), (..|strings|scan(\"\\\\{\\\\{saved\\\\.([A-Za-z0-9_-]+)\\\\}\\\\}\")|.[0])] | unique[]'")
wrapper=get(aut,'run_request_step')
if 'state-predicate-bindings.json' not in wrapper:
    wrapper=wrapper.replace('      if [[ -n "$state_predicate"','''      local state_bindings="$work_dir/state-predicate-bindings.json"
      printf '%s\\n' '{}' > "$state_bindings"
      if [[ "$state_predicate" == *'{{'* ]]; then
        state_predicate="$(python3 "$EVAL_ROOT/runtime/predicate_adapter.py" --predicate "$state_predicate" --saved-dir "$work_dir" --generated "$work_dir/generated-predicate-values.json" --bindings-file "$state_bindings" 2> "$work_dir/state-adapter.err")" || { record_unrun_request "$step" "BLOCKED_BY_FIXTURE: terminal-state saved observation unavailable"; return 0; }
      fi
      if [[ -n "$state_predicate"''',1)
    wrapper=wrapper.replace('jq -e "$state_predicate"','jq -e --slurpfile bindings "$state_bindings" "$state_predicate"')
if '      poll_predicate=' in wrapper:
    start=wrapper.index('      poll_predicate=');end=wrapper.index('      state_predicate=',start)
    wrapper=wrapper[:start]+'      http_request "$step" || true\n'+wrapper[end:]
if 'blocked_by_fixture' not in wrapper:
    wrapper=wrapper.replace('      state_predicate=', '''      if [[ "${last_error:-}" == blocked_by_fixture:* ]]; then
        record_unrun_request "$step" "$last_error"
        return 0
      fi
      state_predicate=''',1)
request_validator=re.search(r'    def request:\n.*?(?=    def common_step:)',data,re.S).group()
if '.request.body_from_saved' not in request_validator:request_validator=request_validator.replace('    def request:\n','    def request:\n      (if .request.body_from_saved then (.request.body_from_saved|type=="string" and test("^[A-Za-z0-9][A-Za-z0-9_-]*$")) and (.request.body==null) and (.request.body_fixture==null) else true end) and\n',1)
request_validator=request_validator.replace('(.assertions|type=="array" and length>0 and all(.[];assertion));','(.assertions|type=="array" and all(.[];assertion)) and ((.assertions|length)>0 or (.captures//[]|length)>0);')
if '.request.fixture' not in request_validator:request_validator=request_validator.replace('    def request:\n','    def request:\n      ((.request.fixture // "candidate")|IN("candidate","workflow")) and\n',1)
if '.request.token_variant' not in request_validator:request_validator=request_validator.replace('    def request:\n','    def request:\n      ((.request.token_variant // "valid")|IN("valid","expired","wrong_audience","missing_scope","wrong_issuer","invalid_signature","unknown_client")) and\n',1)
entry=get(data,'run_entrypoint')
if 'candidate_cli' not in entry:
    entry=entry.replace('    entrypoint_cmd+=("$service")','''    if [[ "$(jq -r '.op' <<< "$step")" == candidate_cli ]]; then
      local cli_file cli_target cli_content
      while IFS=$'\\t' read -r cli_target cli_content; do
        [[ "$cli_target" =~ ^/tmp/cov90-[a-z0-9-]+\\.json$ ]] || return 1
        cli_file="$work_dir/$(basename "$cli_target")"
        printf '%s' "$cli_content" | base64 --decode > "$cli_file" || return 1
        entrypoint_cmd+=(--volume "$cli_file:$cli_target:ro")
      done < <(jq -r '.files // {} | to_entries[] | [.key,(.value|@base64)] | @tsv' <<< "$step")
    fi
    entrypoint_cmd+=("$service")''',1)
    entry=entry.replace('    last_status="$rc"','''    last_process_exit_code="$rc"
    last_process_state=exited
    [[ "$timed_out" != true ]] || last_process_state=timeout
    last_process_elapsed=$((SECONDS - timeout_deadline + entrypoint_timeout))
    last_status="$rc"''',1)
    entry=entry.replace('    last_response_file="$output_file"','''    last_process_stdout_file="$output_file"
    last_process_stderr_file="$work_dir/entrypoint-$sequence.err"
    last_response_file="$output_file"''',1)
prepare='''  # Deployment resources belong exclusively to this run.
  compose_run config --format json > "$work_dir/coverage90-original-compose.json" || { note_failure 3 runtime.compose "cannot resolve deployment"; exit 20; }
  python3 "$EVAL_ROOT/runtime/prepare_compose.py" "$work_dir/coverage90-original-compose.json" "$work_dir/coverage90-compose.json" "$project" '''
for e in es:
    text=patch_diagnostic_selection(patch_startup_variants(patch_runtime_observation((evaluation_path(e, 'run.sh')).read_text(), data), fixture=e==es[2]))
    # The current FND shutdown observer sends only TERM, measures actual HTTP
    # rejection and process exit, and never hides a forced stop in its window.
    service_control=get((ROOT/'compressed-chains/01_FND-CUMULATIVE/evaluation/run.sh').read_text(),'run_service_control')
    service_control=service_control.replace('      last_error=\n    fi\n    last_status="$rc"', '      [[ "$signal_sent" != true ]] || last_error=\n    elif [[ "$rc" -eq 0 ]]; then\n      last_error=\n    fi\n    last_status="$rc"',1)
    text=put(text,'run_service_control',service_control)
    # Older snapshots contain several validator versions. Patch the v5/v6
    # path explicitly; changing only the first legacy match misses CMP.
    vstart=text.index('validate_config_v5() {');vend=text.index('\nredact() {',vstart)
    validator=text[vstart:vend]
    if 'elif $op=="python_case"' not in validator:
        validator=validator.replace('      elif $op=="static"','      elif $op=="python_case" then (.case_id|type=="string" and test("^SYS-[A-Z0-9-]+$")) and common_step\n      elif $op=="static"',1)
    if 'elif $op=="candidate_cli"' not in validator:
        validator=validator.replace('      elif $op=="static"','      elif $op=="candidate_cli" then common_step and (.args|type=="array" and length==2 and all(.[];type=="string" and (contains("\\u0000")|not)) and (.[0]|IN("export","import"))) and ((.files//{})|type=="object" and all(to_entries[];(.key|test("^/tmp/cov90-[a-z0-9-]+\\\\.json$")) and (.value|type=="string")))\n      elif $op=="static"',1)
    if 'elif $op=="database_snapshot"' not in validator:
        validator=validator.replace('      elif $op=="static"','      elif $op=="database_snapshot" then common_step and ((.service//"postgresql") as $service | ($manifest[0].runtime.database_service_names|index($service))!=null)\n      elif $op=="static"',1)
    text=text[:vstart]+validator+text[vend:]
    for function in ['database_snapshot_psql','database_snapshot_verify_password','run_database_snapshot']:
        text=put(text,function,get(data,function))
    if '        database_snapshot)' not in text:
        text=text.replace('        database_target)\n','''        database_snapshot)
          sequence=$((sequence+1))
          run_database_snapshot "$step" || { last_error="database measurement could not be collected"; }
          while IFS= read -r assertion; do assert_one "$assertion" "$stage"; done < <(jq -c '.assertions[]?' <<< "$step")
          ;;
        database_target)
''',1)
    if e==es[0]:
        text=text.replace('select(.assertion_id==$aid and .applicable==true)','select(.assertion_id==$aid)')
        text=text.replace('or any($checks[];.status=="BLOCKED")','or any($checks[];.status=="BLOCKED" or .status=="SKIPPED")')
    if 'benchmark_clock_origin=' not in text:
        marker='  export APP_BASE_URL="${APP_BASE_URL:-http://127.0.0.1:$port}"'
        text=text.replace(marker,marker+'''\n  benchmark_clock_origin="$(python3 -c 'import time; print(time.monotonic())')"
  initial_benchmark_now="${BENCHMARK_NOW:-}"''',1)
        advance='''  advance_benchmark_clock() {
    [[ "$TASK_ID" == 05_AUT-CUMULATIVE ]] || return 0
    python3 "$EVAL_ROOT/runtime/compose_clock.py" --project "$project" --file "$compose_file" --app "$app_service" --benchmark-base "$initial_benchmark_now" --started-at-monotonic "$benchmark_clock_origin" --owned-root "$work_dir" --advance-only >> "$evidence_dir/business-clock-observations.jsonl" || { note_failure 3 fixture.clock "cannot advance owned business clock"; return 1; }
  }'''
        text=put(text,'advance_benchmark_clock',advance)
        for func in ['restart_service','ensure_app_ready']:
            body=get(text,func)
            body=body.replace('    compose_run up --detach --force-recreate --no-deps "$app_service"','    advance_benchmark_clock || return 1\n    compose_run up --detach --force-recreate --no-deps "$app_service"',1)
            text=put(text,func,body)
        marker='          if ! python3 "$EVAL_ROOT/runtime/foundation/sys_case_adapter.py"'
        text=text.replace(marker,'''          if [[ "$TASK_ID" == 05_AUT-CUMULATIVE ]]; then
            jq --arg helper "$EVAL_ROOT/runtime/compose_clock.py" --arg project "$project" --arg file "$compose_file" --arg app "$app_service" --arg base "$initial_benchmark_now" --arg started "$benchmark_clock_origin" --arg owned "$work_dir" '.compose=["python3",$helper,"--project",$project,"--file",$file,"--app",$app,"--benchmark-base",$base,"--started-at-monotonic",$started,"--owned-root",$owned,"--"]' "$work_dir/foundation-context.json" > "$work_dir/foundation-context.tmp"
            mv "$work_dir/foundation-context.tmp" "$work_dir/foundation-context.json"
          fi
'''+marker,1)
    if 'generated-predicate-values.json' not in text:
        if '  generated_build_version="$BUILD_VERSION"' not in text:
            text=text.replace('  export APP_BASE_URL="${APP_BASE_URL:-http://127.0.0.1:$port}"','  export APP_BASE_URL="${APP_BASE_URL:-http://127.0.0.1:$port}"\n  generated_build_version="$BUILD_VERSION"',1)
        text=text.replace('  export HTTP_METRICS_PASSWORD="${HTTP_METRICS_PASSWORD:-$generated_metrics_password}"','''  export HTTP_METRICS_PASSWORD="${HTTP_METRICS_PASSWORD:-$generated_metrics_password}"
  jq -n --arg app_base_url "$APP_BASE_URL" --arg database_password "$generated_database_password" --arg database_url "$generated_database_url" --arg metrics_username "$generated_metrics_username" --arg metrics_password "$generated_metrics_password" --arg build_version "$generated_build_version" '{app_base_url:$app_base_url,database_password:$database_password,database_url:$database_url,metrics_username:$metrics_username,metrics_password:$metrics_password,build_version:$build_version}' > "$work_dir/generated-predicate-values.json"''',1)
        original=get(text,'assert_json')
        original=original.replace('    if [[ -n "$last_error" ]]; then','''    local predicate_bindings="$work_dir/assertion-predicate-$sequence-bindings.json"
    printf '%s\\n' '{}' > "$predicate_bindings"
    if [[ "$predicate" == *'{{'* ]]; then
      if ! predicate="$(python3 "$EVAL_ROOT/runtime/predicate_adapter.py" --predicate "$predicate" --saved-dir "$work_dir" --generated "$work_dir/generated-predicate-values.json" --bindings-file "$predicate_bindings" 2> "$work_dir/predicate-adapter.err")"; then
        record "$id" SKIPPED "$stage" "required typed observation" "unavailable" "BLOCKED_BY_FIXTURE: predicate saved observation unavailable or unsupported" false
        return 0
      fi
    fi
    if [[ -n "$last_error" ]]; then''',1)
        original=original.replace('elif jq -e "$predicate"','elif jq -e --slurpfile bindings "$predicate_bindings" "$predicate"')
        text=put(text,'assert_json',original)
    text=text.replace('literal) jq -c \'.value\' <<< "$ref" ;;','literal) jq -c --arg origin "$APP_BASE_URL" \'.value | walk(if type=="string" then split("{{generated.app_base_url}}")|join($origin) else . end)\' <<< "$ref" ;;')
    if 'app_base_url) replacement=' not in text:
        text=text.replace('        *) return 1 ;;\n      esac\n      placeholder="{{generated.$key}}"','        app_base_url) replacement="$APP_BASE_URL" ;;\n        build_version) replacement="$generated_build_version" ;;\n        *) return 1 ;;\n      esac\n      placeholder="{{generated.$key}}"',1)
        if 'app_base_url) replacement=' not in text:text=text.replace('        build_version) replacement=', '        app_base_url) replacement="$APP_BASE_URL" ;;\n        build_version) replacement=',1)
        text=text.replace('generated.build_version)', 'generated.build_version|generated.app_base_url)')
        text=text.replace('generated.metrics_password)', 'generated.metrics_password|generated.build_version|generated.app_base_url)')
        text=text.replace('metrics_username|metrics_password))','metrics_username|metrics_password|build_version|app_base_url))')
    text=text.replace('metrics_password|build_version))','metrics_password|build_version|app_base_url))')
    text=text.replace('generated.build_version|generated.app_base_url)', 'generated.build_version|generated.app_base_url|fixture.base64_over_attachment_limit)')
    text=text.replace('build_version|app_base_url))','build_version|app_base_url)|fixture\\\\.base64_over_attachment_limit))')
    text=text.replace('$EVAL_ROOT/sys_case_adapter.py','$EVAL_ROOT/runtime/foundation/sys_case_adapter.py')
    text=text.replace('"$current_case" == data-expanded-docs-*','( "$current_case" == data-expanded-docs-* || "$current_case" == cov90-data-docs-* )')
    if 'Documentation format is open' not in text:
        text=text.replace('    assertion_source_kind="$(jq -r \'.source.kind // empty\' <<< "$assertion")"','''    assertion_source_kind="$(jq -r '.source.kind // empty' <<< "$assertion")"
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi''',1)
    text=text.replace('      last_response_file="${last_process_stderr_file:-/dev/null}"','      last_error=\n      last_response_file="${last_process_stderr_file:-/dev/null}"').replace('      last_response_file="${last_process_stdout_file:-/dev/null}"','      last_error=\n      last_response_file="${last_process_stdout_file:-/dev/null}"')
    if 'python_case)' not in text:
        text=text.replace('      elif $op=="static" then common_step','''      elif $op=="python_case" then (.case_id|type=="string" and test("^SYS-[A-Z0-9-]+$")) and common_step
      elif $op=="static" then common_step''',1)
        branch='''        python_case)
          sequence=$((sequence+1))
          last_response_file="$work_dir/python-case-$sequence.json"
          last_request_file="$requests_dir/python-case-$sequence.json"
          jq -n --arg candidate "$candidate_physical" --arg project "$project" --arg compose "$compose_file" '{candidate:$candidate,compose:["docker","compose","--project-name",$project,"--file",$compose],network:($project+"-default"),env:env}' > "$work_dir/foundation-context.json"
          if ! python3 "$EVAL_ROOT/sys_case_adapter.py" --case-id "$(jq -r '.case_id' <<< "$step")" --base-url "http://127.0.0.1:$port" --context-json "$work_dir/foundation-context.json" > "$last_response_file" 2> "$work_dir/python-case-$sequence.err"; then
            printf '%s\\n' '{"status":"error","detail":"SYS adapter rejected case or failed; see redacted stderr receipt"}' > "$last_response_file"
          fi
          last_body="$(cat "$last_response_file")";last_status=200;last_error=
          redact_json < "$last_response_file" > "$last_request_file"
          redact < "$work_dir/python-case-$sequence.err" > "$requests_dir/python-case-$sequence.stderr"
          if [[ "$(jq -r '.status' "$last_response_file")" == blocked ]]; then
            record_unrun_request "$step" "$(jq -r '.detail' "$last_response_file")"
          else
            while IFS= read -r assertion; do assert_one "$assertion" "$stage"; done < <(jq -c '.assertions[]?' <<< "$step")
          fi
          ;;
'''
        text=text.replace('        static)\n',branch+'        static)\n',1)
    if 'assertion-contract-map.json' not in text:
        text=text.replace('  : > "$assertions_file"','''  jq 'reduce (.nodes[] as $node | $node.observables[] as $obs | $obs.assertion_ids[] | {id:.,contract_id:$node.contract_id,observable_id:$obs.observable_id}) as $x ({}; .[$x.id]={contract_id:$x.contract_id,observable_id:$x.observable_id})' "$CONTRACT_EVALUATORS_FILE" > "$work_dir/assertion-contract-map.json"
  : > "$assertions_file"''',1)
        start=text.index('    mapped_contract="$(jq -r --arg id "$id"');end=text.index('    jq -n -c --arg id "$id"',start)
        text=text[:start]+'''    IFS=$'\\t' read -r mapped_contract mapped_observable < <(jq -r --arg id "$id" '[.[$id].contract_id // "", .[$id].observable_id // ""] | @tsv' "$work_dir/assertion-contract-map.json")
'''+text[end:]
    for name in ['http_request','capture_value']:
        text=put(text,name,http if name=='http_request' else get(data,name))
    text=put(text,'run_entrypoint',entry)
    if 'elif $op=="candidate_cli"' not in text:
        text=text.replace('      elif $op=="static" then common_step','''      elif $op=="candidate_cli" then common_step and (.args|type=="array" and length==2 and all(.[];type=="string" and (contains("\\u0000")|not)) and (.[0]|IN("export","import"))) and ((.files//{})|type=="object" and all(to_entries[];(.key|test("^/tmp/cov90-[a-z0-9-]+\\\\.json$")) and (.value|type=="string")))
      elif $op=="static" then common_step''',1)
        text=text.replace('        entrypoint)\n','        entrypoint|candidate_cli)\n',1)
    if 'assertion_source_kind" == process_stderr' not in text:
        marker='    assertion_source_kind="$(jq -r \'.source.kind // empty\' <<< "$assertion")"'
        assert marker in text
        text=text.replace(marker,marker+'''
    if [[ "$assertion_source_kind" == process_stderr ]]; then
      last_response_file="${last_process_stderr_file:-/dev/null}"
      last_body="$(cat "$last_response_file")"
    elif [[ "$assertion_source_kind" == process_stdout ]]; then
      last_response_file="${last_process_stdout_file:-/dev/null}"
      last_body="$(cat "$last_response_file")"
    fi''',1)
    for name in ['request_fixture_ready','record_unrun_request']:
        text=put(text,name,readiness if name=='request_fixture_ready' else get(aut,name))
    text=put(text,'run_request_step',wrapper)
    if 'coverage90 fresh rate window' not in text:
        text=text.replace('    ensure_app_ready || true\n    while IFS= read -r step <&9; do','''    # coverage90 fresh rate window: only wait when a valid bearer fixture is supplied.
    rate_case_started=$SECONDS
    if [[ "$current_case" == cov90-data-client-rate-window && -r "${EVAL_RECORDS_OFFICE_TOKEN_FILE:-/missing}" ]]; then
      sleep 61
      rate_case_started=$SECONDS
    fi
    ensure_app_ready || true
    while IFS= read -r step <&9; do''',1)
        text=text.replace('    if request_fixture_ready "$step"; then','''    if [[ "$current_case" == cov90-data-client-rate-window && $((SECONDS - rate_case_started)) -ge 60 ]]; then
      record_unrun_request "$step" "BLOCKED_BY_OBSERVATION_BUDGET: serial evaluator could not finish requests inside the rate window; not a product SLA"
      return 0
    fi
    if request_fixture_ready "$step"; then''',1)
    text=re.sub(r'    def request:\n.*?(?=    def common_step:)',lambda _:request_validator,text,count=1,flags=re.S)
    # Compile bounded poll predicates alongside assertion predicates.
    text=text.replace('(.matcher?.predicate? // empty | . + "\\u0000")','(.matcher?.predicate? // empty, .poll_until?.predicate? // empty) | . + "\\u0000"')
    if e==es[0]:
        text=text.replace('''          http_request "$step" || true
          while IFS= read -r assertion <&8; do
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null''','''          run_request_step "$step"''',1)
        text=text.replace('''            http_request "$request_step" || true
            while IFS= read -r assertion <&8; do
              assert_one "$assertion" "$stage"
            done 8< <(jq -c '.assertions[]?' <<< "$request_step") </dev/null''','''            run_request_step "$request_step"''',1)
    if 'coverage90-original-compose.json' not in text:
        extra='--fixture "$EVAL_ROOT/runtime/workflow_target.py"' if e==es[2] else ''
        replacement=prepare+extra+''' || { note_failure 3 runtime.compose "cannot prepare owned deployment"; exit 20; }
  compose_file="$work_dir/coverage90-compose.json"
  workflow_fixture_port=
  compose_services() {'''
        text=text.replace('  compose_services() {',replacement,1)
        if e==es[2]:
            # Fixture port is allocated by Docker, preventing collisions.
            text=text.replace('  build_ok=true','''  workflow_fixture_port="$(compose_run port cov90-workflow-target 8090 | awk -F: '{print $NF}')"
  [[ "$workflow_fixture_port" =~ ^[0-9]+$ ]] || { note_failure 3 fixture.workflow "workflow fixture port unavailable"; exit 20; }
  build_ok=true''',1)
    # A source observation must never become the mutable deployment copy:
    # DATA's outage harness keeps the already prepared owned network names.
    text=text.replace('"$work_dir/compose-config.raw" > "$work_dir/runtime-compose.json"', '"$compose_file" > "$work_dir/runtime-compose.json"')
    # Bind helper content to every definition fingerprint.
    text=text.replace('runtime,health_path,readiness_path}', 'runtime,health_path,readiness_path,evaluator_artifacts_sha256}')
    marker='  return 0\n}\n\nredact() {'
    if 'coverage90 helper binding' not in text:
        check='''  # coverage90 helper binding: altered adapters invalidate saved evidence.
  while IFS=$'\\t' read -r artifact digest; do
    [[ "$artifact" != /* && "$artifact" != *..* && "$digest" == "$(file_hash "$EVAL_ROOT/$artifact")" ]] || return 1
  done < <(jq -r '.evaluator_artifacts_sha256 // {} | to_entries[] | [.key,.value] | @tsv' "$MANIFEST_FILE")
'''
        assert marker in text
        text=text.replace(marker,check+marker,1)
    (evaluation_path(e, 'run.sh')).write_text(patch_diagnostic_aggregation(text))
    for f in ['prepare_compose.py','compose_clock.py','fixture_payload.py','predicate_adapter.py']:shutil.copy2(BASE/f,evaluation_path(e, f))
    for f in ['sink-signature.rb','docs-observation.rb']:
        if e!=es[0]:shutil.copy2(evaluation_path(es[0], f),evaluation_path(e, f))
    for f in ['refresh-bindings.py','refresh_definition_bindings.py','refresh_expectations.py']:
        if not (evaluation_path(e, f)).exists():continue
        s=(evaluation_path(e, f)).read_text().replace("'health_path','readiness_path']","'health_path','readiness_path','evaluator_artifacts_sha256']").replace('runtime,health_path,readiness_path}', 'runtime,health_path,readiness_path,evaluator_artifacts_sha256}')
        # AUT's helper binding must preserve adapter entries added by integration.
        s=s.replace("m['evaluator_artifacts_sha256']={'parse_delivery_notes.rb':sha((p/'parse_delivery_notes.rb').read_bytes())}","m.setdefault('evaluator_artifacts_sha256',{})['parse_delivery_notes.rb']=sha((p/'parse_delivery_notes.rb').read_bytes())")
        (evaluation_path(e, f)).write_text(s)
print('Bounded HTTP, cookie jars, fixed fixture origin and owned networks installed.')
