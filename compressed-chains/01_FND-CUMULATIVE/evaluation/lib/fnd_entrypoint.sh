# Bound candidate command execution and remove its owned standalone container.
run_bounded_entrypoint() {
  local container="$1" output="$2" errors="$3" run_pid started deadline
  shift 3
  bounded_entrypoint_timeout="${EVAL_ENTRYPOINT_TIMEOUT:-15}"
  [[ "$bounded_entrypoint_timeout" =~ ^[0-9]+$ && "$bounded_entrypoint_timeout" -ge 1 && "$bounded_entrypoint_timeout" -le 600 ]] || bounded_entrypoint_timeout=15
  bounded_entrypoint_timed_out=false
  bounded_entrypoint_rc=0
  printf '%s\n' "$container" >> "$work_dir/entrypoint-containers"
  started=$SECONDS
  deadline=$((started + bounded_entrypoint_timeout))
  "$@" > "$output" 2> "$errors" &
  run_pid=$!
  while kill -0 "$run_pid" 2>/dev/null; do
    if ((SECONDS >= deadline)); then
      bounded_entrypoint_timed_out=true
      perl -e 'alarm 10; exec @ARGV' docker rm -f "$container" >> "$errors" 2>&1 || true
      kill -TERM "$run_pid" 2>/dev/null || true
      sleep 1
      kill -0 "$run_pid" 2>/dev/null && kill -KILL "$run_pid" 2>/dev/null || true
      break
    fi
    sleep 1
  done
  if [[ "$bounded_entrypoint_timed_out" == true ]]; then
    wait "$run_pid" 2>/dev/null || true
    bounded_entrypoint_rc=124
  elif wait "$run_pid"; then
    bounded_entrypoint_rc=0
  else
    bounded_entrypoint_rc=$?
  fi
  bounded_entrypoint_elapsed=$((SECONDS - started))
  perl -e 'alarm 10; exec @ARGV' docker rm -f "$container" >/dev/null 2>&1 || true
}
