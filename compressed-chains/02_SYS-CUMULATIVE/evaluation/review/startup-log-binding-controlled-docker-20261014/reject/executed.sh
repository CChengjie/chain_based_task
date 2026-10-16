work_dir=/var/folders/82/kg9nhvp106g7t46p9nb9pj9c0000gn/T/sys-startup-output-smoke-m_ommvq8
requests_dir=/var/folders/82/kg9nhvp106g7t46p9nb9pj9c0000gn/T/sys-startup-output-smoke-m_ommvq8
project=c311-eval-output-smoke-e743a1d5bb
sequence=1
app_service=application
MANIFEST_FILE=/var/folders/82/kg9nhvp106g7t46p9nb9pj9c0000gn/T/sys-startup-output-smoke-m_ommvq8/manifest.json
compose_file=/var/folders/82/kg9nhvp106g7t46p9nb9pj9c0000gn/T/sys-startup-output-smoke-m_ommvq8/compose.json
runtime_source_compose_file=/var/folders/82/kg9nhvp106g7t46p9nb9pj9c0000gn/T/sys-startup-output-smoke-m_ommvq8/compose.json
runtime_mode=compose
port=62155
cleanup_status=0
failure_priority=0
first_failure=''
first_failure_reason=''
current_case=synthetic-reject
current_contract=invariant
last_process_elapsed=''
last_error=''

