"""Authoring transform: isolated startup variants must preserve owned resources."""
import re


def patch_startup_variants(text, fixture=False):
    match = re.search(r'^  run_startup_variant\(\) \{\n.*?^  \}', text, re.M | re.S)
    assert match, 'run_startup_variant missing'
    variant = match.group()
    if 'coverage90 variant deployment isolation' not in variant:
        variant = variant.replace('    last_startup_rejected=false', '    last_startup_rejected=false\n    last_process_listener_open=false', 1)
        marker = '        variant_compose_file="$work_dir/startup-variant-$sequence-compose.json"'
        assert marker in variant
        # Resolve user environment overrides from the original observation,
        # then apply exactly the same ownership transform as initial startup.
        variant = variant.replace(marker, '''        # coverage90 variant deployment isolation: initial and alternate
        # deployments share owned network keys/names and workflow bindings.
        python3 "$EVAL_ROOT/runtime/prepare_compose.py" "$variant_config_raw" "$work_dir/startup-variant-$sequence-owned.json" "$project"''' + (' --fixture "$EVAL_ROOT/runtime/workflow_target.py"' if fixture else '') + ''' || {
          last_process_state=compose_config_failed
          last_process_exit_code=1
          last_status=1
          last_error="startup variant owned Compose preparation failed"
          return 1
        }
        variant_config_raw="$work_dir/startup-variant-$sequence-owned.json"
''' + marker, 1)
        old = '''      container_state=running
      [[ -n "$container_id" ]] && container_state="$(docker inspect -f '{{.State.Status}}' "$container_id" 2>/dev/null || printf unknown)"
      if [[ "$container_state" != running && "$rc" -eq 0 ]]; then rc=1; fi
      process_exit_code=0
      [[ -n "$container_id" ]] && process_exit_code="$(docker inspect -f '{{.State.ExitCode}}' "$container_id" 2>/dev/null || printf 0)"
      [[ "$process_exit_code" =~ ^-?[0-9]+$ ]] || process_exit_code=0'''
        new = '''      container_state=launch_failed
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
      fi'''
        assert old in variant, 'startup process observation anchor missing'
        variant = variant.replace(old, new, 1)
        old = '''        if [[ "$variant_database_override" == true ]]; then
          wait_transport && variant_wait_ok=true
        else
          wait_ready && variant_wait_ok=true
        fi'''
        new = '''        # A 503 response proves the listener exists but does not prove
        # readiness. Record these independently; a running container alone
        # never proves that HTTP is reachable.
        if wait_transport; then
          last_process_listener_open=true
          if [[ "$variant_database_override" == true ]]; then
            variant_wait_ok=true
          else
            wait_readiness && variant_wait_ok=true
          fi
        fi'''
        assert old in variant, 'startup readiness observation anchor missing'
        variant = variant.replace(old, new, 1)
        # Readiness failure is already recorded through failure_priority. It
        # must not erase the actual process exit code or transport observation.
        text = text[:match.start()] + variant + text[match.end():]
    old = '''    elif [[ "$expected_listener" == open && "${last_process_state:-unknown}" != running ]]; then
      matched=false; reason="listener process is not running"'''
    new = '''    elif [[ "$expected_listener" == open && "${last_process_listener_open:-false}" != true ]]; then
      matched=false; reason="no HTTP listener response was observed"'''
    if old in text:
        text = text.replace(old, new, 1)
    return text