expand_runtime_value() { printf '%s' "$1"; }
compose_run() { :; }
redact() { cat; }
register_product_output() { :; }
note_failure() { (( $1 > failure_priority )) && failure_priority=$1; return 0; }
record() { printf '%s' "$2" > "$work_dir/assertion-status"; }
  run_startup_variant() {
    local step="$1" service expect env_file output_file rc build_rc build_log key value build_args container_id container_state variant_err variant_log_file run_pid variant_timeout variant_grace timeout_deadline grace_deadline timed_out semantic_running variant_started_seconds running_container_id variant_remove_rc
    local variant_database_override variant_database_target variant_database_target_set=false variant_wait_ok variant_http_addr variant_container_port variant_compose_file variant_config_raw variant_config_error variant_namespace=false variant_probe_timeout variant_probe_file
    local variant_container_name= variant_logs_rc variant_cleanup_rc variant_inspect_file
    last_startup_rejected=false
    last_process_listener_open=false
    service="$(jq -r '.service // "'"$app_service"'"' <<< "$step")"
    expect="$(jq -r '.expect_exit // (if .expect_exit_nonzero==true then "nonzero" else "zero" end)' <<< "$step")"
    env_file="$work_dir/startup-variant-$sequence.env"
    output_file="$work_dir/startup-variant-$sequence.output"
    : > "$env_file"
    while IFS=$'\t' read -r key value; do
      [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
      value="$(expand_runtime_value "$value")" || { last_error="invalid startup variant placeholder"; return 1; }
      printf '%s=%s\n' "$key" "$value" >> "$env_file"
      if [[ "$key" == DATABASE_URL ]]; then
        variant_database_target="$value"
        variant_database_target_set=true
      fi
    done < <(jq -r '(.environment // .env // {}) | to_entries[] | select(.value!=null) | [.key,.value|tostring] | @tsv' <<< "$step")
    env_args=()
    env_unset_args=()
    variant_container_env=()
    while IFS= read -r key; do
      if jq -e --arg key "$key" '(.environment // .env // {}) | has($key) and .[$key]==null' <<< "$step" >/dev/null; then
        env_unset_args+=(-u "$key")
        variant_container_env+=(-e "$key")
      elif [[ -n "${!key+x}" ]]; then
        env_args+=("$key=${!key}")
      fi
    done < <(jq -r '.runtime.allowed_environment_keys[]' "$MANIFEST_FILE")
    while IFS=$'\t' read -r key value; do
      [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
      value="$(expand_runtime_value "$value")" || { last_error="invalid startup variant placeholder"; return 1; }
      env_args+=("$key=$value")
      variant_container_env+=(-e "$key=$value")
    done < <(jq -r '(.environment // .env // {}) | to_entries[] | select(.value!=null) | [.key,.value|tostring] | @tsv' <<< "$step")
    [[ "$variant_database_target_set" == true ]] && capture_database_target "${variant_database_target:-}" "startup-$sequence" || true
    variant_http_addr="$(jq -r '.environment.HTTP_ADDR // .env.HTTP_ADDR // empty' <<< "$step")"
    case "$variant_http_addr" in
      '[::]':*|'[::1]':*|127.0.0.1:*|localhost:*) variant_namespace=true ;;
    esac
    if [[ "$runtime_mode" == direct_image && "$generated_compose" == true ]]; then
      variant_http_addr="$(jq -r '.environment.HTTP_ADDR // .env.HTTP_ADDR // empty' <<< "$step")"
      [[ -n "$variant_http_addr" ]] || variant_http_addr="$HTTP_ADDR"
      variant_container_port="$(direct_image_container_port "$variant_http_addr" 2>/dev/null || printf '%s' "$C311_EVAL_CONTAINER_PORT")"
      env_args+=("C311_EVAL_CONTAINER_PORT=$variant_container_port")
    fi
    variant_compose_file="$compose_file"
    if [[ "$runtime_mode" != direct_image && "$expect" == zero ]]; then
      variant_http_addr="$(jq -r '.environment.HTTP_ADDR // .env.HTTP_ADDR // empty' <<< "$step")"
      if [[ -n "$variant_http_addr" ]]; then
        variant_container_port="$(direct_image_container_port "$variant_http_addr" 2>/dev/null || true)"
        if [[ -z "$variant_container_port" ]]; then
          last_process_state=invalid_address
          last_process_exit_code=1
          last_process_elapsed=0
          last_status=1
          last_error="startup variant contains an unsupported HTTP_ADDR"
          last_body="$last_error"
          last_response_file="$output_file"
          last_headers_file=/dev/null
          last_request_file="$requests_dir/startup-variant-$sequence.log"
          printf '%s' "$last_body" > "$last_request_file"
          return 1
        fi
        variant_config_raw="$work_dir/startup-variant-$sequence-compose.raw.json"
        variant_config_error="$work_dir/startup-variant-$sequence-compose.err"
        if ! env ${env_unset_args[@]+"${env_unset_args[@]}"} ${env_args[@]+"${env_args[@]}"} docker compose --project-name "$project" --file "$runtime_source_compose_file" config --format json > "$variant_config_raw" 2> "$variant_config_error"; then
          last_process_state=compose_config_failed
          last_process_exit_code=1
          last_process_elapsed=0
          last_status=1
          last_error="startup variant Compose configuration failed"
          last_body="$(redact < "$variant_config_error" 2>/dev/null || true)"
          last_response_file="$variant_config_error"
          last_headers_file=/dev/null
          last_request_file="$requests_dir/startup-variant-$sequence.log"
          printf '%s' "$last_body" > "$last_request_file"
          return 1
        fi
        # coverage90 variant deployment isolation: initial and alternate
        # deployments share owned network keys/names and workflow bindings.
        python3 "$EVAL_ROOT/runtime/prepare_compose.py" "$variant_config_raw" "$work_dir/startup-variant-$sequence-owned.json" "$project" || {
          last_process_state=compose_config_failed
          last_process_exit_code=1
          last_status=1
          last_error="startup variant owned Compose preparation failed"
          return 1
        }
        variant_config_raw="$work_dir/startup-variant-$sequence-owned.json"
        variant_compose_file="$work_dir/startup-variant-$sequence-compose.json"
        if ! jq -e --arg service "$service" --arg published "$port" --argjson target "$variant_container_port" '
          .services[$service].ports as $ports |
          if ($ports | type == "array") and
             ([ $ports[] | select((.published | tostring) == $published) ] | length == 1)
          then .services[$service].ports |= map(if (.published | tostring) == $published then .target = $target else . end)
          else error("evaluator host-port mapping is missing or ambiguous")
          end
        ' "$variant_config_raw" > "$variant_compose_file"; then
          last_process_state=port_mapping_failed
          last_process_exit_code=1
          last_process_elapsed=0
          last_status=1
          last_error="startup variant could not map the evaluator port"
          last_body="$last_error"
          last_response_file="$variant_config_raw"
          last_headers_file=/dev/null
          last_request_file="$requests_dir/startup-variant-$sequence.log"
          printf '%s' "$last_body" > "$last_request_file"
          return 1
        fi
      fi
    fi
    # The owned Compose file contains resolved values, so changing the host
    # environment alone cannot alter a running variant's service environment.
    jq -Rn '[inputs | select(length>0) | capture("^(?<key>[^=]+)=(?<value>.*)$")] | from_entries' < "$env_file" > "$work_dir/startup-variant-$sequence-overrides.json"
    jq --arg service "$service" --slurpfile overrides "$work_dir/startup-variant-$sequence-overrides.json" --argjson unset "$(jq '(.environment // .env // {}) | to_entries | map(select(.value==null)|.key)' <<< "$step")" '
      .services[$service].environment = ((.services[$service].environment + $overrides[0]) | delpaths($unset|map([.])))
    ' "$variant_compose_file" > "$work_dir/startup-variant-$sequence-effective.json"
    variant_compose_file="$work_dir/startup-variant-$sequence-effective.json"
    build_args=()
    while IFS=$'\t' read -r key value; do
      [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
      value="$(expand_runtime_value "$value")" || { last_error="invalid startup build placeholder"; return 1; }
      build_args+=(--build-arg "$key=$value")
    done < <(jq -r '(.build_args // {}) | to_entries[] | select(.value!=null) | [.key,.value|tostring] | @tsv' <<< "$step")
    if ((${#build_args[@]})); then
      build_log="$work_dir/startup-variant-$sequence-build.log"
      set +e
      env ${env_unset_args[@]+"${env_unset_args[@]}"} ${env_args[@]+"${env_args[@]}"} docker compose --project-name "$project" --file "$variant_compose_file" build "${build_args[@]}" "$service" > "$build_log" 2>&1
      build_rc=$?
      set -e
      if [[ "$build_rc" -ne 0 ]]; then
        last_process_state=build_failed
        last_process_exit_code="$build_rc"
        last_process_elapsed=0
        last_status="$build_rc"
        last_error="startup variant image build failed"
        last_body="$(redact < "$build_log" 2>/dev/null || true)"
        last_response_file="$build_log"
        last_headers_file=/dev/null
        last_request_file="$requests_dir/startup-variant-$sequence-build.log"
        printf '%s' "$last_body" > "$last_request_file"
        note_failure 2 "$current_case.build" "$last_error"
        return 1
      fi
    fi
    if [[ "$expect" == nonzero ]]; then
      # One-shot startup checks must observe the process exit directly.  This
      # avoids a Compose restart policy hiding a rejected configuration.
      compose_run stop "$service" > "$work_dir/startup-variant-$sequence-stop.log" 2>&1 || true
      variant_timeout="$(printenv EVAL_VARIANT_TIMEOUT 2>/dev/null || true)"
      [[ "$variant_timeout" =~ ^[0-9]+$ && "$variant_timeout" -ge 1 && "$variant_timeout" -le 600 ]] || variant_timeout=15
      variant_grace="$(printenv EVAL_VARIANT_GRACE 2>/dev/null || true)"
      [[ "$variant_grace" =~ ^[0-9]+$ && "$variant_grace" -ge 1 && "$variant_grace" -le 30 ]] || variant_grace=3
      container_id=
      container_state=unknown
      semantic_running=false
      variant_started_seconds=$SECONDS
      variant_container_name="$project-startup-$sequence"
      set +e
      env ${env_unset_args[@]+"${env_unset_args[@]}"} ${env_args[@]+"${env_args[@]}"} docker compose --project-name "$project" --file "$variant_compose_file" run --name "$variant_container_name" --service-ports --no-deps ${variant_container_env[@]+"${variant_container_env[@]}"} "$service" > "$output_file" 2> "$work_dir/startup-variant-$sequence.err" &
      run_pid=$!
      set -e
      timed_out=false
      timeout_deadline=$((SECONDS + variant_timeout))
      grace_deadline=$((SECONDS + variant_grace))
      while kill -0 "$run_pid" 2>/dev/null; do
        # Running is not equivalent to listening: allow slow validation to
        # exit without opening HTTP. An observed listener is direct failure.
        running_container_id="$(docker ps \
          --filter "label=com.docker.compose.project=$project" \
          --filter "label=com.docker.compose.service=$service" \
          --format '{{.ID}}' 2>/dev/null | head -n 1 || true)"
        if [[ -n "$running_container_id" ]]; then
          listener_status="$(curl --silent --connect-timeout 1 --max-time 1 --output /dev/null --write-out '%{http_code}' "http://127.0.0.1:$port$(jq -r '.health_path' "$MANIFEST_FILE")" 2>/dev/null || true)"
          if [[ "$listener_status" =~ ^[1-5][0-9][0-9]$ ]]; then
            jq -n --arg status "$listener_status" --argjson elapsed "$((SECONDS - variant_started_seconds))" '{http_status:($status|tonumber),elapsed_seconds:$elapsed,listener_observed:true}' > "$requests_dir/startup-listener-$sequence.json"
            semantic_running=true
            container_id="$running_container_id"
            container_state=running
            break
          fi
        fi
        if ((SECONDS >= timeout_deadline)); then
          timed_out=true
          kill -TERM "$run_pid" 2>/dev/null || true
          sleep 1
          kill -0 "$run_pid" 2>/dev/null && kill -KILL "$run_pid" 2>/dev/null || true
          break
        fi
        sleep 1
      done
      if [[ "$semantic_running" == true ]]; then
        # Stop and remove the one-shot container so the following variant and
        # the normal cleanup cannot observe a leaked listener.  Keep this as
        # a direct process mismatch (rc=1), rather than an infrastructure
        # timeout, so B can provide Negative Validation coverage.
        set +e
        kill -TERM "$run_pid" 2>/dev/null || true
        sleep 1
        kill -0 "$run_pid" 2>/dev/null && kill -KILL "$run_pid" 2>/dev/null || true
        wait "$run_pid"
        rc=$?
        set -e
        # Retain the owned container until its product logs have been read.
        rc=1
        container_state=running
        process_exit_code=0
      else
        set +e
        wait "$run_pid"
        rc=$?
        set -e
      fi
      if [[ "$semantic_running" != true && "$timed_out" == true ]]; then
        rc=124
        container_id=
        container_state=timeout
        process_exit_code=124
        failure_priority=3
        [[ -n "$first_failure" ]] || first_failure="startup_variant.$sequence"
        [[ -n "$first_failure_reason" ]] || first_failure_reason="startup variant did not exit within ${variant_timeout}s"
      elif [[ "$semantic_running" != true ]]; then
        variant_inspect_file="$work_dir/startup-variant-$sequence-state.json"
        if docker inspect -f '{{json .State}}' "$variant_container_name" > "$variant_inspect_file" 2> "$work_dir/startup-variant-$sequence-inspect.err" &&
           jq -e '(.Status=="exited" or .Status=="dead") and (.ExitCode|type)=="number"' "$variant_inspect_file" >/dev/null; then
          container_state="$(jq -r '.Status' "$variant_inspect_file")"
          process_exit_code="$(jq -r '.ExitCode' "$variant_inspect_file")"
          rc="$process_exit_code"
        else
          container_state=observation_failed
          process_exit_code=-1
          rc=1
          note_failure 3 "$current_case.process" "startup variant product exit could not be observed"
        fi
      fi
      last_process_elapsed=$((SECONDS - variant_started_seconds))
      if [[ "$container_state" =~ ^(exited|dead)$ && "$process_exit_code" =~ ^-?[1-9][0-9]*$ ]]; then
        last_startup_rejected=true
      fi
    else
      # A previous variant can expose the same host port with a different
      # container target. Remove only this project's application container
      # before recreating it so Docker does not reject the new mapping.
      set +e
      compose_run rm --force --stop "$service" > "$work_dir/startup-variant-$sequence-remove.log" 2>&1
      variant_remove_rc=$?
      set -e
      if [[ "$variant_remove_rc" -ne 0 ]]; then
        last_process_state=remove_failed
        last_process_exit_code="$variant_remove_rc"
        last_process_elapsed=0
        last_status="$variant_remove_rc"
        last_error="startup variant could not replace the previous application container"
        last_body="$(redact < "$work_dir/startup-variant-$sequence-remove.log" 2>/dev/null || true)"
        last_response_file="$work_dir/startup-variant-$sequence-remove.log"
        last_headers_file=/dev/null
        last_request_file="$requests_dir/startup-variant-$sequence.log"
        printf '%s' "$last_body" > "$last_request_file"
        return 1
      fi
      set +e
      env ${env_unset_args[@]+"${env_unset_args[@]}"} ${env_args[@]+"${env_args[@]}"} docker compose --project-name "$project" --file "$variant_compose_file" up --detach --force-recreate --no-deps "$service" > "$output_file" 2>&1
      rc=$?
      set -e
      # Compose starts in the background; inspect the service shortly after
      # launch to distinguish a rejected configuration from a healthy listener.
      sleep 1
      container_id="$(compose_run ps -aq "$service" 2>/dev/null | head -n 1 || true)"
      container_state=launch_failed
      process_exit_code="$rc"
      if [[ "$rc" -eq 0 ]]; then
        container_state=missing
        process_exit_code=1
        if [[ -n "$container_id" ]]; then
          container_state="$(docker inspect -f '{{.State.Status}}' "$container_id" 2>/dev/null || printf unknown)"
          process_exit_code="$(docker inspect -f '{{.State.ExitCode}}' "$container_id" 2>/dev/null || printf 1)"
          [[ "$process_exit_code" =~ ^-?[0-9]+$ ]] || process_exit_code=1
        fi
        [[ "$container_state" == running ]] || rc=1
      fi
      if [[ "$rc" -eq 0 && "$container_state" == running ]]; then
        # A zero-exit variant recreates the application asynchronously.  Wait
        # for the next operation to observe a stable listener instead of
        # racing the container's startup.  Explicit database overrides may
        # intentionally make health return 503, so those variants only need
        # transport readiness.
        variant_wait_ok=false
        variant_database_override="$(jq -r '((.environment // {}) + (.env // {})) | has("DATABASE_URL")' <<< "$step")"
        # A 503 response proves the listener exists but does not prove
        # readiness. Record these independently; a running container alone
        # never proves that HTTP is reachable.
        if [[ "$variant_namespace" == true ]]; then
          variant_probe_timeout="$(printenv EVAL_STARTUP_TIMEOUT 2>/dev/null || true)"
          [[ "$variant_probe_timeout" =~ ^[0-9]+$ && "$variant_probe_timeout" -ge 1 && "$variant_probe_timeout" -le 600 ]] || variant_probe_timeout=120
          variant_probe_file="$requests_dir/startup-listener-$sequence.json"
          variant_probe_args=(--container "$container_id" --project "$project" --address "$variant_http_addr" --timeout "$variant_probe_timeout" --output "$variant_probe_file")
          [[ "$variant_database_override" != true ]] || variant_probe_args+=(--any-http)
          printf '[evaluation] namespace startup listener; timeout %ss\n' "$variant_probe_timeout" >&2
          if python3 "$EVAL_ROOT/runtime/startup_listener.py" "${variant_probe_args[@]}"; then
            last_process_listener_open="$(jq -r '.listener_open==true' "$variant_probe_file")"
            if [[ "$last_process_listener_open" == true ]] && { [[ "$variant_database_override" == true ]] || jq -e '.ready==true' "$variant_probe_file" >/dev/null; }; then
              variant_wait_ok=true
            fi
          else
            note_failure 3 "$current_case.observer" "namespace startup observer unavailable; see startup listener receipt"
          fi
        elif wait_transport; then
          last_process_listener_open=true
          if [[ "$variant_database_override" == true ]]; then
            variant_wait_ok=true
          else
            wait_readiness && variant_wait_ok=true
          fi
        fi
        if [[ "$variant_wait_ok" != true ]]; then
          failure_priority=3
          [[ -n "$first_failure" ]] || first_failure="startup_variant.$sequence"
          [[ -n "$first_failure_reason" ]] || first_failure_reason="app did not become ready after startup variant"
        fi
      elif [[ "$rc" -ne 0 || "$container_state" != running ]]; then
        last_startup_rejected=true
      fi
    fi
    last_process_state="$container_state"
    last_process_exit_code="$process_exit_code"
    [[ -n "${last_process_elapsed:-}" ]] || last_process_elapsed=1
    # Startup-variant status assertions describe the process result, while
    # the function return value describes whether the requested expectation
    # was met.  Keep those two signals separate.
    last_status="$process_exit_code"
    last_error=
    # Compose emits progress and may echo product output. Keep its receipt
    # separate; only Docker's container log stream is product evidence.
    cat "$output_file" "$work_dir/startup-variant-$sequence.err" 2>/dev/null | redact > "$requests_dir/startup-orchestration-$sequence.log" || :
    variant_logs="$work_dir/startup-variant-$sequence.logs"
    set +e
    docker logs "${variant_container_name:-$container_id}" > "$variant_logs" 2>&1
    variant_logs_rc=$?
    set -e
    if [[ "$variant_logs_rc" -ne 0 ]]; then
      redact < "$variant_logs" > "$requests_dir/startup-log-observation-$sequence.err"
      : > "$variant_logs"
      last_error="startup variant product logs unavailable"
      note_failure 3 "$current_case.log" "$last_error"
      rc=1
    fi
    if [[ -n "$variant_container_name" ]]; then
      set +e
      docker rm -f "$variant_container_name" > "$work_dir/startup-variant-$sequence-rm.log" 2>&1
      variant_cleanup_rc=$?
      set -e
      if [[ "$variant_cleanup_rc" -ne 0 ]]; then
        cleanup_status="$variant_cleanup_rc"
        note_failure 3 "$current_case.cleanup" "startup variant owned container cleanup failed"
        rc=1
      fi
    fi
    last_body="$(cat "$variant_logs")"
    variant_log_file="$variant_logs"
    last_variant_log_file="$variant_log_file"
    register_product_output "$variant_log_file" startup_log
    last_response_file="$variant_log_file"
    last_headers_file=/dev/null
    last_request_file="$requests_dir/startup-variant-$sequence.log"
    redact < "$variant_log_file" > "$last_request_file"
    [[ "$rc" -eq 0 ]]
  }

  assert_log_json() {
    local id="$1" stage="$2" assertion="$3" hard="$4" predicate expectation matched=false line_count=0 invalid_json=false relation=false expected
    local normalized_file scan_file complete_json=false observed_documents expected_documents
    predicate="$(jq -r '.matcher.predicate // empty' <<< "$assertion")"
    expectation="$(jq -r '.matcher.expect // "present"' <<< "$assertion")"
    if [[ "$current_contract" == relational ]]; then
      relation=true
      expected="JSON log relation $(jq -r '.matcher.operator' <<< "$assertion")"
    else
      expected="$predicate"
    fi
    if [[ -n "$last_error" && ! -s "$last_response_file" ]]; then
      record "$id" ERROR "$stage" "$expected" "transport error" "$last_error" true
      note_failure 3 "$id" "$last_error"
      return
    fi
    normalized_file="$(mktemp "${work_dir:-${TMPDIR:-/tmp}}/log-json.XXXXXX")" || {
      record "$id" ERROR "$stage" "$expected" "observation unavailable" "cannot prepare private JSON log observation" true
      note_failure 3 "$id" "cannot prepare private JSON log observation"
      return
    }
    scan_file="$last_response_file"
    # JSON whitespace is unrestricted: normalize complete documents before
    # inspecting them, without changing the raw product evidence. A partial
    # parse must never prove absence over the remainder of the stream.
    if jq -c . "$last_response_file" > "$normalized_file" 2>/dev/null; then
      complete_json=true
      scan_file="$normalized_file"
    elif [[ "$expectation" == absent ]]; then
      invalid_json=true
    fi
    if jq -e '.matcher.json_document_count != null' <<< "$assertion" >/dev/null; then
      expected_documents="$(jq -r '.matcher.json_document_count' <<< "$assertion")"
      if [[ "$complete_json" != true ]] || ! jq -se 'all(.[]; type=="object")' "$normalized_file" >/dev/null; then
        rm -f "$normalized_file"
        record "$id" FAIL "$stage" "$expected_documents JSON diagnostic objects" "not a complete JSON object stream" "diagnostic object stream is invalid" true
        note_failure 1 "$id" "diagnostic object stream is invalid"
        return
      fi
      observed_documents="$(jq -s 'length' "$normalized_file")"
      if [[ "$observed_documents" != "$expected_documents" ]]; then
        rm -f "$normalized_file"
        record "$id" FAIL "$stage" "$expected_documents JSON diagnostic objects" "$observed_documents JSON objects" "diagnostic object count mismatch" true
        note_failure 1 "$id" "diagnostic object count mismatch"
        return
      fi
    fi
    while IFS= read -r line || [[ -n "$line" ]]; do
      [[ -n "$line" ]] || continue
      if ! jq empty >/dev/null 2>&1 <<< "$line"; then
        # An absence claim over structured logs cannot be proven when a
        # non-empty line is not JSON. Keep presence checks tolerant so a
        # mixed log stream can still expose a matching structured event.
        [[ "$expectation" == absent ]] && invalid_json=true
        continue
      fi
      line_count=$((line_count+1))
      if [[ "$relation" == true ]]; then
        if log_relation_matches "$assertion" "$line"; then matched=true; break; fi
      elif jq -e "$predicate" <<< "$line" >/dev/null 2>&1; then
        matched=true
        break
      fi
    done < "$scan_file"
    rm -f "$normalized_file"
    if [[ "$matched" != true && "$line_count" -eq 0 ]]; then
      # Some Compose log drivers return a JSON array or a single JSON object.
      if [[ "$relation" == true ]]; then
        log_relation_matches "$assertion" "$(cat "$last_response_file")" && matched=true || true
      else
        jq -e "$predicate" "$last_response_file" >/dev/null 2>&1 && matched=true || true
      fi
    fi
    if [[ "$expectation" == absent ]]; then
      if [[ "$matched" == true || "$invalid_json" == true ]]; then
        if [[ "$invalid_json" == true && "$matched" != true ]]; then
          record "$id" FAIL "$stage" "no log entry matching $expected" "non-JSON log line found" "structured log absence cannot be proven" true
          [[ "$hard" == true ]] && note_failure 2 "$id" "structured log absence cannot be proven" || note_failure 1 "$id" "structured log absence cannot be proven"
        else
          record "$id" FAIL "$stage" "no log entry matching $expected" "forbidden JSON log entry found" "JSON log absence assertion failed" true
          [[ "$hard" == true ]] && note_failure 2 "$id" "JSON log absence assertion failed" || note_failure 1 "$id" "JSON log absence assertion failed"
        fi
      else
        record "$id" PASS "$stage" "no log entry matching $expected" "no forbidden JSON log entry" "" true
      fi
    elif [[ "$matched" == true ]]; then
      record "$id" PASS "$stage" "$expected" "matching JSON log entry" "" true
    else
      record "$id" FAIL "$stage" "$expected" "no matching JSON log entry" "JSON log predicate failed" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "JSON log predicate failed" || note_failure 1 "$id" "JSON log predicate failed"
    fi
  }

if run_startup_variant '{"environment":{},"expect_exit":"nonzero"}'; then operation_status=0; else operation_status=$?; fi
assert_log_json synthetic inherited '{"matcher":{"predicate":"[..|strings]|any(.[];contains("synthetic-only-password"))","expect":"absent"}}' false
jq -n --arg state "$last_process_state" --argjson exit_code "$last_process_exit_code" --argjson rejected "$last_startup_rejected" --argjson priority "$failure_priority" --argjson cleanup "$cleanup_status" --argjson status "$operation_status" --rawfile assertion "$work_dir/assertion-status" '{state:$state,product_exit_code:$exit_code,rejected:$rejected,failure_priority:$priority,cleanup_status:$cleanup,operation_exit_code:$status,secrecy_assertion:$assertion}' > "$work_dir/result.json"
