#!/usr/bin/env bash
set -Eeuo pipefail

# Keep case fingerprints independent of the caller's locale.
export LC_ALL=C

EVAL_ROOT="$(cd "$(dirname "$0")" && pwd)"
TASK_ROOT="$(cd "$EVAL_ROOT/.." && pwd)"
MANIFEST_FILE="$EVAL_ROOT/config/manifest.json"
CASES_FILE="$EVAL_ROOT/config/cases.json"
POLICY_FILE="$EVAL_ROOT/config/policy.json"
BASELINE_FILE="$EVAL_ROOT/config/baseline.json"
CONTRACT_EVALUATORS_FILE="$EVAL_ROOT/config/contract-evaluators.json"
EVIDENCE_ROOT_DEFAULT="$EVAL_ROOT/evidence"
MODE=candidate
CANDIDATE_ROOT=

# v6 keeps the single runner entry point while accepting older snapshots.  The
# manifest remains the source of truth for the actual evaluator version.
SUPPORTED_MANIFEST_SCHEMAS='c311-evaluation-manifest-v3|c311-evaluation-manifest-v4|c311-evaluation-manifest-v5|c311-evaluation-manifest-v6'
SUPPORTED_POLICY_SCHEMAS='c311-evaluation-policy-v3|c311-evaluation-policy-v4|c311-evaluation-policy-v5|c311-evaluation-policy-v6'
SUPPORTED_CASE_SCHEMAS='c311-evaluation-cases-v3|c311-evaluation-cases-v4|c311-evaluation-cases-v5'
SUPPORTED_PROJECTION_SCHEMAS='c311-contract-evaluators-v2|c311-contract-evaluators-v3|c311-contract-evaluators-v4'

write_fallback_report() {
  local report_file="$1" status="$2" reason="$3" summary_file="$4"
  reason="${reason//$'\r'/ }"
  reason="${reason//$'\n'/ }"
  reason="${reason//\\/\\\\}"
  reason="${reason//|/\\|}"
  {
    printf '# C311 评测报告\n\n'
    printf '> 结构化报告无法生成，以下为最小失败报告。\n\n'
    printf '| 项目 | 内容 |\n'
    printf '|---|---|\n'
    printf '| 状态 | `%s` |\n' "$status"
    printf '| 原因 | %s |\n' "$reason"
    printf '| summary | `%s` |\n' "$summary_file"
  } > "$report_file" 2>/dev/null || :
}

early_config_error() {
  local reason="${1:-configuration error}" run_id evidence_dir file report_file evidence_root
  if [[ "$MODE" == validate ]]; then printf 'CONFIG_ERROR: %s\n' "$reason" >&2; exit 30; fi
  run_id="$(date -u +%Y%m%d%H%M%S 2>/dev/null || printf 'unknown')-$$-${RANDOM}${RANDOM}"
  evidence_root="$(printenv EVIDENCE_ROOT 2>/dev/null || true)"
  [[ -n "$evidence_root" ]] || evidence_root="$EVIDENCE_ROOT_DEFAULT"
  if [[ "${MODE:-candidate}" == release ]]; then
    evidence_dir="$evidence_root/.release-$run_id"
  else
    evidence_dir="$evidence_root/$run_id-config"
  fi
  report_file="$evidence_dir/report.md"
  mkdir -p "$evidence_dir/requests" 2>/dev/null || :
  for file in assertions.jsonl contracts.jsonl reference-gaps.jsonl compose-ps.txt build.log app.log postgres.log dependency.log; do
    : > "$evidence_dir/$file" 2>/dev/null || :
  done
  for file in contract-coverage.json requirement-coverage.json traceability.json evaluator-version.json manifest-and-policy.json baseline.json compose-config.json summary.json; do
    printf '%s\n' '{}' > "$evidence_dir/$file" 2>/dev/null || :
  done
  printf '%s\n' '{}' > "$evidence_dir/manifest-and-policy.json" 2>/dev/null || :
  printf '%s\n' '{}' > "$evidence_dir/compose-config.json" 2>/dev/null || :
  jq -n --arg task "${TASK_ID:-unknown}" '{schema:"c311-build-provenance-v1",task_id:$task,checks:[]}' > "$evidence_dir/build-provenance.json" 2>/dev/null || printf '%s\n' '{"schema":"c311-build-provenance-v1","checks":[]}' > "$evidence_dir/build-provenance.json"
  printf '%s\n' '{"schema":"c311-database-target-v1","variants":[]}' > "$evidence_dir/database-target.json" 2>/dev/null || :
  printf '%s\n' '{"schema":"c311-network-inspection-v1","snapshots":[]}' > "$evidence_dir/network-inspect.json" 2>/dev/null || :
  printf '%s\n' '{"schema":"c311-shutdown-timeline-v1","status":"not_observed"}' > "$evidence_dir/shutdown-timeline.json" 2>/dev/null || :
  printf '%s\n' '{}' > "$evidence_dir/sentinel-hashes.json" 2>/dev/null || :
  printf '%s\n' '{"schema":"c311-sentinel-scan-v1","raw_hit_count":0,"sentinel_hashes":{}}' > "$evidence_dir/sentinel-scan.json" 2>/dev/null || :
  if [[ -f "$BASELINE_FILE" ]] && command -v jq >/dev/null 2>&1; then
    jq -c . "$BASELINE_FILE" > "$evidence_dir/baseline.json" 2>/dev/null || printf '%s\n' '{}' > "$evidence_dir/baseline.json"
  fi
  printf '%s\n' "$reason" > "$evidence_dir/dependency.log" 2>/dev/null || :
  if command -v jq >/dev/null 2>&1; then
    jq -n --arg reason "$reason" '{status:"CONFIG_ERROR",score:null,max_score:100,assertion_score:null,passed_assertions:0,failed_assertions:0,applicable_assertions:0,score_breakdown:{inherited:{score:null,max_score:100,passed_assertions:0,failed_assertions:0,applicable_assertions:0},current:{score:null,max_score:100,passed_assertions:0,failed_assertions:0,applicable_assertions:0}},contract_counts:{supported:0,executable:0,executed:0,passed:0,failed:0,blocked:0},contract_coverage:{active_contracts:0,partial_contracts:0,deferred_contracts:0,blocked_contracts:0},requirement_coverage:{supported_contracts:0,reference_gaps:0,total_requirements:0},reference_gaps:[],contracts:[],cases:[],evidence_classes:[],evidence_strength:[],limitations:[],unverified_observable_ids:[],error:$reason}' > "$evidence_dir/summary.json" 2>/dev/null || :
  else
    printf '%s\n' '{"status":"CONFIG_ERROR","score":null,"max_score":100,"assertion_score":null,"passed_assertions":0,"failed_assertions":0,"applicable_assertions":0,"score_breakdown":{"inherited":{"score":null},"current":{"score":null}},"contract_counts":{"supported":0,"executable":0,"executed":0,"passed":0,"failed":0,"blocked":0},"contract_coverage":{"active_contracts":0,"partial_contracts":0,"deferred_contracts":0,"blocked_contracts":0,"active_weight":0,"partial_weight":0,"deferred_weight":0,"blocked_weight":0},"requirement_coverage":{"supported_contracts":0,"reference_gaps":0,"total_requirements":0},"reference_gaps":[],"contracts":[],"cases":[],"evidence_classes":[],"evidence_strength":[],"limitations":[],"unverified_observable_ids":[]}' > "$evidence_dir/summary.json" 2>/dev/null || :
  fi
  printf '%s\n' '{"status":"CONFIG_ERROR","evaluator_version":"unknown"}' > "$evidence_dir/evaluator-version.json" 2>/dev/null || :
  write_fallback_report "$report_file" CONFIG_ERROR "$reason" "$evidence_dir/summary.json"
  printf '%s\n' "$reason" >&2
  printf 'report: %s\n' "$report_file" >&2
  exit 30
}

usage() {
  echo "usage: $0 CANDIDATE_SOURCE_DIRECTORY | $0 --candidate PATH | $0 --release | $0 --validate-only" >&2
}

while (($#)); do
  case "$1" in
    --release) MODE=release; shift ;;
    --validate-only) MODE=validate; shift ;;
    --candidate) [[ $# -ge 2 ]] || { usage; early_config_error "missing candidate path"; }; CANDIDATE_ROOT="$2"; shift 2 ;;
    --mode) [[ $# -ge 2 ]] || { usage; early_config_error "missing mode"; }; MODE="$2"; shift 2 ;;
    --help|-h) usage; exit 0 ;;
    -*) echo "unknown option: $1" >&2; usage; early_config_error "unknown option: $1" ;;
    *) [[ -z "$CANDIDATE_ROOT" ]] || early_config_error "candidate specified twice"; CANDIDATE_ROOT="$1"; shift ;;
  esac
done
[[ "$MODE" == candidate || "$MODE" == release || "$MODE" == validate ]] || early_config_error "unsupported mode: $MODE"
# coverage90 diagnostic selection is forbidden at the release boundary.
[[ -z "${EVAL_CASE_PREFIX:-}" ]] || early_config_error "EVAL_CASE_PREFIX is unsupported; use explicit diagnostic EVAL_CASE_IDS"
[[ "$MODE" != release || -z "${EVAL_CASE_IDS:-}" ]] || early_config_error "EVAL_CASE_IDS is diagnostic only; release requires the complete case set"


for command in bash ruby docker curl jq awk sed tr grep date dirname mkdir mktemp mv printenv realpath rm sort seq sleep cat head find wc uniq env cp; do
  if [[ "$MODE" == validate && ( "$command" == docker || "$command" == curl ) ]]; then continue; fi
  command -v "$command" >/dev/null 2>&1 || early_config_error "missing dependency: $command"
done
if [[ "$MODE" != validate ]]; then
  docker compose version >/dev/null 2>&1 || early_config_error "missing docker compose plugin"
fi
for file in "$MANIFEST_FILE" "$CASES_FILE" "$POLICY_FILE" "$BASELINE_FILE" "$CONTRACT_EVALUATORS_FILE"; do
  [[ -f "$file" ]] || early_config_error "missing evaluation configuration: $file"
done
if ! command -v sha256sum >/dev/null 2>&1 && ! command -v shasum >/dev/null 2>&1; then
  early_config_error "missing sha256sum or shasum"
fi

file_hash() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'; else shasum -a 256 "$1" | awk '{print $1}'; fi
}

TASK_ID="$(jq -er '.task_id' "$MANIFEST_FILE")" || early_config_error "manifest task_id is invalid"
PROFILE="$(jq -er '.profile' "$MANIFEST_FILE")" || early_config_error "manifest profile is invalid"
RUNNER_VERSION="$(jq -er '.evaluator_version // .runner_version' "$MANIFEST_FILE")" || early_config_error "manifest evaluator version is invalid"

case_fingerprint() {
  {
    jq -S -c . "$CASES_FILE"
    jq -S -c '{case_order,current_cases,inherited_cases,control_cases,contract_scope,runtime,health_path,readiness_path,evaluator_artifacts_sha256}' "$MANIFEST_FILE"
    jq -S -c . "$POLICY_FILE"
    while IFS= read -r path; do
      [[ -n "$path" ]] || continue
      [[ "$path" != /* && "$path" != *..* && -f "$EVAL_ROOT/$path" ]] || return 1
      printf 'FILE:%s\n' "$path"
      cat "$EVAL_ROOT/$path"
    done < <(jq -r '.. | objects | (.body_fixture?, .matcher.expected_fixture?) // empty' "$CASES_FILE" | LC_ALL=C sort -u)
    while IFS= read -r path; do
      [[ -n "$path" ]] || continue
      [[ "$path" != /* && "$path" != *..* && -f "$EVAL_ROOT/$path" ]] || return 1
      printf 'FILE:%s\n' "$path"
      cat "$EVAL_ROOT/$path"
    done < <(jq -r '.cases[].steps[]? | select(.op == "hash") | (.hash_file // "reference-slice.sha256")' "$CASES_FILE" | LC_ALL=C sort -u)
  } | file_hash /dev/stdin
}

CASE_FINGERPRINT="$(case_fingerprint)" || early_config_error "case fingerprint generation failed"
CASE_CONTENT_FINGERPRINT="$(jq -S -c . "$CASES_FILE" | file_hash /dev/stdin)" || early_config_error "canonical case fingerprint generation failed"
CONTRACT_FINGERPRINT="$(jq -S -c . "$CONTRACT_EVALUATORS_FILE" | file_hash /dev/stdin)" || early_config_error "contract evaluator fingerprint generation failed"
REFERENCE_GAP_FINGERPRINT="$(jq -S -c '.reference_gaps // []' "$CONTRACT_EVALUATORS_FILE" | file_hash /dev/stdin)" || early_config_error "reference gap fingerprint generation failed"

validate_config() {
  local runner_hash policy_hash contract_hash behavior_path dag_path
  local case_ids order_ids declared_ids declared_captures referenced_captures placeholder_captures
  local hash_paths
  runner_hash="$(file_hash "$EVAL_ROOT/run.sh")" || return 1
  policy_hash="$(file_hash "$POLICY_FILE")" || return 1
  contract_hash="$(file_hash "$CONTRACT_EVALUATORS_FILE")" || return 1

  jq -e --arg runner_hash "$runner_hash" --arg policy_hash "$policy_hash" --arg contract_hash "$contract_hash" '
    (.schema == "c311-evaluation-manifest-v5") and
    (.evaluator_version == "c311-eval-v5") and (.runner_version == "c311-eval-v5") and
    (.task_id|type=="string" and length>0) and
    (.profile|type=="string" and length>0) and
    ((.predecessor|type)=="string" or .predecessor==null) and
    (.runtime|type=="string" and length>0 and (startswith("/")|not) and (contains("..")|not)) and
    (.health_path|type=="string" and length>0) and (.readiness_path|type=="string") and
    (.case_order|type=="array") and (.current_cases|type=="array") and (.inherited_cases|type=="array") and (.control_cases|type=="array") and
    (([.current_cases[],.inherited_cases[],.control_cases[]]|length) == ([.current_cases[],.inherited_cases[],.control_cases[]]|unique|length)) and
    (.reference_hash|type=="object") and .contract_evaluators=="config/contract-evaluators.json" and
    .behavior=="R/work-order.md" and .contract_dag=="R/contract-dag.yaml" and
    .contract_evaluators_sha256==$contract_hash and .runner_sha256==$runner_hash and .policy_sha256==$policy_hash
  ' "$MANIFEST_FILE" >/dev/null || return 1

  jq -e --arg version "$RUNNER_VERSION" '
    (.schema == "c311-evaluation-policy-v5") and ((.runner_version // .evaluator_version)==$version) and
    .score.algorithm=="weighted_contract_nodes" and .score.scale==100 and .score.round_digits==2 and
    .score.groups==["inherited","current"] and .score.group_aggregation=="weighted_mean" and
    ((.score.overall_group_weights.inherited|type)=="number" and .score.overall_group_weights.inherited>0) and
    ((.score.overall_group_weights.current|type)=="number" and .score.overall_group_weights.current>0) and
    .score.empty_group=="renormalize_present_groups" and
    .score.blocked_aggregate_contribution=="zero" and .score.hard_failure_group=="zero_owning_group" and
    .score.invalid_run_group=="not_evaluated" and .score.diagnostic_assertion_algorithm=="equal_atomic_assertions" and
    .score.reference_gaps=="excluded" and
    .contract_evaluation=={coverage:"active",aggregation:"all_observables",pass_score:100,fail_score:0,prerequisite_mode:"all",unmet_status:"BLOCKED",blocked_score:null} and
    .reference_gaps=={execute:false,score:false,hard_failure:false,report_requirement_coverage:true} and
    (.hard_failure_categories|type=="array") and
    .exit_codes=={PASS:0,CANDIDATE_FAIL:10,HARD_FAIL:11,INFRA_ERROR:20,CONFIG_ERROR:30,UNSUPPORTED:31,RELEASE_FAIL:40} and
    (.release.require_b_build|type=="boolean") and (.release.require_b_transport|type=="boolean") and
    (.release.require_b_inherited_pass|type=="boolean") and
    (.release.require_all_non_pass_delta_non_pass|type=="boolean") and
    (.release.require_delta_direct_failure_when_targeted|type=="boolean") and
    (.release.allow_no_delta|type=="boolean") and (.release.require_ref_pass|type=="boolean") and
    (.release.require_ref_controls_pass|type=="boolean") and
    .release.blocked_satisfies_non_pass==true and
    .release.blocked_satisfies_direct_negative==false and
    .release.invalid_run_satisfies_negative==false and
    ((.release.ref_score|type)=="number" and .release.ref_score==100)
  ' "$POLICY_FILE" >/dev/null || return 1

  jq -e '
    def safe_path:
      type=="string" and length>0 and (contains("\u0000")|not) and (startswith("/")|not) and
      (contains("..")|not);
    def ref_value:
      type=="object" and ((.source // .kind) as $source |
        (["response","saved","request","literal"]|index($source))!=null and
        ((.path // ".")|type)=="string" and
        (if $source=="saved" then (.key|type=="string" and test("^[A-Za-z0-9][A-Za-z0-9_-]*$"))
         elif $source=="literal" then has("value") else true end));
    def base:
      . as $base |
      ($base.id|type=="string" and length>0) and ($base.type|type=="string") and
      (["status","json","text","hash","path"]|index($base.type))!=null and
      ($base.contract|type=="string") and (["exact","invariant","normalized","alternative","relational"]|index($base.contract))!=null and
      ($base.source|type=="object") and ($base.matcher|type=="object") and (($base.hard // false)|type=="boolean");
    def valid_assertion:
      . as $a | base and
      if $a.contract=="exact" then
        if $a.type=="status" then ($a.matcher|keys)==["status"] and ($a.matcher.status|type=="number")
        elif $a.type=="json" then ($a.matcher|keys)==["predicate"] and ($a.matcher.predicate|type=="string" and length>0)
        elif $a.type=="text" then (($a.matcher|keys)-["expect","pattern","pattern_mode"]|length)==0 and
          ($a.matcher.pattern|type=="string") and ($a.matcher.pattern_mode=="literal" or $a.matcher.pattern_mode=="regex") and
          (($a.matcher.expect // "contains")=="contains" or ($a.matcher.expect // "contains")=="absent")
        elif $a.type=="hash" then ($a.matcher=={provenance_only:true})
        elif $a.type=="path" then (($a.matcher|keys)-["path_type","non_empty"]|length)==0 and
          ($a.matcher.path_type=="file" or $a.matcher.path_type=="directory") and (($a.matcher.non_empty // false)|type=="boolean")
        else false end
      elif $a.contract=="invariant" then
        if $a.type=="status" then (($a.matcher|keys)-["status_range","allow_unreachable"]|length)==0 and
          (($a.matcher.allow_unreachable // false)|type)=="boolean" and
          ($a.matcher.status_range|type=="object") and ($a.matcher.status_range|keys)==["max","min"] and
          ($a.matcher.status_range.min|type=="number" and floor==.) and ($a.matcher.status_range.max|type=="number" and floor==.) and
          $a.matcher.status_range.min>=100 and $a.matcher.status_range.max<=599 and $a.matcher.status_range.min<=$a.matcher.status_range.max
        elif $a.type=="json" then ($a.matcher|keys)==["predicate"] and ($a.matcher.predicate|type=="string" and length>0)
        elif $a.type=="text" then (($a.matcher|keys)-["expect","pattern","pattern_mode"]|length)==0 and
          ($a.matcher.pattern|type=="string") and ($a.matcher.pattern_mode=="literal" or $a.matcher.pattern_mode=="regex") and
          (($a.matcher.expect // "contains")=="contains" or ($a.matcher.expect // "contains")=="absent")
        elif $a.type=="path" then (($a.matcher|keys)-["path_type","non_empty"]|length)==0 and
          ($a.matcher.path_type=="file" or $a.matcher.path_type=="directory") and (($a.matcher.non_empty // false)|type=="boolean")
        else false end
      elif $a.contract=="alternative" then
        $a.type=="status" and ($a.matcher|keys)==["allowed_statuses","reason"] and
        ($a.matcher.allowed_statuses|type=="array" and length>=2 and length==(unique|length) and
          all(.[]; type=="number" and floor==. and .>=100 and .<=599)) and
        ($a.matcher.reason|type=="string" and length>0)
      elif $a.contract=="normalized" then
        $a.type=="json" and ($a.matcher|keys)==["comparison","left","normalize","right"] and
        ($a.matcher.left|ref_value) and ($a.matcher.right|ref_value) and
        ($a.matcher.comparison=="equal" or $a.matcher.comparison=="subset") and
        ($a.matcher.normalize|type=="object") and
        (($a.matcher.normalize|keys)-["ignore_paths","sort_arrays","trim_strings"]|length)==0 and
        (($a.matcher.normalize.ignore_paths // [])|type=="array" and all(.[];type=="string" and length>0)) and
        (($a.matcher.normalize.sort_arrays // [])|type=="array" and all(.[];type=="string" and length>0)) and
        (($a.matcher.normalize.trim_strings // false)|type=="boolean")
      elif $a.contract=="relational" then
        $a.type=="json" and ($a.matcher|keys)==["left","operator","right"] and
        ($a.matcher.left|ref_value) and ($a.matcher.right|ref_value) and
        (["equal","not_equal","greater_than","greater_or_equal","contains","same_set"]|index($a.matcher.operator))!=null
      else false end;
    def valid_capture:
      . as $capture | type=="object" and ($capture.key|type=="string" and test("^[A-Za-z0-9][A-Za-z0-9_-]*$")) and
      (["status","response_json","request_json","response_text"]|index($capture.source))!=null and
      (($capture.path // ".")|type=="string" and length>0);
    def valid_request:
      (.request|type=="object") and (.request.method|type=="string" and length>0) and
      (.request.path|type=="string" and length>0) and
      ((.captures // [])|type=="array" and all(.[];valid_capture) and ([.[].key]|length)==([.[].key]|unique|length)) and
      (.assertions|type=="array" and length>0 and all(.[];valid_assertion));
    (.schema=="c311-evaluation-cases-v4") and (.cases|type=="array" and length>0) and
    all(.cases[]; (has("deferred")|not) and (.id|type=="string" and length>0) and (.stage|type=="string" and length>0) and
      (.steps|type=="array" and length>0) and
      all(.steps[]; (.op // "request") as $op |
        if $op=="request" then valid_request
        elif $op=="sequence" then (.requests|type=="array" and length>0 and all(.[];valid_request))
        elif $op=="restart" then true
        elif $op=="hash" then (.hash_file|safe_path) and (.assertions|type=="array" and length==1 and all(.[];valid_assertion))
        elif $op=="log_scan" or $op=="static" then (.assertions|type=="array" and length>0 and all(.[];valid_assertion))
        else false end))
  ' "$CASES_FILE" >/dev/null || return 1

  jq -e '([.cases[].id]|length)==([.cases[].id]|unique|length)' "$CASES_FILE" >/dev/null || return 1
  jq -e '([.cases[].steps[] as $s | if (($s.op // "request")=="sequence") then $s.requests[]?.assertions[]?.id else $s.assertions[]?.id end]|length) == ([.cases[].steps[] as $s | if (($s.op // "request")=="sequence") then $s.requests[]?.assertions[]?.id else $s.assertions[]?.id end]|unique|length)' "$CASES_FILE" >/dev/null || return 1
  jq -e '([..|objects|select(has("shell") or has("command") or has("exec"))]|length)==0' "$CASES_FILE" >/dev/null || return 1
  while IFS= read -r predicate; do
    jq -n "def __c311_predicate: ($predicate); null" >/dev/null 2>&1 || return 1
  done < <(jq -j '..|objects|(.matcher?.predicate? // empty, .poll_until?.predicate? // empty) | . + "\u0000"' "$CASES_FILE")
  jq -e '
    [..|objects|select(.matcher?.pattern_mode=="regex")|
      (.matcher.pattern as $pattern | try ((""|test($pattern))|true) catch false)] |
    all
  ' "$CASES_FILE" >/dev/null 2>&1 || return 1
  while IFS= read -r jq_path; do
    [[ -n "$jq_path" ]] || continue
    jq -n "def __c311_path: ($jq_path); null" >/dev/null 2>&1 || return 1
  done < <(jq -r '[..|objects|select((.source? // .kind?)=="response" or (.source? // .kind?)=="request" or (.source? // .kind?)=="saved")|.path? // empty,
                         ..|objects|.captures?[]?|select(.source=="response_json" or .source=="request_json")|.path? // empty,
                         ..|objects|.matcher?.normalize?.ignore_paths[]? // empty,
                         ..|objects|.matcher?.normalize?.sort_arrays[]? // empty] | .[]' "$CASES_FILE")

  case_ids="$(jq -c '[.cases[].id]|sort' "$CASES_FILE")" || return 1
  order_ids="$(jq -c '.case_order|sort' "$MANIFEST_FILE")" || return 1
  declared_ids="$(jq -c '([.current_cases[],.inherited_cases[],.control_cases[]]|unique|sort)' "$MANIFEST_FILE")" || return 1
  [[ "$case_ids" == "$order_ids" && "$case_ids" == "$declared_ids" ]] || return 1

  while IFS= read -r fixture; do
    [[ "$fixture" != /* && "$fixture" != *..* && -f "$EVAL_ROOT/$fixture" ]] || return 1
  done < <(jq -r '..|objects|.body_fixture? // empty' "$CASES_FILE" | LC_ALL=C sort -u)

  jq -e '
    def safe_path: type=="string" and length>0 and (startswith("/")|not) and (contains("..")|not);
    [.cases[].steps[]?|select(.op=="static")|.assertions[] |
      (.source.kind as $kind |
       (["candidate_path","candidate_file_text","candidate_file_json","compose_config_json"]|index($kind))!=null and
       (if $kind=="compose_config_json" then (.source|has("path")|not) and .type=="json"
        else (.source.path|safe_path) and
          (($kind=="candidate_path" and .type=="path") or ($kind=="candidate_file_text" and .type=="text") or ($kind=="candidate_file_json" and .type=="json")) end))] | all
  ' "$CASES_FILE" >/dev/null || return 1

  declared_captures="$(jq -c '[..|objects|.captures?[]?.key]|unique|sort' "$CASES_FILE")" || return 1
  referenced_captures="$(jq -c '[..|objects|select((.source? // .kind?)=="saved")|.key]|unique|sort' "$CASES_FILE")" || return 1
  placeholder_captures="$(jq -c '[..|strings|scan("\\{\\{saved\\.([^}]+)\\}\\}")|.[0]]|unique|sort' "$CASES_FILE")" || return 1
  jq -n -e --argjson declared "$declared_captures" --argjson referenced "$referenced_captures" --argjson placeholders "$placeholder_captures" '($referenced+$placeholders|unique)-$declared|length==0' >/dev/null || return 1
  jq -e '[..|objects|.captures?[]?.key] as $keys | ($keys|length)==($keys|unique|length)' "$CASES_FILE" >/dev/null || return 1
  jq -e '[..|strings|select(gsub("\\{\\{saved\\.[A-Za-z0-9][A-Za-z0-9_-]*\\}\\}";"")|contains("{{saved."))]|length==0' "$CASES_FILE" >/dev/null || return 1
  jq -n -e --slurpfile cases "$CASES_FILE" --slurpfile manifest "$MANIFEST_FILE" '
    def placeholder_keys: [..|strings|scan("\\{\\{saved\\.([^}]+)\\}\\}")|.[0]];
    def saved_ref_keys: [..|objects|select((.source? // .kind?)=="saved")|.key];
    def request_events:
      (.request // {}) as $request |
      (($request|placeholder_keys)[] as $key|{kind:"ref",key:$key}),
      ((.captures // [])[]?.key as $key|{kind:"save",key:$key}),
      (((.assertions // [])|saved_ref_keys)[] as $key|{kind:"ref",key:$key});
    def step_events:
      (.op // "request") as $op |
      if $op=="sequence" then .requests[]|request_events
      elif $op=="request" then request_events
      elif $op=="log_scan" then (((.assertions // [])|saved_ref_keys)[] as $key|{kind:"ref",key:$key})
      else empty end;
    def valid_order($role):
      [$manifest[0].case_order[] as $id | $cases[0].cases[] | select(.id==$id) |
       select((.applies_to // ["candidate","B","ref"])|index($role)) | .steps[] | step_events] as $events |
      reduce $events[] as $event ({seen:[],ok:true};
        if $event.kind=="save" then .seen += [$event.key] | .seen |= unique
        elif (.seen|index($event.key))==null then .ok=false else . end) | .ok;
    all(["candidate","B","ref"][];valid_order(.))
  ' >/dev/null || return 1

  while IFS= read -r hash_path; do
    [[ "$hash_path" != /* && "$hash_path" != *..* ]] || return 1
  done < <(jq -r '.cases[].steps[]?|select(.op=="hash")|.hash_file' "$CASES_FILE")
  while IFS= read -r hash_file; do
    [[ -f "$EVAL_ROOT/$hash_file" ]] || return 1
    hash_paths="$(awk '{print $2}' "$EVAL_ROOT/$hash_file")" || return 1
    [[ "$(printf '%s\n' "$hash_paths" | sed '/^$/d' | sort | uniq -d)" == "" ]] || return 1
    while read -r expected hash_target; do
      [[ "$expected" =~ ^[0-9a-fA-F]{64}$ && -n "$hash_target" && "$hash_target" != *[[:space:]]* ]] || return 1
      [[ "$hash_target" != /* && "$hash_target" != *..* && -f "$TASK_ROOT/ref-answer/customer-system/$hash_target" ]] || return 1
    done < "$EVAL_ROOT/$hash_file"
  done < <(jq -r '.cases[].steps[]?|select(.op=="hash")|.hash_file' "$CASES_FILE" | LC_ALL=C sort -u)

  behavior_path="$(jq -er '.sources.behavior.path' "$CONTRACT_EVALUATORS_FILE")" || return 1
  dag_path="$(jq -er '.sources.dag.path' "$CONTRACT_EVALUATORS_FILE")" || return 1
  [[ "$behavior_path" == "$(jq -r '.behavior' "$MANIFEST_FILE")" && "$dag_path" == "$(jq -r '.contract_dag' "$MANIFEST_FILE")" ]] || return 1
  [[ "$behavior_path" != /* && "$behavior_path" != *..* && "$dag_path" != /* && "$dag_path" != *..* ]] || return 1
  [[ -f "$TASK_ROOT/$behavior_path" && -f "$TASK_ROOT/$dag_path" ]] || return 1
  [[ "$(file_hash "$TASK_ROOT/$behavior_path")" == "$(jq -r '.sources.behavior.sha256' "$CONTRACT_EVALUATORS_FILE")" ]] || return 1
  [[ "$(file_hash "$TASK_ROOT/$dag_path")" == "$(jq -r '.sources.dag.sha256' "$CONTRACT_EVALUATORS_FILE")" ]] || return 1

  jq -e --arg task "$TASK_ID" --arg profile "$PROFILE" --slurpfile cases "$CASES_FILE" --slurpfile manifest "$MANIFEST_FILE" '
    . as $root |
    def all_case_assertions:
      [$cases[0].cases[].steps[] as $step |
       if (($step.op // "request")=="sequence") then $step.requests[]?.assertions[]?.id else $step.assertions[]?.id end];
    def case_assertions:
      $cases[0].cases[] as $case | $case.steps[] as $step |
      (if (($step.op // "request")=="sequence") then $step.requests[]?.assertions[]? else $step.assertions[]? end) |
      {id:.id,roles:($case.applies_to // ["candidate","B","ref"])};
    (.schema=="c311-contract-evaluators-v2") and .task_id==$task and .profile==$profile and
    (.nodes|type=="array" and length>0) and (.topological_order|type=="array") and
    ([.nodes[].contract_id]|length)==([.nodes[].contract_id]|unique|length) and
    ([.nodes[].contract_id]|sort)==(.topological_order|sort) and
    (.reference_gaps|type=="array") and ([.reference_gaps[].id]|length)==([.reference_gaps[].id]|unique|length) and
    (([$root.reference_gaps[].id] - [$cases[0].cases[].id])|length)==([$root.reference_gaps[].id]|length) and
    (([.nodes[].contract_id] - [.reference_gaps[].id])|length)==([.nodes[].contract_id]|length) and
    (.controls.assertions|type=="array") and
    all(.controls.assertions[]; (.assertion_id|type=="string" and length>0) and (.purpose|type=="string" and length>0) and
      (.applies_to|type=="array" and length>0 and all(.[]; . as $role | ["candidate","B","ref"]|index($role)!=null))) and
    (.controls.assertion_ids|sort)==([.controls.assertions[].assertion_id]|sort) and
    (all(.controls.assertions[]; . as $control |
      if ($control.assertion_id|startswith("lifecycle.")) then true
      else ([ $cases[0].cases[] as $case | $case.steps[] as $step |
              (if (($step.op // "request")=="sequence") then $step.requests[]?.assertions[]? else $step.assertions[]? end) |
              select(.id==$control.assertion_id) | (($case.applies_to // ["candidate","B","ref"])|sort) ] == [($control.applies_to|sort)]) end)) and
    all(.nodes[]; . as $node |
      (.contract_id|type=="string" and length>0) and (.scope=="inherited" or .scope=="delta") and
      (.weight==1 or .weight==2 or .weight==3) and .coverage=="active" and .aggregation=="all_observables" and
      (.prerequisites|type=="array" and length==(unique|length) and index($node.contract_id)==null) and
      (.requirement_source_refs|type=="array" and length>0) and
      (.validation_expectations.ref=="PASS") and
      (["PASS","NON_PASS","PASS_ALREADY_PRESENT"]|index($node.validation_expectations.B))!=null and
      (.observables|type=="array" and length>0) and
      ([.observables[].observable_id]|length)==([.observables[].observable_id]|unique|length) and
      all(.observables[]; (.observable_id|type=="string" and length>0) and (.statement|type=="string" and length>0) and
        (.evaluator_kind|type=="string" and length>0) and (.assertion_ids|type=="array" and length>0 and length==(unique|length)))) and
    all(.reference_gaps[]; (.id|type=="string" and length>0) and (.scope=="inherited" or .scope=="delta") and (.reason|type=="string" and length>0)) and
    ([.nodes[].prerequisites[]] - [.nodes[].contract_id] | length)==0 and
    (reduce .topological_order[] as $id ({seen:[],ok:true};
      . as $state | ($root.nodes[]|select(.contract_id==$id)) as $node |
      if (($node.prerequisites-$state.seen)|length)>0 then .ok=false else .seen += [$id] end) | .ok) and
    ([.nodes[].observables[].assertion_ids[],.controls.assertions[].assertion_id]|length)==
      ([.nodes[].observables[].assertion_ids[],.controls.assertions[].assertion_id]|unique|length) and
    ([.nodes[].observables[].assertion_ids[],.controls.assertions[].assertion_id]|sort)==
      ((["lifecycle.build","lifecycle.startup","lifecycle.readiness"]+all_case_assertions)|unique|sort) and
    all(.nodes[].observables[].assertion_ids[]; . as $aid |
      if ($aid|startswith("lifecycle.")) then true
      else (["candidate","B","ref"] - ([case_assertions|select(.id==$aid)|.roles[]]|unique) | length)==0 end) and
    ([.nodes[] as $node |
      ([ $node.observables[].assertion_ids[] as $aid |
        ([ $cases[0].cases[] as $case | $case.steps[] as $step |
          (if (($step.op // "request")=="sequence") then $step.requests[]?.assertions[]? else $step.assertions[]? end) |
          select(.id==$aid) | if ($manifest[0].inherited_cases|index($case.id)) then "inherited" else "delta" end ]|unique) as $scopes |
        (($scopes|length)==0 or $scopes==[$node.scope]) ]|all)]|all)
  ' "$CONTRACT_EVALUATORS_FILE" >/dev/null || return 1
  jq -e '([..|objects|select(has("shell") or has("command") or has("exec"))]|length)==0' "$CONTRACT_EVALUATORS_FILE" >/dev/null || return 1

  jq -e --arg task "$TASK_ID" --arg profile "$PROFILE" --arg version "$RUNNER_VERSION" \
    --arg fingerprint "$CASE_FINGERPRINT" --arg content_fingerprint "$CASE_CONTENT_FINGERPRINT" \
    --arg contract_fingerprint "$CONTRACT_FINGERPRINT" --arg gap_fingerprint "$REFERENCE_GAP_FINGERPRINT" \
    --slurpfile projection "$CONTRACT_EVALUATORS_FILE" '
    (.schema|test("^(c311-evaluation-baseline-v[3-6])$")) and .task_id==$task and .profile==$profile and .evaluator_version==$version and
    .source_role=="ref" and .source_path=="ref-answer/customer-system" and
    .case_fingerprint==$fingerprint and .case_content_fingerprint==$content_fingerprint and
    .contract_fingerprint==$contract_fingerprint and .reference_gap_fingerprint==$gap_fingerprint and
    .contract_count==($projection[0].nodes|length) and (.contract_ids|sort)==([$projection[0].nodes[].contract_id]|sort) and
    .observable_count==([$projection[0].nodes[].observables[]]|length) and
    (.observable_ids|sort)==([$projection[0].nodes[].observables[].observable_id]|sort) and
    .reference_gap_count==($projection[0].reference_gaps|length) and
    (.reference_gap_ids|sort)==([$projection[0].reference_gaps[].id]|sort) and
    (.assertion_ids|sort)==([$projection[0].nodes[].observables[].assertion_ids[],$projection[0].controls.assertions[].assertion_id]|unique|sort) and
    (.control_assertion_ids|sort)==([$projection[0].controls.assertions[].assertion_id]|sort) and
    .atomic_assertion_count==(.assertion_ids|length) and
    (.validation_expectations.ref_pass_contract_ids|sort)==([$projection[0].nodes[]|select(.validation_expectations.ref=="PASS")|.contract_id]|sort) and
    (.validation_expectations.b_pass_contract_ids|sort)==([$projection[0].nodes[]|select(.validation_expectations.B=="PASS")|.contract_id]|sort) and
    (.validation_expectations.b_non_pass_contract_ids|sort)==([$projection[0].nodes[]|select(.validation_expectations.B=="NON_PASS")|.contract_id]|sort) and
    (.validation_expectations.b_pass_already_present_contract_ids|sort)==([$projection[0].nodes[]|select(.validation_expectations.B=="PASS_ALREADY_PRESENT")|.contract_id]|sort) and
    ([.contract_inventory[]|{contract_id,scope,weight,prerequisites,observable_ids,ref_expectation,b_expectation}]|sort_by(.contract_id))==([$projection[0].nodes[]|{contract_id,scope,weight,prerequisites,observable_ids:[.observables[].observable_id],ref_expectation:.validation_expectations.ref,b_expectation:.validation_expectations.B}]|sort_by(.contract_id)) and
    .source_hashes.behavior==$projection[0].sources.behavior.sha256 and .source_hashes.dag==$projection[0].sources.dag.sha256 and
    (has("reference_status")|not) and (has("reference_score")|not)
  ' "$BASELINE_FILE" >/dev/null || return 1
  return 0
}

# v5 accepts the work-order-backed projection and the restricted runtime
# primitives.  The older validator above is kept for historical readability;
# this validator is the only one called by the v5 entry point.
validate_config_v5() {
  local runner_hash policy_hash contract_hash behavior_path dag_path hash_paths
  runner_hash="$(file_hash "$EVAL_ROOT/run.sh")" || return 1
  policy_hash="$(file_hash "$POLICY_FILE")" || return 1
  contract_hash="$(file_hash "$CONTRACT_EVALUATORS_FILE")" || return 1

  jq -e --arg runner_hash "$runner_hash" --arg policy_hash "$policy_hash" --arg contract_hash "$contract_hash" '
    def safe_path:
      type=="string" and length>0 and (contains("\u0000")|not) and (startswith("/")|not) and (contains("..")|not);
    (.schema|test("^(c311-evaluation-manifest-v[3-6])$")) and
    (.runner_version|type=="string" and test("^c311-eval-v[3-6]$")) and (.evaluator_version|type=="string" and test("^c311-eval-v[3-6]$")) and
    (.task_id|type=="string" and length>0) and
    (.profile|type=="string" and length>0) and
    ((.predecessor|type)=="string" or .predecessor==null) and
    (.runtime|type=="object" or type=="string") and
    (if (.runtime|type)=="string" then true else
    (.runtime.mode=="direct_image" or .runtime.mode=="candidate_compose_or_generated") and
    ((.runtime.compose_path==null) or (.runtime.compose_path|safe_path)) and
    (.runtime.app_service_names as $apps | ($apps|type)=="array" and ($apps|length)>0 and all($apps[];type=="string" and length>0 and test("^[A-Za-z0-9_.-]+$"))) and
    (.runtime.database_service_names as $dbs | ($dbs|type)=="array" and all($dbs[];type=="string" and length>0 and test("^[A-Za-z0-9_.-]+$"))) and
    (.runtime.allowed_environment_keys as $envs | ($envs|type)=="array" and ($envs|length)==($envs|unique|length) and all($envs[];type=="string" and test("^[A-Za-z_][A-Za-z0-9_]*$"))) and
    (.runtime.allowed_build_args as $args | ($args|type)=="array" and ($args|length)==($args|unique|length) and all($args[];type=="string" and test("^[A-Za-z_][A-Za-z0-9_]*$"))) and
    ((.runtime.env_defaults // {}) as $defaults |
      (.runtime.allowed_environment_keys) as $allowed_environment_keys |
      ($defaults|type)=="object" and
      ((($defaults|keys) - $allowed_environment_keys)|length)==0 and
      all($defaults|to_entries[]; (.key|type=="string" and test("^[A-Za-z_][A-Za-z0-9_]*$")) and
        (.value|type=="string" or type=="number" or type=="boolean"))) end) and
    (.health_path|type=="string" and length>0 and startswith("/")) and
    ((.readiness_path//"")|type=="string") and
    (.case_order|type=="array") and (.current_cases|type=="array") and (.inherited_cases|type=="array") and (.control_cases|type=="array") and
    (([.current_cases[],.inherited_cases[],.control_cases[]]|length)==([.current_cases[],.inherited_cases[],.control_cases[]]|unique|length)) and
    (([.case_order[]]|sort)==([.current_cases[],.inherited_cases[],.control_cases[]]|sort)) and
    (.contract_evaluators=="config/contract-evaluators.json") and (.behavior==null or (.behavior|safe_path)) and (.contract_dag|safe_path) and
    (.contract_evaluators_sha256==$contract_hash) and (.runner_sha256==$runner_hash) and (.policy_sha256==$policy_hash) and
    (.reference_hash|type=="object")
  ' "$MANIFEST_FILE" >/dev/null || return 1

  # Case groups are a closed partition.  Contract controls deliberately stay
  # outside contract_scope because they do not own a Contract node.
  jq -e '
    def safe_path:
      type=="string" and length>0 and (contains("\u0000")|not) and (startswith("/")|not) and (contains("..")|not);
    def id_list:
      type=="array" and all(.[]; type=="string" and length>0) and length==(unique|length);
    def http_path:
      type=="string" and length>0 and startswith("/") and (contains("\u0000")|not) and
      (contains("\n")|not) and (contains("\r")|not) and (contains("..")|not);
    . as $manifest |
    (.case_order|id_list) and (.current_cases|id_list) and (.inherited_cases|id_list) and (.control_cases|id_list) and
    (([.current_cases[],.inherited_cases[],.control_cases[]]|length)==([.current_cases[],.inherited_cases[],.control_cases[]]|unique|length)) and
    ((.case_order|sort)==([.current_cases[],.inherited_cases[],.control_cases[]]|sort)) and
    (.contract_scope|type=="object") and
    ((.contract_scope|keys|sort)==([.current_cases[],.inherited_cases[]]|sort)) and
    all(.current_cases[]; . as $id | $manifest.contract_scope[$id]=="current") and
    all(.inherited_cases[]; . as $id | $manifest.contract_scope[$id]=="inherited") and
    (.health_path|http_path) and ((.readiness_path=="") or (.readiness_path|http_path)) and
    (.behavior==null or (.behavior|safe_path)) and (.contract_dag|safe_path) and
    ((.reference_hash=={strategy:"excluded"}) or
      ((.reference_hash|type=="object") and (.reference_hash.path|safe_path) and
       (.reference_hash.required_for|id_list) and (.reference_hash.required_for==["ref"]))) and
    (.runtime as $runtime |
      if ($runtime|type)=="string" then true else
        ($runtime.mode=="direct_image" or $runtime.mode=="candidate_compose_or_generated") and
        (if $runtime.mode=="direct_image" then
           ($runtime.compose_path==null or ($runtime.compose_path|safe_path))
         else
           ($runtime.compose_path|safe_path)
         end) and
        ($runtime.app_service_names|id_list) and ($runtime.app_service_names|length>0) and
        ($runtime.database_service_names|id_list) and
        ($runtime.allowed_environment_keys|id_list) and
        all($runtime.allowed_environment_keys[]; test("^[A-Za-z_][A-Za-z0-9_]*$")) and
        ($runtime.allowed_build_args|id_list) and
        all($runtime.allowed_build_args[]; test("^[A-Za-z_][A-Za-z0-9_]*$")) and
        (($runtime.env_defaults // {})|type=="object") and
        (((($runtime.env_defaults // {})|keys) - $runtime.allowed_environment_keys)|length==0) and
        all(($runtime.env_defaults // {})|to_entries[];
          (.key|test("^[A-Za-z_][A-Za-z0-9_]*$")) and
          (.value | (type=="string" or type=="number" or type=="boolean")))
      end)
  ' "$MANIFEST_FILE" >/dev/null || return 1

  jq -e --arg version "$RUNNER_VERSION" '
    (.schema|test("^(c311-evaluation-policy-v[3-6])$")) and ((.runner_version//.evaluator_version)==$version) and
    (.score.algorithm=="weighted_contract_nodes" and .score.scale==100 and .score.round_digits==2 and
      .score.groups==["inherited","current"] and .score.group_aggregation=="weighted_mean" and
      (.score.overall_group_weights.inherited|type)=="number" and (.score.overall_group_weights.current|type)=="number" and
      .score.empty_group=="renormalize_present_groups" and .score.blocked_aggregate_contribution=="zero" and
      .score.reference_gaps=="excluded") and
    (.contract_evaluation.coverage=="active" and .contract_evaluation.aggregation=="all_observables" and
      ((.contract_evaluation.partial_status // "NOT_EVALUATED")|type)=="string" and
      .contract_evaluation.pass_score==100 and .contract_evaluation.fail_score==0 and
      .contract_evaluation.prerequisite_mode=="all" and .contract_evaluation.unmet_status=="BLOCKED" and
      .contract_evaluation.blocked_score==null) and
    (.reference_gaps.execute==false and .reference_gaps.score==false) and
    (.hard_failure_categories|type=="array" and length==(unique|length) and all(.[]; type=="string" and length>0 and IN("BUILD","SECURITY","AUTHORIZATION","PERSISTENCE","EXPRESSION_ESCAPE"))) and
    (.exit_codes.PASS==0 and .exit_codes.CANDIDATE_FAIL==10 and .exit_codes.HARD_FAIL==11 and
      .exit_codes.INFRA_ERROR==20 and .exit_codes.CONFIG_ERROR==30 and .exit_codes.UNSUPPORTED==31 and .exit_codes.RELEASE_FAIL==40) and
    (.release|type=="object") and
    .release.require_ref_pass==true and .release.require_ref_controls_pass==true and
    .release.require_ref_partial_pass==true and .release.ref_score==100 and
    .release.require_b_build==true and .release.require_b_transport==true and
    .release.require_b_inherited_pass==true and .release.require_b_inherited_partial_pass==true and
    .release.require_all_non_pass_delta_non_pass==true and
    .release.require_delta_direct_failure_when_targeted==true and
    .release.allow_no_delta==true and .release.blocked_satisfies_non_pass==true and
    .release.blocked_satisfies_direct_negative==false and
    .release.partial_satisfies_direct_negative==false and
    .release.invalid_run_satisfies_negative==false
  ' "$POLICY_FILE" >/dev/null || return 1

  jq -e --slurpfile manifest "$MANIFEST_FILE" --slurpfile policy "$POLICY_FILE" '
    def safe_path:
      type=="string" and length>0 and (contains("\u0000")|not) and (startswith("/")|not) and (contains("..")|not);
    def ref_value:
      type=="object" and ((.source//.kind) as $source |
        (["response","saved","request","literal"]|index($source))!=null and
        ((.path//".")|type)=="string" and ($source!="saved" or (.key|type=="string" and test("^[A-Za-z0-9][A-Za-z0-9_-]*$"))) and
        ($source!="literal" or has("value")));
    def valid_failure_category:
      if has("failure_category") then
        .failure_category as $category |
        ($category|type)=="string" and ($category|length)>0 and
        ($policy[0].hard_failure_categories|index($category))!=null
      else true end;
    def assertion:
      . as $a |
      ($a|type)=="object" and ($a.id|type)=="string" and ($a.id|length)>0 and
      (($a.type) as $type | ($type|type)=="string" and (["status","json","text","hash","path","metric","process"]|index($type))!=null) and
      (($a.contract) as $contract | ($contract|type)=="string" and (["exact","invariant","normalized","alternative","relational"]|index($contract))!=null) and
      ($a.source|type)=="object" and ($a.matcher|type)=="object" and (($a.hard//false)|type)=="boolean" and
      valid_failure_category and
      (if $a.contract=="normalized" then
        $a.type=="json" and ($a.matcher.comparison=="equal" or $a.matcher.comparison=="subset") and ($a.matcher.left|ref_value) and ($a.matcher.right|ref_value) and
        ($a.matcher.normalize|type=="object")
       elif $a.contract=="relational" then
        ($a.type=="json" and ($a.matcher.left|ref_value) and ($a.matcher.right|ref_value) and
          ($a.matcher.operator as $operator | (["equal","not_equal","greater_than","greater_or_equal","contains","same_set"]|index($operator))!=null))
       elif $a.contract=="alternative" then
        ($a.matcher.allowed_statuses|type=="array" and ($a.matcher.allowed_statuses|length)>=2 and ($a.matcher.reason|type=="string" and ($a.matcher.reason|length)>0))
      else true end) and
      (if $a.type=="metric" and $a.matcher.comparison=="labels_constrained" then
        $a.contract=="invariant" and
        ($a.matcher.metric_name|type)=="string" and ($a.matcher.metric_name|length)>0 and
        ($a.matcher.allowed_label_names|type)=="array" and ($a.matcher.allowed_label_names|length)>0 and
        ($a.matcher.allowed_label_names|length)==($a.matcher.allowed_label_names|unique|length) and
        all($a.matcher.allowed_label_names[];type=="string" and test("^[A-Za-z_][A-Za-z0-9_]*$")) and
        ($a.matcher.required_label_names|type)=="array" and
        ($a.matcher.required_label_names|length)==($a.matcher.required_label_names|unique|length) and
        all($a.matcher.required_label_names[];type=="string" and test("^[A-Za-z_][A-Za-z0-9_]*$")) and
        (($a.matcher.required_label_names - $a.matcher.allowed_label_names)|length)==0 and
        ($a.matcher.max_label_count|type)=="number" and ($a.matcher.max_label_count|floor)==$a.matcher.max_label_count and
        $a.matcher.max_label_count>=($a.matcher.required_label_names|length) and
        ($a.matcher.label_value_patterns|type)=="object" and
        (($a.matcher.label_value_patterns|keys) - $a.matcher.allowed_label_names | length)==0 and
        all($a.matcher.label_value_patterns|to_entries[]; (.key|type)=="string" and (.value|type)=="string")
      else true end);
    def app_service:
      . as $service |
      type=="string" and length>0 and test("^[A-Za-z0-9_.-]+$") and
      ($manifest[0].runtime.app_service_names|index($service))!=null;
    def declared_service:
      . as $service |
      type=="string" and length>0 and test("^[A-Za-z0-9_.-]+$") and
      (($manifest[0].runtime.app_service_names + $manifest[0].runtime.database_service_names)|index($service))!=null;
    def scalar: (type=="string" or type=="number" or type=="boolean");
    def env_map:
      type=="object" and all(to_entries[];
        (.key as $key | ($key|type)=="string" and ($key|test("^[A-Za-z_][A-Za-z0-9_]*$")) and ($manifest[0].runtime.allowed_environment_keys|index($key))!=null) and
        (.value|scalar));
    def build_arg_map:
      type=="object" and all(to_entries[];
        (.key as $key | ($key|type)=="string" and ($key|test("^[A-Za-z_][A-Za-z0-9_]*$")) and ($manifest[0].runtime.allowed_build_args|index($key))!=null) and
        (.value|scalar));
    def request:
      ((.request.csrf_fixture // "session")|IN("session","session_if_present")) and
      ((.request.origin_fixture // "app")|IN("app")) and
      (if .request.csrf_fixture then ((.request.headers // {} | keys | any(.[]; ascii_downcase=="x-csrf-token"))|not) else true end) and
      (if .request.origin_fixture then ((.request.headers // {} | keys | any(.[]; ascii_downcase=="origin"))|not) else true end) and
      (if .request.body_from_saved then (.request.body_from_saved|type=="string" and test("^[A-Za-z0-9][A-Za-z0-9_-]*$")) and (.request.body==null) and (.request.body_fixture==null) else true end) and
      ((.request.token_variant // "valid")|IN("valid","expired","wrong_audience","missing_scope","wrong_issuer","invalid_signature","unknown_client")) and
      ((.request.fixture // "candidate")|IN("candidate","workflow")) and
      (.request|type=="object" and (.method|type=="string" and test("^[A-Za-z]+$")) and (.path|type=="string" and startswith("/")) and (if has("session") then (.session|type=="string" and test("^[A-Za-z0-9][A-Za-z0-9_-]*$")) else true end)) and
      (if (.request|has("cookie_jar")) then
        (.request.cookie_jar|type=="string" and test("^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")) and
        ((.request.headers // {} | keys | any(.[]; ascii_downcase=="cookie"))|not)
       else true end) and
      (if has("pagination") then
        (.request.method=="GET") and (.poll_until==null) and
        (.pagination|type=="object" and (keys|sort)==["id_field","max_items","max_pages","max_seconds"] and
          (.id_field|type=="string" and test("^[A-Za-z_][A-Za-z0-9_]*$")) and
          (.max_pages|type=="number" and floor==. and .>=1 and .<=100) and
          (.max_items|type=="number" and floor==. and .>=1 and .<=10000) and
          (.max_seconds|type=="number" and floor==. and .>=1 and .<=120))
       else true end) and
      (if has("poll_until") then
        (.poll_until|type=="object" and (keys|sort)==["max_seconds","predicate","status"] and
          (.status|type=="number" and floor==. and .>=100 and .<=599) and
          (.predicate|type=="string" and length>0 and (contains("\u0000")|not)) and
          (.max_seconds|type=="number" and floor==. and .>=1 and .<=120))
       else true end) and
      ((.captures//[])|type=="array" and all(.[];
        type=="object" and (.key|type=="string" and test("^[A-Za-z0-9][A-Za-z0-9_-]*$")) and
        (.source as $source | (["status","response_json","request_json","response_text","response_header","metric"]|index($source))!=null) and
        ((.path//.header//".")|type=="string") and (if has("all") then .source=="response_header" and (.all|type)=="boolean" else true end))) and
      (.assertions|type=="array" and all(.[];assertion)) and ((.assertions|length)>0 or (.captures//[]|length)>0);
    def common_step:
      ((.assertions//[])|type=="array" and all(.[];assertion));
    def valid_step:
      (.op//"request") as $op |
      if $op=="request" then request
      elif $op=="sequence" then (.requests|type=="array" and length>0 and all(.[];request))
      elif $op=="external_case" or $op=="browser" then common_step and (.adapter|safe_path) and (.scenario|type=="string" and test("^[A-Za-z0-9_.:-]+$"))
      elif $op=="python_case" then (.case_id|type=="string" and test("^SYS-[A-Z0-9-]+$")) and common_step
      elif $op=="candidate_cli" then common_step and (.args|type=="array" and length==2 and all(.[];type=="string" and (contains("\u0000")|not)) and (.[0]|IN("export","import"))) and ((.files//{})|type=="object" and all(to_entries[];(.key|test("^/tmp/cov90-[a-z0-9-]+\\.json$")) and (.value|type=="string")))
      elif $op=="database_snapshot" then common_step and ((.service//"postgresql") as $service | ($manifest[0].runtime.database_service_names|index($service))!=null)
      elif $op=="static" then common_step
      elif $op=="log_scan" then common_step and ((.service//"application")|app_service)
      elif $op=="log_json" then common_step and ((.service//"application")|app_service) and all(.assertions[]; ((.matcher.expect // "present")|IN("present","absent")))
      elif $op=="metric_sample" then common_step and ((.service//"application")|app_service)
      elif $op=="restart" then true
      elif $op=="entrypoint" then ((.service//"application")|app_service) and ((.args//["version"]) as $args | ($args|type)=="array" and ($args|length)==1 and $args[0]=="version") and ((.build_args//{})|build_arg_map) and ((.environment//.env//{})|env_map) and common_step
      elif $op=="startup_variant" then ((.service//"application")|app_service) and ((.environment//.env//{})|env_map) and ((.build_args//{})|build_arg_map) and (((.expect_exit//(if .expect_exit_nonzero==true then "nonzero" else "zero" end)) as $expect | (["zero","nonzero"]|index($expect))!=null)) and common_step
      elif $op=="service_control" then ((.service//"application")|declared_service) and ((.action//"restart")|IN("start","stop","restart","SIGTERM")) and common_step
      elif $op=="signal" then ((.service//"application")|declared_service) and (((.signal//"TERM") as $signal | (["TERM","SIGTERM"]|index($signal))!=null)) and (((.max_seconds//10) as $seconds | ($seconds|type)=="number" and $seconds>=1 and $seconds<=600)) and common_step
      elif $op=="header_capture" then request
      elif $op=="network_inspect_json" or $op=="database_target" then common_step
      elif $op=="hash" then (.hash_file|safe_path) and common_step
      else false end;
    (.schema|test("^(c311-evaluation-cases-v[3-5])$")) and (.cases|type=="array") and
      all(.cases[]; (.id|type=="string" and length>0) and (.stage|type=="string" and length>0) and (.steps|type=="array" and length>0 and all(.[];valid_step))) and
      ([.cases[].id]|length)==([.cases[].id]|unique|length) and
      ([..|objects|select(has("shell") or has("command") or has("exec"))]|length)==0
  ' "$CASES_FILE" >/dev/null || return 1

  # Compile every user-supplied jq expression, regex, and JSON path during
  # configuration validation.  A malformed matcher is a configuration error,
  # rather than a business assertion failure discovered after startup.
  while IFS= read -r -d '' predicate; do
    jq -n "def __c311_predicate: ($predicate); null" >/dev/null 2>&1 || return 1
  done < <(jq -j '..|objects|(.matcher?.predicate? // empty, .poll_until?.predicate? // empty) | . + "\u0000"' "$CASES_FILE")
  jq -e '
    [..|objects|select(.matcher?.pattern_mode=="regex")|
      (.matcher.pattern as $pattern | try ((""|test($pattern))|true) catch false)] |
    all
  ' "$CASES_FILE" >/dev/null 2>&1 || return 1
  while IFS= read -r jq_path; do
    [[ -n "$jq_path" ]] || continue
    jq -n "def __c311_path: ($jq_path); null" >/dev/null 2>&1 || return 1
  done < <(jq -r '[..|objects|select((.source? // .kind?)=="response" or (.source? // .kind?)=="request" or (.source? // .kind?)=="saved")|.path? // empty,
                         ..|objects|.captures?[]?|select(.source=="response_json" or .source=="request_json")|.path? // empty,
                         ..|objects|.matcher?.normalize?.ignore_paths[]? // empty,
                         ..|objects|.matcher?.normalize?.sort_arrays[]? // empty] | .[]' "$CASES_FILE")

  jq -e --slurpfile manifest "$MANIFEST_FILE" '
    def safe_path:
      type=="string" and length>0 and (contains("\u0000")|not) and (startswith("/")|not) and (contains("..")|not);
    def roles:
      type=="array" and length>0 and length==(unique|length) and
      all(.[]; . as $role | ["candidate","B","ref"]|index($role)!=null);
    def assertion_list:
      [ .cases[]?.steps[]? as $step |
        if (($step.op//"request")=="sequence") then $step.requests[]?.assertions[]? else $step.assertions[]? end ];
    ([.cases[].id]|sort)==($manifest[0].case_order|sort) and
    all(.cases[];
      (.id|type=="string" and length>0) and (.stage|type=="string" and length>0) and
      ((.applies_to // ["candidate","B","ref"])|roles)) and
    ([assertion_list[].id]|length)==([assertion_list[].id]|unique|length) and
    all(assertion_list[];
      . as $assertion |
      ($assertion.id|type=="string" and length>0) and
      (($assertion.type) as $type | ($type|type)=="string" and
        (["status","json","text","hash","path","metric","process"]|index($type))!=null) and
      (($assertion.contract) as $contract | ($contract|type)=="string" and
        (["exact","invariant","normalized","alternative","relational"]|index($contract))!=null) and
      ($assertion.source|type=="object") and ($assertion.source.kind|type=="string" and length>0) and
      ($assertion.matcher|type=="object") and (($assertion.hard//false)|type=="boolean") and
      (($assertion.source.kind) as $kind |
        if (["candidate_path","candidate_file_text","candidate_file_json","hash_manifest"]|index($kind))!=null
        then ($assertion.source.path|safe_path)
        else true end)) and
    all(.cases[].steps[]? | select((.op//"request")=="hash");
      (.hash_file|safe_path) and ((.assertions|type)=="array" and (.assertions|length)>0)) and
    all(.cases[] | select(any(.steps[]?; (.op//"request")=="hash"));
      ((.applies_to // ["candidate","B","ref"])==["ref"])) and
    all(.. | objects | (.body_fixture?, .matcher?.expected_fixture?) // empty; safe_path) and
    ([..|objects|select(has("shell") or has("command") or has("exec"))]|length)==0
  ' "$CASES_FILE" >/dev/null || return 1

  # Runtime placeholders are deliberately closed over a small allow-list.  A
  # typo must be a configuration error before Docker or the candidate starts.
  while IFS= read -r placeholder; do
    [[ -n "$placeholder" ]] || continue
    case "$placeholder" in
      saved.[A-Za-z0-9_-]*|generated.database_password|generated.database_url|generated.metrics_username|generated.metrics_password|generated.build_version|generated.app_base_url|generated.seed_password|fixture.base64_over_attachment_limit) ;;
      *) return 1 ;;
    esac
  done < <(jq -r '..|strings|scan("\\{\\{([^}]+)\\}\\}")|.[0]' "$CASES_FILE" 2>/dev/null | LC_ALL=C sort -u)
  if jq -e '[..|strings|select(gsub("\\{\\{(saved\\.[A-Za-z0-9_-]+|generated\\.(database_password|database_url|metrics_username|metrics_password|build_version|app_base_url|seed_password)|fixture\\.base64_over_attachment_limit))\\}\\}";"")|contains("{{"))]|length>0' "$CASES_FILE" >/dev/null 2>&1; then
    return 1
  fi

  while IFS= read -r fixture; do
    [[ -n "$fixture" && -f "$EVAL_ROOT/$fixture" ]] || return 1
  done < <(jq -r '.. | objects | (.body_fixture?, .matcher?.expected_fixture?) // empty' "$CASES_FILE" | LC_ALL=C sort -u)
  while IFS= read -r fixture; do
    jq -e . "$EVAL_ROOT/$fixture" >/dev/null || return 1
  done < <(jq -r '.. | objects | .matcher?.expected_fixture? // empty' "$CASES_FILE" | LC_ALL=C sort -u)

  while IFS= read -r hash_file; do
    [[ -f "$EVAL_ROOT/$hash_file" ]] || return 1
    hash_paths="$(awk 'NF {print $2}' "$EVAL_ROOT/$hash_file")" || return 1
    [[ "$(printf '%s\n' "$hash_paths" | sed '/^$/d' | LC_ALL=C sort | uniq -d)" == "" ]] || return 1
    while IFS=' ' read -r expected hash_target extra; do
      [[ -z "$expected$hash_target$extra" ]] && continue
      [[ "$expected" =~ ^[0-9a-fA-F]{64}$ && -n "$hash_target" && -z "$extra" && "$hash_target" != *[[:space:]]* ]] || return 1
      [[ "$hash_target" != /* && "$hash_target" != *..* && -f "$TASK_ROOT/ref-answer/customer-system/$hash_target" ]] || return 1
    done < "$EVAL_ROOT/$hash_file"
  done < <(jq -r '.cases[].steps[]? | select((.op//"request")=="hash") | .hash_file' "$CASES_FILE" | LC_ALL=C sort -u)

  # Behavior is optional for DAG-only generation; the DAG source is mandatory.
  if jq -e '.behavior==null' "$MANIFEST_FILE" >/dev/null; then
    jq -e '.sources.behavior==null' "$CONTRACT_EVALUATORS_FILE" >/dev/null || return 1
    jq -e '.source_hashes.behavior==null' "$BASELINE_FILE" >/dev/null || return 1
    behavior_path=
  else
    behavior_path="$(jq -er '.sources.behavior.path' "$CONTRACT_EVALUATORS_FILE")" || return 1
    [[ "$behavior_path" == "$(jq -r '.behavior' "$MANIFEST_FILE")" && -f "$TASK_ROOT/$behavior_path" ]] || return 1
    [[ "$(file_hash "$TASK_ROOT/$behavior_path")" == "$(jq -r '.sources.behavior.sha256' "$CONTRACT_EVALUATORS_FILE")" ]] || return 1
  fi
  dag_path="$(jq -er '.sources.dag.path' "$CONTRACT_EVALUATORS_FILE")" || return 1
  [[ "$dag_path" == "$(jq -r '.contract_dag' "$MANIFEST_FILE")" && -f "$TASK_ROOT/$dag_path" ]] || return 1
  [[ "$(file_hash "$TASK_ROOT/$dag_path")" == "$(jq -r '.sources.dag.sha256' "$CONTRACT_EVALUATORS_FILE")" ]] || return 1

  jq -e --arg task "$TASK_ID" --arg profile "$PROFILE" --slurpfile cases "$CASES_FILE" --slurpfile manifest "$MANIFEST_FILE" '
    . as $root |
    def case_assertions:
      [ $cases[0].cases[] as $case |
        $case.steps[] as $step |
        (if (($step.op//"request")=="sequence") then $step.requests[]?.assertions[]? else $step.assertions[]? end) |
        {assertion_id:.id,case_id:$case.id,roles:($case.applies_to // ["candidate","B","ref"]),
         scope:(if ($manifest[0].inherited_cases|index($case.id))!=null then "inherited"
                elif ($manifest[0].current_cases|index($case.id))!=null then "current" else "control" end)} ];
    def case_assertion_ids: [case_assertions[].assertion_id];
    def lifecycle_control_ids: ["lifecycle.build","lifecycle.startup","lifecycle.readiness"];
    def projection_assertion_ids:
      ([.nodes[].observables[].assertion_ids[]] + [.controls.assertions[].assertion_id]);
    def valid_kind:
      . as $kind | ($kind|type)=="string" and
      (["static","static_build","compose_static","health","health_db","health_exclusion","health_json","health_variant","entrypoint","startup_variant","startup_log","startup_secrecy","database_failure","database_invalid","database_outage","database_outage_secrecy","database_secrecy","typed_error","not_found","error_secrecy","correlation","correlated_log","operational_log","metrics_auth","metrics_counter","metrics_labels","shutdown","integration","e2e"]|index($kind))!=null;
    def roles:
      type=="array" and length>0 and length==(unique|length) and
      all(.[]; . as $role | ["candidate","B","ref"]|index($role)!=null);
    (case_assertions | map({key:.assertion_id,value:.}) | from_entries) as $case_index |
    (.schema|test("^(c311-contract-evaluators-v[2-4])$")) and .task_id==$task and .profile==$profile and
    (.nodes|type=="array" and length>0) and (.topological_order|type=="array") and
    ([.nodes[].contract_id]|length)==([.nodes[].contract_id]|unique|length) and
    ([.nodes[].contract_id]|sort)==(.topological_order|sort) and
    (.reference_gaps|type=="array") and ([.reference_gaps[].id]|length)==([.reference_gaps[].id]|unique|length) and
    (([$root.reference_gaps[].id] - [$cases[0].cases[].id])|length)==([$root.reference_gaps[].id]|length) and
    (([.nodes[].contract_id] - [.reference_gaps[].id])|length)==([.nodes[].contract_id]|length) and
    (.controls|type=="object") and (.controls.aggregation=="all") and (.controls.assertions|type=="array") and
    ((.controls.assertion_ids|type)=="array") and
    ((.controls.assertion_ids|sort)==([.controls.assertions[].assertion_id]|sort)) and
    all(.controls.assertions[];
      (.assertion_id|type=="string" and length>0) and (.purpose|type=="string" and length>0) and (.applies_to|roles)) and
    (([.controls.assertions[].assertion_id]|length)==([.controls.assertions[].assertion_id]|unique|length)) and
    all(.nodes[]; . as $node |
      (.contract_id|type=="string" and length>0) and (.scope=="inherited" or .scope=="delta") and
      (.weight|type=="number" and floor==. and (.==1 or .==2 or .==3)) and (["active","partial","deferred","planned","not_applicable"]|index($node.coverage))!=null and .aggregation=="all_observables" and
      (.prerequisites|type=="array" and length==(unique|length) and index($node.contract_id)==null) and
      (.requirement_source_refs|type=="array") and
      (.validation_expectations as $expect |
        ($expect|type)=="object" and ($expect|keys|sort)==["B","ref"] and
        $expect.ref=="PASS" and
        (["PASS","NON_PASS","PASS_ALREADY_PRESENT"]|index($expect.B))!=null) and
      (.observables|type=="array" and length>0) and
      ([.observables[].observable_id]|length)==([.observables[].observable_id]|unique|length) and
      ((.unverified_observable_ids // []) as $unverified |
        ($unverified|type)=="array" and ($unverified|length)==($unverified|unique|length) and
        (($unverified - [.observables[].observable_id])|length)==0 and
        (if .coverage=="active" then ($unverified|length)==0
         else (.coverage_reason|type=="string" and length>0) and ($unverified|length)>0 end) and
        (if (.coverage|IN("deferred","planned","not_applicable")) then
           ([.observables[].assertion_ids[]]|length)==0 and
           ($unverified|sort)==([.observables[].observable_id]|sort)
         elif .coverage=="partial" then ([.observables[].assertion_ids[]]|length)>0
         else true end) and
        all(.observables[]; . as $observable |
          (.observable_id|type=="string" and length>0) and (.statement|type=="string" and length>0) and
          (.evaluator_kind|valid_kind) and (.assertion_ids|type=="array" and length==(unique|length)) and
          (if (.assertion_ids|length)==0 then ($unverified|index($observable.observable_id))!=null else true end)))) and
    all(.reference_gaps[]; (.id|type=="string" and length>0) and (.scope=="inherited" or .scope=="delta") and (.reason|type=="string" and length>0)) and
    ([.nodes[].prerequisites[]] - [.nodes[].contract_id] | length)==0 and
    (reduce .topological_order[] as $id ({seen:[],ok:true};
      . as $state | ($root.nodes[]|select(.contract_id==$id)) as $node |
      if (($node.prerequisites-$state.seen)|length)>0 then .ok=false else .seen += [$id] end) | .ok) and
    all(.nodes[]; . as $node |
      all($node.prerequisites[]; . as $parent_id |
        ($root.nodes[]|select(.contract_id==$parent_id)) as $parent |
        (($node.scope=="inherited" and $parent.scope=="delta")|not) and
        ($node.coverage!="active" or $parent.coverage=="active"))) and
    ([.nodes[].observables[].assertion_ids[],.controls.assertions[].assertion_id]|length)==
      ([.nodes[].observables[].assertion_ids[],.controls.assertions[].assertion_id]|unique|length) and
    (projection_assertion_ids|sort)==((case_assertion_ids + [.controls.assertions[] | select(.assertion_id|startswith("lifecycle.")) | .assertion_id])|sort) and
    all(.controls.assertions[] | select(.assertion_id|startswith("lifecycle."));
      . as $control | (lifecycle_control_ids|index($control.assertion_id))!=null) and
    all(.nodes[]; . as $node |
      all($node.observables[]; . as $observable |
        all($observable.assertion_ids[]; . as $assertion_id |
          [$case_index[$assertion_id] // empty] as $mapped |
          ($mapped|length)==1 and
          ($mapped[0].scope==(if $node.scope=="delta" then "current" else "inherited" end)) and
          (["candidate","B","ref"] - ($mapped[0].roles|unique)|length)==0))) and
    all(.controls.assertions[]; . as $control |
      if ($control.assertion_id|startswith("lifecycle.")) then true
      else
        [$case_index[$control.assertion_id] // empty] as $mapped |
        ($mapped|length)==1 and $mapped[0].scope=="control" and
        (($manifest[0].control_cases|index($mapped[0].case_id))!=null) and
        (($mapped[0].roles|sort)==($control.applies_to|sort))
      end)
  ' "$CONTRACT_EVALUATORS_FILE" >/dev/null || return 1

  jq -e --arg task "$TASK_ID" --arg profile "$PROFILE" --arg version "$RUNNER_VERSION" \
    --arg fingerprint "$CASE_FINGERPRINT" --arg content_fingerprint "$CASE_CONTENT_FINGERPRINT" \
    --arg contract_fingerprint "$CONTRACT_FINGERPRINT" --arg gap_fingerprint "$REFERENCE_GAP_FINGERPRINT" \
    --slurpfile projection "$CONTRACT_EVALUATORS_FILE" '
    (.schema|test("^(c311-evaluation-baseline-v[3-6])$")) and .task_id==$task and .profile==$profile and .evaluator_version==$version and
    .source_role=="ref" and .source_path=="ref-answer/customer-system" and
    .case_fingerprint==$fingerprint and .case_content_fingerprint==$content_fingerprint and
    .contract_fingerprint==$contract_fingerprint and .reference_gap_fingerprint==$gap_fingerprint and
    .contract_count==($projection[0].nodes|length) and (.contract_ids|sort)==([$projection[0].nodes[].contract_id]|sort) and
    .observable_count==([$projection[0].nodes[].observables[]]|length) and
    (.observable_ids|sort)==([$projection[0].nodes[].observables[].observable_id]|sort) and
    .reference_gap_count==($projection[0].reference_gaps|length) and
    (.reference_gap_ids|sort)==([$projection[0].reference_gaps[].id]|sort) and
    (.assertion_ids|sort)==([$projection[0].nodes[].observables[].assertion_ids[],$projection[0].controls.assertions[].assertion_id]|unique|sort) and
    (.control_assertion_ids|sort)==([$projection[0].controls.assertions[].assertion_id]|sort) and
    .atomic_assertion_count==(.assertion_ids|length) and
    (.validation_expectations.ref_pass_contract_ids|sort)==([$projection[0].nodes[]|select(.validation_expectations.ref=="PASS")|.contract_id]|sort) and
    (.validation_expectations.b_pass_contract_ids|sort)==([$projection[0].nodes[]|select(.validation_expectations.B=="PASS")|.contract_id]|sort) and
    (.validation_expectations.b_non_pass_contract_ids|sort)==([$projection[0].nodes[]|select(.validation_expectations.B=="NON_PASS")|.contract_id]|sort) and
    (.validation_expectations.b_pass_already_present_contract_ids|sort)==([$projection[0].nodes[]|select(.validation_expectations.B=="PASS_ALREADY_PRESENT")|.contract_id]|sort) and
    ([.contract_inventory[]|{contract_id,scope,weight,prerequisites,observable_ids,ref_expectation,b_expectation}]|sort_by(.contract_id))==([$projection[0].nodes[]|{contract_id,scope,weight,prerequisites,observable_ids:[.observables[].observable_id],ref_expectation:.validation_expectations.ref,b_expectation:.validation_expectations.B}]|sort_by(.contract_id)) and
    .source_hashes.behavior==$projection[0].sources.behavior.sha256 and .source_hashes.dag==$projection[0].sources.dag.sha256 and
    (has("reference_status")|not) and (has("reference_score")|not)
  ' "$BASELINE_FILE" >/dev/null || return 1
  if [[ -n "$behavior_path" ]]; then
    [[ "$(jq -r '.sources.behavior.sha256' "$CONTRACT_EVALUATORS_FILE")" == "$(file_hash "$TASK_ROOT/$behavior_path")" ]] || return 1
  fi
  [[ "$(jq -r '.sources.dag.sha256' "$CONTRACT_EVALUATORS_FILE")" == "$(file_hash "$TASK_ROOT/$dag_path")" ]] || return 1
  [[ "$(jq -r '.source_hashes.behavior' "$BASELINE_FILE")" == "$(jq -r '.sources.behavior.sha256' "$CONTRACT_EVALUATORS_FILE")" ]] || return 1
  [[ "$(jq -r '.source_hashes.dag' "$BASELINE_FILE")" == "$(jq -r '.sources.dag.sha256' "$CONTRACT_EVALUATORS_FILE")" ]] || return 1
  [[ "$(jq -r '.evaluator_artifacts_sha256["runtime/parse_delivery_notes.rb"]' "$MANIFEST_FILE")" == "$(file_hash "$EVAL_ROOT/runtime/parse_delivery_notes.rb")" ]] || return 1
  python3 "$EVAL_ROOT/runtime/late/dispatch.py" --validate --evaluation "$EVAL_ROOT" || return 1
  # coverage90 helper binding: altered adapters invalidate saved evidence.
  while IFS=$'\t' read -r artifact digest; do
    [[ "$artifact" != /* && "$artifact" != *..* && "$digest" == "$(file_hash "$EVAL_ROOT/$artifact")" ]] || return 1
  done < <(jq -r '.evaluator_artifacts_sha256 // {} | to_entries[] | [.key,.value] | @tsv' "$MANIFEST_FILE")
  return 0
}

redact() {
  sed -E \
    -e 's#("(DATABASE_URL|C311_SMTP_FAULT_USERNAME|MAIL_SMTP_USERNAME|password|passwd|token|session|session_id|access_token|refresh_token|cookie|authorization|attachment_body|attachment_content|secret)"[[:space:]]*:[[:space:]]*)"[^"]*"#\1"<REDACTED>"#gi' \
    -e 's#(^|[[:space:]])((DATABASE_URL|C311_SMTP_FAULT_USERNAME|MAIL_SMTP_USERNAME|password|passwd|token|session|session_id|access_token|refresh_token|cookie|authorization|attachment_body|attachment_content|secret)[[:space:]]*[=:][[:space:]]*)[^,}[:space:]]+#\1\2<REDACTED>#gi' \
    -e 's#(postgres(ql)?://)[^[:space:]"'\"']+#\1<REDACTED_DATABASE_URL>#gi' \
    -e 's#(DATABASE_URL[[:space:]]*[=:][[:space:]]*)[^[:space:],}"'\"']+#\1<REDACTED_DATABASE_URL>#gi' \
    -e 's#((password|passwd|token|session|cookie|authorization)[[:space:]]*[=:][[:space:]]*)[^[:space:],}"'\"']+#\1<REDACTED>#gi' \
    -e 's#(Bearer[[:space:]]+)[^[:space:]]+#\1<REDACTED>#gi' \
    -e 's#("?(attachment_body|secret)"?[[:space:]]*:[[:space:]]*")[^"]*(")#\1<REDACTED>\3#gi' \
    -e 's#C311_SENTINEL_[A-Za-z0-9_-]+#<REDACTED_SENTINEL>#g' \
    -e 's#c311-[[:alnum:]_-]*(password|token|secret)[[:alnum:]_-]*#<REDACTED_SECRET>#gi' \
    -e 's#(scim|session|access|refresh)[-_]?[[:alnum:]]*[-_]?(token|secret)[[:alnum:]_-]*#<REDACTED_SECRET>#gi' \
    -e 's#(correct|wrong|current|new)-password#<REDACTED_SECRET>#gi'
}

redact_json() {
  jq '
    def sensitive_key:
      test("^(C311_SMTP_FAULT_USERNAME|MAIL_SMTP_USERNAME)$"; "i") or test("(^|_)(database_url|password|passwd|token|session|session_id|access_token|refresh_token|cookie|authorization|attachment_body|attachment_content|secret)($|_)"; "i");
    def sensitive_string:
      test("((DATABASE_URL|password|passwd|token|session|session_id|access_token|refresh_token|cookie|authorization|attachment_(body|content)|secret)[\\\"]?[[:space:]]*[=:]|postgres(ql)?://|Bearer[[:space:]]+|(correct|wrong|current|new)-password|c311-[[:alnum:]_-]*(password|token|secret)[[:alnum:]_-]*)"; "i");
    def scrub:
      if type == "object" then
        with_entries(if (.key|sensitive_key) then .value = "<REDACTED>" else .value |= scrub end)
      elif type == "array" then map(scrub)
      elif type == "string" and (sensitive_string or test("C311_SENTINEL_[A-Za-z0-9_-]+")) then "<REDACTED>"
      else . end;
    scrub'
}

# Only these public-observation artifacts may leave the disposable work tree.
late_actual_observation_paths() {
  printf '%s\n' 'late-probe-observations.json'
  case "$1" in
    late-fed-session-idle) printf '%s\n' 'session-boundary-evidence/idle.json' ;;
    late-fed-session-absolute) printf '%s\n' 'session-boundary-evidence/absolute.json' ;;
    late-fed-invalid-missing-claim|late-fed-invalid-disallowed-actor|late-fed-invalid-invalid-signature|late-fed-invalid-invalid-issuer|late-fed-invalid-expired|late-fed-invalid-invalid-audience)
      local condition="${1#late-fed-invalid-}"
      printf '%s\n' "identity-faults/$condition/result.json" "identity-mapper-proofs/$condition.json"
      ;;
  esac
}
clear_late_actual_observations() {
  local relative
  while IFS= read -r relative; do
    [[ -n "$relative" ]] || continue
    # No recursive cleanup; private context and token material are untouched.
    [[ ! -L "$work_dir/session-boundary-evidence" && ! -L "$work_dir/identity-faults" && ! -L "$work_dir/identity-mapper-proofs" && ! -L "$(dirname "$work_dir/$relative")" ]] || continue
    rm -f "$work_dir/$relative"
  done < <(late_actual_observation_paths "$1")
}
persist_late_actual_observations() {
  local scenario="$1" target="$requests_dir/actual-observations/late-case-$sequence" relative source destination record
  local records='[]'
  mkdir -p "$target"
  while IFS= read -r relative; do
    [[ -n "$relative" ]] || continue
    source="$work_dir/$relative"
    # Drivers may write a safe result straight into this exact case directory.
    [[ -f "$source" ]] || source="$target/$relative"
    [[ -f "$source" && ! -L "$source" ]] || continue
    # Reject a symlink at any named artifact directory; no other paths are read.
    [[ ! -L "$work_dir/session-boundary-evidence" && ! -L "$work_dir/identity-faults" && ! -L "$work_dir/identity-mapper-proofs" ]] || continue
    [[ ! -L "$target/session-boundary-evidence" && ! -L "$target/identity-faults" && ! -L "$target/identity-mapper-proofs" && ! -L "$(dirname "$source")" ]] || continue
    destination="$target/$relative"
    mkdir -p "$(dirname "$destination")"
    if redact_json < "$source" > "$destination.tmp"; then
      chmod 600 "$destination.tmp"
      mv "$destination.tmp" "$destination"
      record="$(jq -n --arg artifact "$relative" --arg digest "$(file_hash "$destination")" '{artifact:$artifact,sha256:$digest,status:"saved"}')"
    else
      rm -f "$destination.tmp" "$destination"
      record="$(jq -n --arg artifact "$relative" '{artifact:$artifact,status:"invalid_json_not_saved"}')"
    fi
    records="$(jq --argjson record "$record" '.+[$record]' <<< "$records")"
  done < <(late_actual_observation_paths "$scenario")
  jq -n --arg scenario "$scenario" --argjson artifacts "$records" '{schema:"late-actual-observations-index-v1",scenario:$scenario,artifacts:$artifacts,private_material_copied:false}' > "$target/index.json"
}

redact_omission_json() {
  jq -c '
    def sensitive_key:
      test("^(C311_SMTP_FAULT_USERNAME|MAIL_SMTP_USERNAME)$"; "i") or test("(^|_)(database_url|password|passwd|token|session|session_id|access_token|refresh_token|cookie|authorization|attachment_body|attachment_content|secret)($|_)"; "i");
    def sensitive_string:
      test("((DATABASE_URL|password|passwd|token|session|session_id|access_token|refresh_token|cookie|authorization|attachment_(body|content)|secret)[\\\"]?[[:space:]]*[=:]|postgres(ql)?://|Bearer[[:space:]]+|(correct|wrong|current|new)-password|c311-[[:alnum:]_-]*(password|token|secret)[[:alnum:]_-]*)"; "i");
    def scrub:
      if type == "object" then
        with_entries(if (.key|sensitive_key) then .value = "<REDACTED>" else .value |= scrub end)
      elif type == "array" then map(scrub)
      elif type == "string" and (sensitive_string or test("C311_SENTINEL_[A-Za-z0-9_-]+")) then "<REDACTED>"
      else . end;
    .assertion_id as $id | .case_id as $case | scrub | .assertion_id=$id | .case_id=$case'
}

write_config_error() {
  reason="$1"
  if [[ "$MODE" == validate ]]; then printf 'CONFIG_ERROR: %s\n' "$reason" >&2; exit 30; fi
  run_id="$(date -u +%Y%m%d%H%M%S)-$$-$RANDOM$RANDOM"
  evidence_root="$(printenv EVIDENCE_ROOT 2>/dev/null || true)"
  [[ -n "$evidence_root" ]] || evidence_root="$EVIDENCE_ROOT_DEFAULT"
  if [[ "${MODE:-candidate}" == release ]]; then
    evidence_dir="$evidence_root/.release-$run_id"
  else
    evidence_dir="$evidence_root/$run_id-config"
  fi
  report_file="$evidence_dir/report.md"
  mkdir -p "$evidence_dir/requests"
  {
    printf 'bash: '; bash --version | head -n 1
    printf 'docker: '; docker --version 2>&1 || true
    printf 'docker compose: '; docker compose version 2>&1 || true
    printf 'curl: '; curl --version | head -n 1
    printf 'jq: '; jq --version
  } > "$evidence_dir/dependency.log" 2>&1 || true
  for evidence_file in compose-ps.txt build.log app.log postgres.log cleanup.log dependency.log; do : > "$evidence_dir/$evidence_file"; done
  : > "$evidence_dir/assertions.jsonl"
  : > "$evidence_dir/contracts.jsonl"
  : > "$evidence_dir/reference-gaps.jsonl"
  printf '%s\n' '{}' > "$evidence_dir/contract-coverage.json"
  printf '%s\n' '{}' > "$evidence_dir/requirement-coverage.json"
  printf '%s\n' '{}' > "$evidence_dir/traceability.json"
  printf '%s\n' '{}' > "$evidence_dir/compose-config.json"
  jq -n --arg task "${TASK_ID:-unknown}" '{schema:"c311-build-provenance-v1",task_id:$task,checks:[]}' > "$evidence_dir/build-provenance.json"
  printf '%s\n' '{"schema":"c311-database-target-v1","variants":[]}' > "$evidence_dir/database-target.json"
  printf '%s\n' '{"schema":"c311-network-inspection-v1","snapshots":[]}' > "$evidence_dir/network-inspect.json"
  printf '%s\n' '{"schema":"c311-shutdown-timeline-v1","status":"not_observed"}' > "$evidence_dir/shutdown-timeline.json"
  printf '%s\n' '{}' > "$evidence_dir/sentinel-hashes.json"
  printf '%s\n' '{"schema":"c311-sentinel-scan-v1","raw_hit_count":0,"sentinel_hashes":{}}' > "$evidence_dir/sentinel-scan.json"
  [ -f "$MANIFEST_FILE" ] && redact_json < "$MANIFEST_FILE" > "$evidence_dir/manifest.json"
  [ -f "$POLICY_FILE" ] && redact_json < "$POLICY_FILE" > "$evidence_dir/policy.json"
  [ -f "$CASES_FILE" ] && redact_json < "$CASES_FILE" > "$evidence_dir/cases.json"
  [ -f "$BASELINE_FILE" ] && redact_json < "$BASELINE_FILE" > "$evidence_dir/baseline.json"
  [ -f "$CONTRACT_EVALUATORS_FILE" ] && redact_json < "$CONTRACT_EVALUATORS_FILE" > "$evidence_dir/contract-evaluators.json"
  if [[ -f "$MANIFEST_FILE" && -f "$POLICY_FILE" ]]; then
    jq -n --slurpfile manifest "$evidence_dir/manifest.json" --slurpfile policy "$evidence_dir/policy.json" '{manifest:$manifest[0],policy:$policy[0]}' > "$evidence_dir/manifest-and-policy.json" 2>/dev/null || printf '%s\n' '{}' > "$evidence_dir/manifest-and-policy.json"
  else printf '%s\n' '{}' > "$evidence_dir/manifest-and-policy.json"; fi
  jq -n --arg version "${RUNNER_VERSION:-unknown}" --arg task "${TASK_ID:-unknown}" --arg profile "${PROFILE:-unknown}" '{runner_version:$version,task_id:$task,profile:$profile,status:"CONFIG_ERROR"}' > "$evidence_dir/evaluator-version.json" 2>/dev/null || :
  jq -n --arg version "${RUNNER_VERSION:-unknown}" --arg task "${TASK_ID:-unknown}" --arg profile "${PROFILE:-unknown}" --arg reason "$reason" --arg evidence "$evidence_dir" \
    '{evaluator_version:$version,task_id:$task,profile:$profile,role:"config",status:"CONFIG_ERROR",score:null,max_score:100,assertion_score:null,passed_assertions:0,failed_assertions:0,applicable_assertions:0,score_breakdown:{inherited:{score:null,max_score:100,passed_assertions:0,failed_assertions:0,applicable_assertions:0},current:{score:null,max_score:100,passed_assertions:0,failed_assertions:0,applicable_assertions:0}},contract_counts:{supported:0,executable:0,executed:0,passed:0,failed:0,blocked:0},contract_coverage:{active_contracts:0,partial_contracts:0,deferred_contracts:0,blocked_contracts:0,active_weight:0,partial_weight:0,deferred_weight:0,blocked_weight:0},requirement_coverage:{supported_contracts:0,reference_gaps:0,total_requirements:0},reference_gaps:[],contracts:[],cases:[],error:$reason,evidence_dir:$evidence}' \
    > "$evidence_dir/summary.json" 2>/dev/null || true
  if [[ -s "$evidence_dir/summary.json" ]]; then
    jq '. + {evidence_classes:(.evidence_classes // []),evidence_strength:(.evidence_strength // []),limitations:(.limitations // []),unverified_observable_ids:(.unverified_observable_ids // [])}' "$evidence_dir/summary.json" > "$evidence_dir/summary.tmp" 2>/dev/null && mv "$evidence_dir/summary.tmp" "$evidence_dir/summary.json" || rm -f "$evidence_dir/summary.tmp"
  fi
  write_fallback_report "$report_file" CONFIG_ERROR "$reason" "$evidence_dir/summary.json"
  echo "$reason" >&2
  printf 'report: %s\n' "$report_file" >&2
  exit 30
}

format_score() {
  local value="${1:-null}"
  if [[ -z "$value" || "$value" == null ]]; then
    printf 'N/A'
  else
    awk -v score="$value" 'BEGIN { printf "%.2f/100", score }'
  fi
}

markdown_escape() {
  jq -nr --arg value "${1:-}" '$value | gsub("\\\\"; "\\\\") | gsub("\\|"; "\\|") | gsub("`"; "\\`") | gsub("[\\r\\n]+"; "<br>")'
}

print_summary_scores() {
  local summary_file="$1" prefix="${2:-}" overall_score assertion_score inherited_score current_score
  local inherited_passed inherited_applicable current_passed current_applicable
  overall_score="$(jq -r '.score' "$summary_file")" || return 1
  assertion_score="$(jq -r 'if .assertion_score==null then "null" else .assertion_score end' "$summary_file")" || return 1
  inherited_score="$(jq -r 'if .score_breakdown.inherited.score == null then "null" else .score_breakdown.inherited.score end' "$summary_file")" || return 1
  current_score="$(jq -r 'if .score_breakdown.current.score == null then "null" else .score_breakdown.current.score end' "$summary_file")" || return 1
  inherited_passed="$(jq -r '.score_breakdown.inherited.passed_assertions' "$summary_file")" || return 1
  inherited_applicable="$(jq -r '.score_breakdown.inherited.applicable_assertions' "$summary_file")" || return 1
  current_passed="$(jq -r '.score_breakdown.current.passed_assertions' "$summary_file")" || return 1
  current_applicable="$(jq -r '.score_breakdown.current.applicable_assertions' "$summary_file")" || return 1
  printf '%soverall: %s\n' "$prefix" "$(format_score "$overall_score")"
  printf '%sassertion score (diagnostic): %s\n' "$prefix" "$(format_score "$assertion_score")"
  printf '%sinherited: %s (%s/%s)\n' "$prefix" "$(format_score "$inherited_score")" "$inherited_passed" "$inherited_applicable"
  printf '%scurrent: %s (%s/%s)\n' "$prefix" "$(format_score "$current_score")" "$current_passed" "$current_applicable"
  if jq -e '.contract_coverage|type=="object"' "$summary_file" >/dev/null 2>&1; then
    printf '%sevaluator coverage: %s/%s contracts (weight %s/%s)\n' "$prefix" \
      "$(jq -r '.contract_coverage.executed_contracts' "$summary_file")" "$(jq -r '.contract_coverage.executable_contracts' "$summary_file")" \
      "$(jq -r '.contract_coverage.executed_weight' "$summary_file")" "$(jq -r '.contract_coverage.executable_weight' "$summary_file")"
    printf '%scontract states: active %s (weight %s), partial %s (weight %s), deferred %s (weight %s), blocked %s (weight %s)\n' "$prefix" \
      "$(jq -r '.contract_coverage.active_contracts // 0' "$summary_file")" "$(jq -r '.contract_coverage.active_weight // 0' "$summary_file")" \
      "$(jq -r '.contract_coverage.partial_contracts // 0' "$summary_file")" "$(jq -r '.contract_coverage.partial_weight // 0' "$summary_file")" \
      "$(jq -r '.contract_coverage.deferred_contracts // 0' "$summary_file")" "$(jq -r '.contract_coverage.deferred_weight // 0' "$summary_file")" \
      "$(jq -r '.contract_coverage.blocked_contracts // 0' "$summary_file")" "$(jq -r '.contract_coverage.blocked_weight // 0' "$summary_file")"
    printf '%srequirement coverage: %s/%s contracts (%s gaps)\n' "$prefix" \
      "$(jq -r '.requirement_coverage.supported_contracts' "$summary_file")" "$(jq -r '.requirement_coverage.total_requirements' "$summary_file")" \
      "$(jq -r '.requirement_coverage.reference_gaps' "$summary_file")"
  fi
}

append_assertion_table() {
  local summary_file="$1" scope="$2" title="$3" count
  printf '### %s\n\n' "$title"
  count="$(jq --arg scope "$scope" '[.cases[] | select(.scope==$scope)] | length' "$summary_file")" || return 1
  if [[ "$count" -eq 0 ]]; then
    printf '_无适用断言。_\n\n'
    return 0
  fi
  printf '| case ID | assertion ID | observable ID | stage | contract | 状态 | 失败原因 | 证据路径 |\n'
  printf '|---|---|---|---|---|---|---|---|\n'
  jq -r --arg scope "$scope" '
    def cell:
      (if . == null or . == "" then "-" else tostring end)
      | gsub("\\\\"; "\\\\")
      | gsub("\\|"; "\\|")
      | gsub("`"; "\\`")
      | gsub("[\\r\\n]+"; "<br>");
    .cases[] | select(.scope==$scope) |
    "| \(.case_id|cell) | \(.assertion_id|cell) | \(.observable_id|cell) | \(.stage|cell) | \(.contract|cell) | \(.status|cell) | \(.reason|cell) | \(.evidence|cell) |"
  ' "$summary_file" || return 1
  printf '\n'
}

append_contract_table() {
  local summary_file="$1" scope="$2" title="$3" count
  printf '### %s\n\n' "$title"
  count="$(jq --arg scope "$scope" '[.contracts[]? | select(.scope==$scope)] | length' "$summary_file")" || return 1
  if [[ "$count" -eq 0 ]]; then
    printf '_无适用 Contract。_\n\n'
    return 0
  fi
  printf '| Contract ID | weight | B/ref expectation | prerequisites | observed | DAG 状态 | 分数 | blocked by | observable 结果 |\n'
  printf '|---|---:|---|---|---|---|---:|---|---|\n'
  jq -r --arg scope "$scope" '
    def cell:
      (if . == null or . == "" or . == [] then "-" else if type=="array" then join(", ") else tostring end end)
      | gsub("\\\\"; "\\\\") | gsub("\\|"; "\\|") | gsub("`"; "\\`") | gsub("[\\r\\n]+"; "<br>");
    .contracts[]? | select(.scope==$scope) |
    "| \(.contract_id|cell) | \(.weight|cell) | \(.validation_expectations|cell) | \(.prerequisites|cell) | \(.observed_status|cell) | \(.status|cell) | \((.score // "N/A")|cell) | \(.blocked_by|cell) | \([.observables[] | (.observable_id + ":" + .observed_status)]|cell) |"
  ' "$summary_file" || return 1
  printf '\n'
}

append_summary_section() {
  local summary_file="$1" heading="$2"
  local task profile role status started completed duration evidence
  local overall_score overall_passed overall_failed overall_applicable
  local assertion_score
  local inherited_score inherited_passed inherited_failed inherited_applicable
  local current_score current_passed current_failed current_applicable
  local hard first_failure first_reason cleanup deferred_count
  jq -e 'type=="object" and (.score_breakdown|type=="object") and (.cases|type=="array")' "$summary_file" >/dev/null || return 1
  task="$(jq -r '.task_id // "unknown"' "$summary_file")" || return 1
  profile="$(jq -r '.profile // "unknown"' "$summary_file")" || return 1
  role="$(jq -r '.role // "unknown"' "$summary_file")" || return 1
  status="$(jq -r '.status // "unknown"' "$summary_file")" || return 1
  started="$(jq -r '.started_at // "unknown"' "$summary_file")" || return 1
  completed="$(jq -r '.completed_at // "unknown"' "$summary_file")" || return 1
  duration="$(jq -r 'if .duration_seconds == null then "unknown" else (.duration_seconds|tostring)+" 秒" end' "$summary_file")" || return 1
  evidence="$(jq -r '.evidence_dir // "unknown"' "$summary_file")" || return 1
  overall_score="$(jq -r '.score' "$summary_file")" || return 1
  assertion_score="$(jq -r 'if .assertion_score==null then "null" else .assertion_score end' "$summary_file")" || return 1
  overall_passed="$(jq -r '.passed_assertions' "$summary_file")" || return 1
  overall_failed="$(jq -r '.failed_assertions' "$summary_file")" || return 1
  overall_applicable="$(jq -r '.applicable_assertions' "$summary_file")" || return 1
  inherited_score="$(jq -r 'if .score_breakdown.inherited.score == null then "null" else .score_breakdown.inherited.score end' "$summary_file")" || return 1
  inherited_passed="$(jq -r '.score_breakdown.inherited.passed_assertions' "$summary_file")" || return 1
  inherited_failed="$(jq -r '.score_breakdown.inherited.failed_assertions' "$summary_file")" || return 1
  inherited_applicable="$(jq -r '.score_breakdown.inherited.applicable_assertions' "$summary_file")" || return 1
  current_score="$(jq -r 'if .score_breakdown.current.score == null then "null" else .score_breakdown.current.score end' "$summary_file")" || return 1
  current_passed="$(jq -r '.score_breakdown.current.passed_assertions' "$summary_file")" || return 1
  current_failed="$(jq -r '.score_breakdown.current.failed_assertions' "$summary_file")" || return 1
  current_applicable="$(jq -r '.score_breakdown.current.applicable_assertions' "$summary_file")" || return 1

  printf '## %s\n\n' "$(markdown_escape "$heading")"
  printf '| 项目 | 内容 |\n'
  printf '|---|---|\n'
  printf '| task | %s |\n' "$(markdown_escape "$task")"
  printf '| profile | %s |\n' "$(markdown_escape "$profile")"
  printf '| role | %s |\n' "$(markdown_escape "$role")"
  printf '| 状态 | %s |\n' "$(markdown_escape "$status")"
  printf '| 开始时间（UTC） | %s |\n' "$(markdown_escape "$started")"
  printf '| 完成时间（UTC） | %s |\n' "$(markdown_escape "$completed")"
  printf '| 运行时间 | %s |\n' "$(markdown_escape "$duration")"
  printf '| evidence | %s |\n\n' "$(markdown_escape "$evidence")"

  printf '### 分数\n\n'
  printf '| 范围 | Contract 分数 | 断言通过 | 断言失败 | 适用断言 |\n'
  printf '|---|---:|---:|---:|---:|\n'
  printf '| 总体 | %s | %s | %s | %s |\n' "$(format_score "$overall_score")" "$overall_passed" "$overall_failed" "$overall_applicable"
  printf '| 继承范围 | %s | %s | %s | %s |\n' "$(format_score "$inherited_score")" "$inherited_passed" "$inherited_failed" "$inherited_applicable"
  printf '| 新增范围 | %s | %s | %s | %s |\n\n' "$(format_score "$current_score")" "$current_passed" "$current_failed" "$current_applicable"
  printf '**原子断言诊断分：%s**（仅用于定位，不参与 Contract 加权总分）\n\n' "$(format_score "$assertion_score")"

  printf '### Contract 加权与 Evaluator Coverage\n\n'
  printf '状态覆盖：active %s（权重 %s），partial %s（权重 %s），deferred %s（权重 %s），blocked %s（权重 %s）。\n\n' \
    "$(jq -r '.contract_coverage.active_contracts // 0' "$summary_file")" "$(jq -r '.contract_coverage.active_weight // 0' "$summary_file")" \
    "$(jq -r '.contract_coverage.partial_contracts // 0' "$summary_file")" "$(jq -r '.contract_coverage.partial_weight // 0' "$summary_file")" \
    "$(jq -r '.contract_coverage.deferred_contracts // 0' "$summary_file")" "$(jq -r '.contract_coverage.deferred_weight // 0' "$summary_file")" \
    "$(jq -r '.contract_coverage.blocked_contracts // 0' "$summary_file")" "$(jq -r '.contract_coverage.blocked_weight // 0' "$summary_file")"
  jq -r '
    def score: if .==null then "N/A" else ((.*100|round)/100|tostring)+"/100" end;
    def pct: if .==null then "N/A" else (((.*10000)|round)/100|tostring)+"%" end;
    "| 分组 | Contract 分数 | 已执行/适用 | 已执行权重/适用权重 | 通过 | 失败 | blocked |\n"+
    "|---|---:|---:|---:|---:|---:|---:|\n"+
    "| 全体 | \(.score|score) | \(.contract_coverage.executed_contracts)/\(.contract_coverage.executable_contracts) | \(.contract_coverage.executed_weight)/\(.contract_coverage.executable_weight) | \(.contract_coverage.passed_contracts) | \(.contract_coverage.failed_contracts) | \(.contract_coverage.blocked_contracts) |\n"+
    "| inherited | \(.score_breakdown.inherited.score|score) | \(.score_breakdown.inherited.executed_contracts)/\(.score_breakdown.inherited.executable_contracts) | \(.score_breakdown.inherited.executed_weight)/\(.score_breakdown.inherited.executable_weight) | \(.score_breakdown.inherited.passed_contracts) | \(.score_breakdown.inherited.failed_contracts) | \(.score_breakdown.inherited.blocked_contracts) |\n"+
    "| current | \(.score_breakdown.current.score|score) | \(.score_breakdown.current.executed_contracts)/\(.score_breakdown.current.executable_contracts) | \(.score_breakdown.current.executed_weight)/\(.score_breakdown.current.executable_weight) | \(.score_breakdown.current.passed_contracts) | \(.score_breakdown.current.failed_contracts) | \(.score_breakdown.current.blocked_contracts) |\n"
  ' "$summary_file" || return 1
  printf '\n'

  printf '### 证据质量与限制\n\n'
  jq -r '
    def cell:
      (if . == null or . == "" or . == [] then "-" else if type=="array" then join(", ") else tostring end end)
      | gsub("\\\\"; "\\\\") | gsub("\\|"; "\\\\|") | gsub("[\\r\\n]+"; "<br>");
    "| evidence classes | evidence strength | limitations | unverified observable IDs |\n"+
    "|---|---|---|---|\n"+
    "| \(.evidence_classes|cell) | \(.evidence_strength|cell) | \(.limitations|cell) | \(.unverified_observable_ids|cell) |\n"
  ' "$summary_file" || return 1
  printf '\n'

  printf '### Requirement Coverage\n\n'
  jq -r '
    def pct: if .==null then "N/A" else (((.*10000)|round)/100|tostring)+"%" end;
    "| 范围 | supported | reference gaps | requirement 总数 | 覆盖率 |\n"+
    "|---|---:|---:|---:|---:|\n"+
    "| 全体 | \(.requirement_coverage.supported_contracts) | \(.requirement_coverage.reference_gaps) | \(.requirement_coverage.total_requirements) | \(.requirement_coverage.ratio|pct) |\n"+
    "| inherited | \(.requirement_coverage.groups.inherited.supported) | \(.requirement_coverage.groups.inherited.reference_gaps) | \(.requirement_coverage.groups.inherited.total) | \(.requirement_coverage.groups.inherited.ratio|pct) |\n"+
    "| current | \(.requirement_coverage.groups.current.supported) | \(.requirement_coverage.groups.current.reference_gaps) | \(.requirement_coverage.groups.current.total) | \(.requirement_coverage.groups.current.ratio|pct) |\n"
  ' "$summary_file" || return 1
  printf '\n> `100/100` 只表示 supported Contract 全部满足；reference gap 未执行、未计分。\n\n'

  append_contract_table "$summary_file" inherited "继承 Contract"
  append_contract_table "$summary_file" current "新增 Contract"

  append_assertion_table "$summary_file" inherited "继承断言"
  append_assertion_table "$summary_file" current "新增断言"
  append_assertion_table "$summary_file" control "Evaluator controls"

  hard="$(jq -r 'if (.hard_failures|length)==0 then "无" else (.hard_failures|join(", ")) end' "$summary_file")" || return 1
  first_failure="$(jq -r '.first_failure.assertion_id // "无"' "$summary_file")" || return 1
  first_reason="$(jq -r '.first_failure.reason // "无"' "$summary_file")" || return 1
  cleanup="$(jq -r '.cleanup_status // "unknown"' "$summary_file")" || return 1
  printf '### 失败与清理\n\n'
  printf '| 项目 | 内容 |\n'
  printf '|---|---|\n'
  printf '| hard failure | %s |\n' "$(markdown_escape "$hard")"
  printf '| first failure | %s |\n' "$(markdown_escape "$first_failure")"
  printf '| failure reason | %s |\n' "$(markdown_escape "$first_reason")"
  printf '| cleanup status | %s |\n\n' "$(markdown_escape "$cleanup")"

  printf '### 当前阶段 reference gaps\n\n'
  deferred_count="$(jq '[.reference_gaps[]? | select(.scope=="delta")]|length' "$summary_file")" || return 1
  if [[ "$deferred_count" -eq 0 ]]; then
    printf '_无。_\n\n'
  else
    jq -r '.reference_gaps[]? | select(.scope=="delta") | "- `\(.id)`: \(.reason // .missing_observables // "not executable")" | gsub("\\|"; "\\|") | gsub("[\\r\\n]+"; "<br>")' "$summary_file" || return 1
    printf '\n'
  fi
}

render_candidate_report() {
  local summary_file="$1" report_file="$2"
  {
    printf '# C311 评测报告\n\n'
    printf '> 主分数按 supported Contract 的 DAG 权重计算；原子断言分数只用于诊断。100/100 仅代表 supported 集合全部满足，必须同时查看 Evaluator Coverage 与 Requirement Coverage。\n\n'
    append_summary_section "$summary_file" "候选程序"
  } > "$report_file"
}

render_release_report() {
  local report_file="$1" b_summary="$2" ref_summary="$3" gate_status="$4" gate_reason="$5" snapshot_file="$6"
  if [[ -n "$b_summary" && -f "$b_summary" ]]; then
    jq -e 'type=="object"' "$b_summary" >/dev/null || return 1
  fi
  if [[ -n "$ref_summary" && -f "$ref_summary" ]]; then
    jq -e 'type=="object"' "$ref_summary" >/dev/null || return 1
  fi
  {
    printf '# C311 Release 评测报告\n\n'
    printf '> 100/100 仅代表 supported Contract 集合全部满足；reference gap 未执行、未计分。\n\n'
    printf '| 项目 | 内容 |\n'
    printf '|---|---|\n'
    printf '| release gate | %s |\n' "$(markdown_escape "$gate_status")"
    if [[ -f "$snapshot_file" ]]; then
      printf '| snapshot contrast | %s |\n' "$(markdown_escape "$(jq -r '.negative_validation.status // "unknown"' "$snapshot_file")")"
      printf '| direct negative coverage | %s |\n' "$(markdown_escape "$(jq -r '.negative_validation.direct_failures // 0' "$snapshot_file")")"
      printf '| BLOCKED | %s |\n' "$(markdown_escape "$(jq -r '.negative_validation.blocked // 0' "$snapshot_file")")"
      printf '| already present | %s |\n' "$(markdown_escape "$(jq -r '.negative_validation.already_present // 0' "$snapshot_file")")"
      printf '| partial delta (not direct negative) | %s |\n' "$(markdown_escape "$(jq -r '.negative_validation.partial_targeted // 0' "$snapshot_file")")"
      printf '| ref partial check failures | %s |\n' "$(markdown_escape "$(jq -r '.negative_validation.ref_partial_failures // 0' "$snapshot_file")")"
    fi
    printf '| 判定说明 | %s |\n' "$(markdown_escape "$gate_reason")"
    printf '| 生成时间（UTC） | %s |\n\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    if [[ -f "$snapshot_file" ]] && jq -e '.contracts|type=="array"' "$snapshot_file" >/dev/null 2>&1; then
      printf '## B/ref Contract Snapshot Contrast\n\n'
      printf '| Contract ID | scope | B expectation | B observed | B DAG | ref DAG | blocked by |\n'
      printf '|---|---|---|---|---|---|---|\n'
      jq -r '
        def cell: (if .==null or .==[] then "-" elif type=="array" then join(", ") else tostring end)|gsub("\\|";"\\|")|gsub("[\\r\\n]+";"<br>");
        .contracts[] | "| \(.contract_id|cell) | \(.scope|cell) | \(.expectation|cell) | \(.b_observed_status|cell) | \(.b_status|cell) | \(.ref_status|cell) | \(.blocked_by|cell) |"
      ' "$snapshot_file"
      printf '\n'
    fi
    if [[ -n "$b_summary" && -f "$b_summary" ]]; then
      append_summary_section "$b_summary" "B" || return 1
    else
      printf '## B\n\n_评测结果缺失。_\n\n'
    fi
    if [[ -n "$ref_summary" && -f "$ref_summary" ]]; then
      append_summary_section "$ref_summary" "ref-answer" || return 1
    else
      printf '## ref-answer\n\n_评测结果缺失。_\n\n'
    fi
  } > "$report_file"
}

validate_legacy_config() {
  local runner_hash policy_hash contract_hash
  runner_hash="$(file_hash "$EVAL_ROOT/run.sh")" || return 1
  policy_hash="$(file_hash "$POLICY_FILE")" || return 1
  contract_hash="$(file_hash "$CONTRACT_EVALUATORS_FILE")" || return 1
  jq -e --arg runner_hash "$runner_hash" --arg policy_hash "$policy_hash" --arg contract_hash "$contract_hash" '
    (.schema|test("^c311-evaluation-manifest-v[3-5]$")) and
    (.runner_version|type=="string" and test("^c311-eval-v[3-5]$")) and
    (.evaluator_version|type=="string" and test("^c311-eval-v[3-5]$")) and
    (.task_id|type=="string" and length>0) and
    (.profile|type=="string" and length>0) and
    ((.predecessor|type)=="string" or .predecessor==null) and
    (.runtime|type=="string" or (.runtime|type=="object")) and
    (.case_order|type=="array" and length>0) and
    (.current_cases|type=="array") and (.inherited_cases|type=="array") and
    ((.control_cases // [])|type=="array") and
    (([.current_cases[],.inherited_cases[],(.control_cases // [])[]]|length)==
      ([.current_cases[],.inherited_cases[],(.control_cases // [])[]]|unique|length)) and
    (.contract_evaluators=="config/contract-evaluators.json") and
    (.behavior|type=="string" and length>0 and ((startswith("/")|not)) and ((contains("..")|not))) and
    (.contract_dag|type=="string" and length>0 and ((startswith("/")|not)) and ((contains("..")|not))) and
    (.contract_evaluators_sha256==$contract_hash) and (.runner_sha256==$runner_hash) and
    (.policy_sha256==$policy_hash)
  ' "$MANIFEST_FILE" >/dev/null || return 1
  jq -e '
    (.schema|test("^c311-evaluation-cases-v[2-4]$")) and
    (.cases|type=="array" and length>0) and
    ([.cases[].id]|length)==([.cases[].id]|unique|length) and
    all(.cases[]; (.id|type=="string" and length>0) and (.steps|type=="array" and length>0)) and
    ([..|objects|select(has("shell") or has("command") or has("exec"))]|length)==0
  ' "$CASES_FILE" >/dev/null || return 1
  jq -e --arg task "$TASK_ID" --arg profile "$PROFILE" --arg version "$RUNNER_VERSION" '
    (.schema|test("^c311-contract-evaluators-v[1-3]$")) and .task_id==$task and .profile==$profile and
    (.nodes|type=="array" and length>0) and (.topological_order|type=="array") and
    ([.nodes[].contract_id]|length)==([.nodes[].contract_id]|unique|length) and
    ([.nodes[].contract_id]|sort)==(.topological_order|sort) and
    (.sources.behavior.path|type=="string" and length>0) and (.sources.dag.path|type=="string" and length>0) and
    ([..|objects|select(has("shell") or has("command") or has("exec"))]|length)==0
  ' "$CONTRACT_EVALUATORS_FILE" >/dev/null || return 1
  jq -e --arg task "$TASK_ID" --arg profile "$PROFILE" --arg version "$RUNNER_VERSION" --slurpfile projection "$CONTRACT_EVALUATORS_FILE" '
    (.schema|test("^c311-evaluation-baseline-v[3-5]$")) and .task_id==$task and .profile==$profile and .evaluator_version==$version and
    .contract_count==($projection[0].nodes|length) and (.contract_ids|sort)==([$projection[0].nodes[].contract_id]|sort) and
    (.source_hashes.behavior==$projection[0].sources.behavior.sha256) and
    (.source_hashes.dag==$projection[0].sources.dag.sha256)
  ' "$BASELINE_FILE" >/dev/null || return 1
  return 0
}

if [[ "$RUNNER_VERSION" == c311-eval-v6 ]]; then
  validate_config_v5 || write_config_error "invalid evaluation configuration"
else
  validate_legacy_config || write_config_error "invalid legacy evaluation configuration"
fi

DIAGNOSTIC_CASE_SELECTION=false
DIAGNOSTIC_CASE_IDS_JSON='[]'
if [[ -n "${EVAL_CASE_IDS:-}" ]]; then
  DIAGNOSTIC_CASE_SELECTION=true
  DIAGNOSTIC_CASE_IDS_JSON="$(jq -n -c --arg ids "$EVAL_CASE_IDS" '$ids|split(",")')"
  jq -e --argjson selected "$DIAGNOSTIC_CASE_IDS_JSON" '
    [.cases[].id] as $registered |
    ($selected|length)>0 and ($selected|length)==($selected|unique|length) and
    all($selected[]; . as $id | ($id|test("^[A-Za-z0-9][A-Za-z0-9_.-]*$")) and ($registered|index($id))!=null)
  ' "$CASES_FILE" >/dev/null || write_config_error "EVAL_CASE_IDS contains an unknown, duplicate or invalid exact case ID"
fi

if [[ "$MODE" == validate ]]; then
  printf 'validation PASS: %s\n' "$TASK_ID"
  exit 0
fi

single_run() (
  set -Eeuo pipefail
  candidate="$1"
  role="$2"
  run_id="$(date -u +%Y%m%d%H%M%S)-$$-$RANDOM$RANDOM"
  started_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  started_epoch="$(date -u +%s)"
  evidence_root="$(printenv EVIDENCE_ROOT 2>/dev/null || true)"
  [[ -n "$evidence_root" ]] || evidence_root="$EVIDENCE_ROOT_DEFAULT"
  tmp_root="$(printenv TMPDIR 2>/dev/null || true)"
  [[ -n "$tmp_root" ]] || tmp_root=/tmp
  evidence_dir="$evidence_root/$run_id-$role"
  work_dir="$(mktemp -d "$tmp_root/c311-eval.XXXXXX")"
  requests_dir="$evidence_dir/requests"
  assertions_file="$evidence_dir/assertions.jsonl"
  contracts_file="$evidence_dir/contracts.jsonl"
  coverage_file="$evidence_dir/contract-coverage.json"
  requirement_coverage_file="$evidence_dir/requirement-coverage.json"
  reference_gaps_file="$evidence_dir/reference-gaps.jsonl"
  traceability_file="$evidence_dir/traceability.json"
  summary_file="$evidence_dir/summary.json"
  project_role="$role"
  [[ "$project_role" == B ]] && project_role=b
  project="c311-eval-$run_id-$project_role"
  sentinel_seed="$(printf '%s' "$run_id" | tr -cd 'A-Za-z0-9')"
  generated_database_password="C311_SENTINEL_${sentinel_seed}_DB_PASSWORD"
  generated_database_url="postgres://city311:${generated_database_password}@postgresql:5432/city311?sslmode=disable"
  generated_metrics_username="C311_SENTINEL_${sentinel_seed}_METRICS_USER"
  generated_metrics_password="C311_SENTINEL_${sentinel_seed}_METRICS_PASSWORD"
  port="$(printenv C311_EVAL_PORT 2>/dev/null || true)"
  runtime=
  compose_file=
  runtime_source_compose_file=
  city_context_file=
  runtime_mode=
  compose_path=
  app_service=
  database_service=
  app_service_names='[]'
  database_service_names='[]'
  generated_compose=false
  sequence=0
  pass_count=0
  applicable_count=0
  failure_priority=0
  result_code=0
  first_failure=
  first_failure_reason=
  hard_failure=
  build_ok=false
  transport_ok=false
  last_status=000
  last_error=
  last_body=
  last_response_file=
  last_headers_file=
  last_request_file=
  last_variant_log_file=
  last_startup_rejected=false
  current_case=
  current_scope=
  current_contract=unknown
  current_matcher='{}'
  current_branch=
  current_assertion_context=
  current_failure_category=
  current_effective_hard=false
  current_operation=request
  cleanup_status=0
  inherited_hard_failure=false
  current_hard_failure=false
  cases_completed=false
  sentinel_hashes='{}'
  sentinel_hits=0
  build_provenance_ok=null
  network_inspection_ok=null
  shutdown_partial=true


  # Record startup/fixture failures before deployment setup can fail.
  note_failure() {
    priority="$1"; assertion="$2"; reason="$3"
    if ((priority > failure_priority)); then
      failure_priority="$priority"; first_failure="$assertion"; first_failure_reason="$reason"
    fi
    if ((priority == 2)); then
      mapped_failure_contract="$(jq -r --arg id "$assertion" '[.nodes[]|select(any(.observables[].assertion_ids[]; .==$id))|.contract_id][0] // empty' "$CONTRACT_EVALUATORS_FILE" 2>/dev/null || true)"
      mapped_failure_coverage="$(jq -r --arg id "$mapped_failure_contract" '[.nodes[]|select(.contract_id==$id)|.coverage][0] // "active"' "$CONTRACT_EVALUATORS_FILE" 2>/dev/null || printf active)"
      if [[ "$mapped_failure_coverage" == active ]]; then
        if [[ "$current_scope" == inherited ]]; then inherited_hard_failure=true; fi
        if [[ "$current_scope" == current ]]; then current_hard_failure=true; fi
      fi
    fi
    if ((priority == 2)) && [[ -z "$hard_failure" ]] && { [[ -z "${mapped_failure_contract:-}" ]] || [[ "${mapped_failure_coverage:-active}" == active ]]; }; then hard_failure="$assertion"; fi
  }
  mkdir -p "$requests_dir"
  jq 'reduce (.nodes[] as $node | $node.observables[] as $obs | $obs.assertion_ids[] | {id:.,contract_id:$node.contract_id,observable_id:$obs.observable_id}) as $x ({}; .[$x.id]={contract_id:$x.contract_id,observable_id:$x.observable_id})' "$CONTRACT_EVALUATORS_FILE" > "$work_dir/assertion-contract-map.json"
  : > "$assertions_file"
  : > "$contracts_file"
  : > "$reference_gaps_file"
  printf '%s\n' '{}' > "$coverage_file"
  printf '%s\n' '{}' > "$requirement_coverage_file"
  for evidence_file in compose-ps.txt build.log app.log postgres.log dependency.log cleanup.log; do
    : > "$evidence_dir/$evidence_file"
  done
  printf '%s\n' '{}' > "$evidence_dir/compose-config.json"
  jq -n --arg task "$TASK_ID" \
    '{schema:"c311-build-provenance-v1",task_id:$task,status:"not_observed",checks:[]}' \
    > "$evidence_dir/build-provenance.json"
  printf '%s\n' '{"schema":"c311-network-inspection-v1","snapshots":[]}' > "$evidence_dir/network-inspect.json"
  printf '%s\n' '{"schema":"c311-database-target-v1","variants":[]}' > "$evidence_dir/database-target.json"
  printf '%s\n' '{"schema":"c311-shutdown-timeline-v1","status":"not_observed"}' > "$evidence_dir/shutdown-timeline.json"
  sentinel_hashes="$(jq -n --arg dbp "$(printf '%s' "$generated_database_password" | file_hash /dev/stdin)" \
    --arg dbu "$(printf '%s' "$generated_database_url" | file_hash /dev/stdin)" \
    --arg mu "$(printf '%s' "$generated_metrics_username" | file_hash /dev/stdin)" \
    --arg mp "$(printf '%s' "$generated_metrics_password" | file_hash /dev/stdin)" \
    '{database_password:$dbp,database_url:$dbu,metrics_username:$mu,metrics_password:$mp}')"
  printf '%s\n' "$sentinel_hashes" > "$evidence_dir/sentinel-hashes.json"
  jq -n --slurpfile manifest "$MANIFEST_FILE" --slurpfile policy "$POLICY_FILE" --slurpfile contracts "$CONTRACT_EVALUATORS_FILE" \
    '{manifest:$manifest[0],policy:$policy[0],contract_evaluators:$contracts[0]}' | redact_json > "$evidence_dir/manifest-and-policy.json"
  jq -n --arg version "$RUNNER_VERSION" --arg task "$TASK_ID" --arg profile "$PROFILE" --arg role "$role" --arg fingerprint "$CASE_FINGERPRINT" \
    --arg case_content_fingerprint "$CASE_CONTENT_FINGERPRINT" --arg contract_fingerprint "$CONTRACT_FINGERPRINT" --arg reference_gap_fingerprint "$REFERENCE_GAP_FINGERPRINT" \
    '{runner_version:$version,task_id:$task,profile:$profile,role:$role,case_fingerprint:$fingerprint,case_content_fingerprint:$case_content_fingerprint,contract_fingerprint:$contract_fingerprint,reference_gap_fingerprint:$reference_gap_fingerprint}' > "$evidence_dir/evaluator-version.json"
  jq '{schema,task_id,profile,sources,topological_order,nodes,controls,reference_gaps,
       assertion_bindings:([.nodes[] as $node|$node.observables[] as $observable|$observable.assertion_ids[]|{assertion_id:.,contract_id:$node.contract_id,observable_id:$observable.observable_id,kind:"contract"}] + [(.controls.assertions//[])[]|{assertion_id:.assertion_id,contract_id:null,observable_id:null,kind:"control",purpose:.purpose,applies_to:.applies_to}])}' \
    "$CONTRACT_EVALUATORS_FILE" > "$traceability_file"
  jq -c '.reference_gaps[]?' "$CONTRACT_EVALUATORS_FILE" > "$reference_gaps_file"
  {
    printf 'bash: '; bash --version | head -n 1
    printf 'docker: '; docker --version
    printf 'docker compose: '; docker compose version
    printf 'curl: '; curl --version | head -n 1
    printf 'jq: '; jq --version
  } > "$evidence_dir/dependency.log" 2>&1 || true

  compose_run() {
    docker compose --project-name "$project" --file "$compose_file" "$@"
  }

  capture_compose_config() {
    config_raw="$work_dir/compose-config.raw"
    config_error="$work_dir/compose-config.err"
    if compose_run config --format json > "$config_raw" 2> "$config_error" && jq -e . "$config_raw" >/dev/null 2>&1; then
      if redact_json < "$config_raw" > "$evidence_dir/compose-config.json"; then
        return 0
      fi
    fi
    config_message="$(redact < "$config_error" 2>/dev/null || true)"
    [[ -n "$config_message" ]] || config_message="compose config did not return valid JSON"
    jq -n --arg error "$config_message" '{error:$error}' > "$evidence_dir/compose-config.json"
    return 1
  }

  capture_database_target() {
    local raw="${1-${DATABASE_URL:-}}" variant="${2:-runtime}" target="$evidence_dir/database-target.json"
    local protocol authority hostport host port database target_hash status entry prior
    prior="$(cat "$target" 2>/dev/null || true)"
    if [[ -z "$prior" ]] || ! jq -e . >/dev/null 2>&1 <<< "$prior"; then
      prior='{"variants":[]}'
    fi
    protocol="${raw%%://*}"
    [[ "$protocol" != "$raw" ]] || protocol=""
    authority="${raw#*://}"
    authority="${authority%%/*}"
    authority="${authority##*@}"
    hostport="$authority"
    host="${hostport%%:*}"
    port="${hostport##*:}"
    [[ "$host" == "$hostport" ]] && port=
    database="${raw#*://*/}"
    database="${database%%\?*}"
    if [[ -n "$raw" ]]; then
      target_hash="$(printf '%s' "$raw" | file_hash /dev/stdin)" || return 1
    else
      target_hash=
    fi
    if [[ -n "$protocol" && -n "$host" && "$port" =~ ^[0-9]+$ && -n "$database" ]]; then
      status=parsed
      entry="$(jq -n --arg variant "$variant" --arg protocol "$protocol" --arg host "$host" --argjson port "$port" --arg database "$database" --arg hash "$target_hash" \
        '{variant:$variant,status:"parsed",protocol:$protocol,host:$host,port:$port,database:$database,target_hash:$hash}')"
      jq -n --argjson entry "$entry" --argjson prior "$prior" \
        --arg protocol "$protocol" --arg host "$host" --argjson port "$port" --arg database "$database" --arg hash "$target_hash" \
        '$prior + {schema:"c311-database-target-v1",status:"parsed",protocol:$protocol,host:$host,port:$port,database:$database,target_hash:$hash,variants:(($prior.variants//[])+[$entry])}' | redact_json > "$target"
    else
      [[ -n "$raw" ]] && status=malformed || status=missing
      entry="$(jq -n --arg variant "$variant" --arg status "$status" --arg hash "$target_hash" \
        '{variant:$variant,status:$status,target_hash:(if $hash=="" then null else $hash end)}')"
      jq -n --argjson entry "$entry" --argjson prior "$prior" --arg status "$status" \
        '$prior + {schema:"c311-database-target-v1",status:$status,variants:(($prior.variants//[])+[$entry])}' | redact_json > "$target"
    fi
    [[ "$status" == parsed ]]
  }

  capture_network_inspection() {
    local phase="${1:-startup}" records='[]' service container_id network_json raw_config snapshot prior updated
    [[ -n "$compose_file" ]] || return 1
    while IFS= read -r service; do
      [[ -n "$service" ]] || continue
      container_id="$(compose_run ps -q "$service" 2>/dev/null | head -n 1 || true)"
      [[ -n "$container_id" ]] || continue
      network_json="$(docker inspect -f '{{json .NetworkSettings.Networks}}' "$container_id" 2>/dev/null || printf '{}')"
      jq -e 'type == "object"' >/dev/null 2>&1 <<< "$network_json" || return 1
      records="$(jq -n -c --arg service "$service" --argjson networks "$network_json" --argjson records "$records" '
        if ($records|type) != "array" or ($networks|type) != "object" then
          error("invalid network inspection input")
        else
          $records + [{service:$service,networks:[($networks|to_entries[]?|{name:(.key|tostring)})]}]
        end
      ' 2>/dev/null)" || return 1
    done < <(jq -r '.[]' <<< "$(jq -c --argjson a "$app_service_names" --argjson d "$database_service_names" -n '$a+$d|unique')")
    [[ "$records" != '[]' ]] || return 1
    jq -e 'type == "array" and all(.[]; type == "object" and (.service|type == "string") and (.networks|type == "array"))' >/dev/null 2>&1 <<< "$records" || return 1
    raw_config="$(cat "$evidence_dir/compose-config.json" 2>/dev/null || printf '{}')"
    jq -e 'type == "object"' >/dev/null 2>&1 <<< "$raw_config" || return 1
    snapshot="$(jq -n -c --arg phase "$phase" --argjson records "$records" --argjson config "$raw_config" '
      ($config.networks // {}) as $declared |
      ([$records[].networks[]?.name] | unique) as $names |
      {phase:$phase,
       services:[$records[]|{service,networks:[.networks[]|{name,external:($declared[.name].external//false)}]}],
       networks:[$names[] as $name | {name:$name,external:($declared[$name].external//false),services:[$records[]|select(any(.networks[]?; .name==$name))|.service]}]}' 2>/dev/null)" || return 1
    jq -e 'type == "object" and (.phase|type == "string") and (.services|type == "array") and (.networks|type == "array")' >/dev/null 2>&1 <<< "$snapshot" || return 1
    prior="$(cat "$evidence_dir/network-inspect.json" 2>/dev/null || printf '{"schema":"c311-network-inspection-v1","snapshots":[]}')"
    jq -e 'type == "object" and ((.snapshots // [])|type == "array")' >/dev/null 2>&1 <<< "$prior" || prior='{"schema":"c311-network-inspection-v1","snapshots":[]}'
    updated="$(jq -n -c --argjson prior "$prior" --argjson snapshot "$snapshot" '
      $prior + {schema:"c311-network-inspection-v1",snapshots:(($prior.snapshots//[])+[$snapshot])}
    ' 2>/dev/null)" || return 1
    jq -e 'type == "object" and .schema == "c311-network-inspection-v1" and (.snapshots|type == "array")' >/dev/null 2>&1 <<< "$updated" || return 1
    printf '%s\n' "$updated" > "$evidence_dir/network-inspect.json"
    network_inspection_ok=true
  }

  capture_build_provenance() {
    local provenance_file="$evidence_dir/build-provenance.json" version label build_log rc image_id image_ref inspect entry_output entry_file entry_rc version_hash output_hash matches_build_version ends_with_newline entries='[]'
    [[ "$(jq -r '.evidence.build_provenance // false' "$MANIFEST_FILE")" == true ]] || return 0
    for label in one two; do
      version="C311_SENTINEL_${sentinel_seed}_BUILD_${label}"
      build_log="$work_dir/provenance-${label}.log"
      set +e
      compose_run build --no-cache --build-arg "BUILD_VERSION=$version" "$app_service" > "$build_log" 2>&1
      rc=$?
      set -e
      printf '\n[%s]\n' "$label" >> "$evidence_dir/build.log"
      redact < "$build_log" >> "$evidence_dir/build.log" 2>/dev/null || true
      if [[ "$rc" -ne 0 ]]; then
        entries="$(jq -n -c --arg label "$label" --arg version "$version" --argjson rc "$rc" --argjson entries "$entries" '$entries + [{label:$label,build_version:$version,status:"FAIL",build_exit_code:$rc}]')"
        if grep -Eq 'failed[[:space:]]+to[[:space:]]+fetch[[:space:]]+anonymous[[:space:]]+token|failed[[:space:]]+to[[:space:]]+resolve[[:space:]]+source[[:space:]]+metadata|TLS[[:space:]]+handshake[[:space:]]+timeout|i/o[[:space:]]+timeout|[Dd]eadline[Ee]xceeded|context[[:space:]]+(deadline[[:space:]]+exceeded|canceled)|[Nn]etwork[[:space:]]+is[[:space:]]+unreachable|dial[[:space:]]+(tcp|unix).*([Tt]imeout|[Rr]efused)|temporary[[:space:]]+failure[[:space:]]+in[[:space:]]+name[[:space:]]+resolution|docker\.io.*(EOF|[Tt]imeout|[Rr]efused)|unexpected[[:space:]]+EOF' "$build_log" 2>/dev/null; then
          if ((failure_priority < 3)); then
            failure_priority=3
            first_failure=provenance-registry
            first_failure_reason="docker registry/network failure during build provenance"
          fi
        fi
        continue
      fi
      image_id="$(compose_run images -q "$app_service" 2>/dev/null | head -n 1 || true)"
      if [[ -z "$image_id" ]]; then
        image_id="$(docker image inspect -f '{{.Id}}' "${project}-${app_service}" 2>/dev/null || true)"
      fi
      if [[ -z "$image_id" ]]; then
        image_ref="$(compose_run config --images 2>/dev/null | head -n 1 || true)"
        [[ -n "$image_ref" ]] && image_id="$(docker image inspect -f '{{.Id}}' "$image_ref" 2>/dev/null || true)"
      fi
      set +e
      entry_file="$work_dir/provenance-${label}.out"
      BUILD_VERSION="$version" compose_run run --rm --no-deps "$app_service" version > "$entry_file" 2> "$work_dir/provenance-${label}.err"
      entry_rc=$?
      set -e
      entry_output="$(cat "$entry_file" 2>/dev/null; printf '\001')"
      entry_output="${entry_output%$'\001'}"
      version_hash="$(printf '%s' "$version" | file_hash /dev/stdin)"
      output_hash="$(printf '%s' "$entry_output" | file_hash /dev/stdin)"
      matches_build_version=false
      ends_with_newline=false
      [[ "$entry_output" == "$version"$'\n' ]] && matches_build_version=true
      [[ "$entry_output" == *$'\n' ]] && ends_with_newline=true
      inspect='{}'
      [[ -n "$image_id" ]] && inspect="$(docker inspect -f '{{json .}}' "$image_id" 2>/dev/null || printf '{}')"
      jq -e . >/dev/null 2>&1 <<< "$inspect" || inspect='{}'
      entries="$(jq -n -c --arg label "$label" --arg version_hash "$version_hash" --arg output_hash "$output_hash" --arg image "$image_id" --argjson matches "$matches_build_version" --argjson newline "$ends_with_newline" --argjson rc "$entry_rc" --argjson inspect "$inspect" --argjson entries "$entries" '$entries + [{label:$label,build_version_hash:$version_hash,status:(if $rc==0 then "PASS" else "FAIL" end),entrypoint_exit_code:$rc,entrypoint_output_hash:$output_hash,entrypoint_matches_build_version:$matches,entrypoint_ends_with_newline:$newline,image_id:$image,inspect:{id:($inspect.Id//null),repo_digests:($inspect.RepoDigests//[]),entrypoint:($inspect.Config.Entrypoint//null),cmd:($inspect.Config.Cmd//null),args_escaped:($inspect.Config.ArgsEscaped//null),env_count:(($inspect.Config.Env//[])|length)}}]')"
    done
    if jq -e 'length==2 and ([.[].image_id]|unique|length)==2 and all(.[]; .status=="PASS" and .entrypoint_matches_build_version==true and .entrypoint_ends_with_newline==true and (.image_id|type)=="string" and (.image_id|length)>0)' <<< "$entries" >/dev/null 2>&1; then
      build_provenance_ok=true
    else
      build_provenance_ok=false
    fi
    jq -n --arg task "$TASK_ID" --argjson entries "$entries" '{schema:"c311-build-provenance-v1",task_id:$task,checks:$entries}' | redact_json > "$provenance_file"
  }

  # Run teardown commands with a hard wall-clock bound.  Docker Compose can
  # otherwise wait forever when a candidate leaves a stuck container or an
  # orphaned port-forward process behind, preventing summary.json from ever
  # being written.  A timeout is recorded as infrastructure evidence; it can
  # never turn a product assertion into PASS.
  run_cleanup_command() {
    local limit="$1" output="$2"; shift 2
    : > "$output"
    set +e
    "$@" > "$output" 2>&1 &
    local pid=$! deadline=$((SECONDS + limit))
    while kill -0 "$pid" 2>/dev/null; do
      if ((SECONDS >= deadline)); then
        kill -TERM "$pid" 2>/dev/null || true
        sleep 1
        kill -0 "$pid" 2>/dev/null && kill -KILL "$pid" 2>/dev/null || true
        wait "$pid" 2>/dev/null
        return 124
      fi
      sleep 1
    done
    wait "$pid"
    local rc=$?
    return "$rc"
  }

  cleanup_running=false
  cleanup() {
    incoming_status=$?
    # EXIT/INT/TERM share this trap.  Avoid recursive teardown when TERM is
    # delivered to the evaluator while a previous cleanup is in progress.
    [[ "$cleanup_running" == true ]] && return 0
    cleanup_running=true
    if [[ "$incoming_status" -ne 0 && "$failure_priority" -eq 0 ]]; then
      failure_priority=4
      first_failure=evaluator.internal
      first_failure_reason="evaluator terminated unexpectedly (exit $incoming_status)"
    fi
    set +e
    aggregation_ok=true
    aggregation_error=
    mark_aggregation_failure() {
      aggregation_ok=false
      [[ -n "$aggregation_error" ]] || aggregation_error="$1"
      if ((failure_priority < 4)); then
        failure_priority=4
        first_failure=evaluator.aggregation
        first_failure_reason="$1"
      fi
    }
    resolve_result() {
      status_name=PASS
      if ((failure_priority >= 5)); then status_name=UNSUPPORTED; result_code="$(jq -r '.exit_codes.UNSUPPORTED' "$POLICY_FILE")"
      elif ((failure_priority >= 4)); then status_name=CONFIG_ERROR; result_code="$(jq -r '.exit_codes.CONFIG_ERROR' "$POLICY_FILE")"
      elif ((failure_priority >= 3)); then status_name=INFRA_ERROR; result_code="$(jq -r '.exit_codes.INFRA_ERROR' "$POLICY_FILE")"
      elif ((failure_priority >= 2)); then status_name=HARD_FAIL; result_code="$(jq -r '.exit_codes.HARD_FAIL' "$POLICY_FILE")"
      elif ((failure_priority >= 1)); then status_name=CANDIDATE_FAIL; result_code="$(jq -r '.exit_codes.CANDIDATE_FAIL' "$POLICY_FILE")"
      else result_code="$(jq -r '.exit_codes.PASS' "$POLICY_FILE")"
      fi
    }
    if [[ -f "$work_dir/ops-owned-projects.json" ]]; then
      run_cleanup_command 120 "$work_dir/cleanup-ops.raw" python3 "$EVAL_ROOT/runtime/cleanup_ops_projects.py" --work-dir "$work_dir" --owner "$project"
      ops_cleanup_status=$?
      redact_json < "$work_dir/cleanup-ops.raw" > "$evidence_dir/ops-owned-cleanup.json" 2>/dev/null || :
      if [[ "$ops_cleanup_status" -ne 0 ]]; then
        note_failure 3 runtime.ops-cleanup "owned OPS restore deployment cleanup failed"
      fi
    fi
    if [[ -n "$city_context_file" && -f "$city_context_file" ]]; then
      run_cleanup_command 40 "$work_dir/cleanup-city.raw" python3 "$EVAL_ROOT/runtime/bind_city_services.py" stop --context "$city_context_file" || true
    fi
    if [[ -n "$compose_file" ]]; then
      compose_run ps 2>&1 | redact > "$evidence_dir/compose-ps.txt" || true
      capture_compose_config || true
      cleanup_timeout="$(printenv EVAL_CLEANUP_TIMEOUT 2>/dev/null || true)"
      [[ "$cleanup_timeout" =~ ^[0-9]+$ && "$cleanup_timeout" -ge 5 && "$cleanup_timeout" -le 300 ]] || cleanup_timeout=30
      if [[ -n "$app_service" ]]; then
        run_cleanup_command "$cleanup_timeout" "$work_dir/cleanup-app.raw" compose_run logs --no-color --no-log-prefix "$app_service" || true
        redact < "$work_dir/cleanup-app.raw" > "$evidence_dir/app.log" 2>/dev/null || :
      fi
      if [[ -n "$database_service" ]]; then
        run_cleanup_command "$cleanup_timeout" "$work_dir/cleanup-postgres.raw" compose_run logs --no-color --no-log-prefix "$database_service" || true
        redact < "$work_dir/cleanup-postgres.raw" > "$evidence_dir/postgres.log" 2>/dev/null || :
      fi
      set +e
      run_cleanup_command "$cleanup_timeout" "$work_dir/cleanup-down.raw" compose_run down --volumes --remove-orphans
      cleanup_status=$?
      set -e
      if [[ "$cleanup_status" -eq 124 ]]; then
        printf '%s\n' "cleanup timed out after ${cleanup_timeout}s" >> "$work_dir/cleanup-down.raw"
      fi
      redact < "$work_dir/cleanup-down.raw" > "$evidence_dir/cleanup.log" 2>/dev/null || :
    fi
    if [[ -n "$city_context_file" && -f "$city_context_file" ]]; then
      run_cleanup_command 15 "$work_dir/cleanup-city-network.raw" python3 "$EVAL_ROOT/runtime/bind_city_services.py" cleanup-network --context "$city_context_file" || { cleanup_status=1; }
    fi
    jq -n --arg work "$work_dir" --arg evidence "$evidence_dir" --arg owner "$project" \
      --arg db_password "$generated_database_password" --arg db_url "$generated_database_url" \
      --arg metrics_user "$generated_metrics_username" --arg metrics_password "$generated_metrics_password" \
      --argjson hashes "$sentinel_hashes" \
      '{work:$work,evidence:$evidence,owner:$owner,values:[$db_password,$db_url,$metrics_user,$metrics_password],hashes:$hashes}' | \
      python3 "$EVAL_ROOT/runtime/sentinel_scan.py" > "$evidence_dir/sentinel-scan.json"
    sentinel_hits="$(jq -r '.raw_hit_count' "$evidence_dir/sentinel-scan.json")"
    if ((sentinel_hits > 0)); then
      if declare -F note_failure >/dev/null 2>&1; then
        note_failure 2 sentinel-leak "run-scoped sentinel appeared in raw response, log, or evidence data"
      elif ((failure_priority < 2)); then
        failure_priority=2
        hard_failure=sentinel-leak
        first_failure=sentinel-leak
        first_failure_reason="run-scoped sentinel appeared in raw response, log, or evidence data"
      fi
    fi
    if [[ "$cleanup_status" -ne 0 && "$failure_priority" -eq 0 ]]; then
      failure_priority=3
      first_failure=cleanup
      first_failure_reason="compose cleanup failed"
    fi
    assertion_json='[]'
    if [[ -s "$assertions_file" ]]; then
      assertion_json="$(jq -s 'if all(.[]; type=="object") then . else error("invalid assertion record") end' "$assertions_file" 2>/dev/null)"
      [[ $? -eq 0 ]] || { mark_aggregation_failure "assertions.jsonl could not be aggregated"; assertion_json='[]'; }
    fi
    assertion_digest="$(jq -c 'map({assertion_id,scope,status,applicable}) | sort_by(.assertion_id)' <<< "$assertion_json" 2>/dev/null | file_hash /dev/stdin 2>/dev/null)"
    [[ -n "$assertion_digest" ]] || mark_aggregation_failure "assertion digest could not be generated"
    assertion_score=null
    [[ $applicable_count -gt 0 ]] && assertion_score="$(awk -v p="$pass_count" -v t="$applicable_count" 'BEGIN { printf "%.2f", (p/t)*100 }')"
    resolve_result
    failed_count=$((applicable_count-pass_count))
    breakdown_valid=true
    if ((failure_priority >= 3)) || [[ "$cases_completed" != true ]]; then
      breakdown_valid=false
    fi
    contract_json="$(jq -n --slurpfile projection "$CONTRACT_EVALUATORS_FILE" --slurpfile assertions "$assertions_file" --argjson valid "$breakdown_valid" '
      reduce $projection[0].topological_order[] as $id ({results:[]};
        ($projection[0].nodes[]|select(.contract_id==$id)) as $node |
        ([ $node.observables[] as $observable |
           ([ $observable.assertion_ids[] as $aid |
              ([ $assertions[] | select(.assertion_id==$aid and (.applicable==true or .status=="NOT_EVALUATED" or (.status=="SKIPPED" and (.failure_category=="precondition_blocked" or ((.reason//"")|ascii_upcase|startswith("BLOCKED_BY_")))))) ][0] //
               {assertion_id:$aid,status:"MISSING",reason:"applicable assertion was not produced"})
            ]) as $checks |
           $observable + {
             observed_status:(if ($valid|not) or ($checks|length)==0 then "NOT_EVALUATED" elif any($checks[];.status=="FAIL" or .status=="ERROR") then "FAIL" elif any($checks[];.status=="NOT_EVALUATED") then "NOT_EVALUATED" elif any($checks[];.status=="SKIPPED") then "NOT_EVALUATED" elif all($checks[];.status=="PASS") then "PASS" else "FAIL" end),
             assertion_results:$checks
           }
         ]) as $observables |
        (if $valid then
           [ $node.prerequisites[] as $pre | .results[] | select(.contract_id==$pre and .status!="PASS") | .contract_id ]
         else [] end) as $blocked |
        (if ($valid|not) or ([$observables[].assertion_results[]]|length)==0 then "NOT_EVALUATED"
         elif any($observables[].assertion_results[];.status=="FAIL" or .status=="ERROR") then "FAIL" elif any($observables[].assertion_results[];.status=="NOT_EVALUATED") then "NOT_EVALUATED" elif any($observables[].assertion_results[];.status=="SKIPPED") then "NOT_EVALUATED" elif all($observables[].assertion_results[];.status=="PASS") then "PASS" else "FAIL" end) as $observed |
        (if ($valid|not) then "NOT_EVALUATED"
         elif $node.coverage!="active" then "NOT_EVALUATED"
         elif ($blocked|length)>0 then "BLOCKED" elif $observed=="NOT_EVALUATED" and any($observables[].assertion_results[];.status=="SKIPPED") then "BLOCKED" else $observed end) as $status |
        .results += [$node + {
          dag_scope:$node.scope,
          scope:(if $node.scope=="delta" then "current" else "inherited" end),
          assertion_ids:([$node.observables[].assertion_ids[]]),
          observables:$observables,
          observed_status:$observed,
          status:$status,
          blocked_by:$blocked,
          score:(if $status=="PASS" then 100 elif $status=="FAIL" then 0 else null end)
        }]
      ) | .results
    ' 2>/dev/null)"
    contract_aggregate_status=$?
    expected_contract_count="$(jq -er '.nodes|length' "$CONTRACT_EVALUATORS_FILE" 2>/dev/null)"
    if [[ "$contract_aggregate_status" -ne 0 || ! "$expected_contract_count" =~ ^[0-9]+$ ]] ||
       ! jq -e --argjson expected "$expected_contract_count" '
         type=="array" and length==$expected and
         all(.[];
           (.contract_id|type)=="string" and
           (.scope=="inherited" or .scope=="current") and
           (.observed_status=="PASS" or .observed_status=="FAIL" or .observed_status=="NOT_EVALUATED") and
           (.status=="PASS" or .status=="FAIL" or .status=="BLOCKED" or .status=="NOT_EVALUATED") and
           (.observables|type)=="array")
       ' <<< "$contract_json" >/dev/null 2>&1; then
      mark_aggregation_failure "Contract aggregation was incomplete"
      breakdown_valid=false
      contract_json='[]'
    fi
    if [[ "$cases_completed" == true && "$breakdown_valid" == true ]] && jq -e '
      any(.[]?.observables[]?.assertion_results[]?; .status=="MISSING")
    ' <<< "$contract_json" >/dev/null 2>&1; then
      mark_aggregation_failure "an applicable Contract assertion was not produced"
      breakdown_valid=false
    fi
    if ! jq -c '.[]' <<< "$contract_json" > "$contracts_file" 2>/dev/null; then
      mark_aggregation_failure "contracts.jsonl could not be written"
      breakdown_valid=false
      : > "$contracts_file"
    fi
    contract_json_file="$work_dir/contracts.aggregate.json"
    printf '%s\n' "$contract_json" > "$contract_json_file"
    contract_coverage="$(jq -n --slurpfile contract_records "$contract_json_file" '
      ($contract_records[0]) as $contracts |
      ($contracts|map(.weight)|add//0) as $supported_weight |
      ($contracts|map(select(.coverage=="active")|.weight)|add//0) as $active_weight |
      ($contracts|map(select(.coverage=="active" and .observed_status!="NOT_EVALUATED")|.weight)|add//0) as $executed_weight |
      {
        supported_contracts:($contracts|length),
        executable_contracts:($contracts|length),
        active_contracts:([$contracts[]|select(.coverage=="active")]|length),
        partial_contracts:([$contracts[]|select(.coverage=="partial")]|length),
        deferred_contracts:([$contracts[]|select(.coverage=="deferred")]|length), planned_contracts:([$contracts[]|select(.coverage=="planned")]|length), non_testable_definition_contracts:([$contracts[]|select(.coverage=="not_applicable")]|length),
        executed_contracts:([$contracts[]|select(.coverage=="active" and .observed_status!="NOT_EVALUATED")]|length),
        passed_contracts:([$contracts[]|select(.status=="PASS")]|length),
        failed_contracts:([$contracts[]|select(.status=="FAIL")]|length),
        blocked_contracts:([$contracts[]|select(.status=="BLOCKED")]|length),
        active_weight:$active_weight,
        partial_weight:($contracts|map(select(.coverage=="partial")|.weight)|add//0),
        deferred_weight:($contracts|map(select(.coverage=="deferred")|.weight)|add//0),
        blocked_weight:($contracts|map(select(.status=="BLOCKED")|.weight)|add//0),
        supported_weight:$supported_weight,
        executable_weight:$supported_weight,
        executed_weight:$executed_weight,
        execution_ratio:(if $active_weight==0 then null else $executed_weight/$active_weight end),
        active_coverage_ratio:(if $supported_weight==0 then null else $executed_weight/$supported_weight end)
      }
    ' 2>/dev/null)"
    if [[ $? -ne 0 ]] || ! jq -e '
      type=="object" and
      ([.supported_contracts,.executable_contracts,.active_contracts,.partial_contracts,.deferred_contracts,
        .executed_contracts,.passed_contracts,.failed_contracts,.blocked_contracts,.active_weight,.partial_weight,
        .deferred_weight,.blocked_weight,.supported_weight,.executable_weight,.executed_weight]|all(.[]; type=="number")) and
      (.execution_ratio==null or (.execution_ratio|type)=="number")
    ' <<< "$contract_coverage" >/dev/null 2>&1; then
      mark_aggregation_failure "Contract coverage could not be calculated"
      breakdown_valid=false
      contract_coverage='{"supported_contracts":0,"executable_contracts":0,"active_contracts":0,"partial_contracts":0,"deferred_contracts":0,"executed_contracts":0,"passed_contracts":0,"failed_contracts":0,"blocked_contracts":0,"active_weight":0,"partial_weight":0,"deferred_weight":0,"blocked_weight":0,"supported_weight":0,"executable_weight":0,"executed_weight":0,"execution_ratio":null}'
    fi
    requirement_coverage="$(jq -n --slurpfile projection "$CONTRACT_EVALUATORS_FILE" '
      def group($scope):
        [$projection[0].nodes[]|select(.scope==$scope)] as $supported |
        [$projection[0].reference_gaps[]?|select(.scope==$scope)] as $gaps |
        {supported:($supported|length),reference_gaps:($gaps|length),total:(($supported|length)+($gaps|length)),
         ratio:(if (($supported|length)+($gaps|length))==0 then null else ($supported|length)/(($supported|length)+($gaps|length)) end)};
      ($projection[0].nodes|length) as $supported |
      (($projection[0].reference_gaps//[])|length) as $gaps |
      {supported_contracts:$supported,reference_gaps:$gaps,total_requirements:($supported+$gaps),
       ratio:(if ($supported+$gaps)==0 then null else $supported/($supported+$gaps) end),
       groups:{inherited:group("inherited"),current:group("delta")}}
    ' 2>/dev/null)"
    if [[ $? -ne 0 ]] || ! jq -e '
      type=="object" and
      ([.supported_contracts,.reference_gaps,.total_requirements]|all(.[]; type=="number")) and
      (.groups.inherited|type)=="object" and (.groups.current|type)=="object"
    ' <<< "$requirement_coverage" >/dev/null 2>&1; then
      mark_aggregation_failure "Requirement coverage could not be calculated"
      breakdown_valid=false
      requirement_coverage='{"supported_contracts":0,"reference_gaps":0,"total_requirements":0,"ratio":null,"groups":{"inherited":{"supported":0,"reference_gaps":0,"total":0,"ratio":null},"current":{"supported":0,"reference_gaps":0,"total":0,"ratio":null}}}'
    fi
    if ! printf '%s\n' "$requirement_coverage" > "$requirement_coverage_file"; then
      mark_aggregation_failure "requirement-coverage.json could not be written"
      breakdown_valid=false
    fi
    score_breakdown="$(jq -n --slurpfile all "$assertions_file" --slurpfile contract_records "$contract_json_file" --argjson valid "$breakdown_valid" \
      --argjson inherited_hard "$inherited_hard_failure" --argjson current_hard "$current_hard_failure" '
      def group($scope; $hard):
        [$all[]|select(.scope==$scope and .applicable==true)] as $assertions |
        [$contract_records[0][]|select(.scope==$scope)] as $nodes |
        [$nodes[]|select(.coverage=="active")] as $active_nodes |
        ($active_nodes|map(.weight)|add//0) as $weight |
        ($nodes|map(.weight)|add//0) as $supported_weight |
        ($active_nodes|map(select(.status=="PASS")|.weight)|add//0) as $passed_weight |
        {
          score:(if ($valid|not) or ($nodes|length)==0 or $weight==0 then null elif $hard then 0 else (((($passed_weight/$weight)*10000)|round)/100) end),
          max_score:100,
          passed_assertions:([$assertions[]|select(.status=="PASS")]|length),
          failed_assertions:([$assertions[]|select(.status!="PASS")]|length),
          applicable_assertions:($assertions|length),
          supported_contracts:($nodes|length),
          executable_contracts:($nodes|length),
          active_contracts:([$nodes[]|select(.coverage=="active")]|length),
          partial_contracts:([$nodes[]|select(.coverage=="partial")]|length),
          deferred_contracts:([$nodes[]|select(.coverage=="deferred")]|length),
          executed_contracts:([$active_nodes[]|select(.observed_status!="NOT_EVALUATED")]|length),
          passed_contracts:([$active_nodes[]|select(.status=="PASS")]|length),
          failed_contracts:([$active_nodes[]|select(.status=="FAIL")]|length),
          blocked_contracts:([$active_nodes[]|select(.status=="BLOCKED")]|length),
          active_weight:($nodes|map(select(.coverage=="active")|.weight)|add//0),
          partial_weight:($nodes|map(select(.coverage=="partial")|.weight)|add//0),
          deferred_weight:($nodes|map(select(.coverage=="deferred")|.weight)|add//0),
          blocked_weight:($nodes|map(select(.status=="BLOCKED")|.weight)|add//0),
          supported_weight:$supported_weight,executable_weight:$supported_weight,
          executed_weight:($active_nodes|map(select(.observed_status!="NOT_EVALUATED")|.weight)|add//0),
          execution_ratio:(if $weight==0 then null else ($active_nodes|map(select(.observed_status!="NOT_EVALUATED")|.weight)|add//0)/$weight end),
          active_coverage_ratio:(if $supported_weight==0 then null else ($active_nodes|map(select(.observed_status!="NOT_EVALUATED")|.weight)|add//0)/$supported_weight end)
        };
      {inherited:group("inherited";$inherited_hard),current:group("current";$current_hard)}
    ' 2>/dev/null)"
    if [[ $? -ne 0 ]] || ! jq -e '
      type=="object" and
      all([.inherited,.current][];
        type=="object" and
        has("score") and
        ([.max_score,.passed_assertions,.failed_assertions,.applicable_assertions,
          .supported_contracts,.executable_contracts,.active_contracts,.partial_contracts,.deferred_contracts,
          .executed_contracts,.passed_contracts,.failed_contracts,.blocked_contracts,.active_weight,.partial_weight,
          .deferred_weight,.blocked_weight,.supported_weight,.executable_weight,.executed_weight]
         |all(.[]; type=="number")) and
        (.execution_ratio==null or (.execution_ratio|type)=="number"))
    ' <<< "$score_breakdown" >/dev/null 2>&1; then
      mark_aggregation_failure "score breakdown could not be calculated"
      breakdown_valid=false
      score_breakdown='{"inherited":{"score":null,"max_score":100,"passed_assertions":0,"failed_assertions":0,"applicable_assertions":0,"supported_contracts":0,"executable_contracts":0,"active_contracts":0,"partial_contracts":0,"deferred_contracts":0,"executed_contracts":0,"passed_contracts":0,"failed_contracts":0,"blocked_contracts":0,"active_weight":0,"partial_weight":0,"deferred_weight":0,"blocked_weight":0,"supported_weight":0,"executable_weight":0,"executed_weight":0,"execution_ratio":null},"current":{"score":null,"max_score":100,"passed_assertions":0,"failed_assertions":0,"applicable_assertions":0,"supported_contracts":0,"executable_contracts":0,"active_contracts":0,"partial_contracts":0,"deferred_contracts":0,"executed_contracts":0,"passed_contracts":0,"failed_contracts":0,"blocked_contracts":0,"active_weight":0,"partial_weight":0,"deferred_weight":0,"blocked_weight":0,"supported_weight":0,"executable_weight":0,"executed_weight":0,"execution_ratio":null}}'
    fi
    contract_coverage="$(jq -n --argjson coverage "$contract_coverage" --argjson groups "$score_breakdown" '
      $coverage + {groups:{
        inherited:($groups.inherited|{supported_contracts,executable_contracts,active_contracts,partial_contracts,deferred_contracts,executed_contracts,passed_contracts,failed_contracts,blocked_contracts,active_weight,partial_weight,deferred_weight,blocked_weight,supported_weight,executable_weight,executed_weight,execution_ratio}),
        current:($groups.current|{supported_contracts,executable_contracts,active_contracts,partial_contracts,deferred_contracts,executed_contracts,passed_contracts,failed_contracts,blocked_contracts,active_weight,partial_weight,deferred_weight,blocked_weight,supported_weight,executable_weight,executed_weight,execution_ratio})
      }}' 2>/dev/null)"
    if [[ $? -ne 0 ]] || ! jq -e 'type=="object" and (.groups.inherited|type)=="object" and (.groups.current|type)=="object"' <<< "$contract_coverage" >/dev/null 2>&1; then
      mark_aggregation_failure "group Contract coverage could not be calculated"
      breakdown_valid=false
      contract_coverage='{"supported_contracts":0,"executable_contracts":0,"active_contracts":0,"partial_contracts":0,"deferred_contracts":0,"executed_contracts":0,"passed_contracts":0,"failed_contracts":0,"blocked_contracts":0,"active_weight":0,"partial_weight":0,"deferred_weight":0,"blocked_weight":0,"supported_weight":0,"executable_weight":0,"executed_weight":0,"execution_ratio":null,"groups":{"inherited":{},"current":{}}}'
    fi
    if ! printf '%s\n' "$contract_coverage" > "$coverage_file"; then
      mark_aggregation_failure "contract-coverage.json could not be written"
      breakdown_valid=false
    fi
    inherited_group_weight="$(jq -r '.score.overall_group_weights.inherited' "$POLICY_FILE")"
    current_group_weight="$(jq -r '.score.overall_group_weights.current' "$POLICY_FILE")"
    empty_group_policy="$(jq -r '.score.empty_group' "$POLICY_FILE")"
    score="$(jq -nr --argjson groups "$score_breakdown" --argjson valid "$breakdown_valid" --argjson hard "$([[ "$hard_failure" == "" ]] && printf false || printf true)" \
      --argjson inherited_weight "$inherited_group_weight" --argjson current_weight "$current_group_weight" --arg empty_policy "$empty_group_policy" '
      if ($valid|not) then null elif $hard then 0
      elif $groups.inherited.score!=null and $groups.current.score!=null then
        (((($groups.inherited.score*$inherited_weight+$groups.current.score*$current_weight)/($inherited_weight+$current_weight))*100|round)/100)
      elif $empty_policy=="renormalize_present_groups" and $groups.inherited.score!=null then $groups.inherited.score
      elif $empty_policy=="renormalize_present_groups" and $groups.current.score!=null then $groups.current.score
      else null end')"
    if [[ $? -ne 0 ]] || ! jq -en --argjson value "$score" '$value==null or ($value|type)=="number"' >/dev/null 2>&1; then
      mark_aggregation_failure "overall score could not be calculated"
      breakdown_valid=false
      score=null
    fi
    inherited_failure_count="$(jq '[.[]|select(.scope=="inherited" and .status!="PASS")]|length' <<< "$contract_json" 2>/dev/null)"
    [[ "$inherited_failure_count" =~ ^[0-9]+$ ]] || { mark_aggregation_failure "inherited Contract failures could not be counted"; inherited_failure_count=0; }
    current_failure_count="$(jq '[.[]|select(.scope=="current" and .observed_status=="FAIL" and .status!="BLOCKED")]|length' <<< "$contract_json" 2>/dev/null)"
    [[ "$current_failure_count" =~ ^[0-9]+$ ]] || { mark_aggregation_failure "current Contract failures could not be counted"; current_failure_count=0; }
    metrics="$(jq -n --slurpfile all "$assertions_file" '
      def rate($stage): ([ $all[] | select(.stage==$stage and .applicable==true) ] as $s |
        if ($s|length)==0 then null else (([$s[]|select(.status=="PASS")]|length)/($s|length)) end);
      {functional_rate:rate("functional"),security_rate:rate("security"),regression_rate:rate("regression"),artifact_rate:rate("artifact")}' 2>/dev/null)"
    if [[ $? -ne 0 ]] || ! jq -e 'type=="object"' <<< "$metrics" >/dev/null 2>&1; then
      mark_aggregation_failure "diagnostic metrics could not be calculated"
      metrics='{}'
    fi
    evidence_classes="$(jq -c '[.[]?.evidence_classes[]?] | unique' <<< "$contract_json" 2>/dev/null || printf '[]')"
    evidence_strength="$(jq -c '[.[]?.evidence_strength? // empty] | unique' <<< "$contract_json" 2>/dev/null || printf '[]')"
    limitations="$(jq -c '[.[]?.limitations[]?] | unique' <<< "$contract_json" 2>/dev/null || printf '[]')"
    unverified_observable_ids="$(jq -c '[.[]?.unverified_observable_ids[]?] | unique' <<< "$contract_json" 2>/dev/null || printf '[]')"
    completed_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    completed_epoch="$(date -u +%s)"
    duration_seconds=$((completed_epoch-started_epoch))
    resolve_result
    summary_tmp="$work_dir/summary.json"
    gaps_json="$(jq -c '.reference_gaps // []' "$CONTRACT_EVALUATORS_FILE" 2>/dev/null)"
    if [[ $? -ne 0 ]] || ! jq -e 'type=="array"' <<< "$gaps_json" >/dev/null 2>&1; then
      mark_aggregation_failure "reference gap inventory could not be loaded"
      gaps_json='[]'
      resolve_result
    fi
    if [[ "$aggregation_ok" == true ]]; then
      jq -n --slurpfile cases "$assertions_file" --slurpfile contract_records "$contract_json_file" \
        --arg version "$RUNNER_VERSION" --arg task "$TASK_ID" --arg profile "$PROFILE" --arg role "$role" --arg fingerprint "$CASE_FINGERPRINT" --arg contract_fingerprint "$CONTRACT_FINGERPRINT" --arg reference_gap_fingerprint "$REFERENCE_GAP_FINGERPRINT" \
        --arg run_id "$run_id" --arg started "$started_at" --arg completed "$completed_at" --arg candidate "$candidate" --arg status "$status_name" --argjson score "$score" --argjson assertion_score "$assertion_score" --arg evidence "$evidence_dir" \
        --arg failure "$first_failure" --arg reason "$first_failure_reason" --arg hard "$hard_failure" \
        --argjson duration "$duration_seconds" --argjson metrics "$metrics" --argjson contract_coverage "$contract_coverage" --argjson requirement_coverage "$requirement_coverage" --argjson score_breakdown "$score_breakdown" --argjson cleanup_status "$cleanup_status" \
        --argjson passed "$pass_count" --argjson failed "$failed_count" --argjson applicable "$applicable_count" --argjson inherited_failures "$inherited_failure_count" --argjson current_failures "$current_failure_count" \
        --argjson build "$build_ok" --argjson transport "$transport_ok" --arg digest "$assertion_digest" --argjson gaps "$gaps_json" --argjson evidence_classes "$evidence_classes" --argjson evidence_strength "$evidence_strength" --argjson limitations "$limitations" --argjson unverified "$unverified_observable_ids" \
        '{evaluator_version:$version,task_id:$task,profile:$profile,role:$role,run_id:$run_id,started_at:$started,completed_at:$completed,duration_seconds:$duration,case_fingerprint:$fingerprint,contract_fingerprint:$contract_fingerprint,reference_gap_fingerprint:$reference_gap_fingerprint,candidate:$candidate,status:$status,score:$score,max_score:100,assertion_score:$assertion_score,passed_assertions:$passed,failed_assertions:$failed,applicable_assertions:$applicable,score_breakdown:$score_breakdown,contract_counts:{supported:$contract_coverage.supported_contracts,executable:$contract_coverage.executable_contracts,executed:$contract_coverage.executed_contracts,passed:$contract_coverage.passed_contracts,failed:$contract_coverage.failed_contracts,blocked:$contract_coverage.blocked_contracts},contract_coverage:$contract_coverage,requirement_coverage:$requirement_coverage,reference_gaps:$gaps,contracts:$contract_records[0],inherited_failures:$inherited_failures,current_failures:$current_failures,build_ok:$build,transport_ok:$transport,assertions_sha256:$digest,evidence_classes:$evidence_classes,evidence_strength:$evidence_strength,limitations:$limitations,unverified_observable_ids:$unverified,hard_failures:(if $hard=="" then [] else [$hard] end),first_failure:(if $failure=="" then null else {assertion_id:$failure,reason:$reason} end),metrics:$metrics,cases:$cases,evidence_dir:$evidence,cleanup_status:$cleanup_status}' > "$summary_tmp" 2>/dev/null
      summary_write_status=$?
      if [[ "$summary_write_status" -ne 0 ]] || ! jq -e --arg status "$status_name" --argjson expected "$expected_contract_count" '
        type=="object" and .status==$status and
        (.score_breakdown|type)=="object" and (.contract_coverage|type)=="object" and
        (.requirement_coverage|type)=="object" and (.cases|type)=="array" and
        (.contracts|type)=="array" and (.contracts|length)==$expected
      ' "$summary_tmp" >/dev/null 2>&1 || ! mv "$summary_tmp" "$summary_file"; then
        mark_aggregation_failure "summary.json could not be written completely"
        resolve_result
      fi
    fi
    if [[ "$aggregation_ok" != true ]]; then
      score=null
      score_breakdown='{"inherited":{"score":null,"max_score":100,"passed_assertions":0,"failed_assertions":0,"applicable_assertions":0,"active_contracts":0,"partial_contracts":0,"deferred_contracts":0,"blocked_contracts":0,"active_weight":0,"partial_weight":0,"deferred_weight":0,"blocked_weight":0},"current":{"score":null,"max_score":100,"passed_assertions":0,"failed_assertions":0,"applicable_assertions":0,"active_contracts":0,"partial_contracts":0,"deferred_contracts":0,"blocked_contracts":0,"active_weight":0,"partial_weight":0,"deferred_weight":0,"blocked_weight":0}}'
      rm -f "$summary_tmp"
      jq -n --slurpfile cases "$assertions_file" --arg version "$RUNNER_VERSION" --arg task "$TASK_ID" --arg profile "$PROFILE" --arg role "$role" --arg run_id "$run_id" \
        --arg started "$started_at" --arg completed "$completed_at" --arg candidate "$candidate" --arg status "$status_name" --arg evidence "$evidence_dir" \
        --arg error "$aggregation_error" --arg failure "$first_failure" --arg reason "$first_failure_reason" \
        --argjson passed "$pass_count" --argjson failed "$failed_count" --argjson applicable "$applicable_count" --argjson build "$build_ok" --argjson transport "$transport_ok" \
        '{evaluator_version:$version,task_id:$task,profile:$profile,role:$role,run_id:$run_id,started_at:$started,completed_at:$completed,candidate:$candidate,status:$status,score:null,max_score:100,assertion_score:null,passed_assertions:$passed,failed_assertions:$failed,applicable_assertions:$applicable,score_breakdown:{inherited:{score:null,max_score:100,passed_assertions:0,failed_assertions:0,applicable_assertions:0,active_contracts:0,partial_contracts:0,deferred_contracts:0,blocked_contracts:0,active_weight:0,partial_weight:0,deferred_weight:0,blocked_weight:0},current:{score:null,max_score:100,passed_assertions:0,failed_assertions:0,applicable_assertions:0,active_contracts:0,partial_contracts:0,deferred_contracts:0,blocked_contracts:0,active_weight:0,partial_weight:0,deferred_weight:0,blocked_weight:0}},contract_counts:{supported:0,executable:0,executed:0,passed:0,failed:0,blocked:0},contract_coverage:{active_contracts:0,partial_contracts:0,deferred_contracts:0,blocked_contracts:0,active_weight:0,partial_weight:0,deferred_weight:0,blocked_weight:0},requirement_coverage:{supported_contracts:0,reference_gaps:0,total_requirements:0},reference_gaps:[],contracts:[],build_ok:$build,transport_ok:$transport,hard_failures:[],first_failure:{assertion_id:$failure,reason:$reason},cases:$cases,evidence_dir:$evidence,cleanup_status:null,error:$error}' > "$summary_tmp" 2>/dev/null
      if [[ $? -eq 0 ]] && jq -e 'type=="object" and (.status=="CONFIG_ERROR" or .status=="UNSUPPORTED") and .score==null and (.contracts|type)=="array" and (.cases|type)=="array"' "$summary_tmp" >/dev/null 2>&1; then
        mv "$summary_tmp" "$summary_file" 2>/dev/null || true
      fi
      if ! jq -e 'type=="object" and (.status=="CONFIG_ERROR" or .status=="UNSUPPORTED") and .score==null' "$summary_file" >/dev/null 2>&1; then
        printf '%s\n' '{"status":"CONFIG_ERROR","score":null,"max_score":100,"score_breakdown":{"inherited":{"score":null},"current":{"score":null}},"contract_counts":{"supported":0,"executable":0,"executed":0,"passed":0,"failed":0,"blocked":0},"contract_coverage":{},"requirement_coverage":{"supported_contracts":0,"reference_gaps":0,"total_requirements":0},"reference_gaps":[],"contracts":[],"cases":[],"error":"evaluator aggregation failed"}' > "$summary_file" 2>/dev/null || true
        status_name=CONFIG_ERROR
        result_code="$(jq -r '.exit_codes.CONFIG_ERROR' "$POLICY_FILE")"
      fi
    fi
    if [[ "${interrupted_run:-false}" == true && -f "$summary_file" ]]; then
      jq --arg signal "${interrupt_signal:-unknown}" '
        . + {execution_scope:"interrupted",full_evidence:false,release_eligible:false,interrupt_signal:$signal,observed_assertion_score:.assertion_score} |
        .status="INFRA_ERROR" | .score=null | .assertion_score=null |
        .score_breakdown.inherited.score=null | .score_breakdown.current.score=null |
        .limitations=((.limitations//[])+["Evaluator interrupted; remaining assertions were not evaluated; observed assertions cannot certify a full score or release."])
      ' "$summary_file" > "$summary_file.interrupted" && mv "$summary_file.interrupted" "$summary_file"
    elif [[ "$DIAGNOSTIC_CASE_SELECTION" == true && -f "$summary_file" ]]; then
      jq --argjson selected "$DIAGNOSTIC_CASE_IDS_JSON" '
        . + {execution_scope:"diagnostic_subset",full_evidence:false,release_eligible:false,selected_case_ids:$selected,diagnostic_original_status:.status,diagnostic_assertion_score:.assertion_score} |
        .status=(if .status=="INFRA_ERROR" then "INFRA_ERROR" else "DIAGNOSTIC_NOT_FULL_EVIDENCE" end) | .score=null | .assertion_score=null |
        .score_breakdown.inherited.score=null | .score_breakdown.current.score=null |
        .limitations=((.limitations//[])+["Exact diagnostic case subset; excluded assertions are NOT_EVALUATED; cannot certify full coverage or release."])
      ' "$summary_file" > "$summary_file.selection" && mv "$summary_file.selection" "$summary_file"
    fi
    rm -rf "$work_dir"
    if [[ "$role" == candidate ]]; then
      report_file="$evidence_dir/report.md"
      if [[ "$aggregation_ok" == true ]]; then
        render_candidate_report "$summary_file" "$report_file" || write_fallback_report "$report_file" "$status_name" "report rendering failed" "$summary_file"
      else
        write_fallback_report "$report_file" "$status_name" "$aggregation_error" "$summary_file"
      fi
      # The report is derived from redacted structured data, but keep it in
      # the final sentinel scan so a renderer regression cannot publish a
      # run-scoped credential.  Sanitize before the report becomes evidence.
      report_sentinel_hits=0
      if [[ -f "$report_file" ]]; then
        for sentinel_value in "$generated_database_password" "$generated_database_url" "$generated_metrics_username" "$generated_metrics_password"; do
          [[ -n "$sentinel_value" ]] || continue
          if grep -F -q -- "$sentinel_value" "$report_file" 2>/dev/null; then
            report_sentinel_hits=$((report_sentinel_hits+1))
          fi
        done
        if ((report_sentinel_hits > 0)); then
          redact < "$report_file" > "$report_file.redacted" 2>/dev/null && mv "$report_file.redacted" "$report_file"
          note_failure 2 sentinel-report-leak "run-scoped sentinel appeared in rendered report"
          resolve_result
          if [[ -f "$summary_file" ]]; then
            jq --arg status "$status_name" --arg id "$first_failure" --arg reason "$first_failure_reason" --arg hard "$hard_failure" \
              '.status=$status | .score=0 | .hard_failures=((.hard_failures // []) + [$hard] | unique) | .first_failure={assertion_id:$id,reason:$reason}' \
              "$summary_file" > "$summary_file.tmp" 2>/dev/null && mv "$summary_file.tmp" "$summary_file"
            render_candidate_report "$summary_file" "$report_file" || write_fallback_report "$report_file" "$status_name" "report rendering failed after sentinel leak" "$summary_file"
            redact < "$report_file" > "$report_file.redacted" 2>/dev/null && mv "$report_file.redacted" "$report_file" || :
          fi
        fi
        sentinel_hits=$((sentinel_hits+report_sentinel_hits))
        # Preserve the scanner's safe input classifications and per-path evidence.
        jq --argjson hits "$sentinel_hits" --argjson report_hits "$report_sentinel_hits" \
          '.raw_hit_count=$hits | .rendered_report_hit_count=$report_hits' \
          "$evidence_dir/sentinel-scan.json" > "$evidence_dir/sentinel-scan.json.tmp" && \
          mv "$evidence_dir/sentinel-scan.json.tmp" "$evidence_dir/sentinel-scan.json"
      fi
      print_summary_scores "$summary_file" || true
      printf 'report: %s\n' "$report_file"
    fi
    exit "$result_code"
  }
  interrupted_run=false
  interrupted_cleanup() {
    trap '' INT TERM
    interrupted_run=true
    interrupt_signal="$1"
    failure_priority=3
    first_failure=evaluator.interrupted
    first_failure_reason="evaluator interrupted by $1; remaining assertions were not evaluated"
    cases_completed=false
    cleanup
  }
  trap cleanup EXIT
  trap 'interrupted_cleanup INT' INT
  trap 'interrupted_cleanup TERM' TERM

  record_lifecycle() {
    local id="$1" assertion_status="$2" expected="$3" actual="$4" reason="$5" evidence="$6" dag_scope mapped_contract scope
    IFS=$'\t' read -r mapped_contract mapped_observable < <(jq -r --arg id "$id" '[.[$id].contract_id // "", .[$id].observable_id // ""] | @tsv' "$work_dir/assertion-contract-map.json")
    jq -n -c --arg id "$id" --arg scope "$scope" --arg status "$assertion_status" --arg contract_id "$mapped_contract" --arg observable_id "$mapped_observable" \
      --arg expected "$expected" --arg actual "$actual" --arg reason "$reason" --arg evidence "$evidence" \
      '{assertion_id:$id,case_id:"lifecycle",scope:$scope,stage:"lifecycle",status:$status,contract:"invariant",contract_id:(if $contract_id=="" then null else $contract_id end),observable_id:(if $observable_id=="" then null else $observable_id end),matcher:{check:$id},matched_branch:null,expected:$expected,actual:$actual,reason:(if $reason=="" then null else $reason end),failure_category:null,hard:false,applicable:true,evidence:$evidence}' >> "$assertions_file"
    applicable_count=$((applicable_count+1))
    if [[ "$assertion_status" == PASS ]]; then
      pass_count=$((pass_count+1))
    fi
    return 0
  }


  [[ -d "$candidate" ]] || { failure_priority=4; first_failure=candidate; first_failure_reason="candidate directory missing"; exit 30; }
  candidate_physical="$(cd "$candidate" && pwd -P)" || { failure_priority=4; first_failure=candidate; first_failure_reason="candidate directory cannot be resolved"; exit 30; }
  runtime_type="$(jq -r '.runtime|type' "$MANIFEST_FILE")" || { failure_priority=4; first_failure=runtime; first_failure_reason="runtime adapter is invalid"; exit 30; }
  if [[ "$runtime_type" == object ]]; then
    runtime_mode="$(jq -r '.runtime.mode // "candidate_compose_or_generated"' "$MANIFEST_FILE")" || { failure_priority=4; first_failure=runtime; first_failure_reason="runtime adapter is invalid"; exit 30; }
    compose_path="$(jq -r '.runtime.compose_path // "docker-compose.yml"' "$MANIFEST_FILE")" || { failure_priority=4; first_failure=runtime; first_failure_reason="runtime compose path is invalid"; exit 30; }
  elif [[ "$runtime_type" == string ]]; then
    runtime_mode=candidate_compose_or_generated
    compose_path="$(jq -r '.runtime' "$MANIFEST_FILE")" || { failure_priority=4; first_failure=runtime; first_failure_reason="runtime compose path is invalid"; exit 30; }
  else
    failure_priority=4; first_failure=runtime; first_failure_reason="runtime adapter is invalid"; exit 30
  fi
  if [[ "$runtime_type" == object ]]; then
    app_service_names="$(jq -c '.runtime.app_service_names // ["application","app"]' "$MANIFEST_FILE")" || app_service_names='["application","app"]'
    database_service_names="$(jq -c '.runtime.database_service_names // ["postgresql","postgres"]' "$MANIFEST_FILE")" || database_service_names='["postgresql","postgres"]'
  else
    app_service_names='["application","app"]'
    database_service_names='["postgresql","postgres"]'
  fi
  if [[ -n "$port" ]]; then
    if [[ ! "$port" =~ ^[0-9]+$ ]] || ((10#$port < 1024 || 10#$port > 65535)); then
      failure_priority=4; first_failure=port; first_failure_reason="C311_EVAL_PORT must be an integer from 1024 to 65535"; exit 30
    fi
    if (echo >/dev/tcp/127.0.0.1/$port) >/dev/null 2>&1; then
      record_lifecycle lifecycle.startup ERROR "evaluator port is available" "port $port is already in use" "configured evaluator port is occupied" "$evidence_dir/build.log"
      failure_priority=3; first_failure=port; first_failure_reason="configured evaluator port is occupied"; exit 20
    fi
  else
    for _ in $(seq 1 80); do
      port=$((18000 + RANDOM % 1000))
      if ! (echo >/dev/tcp/127.0.0.1/$port) >/dev/null 2>&1; then break; fi
      port=
    done
  fi
  [[ -n "$port" ]] || { failure_priority=3; first_failure=port; first_failure_reason="no available port"; exit 20; }
  # Supply deterministic, non-secret defaults for the reference Compose files.
  # A case may override these through startup_variant; ordinary candidate
  # environment values still take precedence.
  export CANDIDATE_ROOT="$candidate" APP_PORT="$port"
  # Runtime adapters may provide task-specific, non-secret defaults.  Apply
  # them only when the caller did not already provide a value so local
  # overrides remain useful for candidate runs.
  if [[ "$runtime_type" == object ]]; then
    while IFS=$'\t' read -r runtime_key runtime_value; do
      [[ "$runtime_key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
      if [[ -z "${!runtime_key+x}" ]]; then
        export "$runtime_key=$runtime_value"
      fi
    done < <(jq -r '(.runtime.env_defaults // {}) | to_entries[] | [.key,.value|tostring] | @tsv' "$MANIFEST_FILE")
  fi
  export BUILD_VERSION="${BUILD_VERSION:-city311-development}"
  export HTTP_ADDR="${HTTP_ADDR:-0.0.0.0:8080}"
  export APP_BASE_URL="${APP_BASE_URL:-http://127.0.0.1:$port}"
  benchmark_clock_origin="$(python3 "$EVAL_ROOT/runtime/compose_clock.py" --read-monotonic)" || { note_failure 3 fixture.clock "cross-process monotonic clock unavailable"; exit 20; }
  initial_benchmark_now="${BENCHMARK_NOW:-}"
  generated_build_version="$BUILD_VERSION"
  export POSTGRES_DB="${POSTGRES_DB:-city311}"
  export POSTGRES_USER="${POSTGRES_USER:-city311}"
  export POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-$generated_database_password}"
  export DATABASE_URL="${DATABASE_URL:-$generated_database_url}"
  export LOG_LEVEL="${LOG_LEVEL:-info}"
  export HTTP_METRICS="${HTTP_METRICS:-true}"
  export HTTP_METRICS_NAME="${HTTP_METRICS_NAME:-city311}"
  export HTTP_METRICS_USERNAME="${HTTP_METRICS_USERNAME:-$generated_metrics_username}"
  export HTTP_METRICS_PASSWORD="${HTTP_METRICS_PASSWORD:-$generated_metrics_password}"
  jq -n --arg app_base_url "$APP_BASE_URL" --arg database_password "$generated_database_password" --arg database_url "$generated_database_url" --arg metrics_username "$generated_metrics_username" --arg metrics_password "$generated_metrics_password" --arg build_version "$generated_build_version" '{app_base_url:$app_base_url,database_password:$database_password,database_url:$database_url,metrics_username:$metrics_username,metrics_password:$metrics_password,build_version:$build_version}' > "$work_dir/generated-predicate-values.json"

  direct_image_container_port() {
    local address="$1" candidate_port=
    case "$address" in
      :*) candidate_port="${address#:}" ;;
      0.0.0.0:*) candidate_port="${address##*:}" ;;
      127.0.0.1:*) candidate_port="${address##*:}" ;;
      localhost:*) candidate_port="${address##*:}" ;;
      *) return 1 ;;
    esac
    [[ "$candidate_port" =~ ^[0-9]+$ ]] || return 1
    ((10#$candidate_port >= 1 && 10#$candidate_port <= 65535)) || return 1
    printf '%s' "$candidate_port"
  }

  # direct_image deliberately ignores a candidate Compose file so FND-01 is
  # evaluated with only the delivered server image and no application peer.
  # Later snapshots use the candidate Compose file when present.  If it is
  # absent, create a disposable PostgreSQL/application harness so dynamic
  # checks can still produce useful evidence; static Compose assertions are
  # marked failed below because the candidate did not provide the required
  # deployment artifact.
  if [[ "$runtime_mode" == direct_image || ! -f "$candidate_physical/$compose_path" ]]; then
    compose_file="$work_dir/generated-compose.yml"
    if [[ "$runtime_mode" == direct_image ]]; then
      C311_EVAL_CONTAINER_PORT="$(direct_image_container_port "$HTTP_ADDR" 2>/dev/null || printf 8080)"
      export C311_EVAL_CONTAINER_PORT
      cat > "$compose_file" <<EOF
services:
  application:
    build:
      context: $candidate_physical
      dockerfile: Dockerfile
      args:
        BUILD_VERSION: \${BUILD_VERSION:-city311-development}
    environment:
      HTTP_ADDR: \${HTTP_ADDR:-:8080}
      APP_BASE_URL: \${APP_BASE_URL:-http://127.0.0.1:\${APP_PORT}}
    ports:
      - "127.0.0.1:\${APP_PORT}:\${C311_EVAL_CONTAINER_PORT:-8080}"
EOF
    else
      cat > "$compose_file" <<EOF
services:
  postgresql:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: \${POSTGRES_DB:-city311}
      POSTGRES_USER: \${POSTGRES_USER:-city311}
      POSTGRES_PASSWORD: \${POSTGRES_PASSWORD:-city311-eval-password}
    volumes:
      - c311_eval_postgresql_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -d \$\${POSTGRES_DB} -U \$\${POSTGRES_USER}"]
      interval: 2s
      timeout: 3s
      retries: 30
  application:
    build:
      context: $candidate_physical
      dockerfile: Dockerfile
      args:
        BUILD_VERSION: \${BUILD_VERSION:-city311-development}
    environment:
      APP_BASE_URL: \${APP_BASE_URL:-http://127.0.0.1:\${APP_PORT}}
      HTTP_ADDR: \${HTTP_ADDR:-:8080}
      DATABASE_URL: \${DATABASE_URL:-postgres://city311:city311-eval-password@postgresql:5432/city311?sslmode=disable}
      LOG_LEVEL: \${LOG_LEVEL:-info}
      HTTP_METRICS: \${HTTP_METRICS:-true}
      HTTP_METRICS_NAME: \${HTTP_METRICS_NAME:-city311}
      HTTP_METRICS_USERNAME: \${HTTP_METRICS_USERNAME:-metrics-user}
      HTTP_METRICS_PASSWORD: \${HTTP_METRICS_PASSWORD:-metrics-secret}
      WORKFLOW_OAUTH_TOKEN_URL: \${WORKFLOW_OAUTH_TOKEN_URL-}
      WORKFLOW_API_BASE_URL: \${WORKFLOW_API_BASE_URL-}
      WORKFLOW_CLIENT_ID: \${WORKFLOW_CLIENT_ID-}
      WORKFLOW_CLIENT_SECRET: \${WORKFLOW_CLIENT_SECRET-}
      SCHEDULER_TICK_SECONDS: \${SCHEDULER_TICK_SECONDS-}
      BENCHMARK_NOW: \${BENCHMARK_NOW-}
    depends_on:
      - postgresql
    ports:
      - "127.0.0.1:\${APP_PORT}:8080"
volumes:
  c311_eval_postgresql_data:
EOF
    fi
    generated_compose=true
  else
    compose_file="$candidate_physical/$compose_path"
  fi
  runtime_source_compose_file="$compose_file"
  # Deployment resources belong exclusively to this run.
  compose_run config --format json > "$work_dir/coverage90-original-compose.json" || { note_failure 3 runtime.compose "cannot resolve deployment"; exit 20; }
  python3 "$EVAL_ROOT/runtime/prepare_compose.py" "$work_dir/coverage90-original-compose.json" "$work_dir/coverage90-compose.json" "$project" --fixture "$EVAL_ROOT/runtime/workflow_target.py" || { note_failure 3 runtime.compose "cannot prepare owned deployment"; exit 20; }
  compose_file="$work_dir/coverage90-compose.json"
  workflow_fixture_port=
  city_context_file="$work_dir/city-services-context.json"
  if ! python3 "$EVAL_ROOT/runtime/bind_city_services.py" start --compose "$compose_file" --context "$city_context_file" --project "$project" > "$work_dir/city-services-start.raw" 2>&1; then
    redact < "$work_dir/city-services-start.raw" > "$evidence_dir/city-services-start.log"
    note_failure 3 runtime.city-services "supplied City fixture failed to start; see evidence"
    exit 20
  fi
  while IFS=$'\t' read -r key value; do export "$key=$value"; done < <(jq -r '.env|to_entries[]|[.key,.value]|@tsv' "$city_context_file")
  compose_services() { compose_run config --services 2>/dev/null; }
  app_service="$(while IFS= read -r name; do compose_services | grep -Fx "$name" >/dev/null 2>&1 && { printf '%s' "$name"; break; }; done < <(jq -r '.[]' <<< "$app_service_names"))"
  database_service="$(while IFS= read -r name; do compose_services | grep -Fx "$name" >/dev/null 2>&1 && { printf '%s' "$name"; break; }; done < <(jq -r '.[]' <<< "$database_service_names") || true)"
  [[ -n "$app_service" ]] || { failure_priority=4; first_failure=runtime; first_failure_reason="application service is not present in Compose"; exit 30; }
  # Private late contexts must describe the credential actually supplied to
  # the owned application, rather than the public development default.
  actual_workflow_secret="$(jq -er --arg app "$app_service" '.services[$app].environment.WORKFLOW_CLIENT_SECRET | select(type=="string" and length>0)' "$compose_file")" || { note_failure 3 runtime.workflow-credential "owned application workflow credential unavailable"; exit 20; }
  export WORKFLOW_CLIENT_SECRET="$actual_workflow_secret"
  python3 "$EVAL_ROOT/runtime/prepare_c311_mock.py" --compose "$compose_file" --context "$work_dir/c311-external-context.json" --project "$project" --source "$EVAL_ROOT/../../../external-customer-mock" --app "$app_service" > "$evidence_dir/c311-external-provenance.json" || { note_failure 3 runtime.c311-fixtures "cannot prepare owned C311 consumer fixture"; exit 20; }
  capture_compose_config || { failure_priority=4; first_failure=compose-config; first_failure_reason="compose config failed"; exit 30; }
  set +e
  build_output="$(compose_run up --build --detach 2>&1)"
  build_rc=$?
  set -e
  printf '%s' "$build_output" | redact > "$evidence_dir/build.log"
  if [[ "$build_rc" -ne 0 ]]; then
    if [[ "$build_output" =~ [Pp]ort[[:space:]]+is[[:space:]]+already[[:space:]]+allocated|[Aa]ddress[[:space:]]+already[[:space:]]+in[[:space:]]+use|[Bb]ind[[:space:]]+forbidden ]]; then
      record_lifecycle lifecycle.build ERROR "compose build and start succeeds" "port allocation failed" "compose port allocation failed" "$evidence_dir/build.log"
      failure_priority=3; first_failure=port; first_failure_reason="compose port allocation failed"; exit 20
    elif [[ "$build_output" =~ Cannot[[:space:]]+connect[[:space:]]+to[[:space:]]+the[[:space:]]+Docker[[:space:]]+daemon|[Ii]s[[:space:]]+the[[:space:]]+docker[[:space:]]+daemon[[:space:]]+running|[Ee]rror[[:space:]]+during[[:space:]]+connect ]]; then
      record_lifecycle lifecycle.build ERROR "compose build and start succeeds" "docker unavailable" "docker compose connection failed" "$evidence_dir/build.log"
      failure_priority=3; first_failure=compose; first_failure_reason="docker compose connection failed"; exit 20
    elif [[ "$build_output" =~ failed[[:space:]]+to[[:space:]]+fetch[[:space:]]+anonymous[[:space:]]+token|failed[[:space:]]+to[[:space:]]+resolve[[:space:]]+source[[:space:]]+metadata|TLS[[:space:]]+handshake[[:space:]]+timeout|i/o[[:space:]]+timeout|[Dd]eadline[Ee]xceeded|context[[:space:]]+(deadline[[:space:]]+exceeded|canceled)|[Nn]etwork[[:space:]]+is[[:space:]]+unreachable|dial[[:space:]]+(tcp|unix).*([Tt]imeout|[Rr]efused)|temporary[[:space:]]+failure[[:space:]]+in[[:space:]]+name[[:space:]]+resolution|docker\.io.*(EOF|[Tt]imeout|[Rr]efused)|unexpected[[:space:]]+EOF ]]; then
      record_lifecycle lifecycle.build ERROR "compose build and start succeeds" "registry or network unavailable" "docker registry/network failure" "$evidence_dir/build.log"
      failure_priority=3; first_failure=registry; first_failure_reason="docker registry/network failure"; exit 20
    fi
    record_lifecycle lifecycle.build FAIL "compose build succeeds" "build or boot failed" "docker build or boot failed" "$evidence_dir/build.log"
    failure_priority=2; hard_failure=build; first_failure=build; first_failure_reason="docker build or boot failed"; exit 11
  fi
  workflow_fixture_port="$(compose_run port cov90-workflow-target 8090 | awk -F: '{print $NF}')"
  [[ "$workflow_fixture_port" =~ ^[0-9]+$ ]] || { note_failure 3 fixture.workflow "workflow fixture port unavailable"; exit 20; }
  build_ok=true
  record_lifecycle lifecycle.build PASS "compose build succeeds" "build succeeded" "" "$evidence_dir/build.log"
  record_lifecycle lifecycle.startup PASS "compose starts the service" "service containers started" "" "$evidence_dir/build.log"
  capture_database_target "${DATABASE_URL:-}" startup || true
  capture_network_inspection startup || true
  capture_build_provenance || true

  application_process_terminal() {
    # A proven nonzero process exit cannot become healthy by waiting for HTTP.
    # Inspect state only; configuration values and raw logs are never exposed.
    local probe_container probe_state
    probe_container="$(compose_run ps -aq "$app_service" 2>/dev/null | head -n 1 || true)"
    [[ -n "$probe_container" ]] || return 1
    probe_state="$(docker inspect --format '{{.State.Status}} {{.State.ExitCode}}' "$probe_container" 2>/dev/null || true)"
    [[ "$probe_state" =~ ^(exited|dead|restarting)[[:space:]]+[1-9][0-9]*$ ]]
  }

  wait_transport() {
    startup_timeout="$(printenv EVAL_STARTUP_TIMEOUT 2>/dev/null || true)"
    [[ -n "$startup_timeout" ]] || startup_timeout=120
    deadline=$((SECONDS + startup_timeout))
    while ((SECONDS < deadline)); do
      health_path="$(jq -r '.health_path // "/"' "$MANIFEST_FILE")"
      set +e
      status="$(curl --silent --show-error --connect-timeout 2 --max-time 3 --output /dev/null --write-out '%{http_code}' "http://127.0.0.1:$port$health_path" 2> "$work_dir/probe.err")"
      probe_rc=$?
      set -e
      [[ $probe_rc -eq 0 && -n "$status" && "$status" != 000 ]] && return 0
      application_process_terminal && return 1
      sleep 1
    done
    return 1
  }
  wait_readiness() {
    readiness_path="$(jq -r '.readiness_path // empty' "$MANIFEST_FILE")"
    [[ -n "$readiness_path" ]] || return 0
    startup_timeout="$(printenv EVAL_STARTUP_TIMEOUT 2>/dev/null || true)"
    [[ -n "$startup_timeout" ]] || startup_timeout=120
    deadline=$((SECONDS + startup_timeout))
    while ((SECONDS < deadline)); do
      set +e
      status="$(curl --silent --show-error --connect-timeout 2 --max-time 3 --output /dev/null --write-out '%{http_code}' "http://127.0.0.1:$port$readiness_path" 2> "$work_dir/readiness.err")"
      readiness_rc=$?
      set -e
      [[ $readiness_rc -eq 0 && "$status" =~ ^2[0-9][0-9]$ ]] && return 0
      application_process_terminal && return 1
      sleep 1
    done
    return 1
  }
  wait_ready() {
    wait_transport && wait_readiness
  }
  if ! wait_ready; then
    record_lifecycle lifecycle.readiness ERROR "HTTP transport reaches the configured probes" "service unavailable" "app never became reachable" "$evidence_dir/app.log"
    failure_priority=3; first_failure=startup; first_failure_reason="app never became reachable"; exit 20
  fi
  transport_ok=true
  record_lifecycle lifecycle.readiness PASS "HTTP transport reaches the configured probes" "probe returned an HTTP response" "" "$evidence_dir/app.log"
  # Capture after readiness as well as immediately after compose up.  The
  # database container may still be starting when the first snapshot runs.
  capture_network_inspection startup || true

  expand_saved() {
    value="$1"
    while [[ "$value" == *'{{saved.'*'}}'* ]]; do
      key="$(printf '%s' "$value" | sed -E 's/.*\{\{saved\.([^}]*)\}\}.*/\1/')"
      saved_file="$work_dir/save-$key"
      replacement=
      if [[ -f "$saved_file" ]]; then
        if jq -e . "$saved_file" >/dev/null 2>&1; then
          replacement="$(jq -r 'if type=="string" then . else tojson end' "$saved_file")"
        else
          replacement="$(cat "$saved_file" 2>/dev/null || true)"
        fi
      fi
      placeholder="{{saved.$key}}"
      value="${value//$placeholder/$replacement}"
    done
    printf '%s' "$value"
  }

  expand_runtime_value() {
    local value="$1" placeholder key replacement
    while [[ "$value" == *'{{generated.'*'}}'* ]]; do
      key="$(printf '%s' "$value" | sed -E 's/.*\{\{generated\.([^}]*)\}\}.*/\1/')"
      case "$key" in
        database_password) replacement="$generated_database_password" ;;
        database_url) replacement="$generated_database_url" ;;
        metrics_username) replacement="$generated_metrics_username" ;;
        metrics_password) replacement="$generated_metrics_password" ;;
        app_base_url) replacement="$APP_BASE_URL" ;;
        build_version) replacement="$generated_build_version" ;;
        seed_password) replacement="$SEED_STAFF_PASSWORD" ;;
        *) return 1 ;;
      esac
      placeholder="{{generated.$key}}"
      value="${value//$placeholder/$replacement}"
    done
    expand_saved "$value"
  }

  extract_metric_value() {
    local metrics="$1" wanted="$2" labels_json="${3:-{}}" line name labels value
    [[ -n "$wanted" ]] || return 1
    while IFS= read -r line; do
      [[ "$line" =~ ^[[:space:]]*# ]] && continue
      [[ "$line" =~ ^[[:space:]]*([A-Za-z_:][A-Za-z0-9_:]*)(\{[^}]*\})?[[:space:]]+([-+]?[0-9]+([.][0-9]+)?([eE][-+]?[0-9]+)?) ]] || continue
      name="${BASH_REMATCH[1]}"
      [[ "$name" == "$wanted" ]] || continue
      labels="${BASH_REMATCH[2]-}"
      value="${BASH_REMATCH[3]}"
      if [[ "$labels_json" != "{}" && -n "$labels_json" ]]; then
        while IFS=$'\t' read -r label_name label_value; do
          [[ -n "$label_name" ]] || continue
          [[ "$labels" == *"$label_name=\"$label_value\""* ]] || { value=; break; }
        done < <(jq -r 'to_entries[] | [.key,.value|tostring] | @tsv' <<< "$labels_json" 2>/dev/null || true)
      fi
      [[ -n "$value" ]] && { printf '%s' "$value"; return 0; }
    done <<< "$metrics"
    return 1
  }

  capture_value() {
    capture="$1"
    capture_key="$(jq -r '.key' <<< "$capture")"
    capture_source="$(jq -r '.source' <<< "$capture")"
    capture_path="$(jq -r '.path // "."' <<< "$capture")"
    [[ "$capture_path" == '$' ]] && capture_path=.
    [[ "$capture_path" == '$.'* ]] && capture_path="${capture_path#\$}"
    capture_file="$work_dir/save-$capture_key"
    case "$capture_source" in
      status)
        jq -n --arg value "$last_status" '$value|tonumber' > "$capture_file" 2>/dev/null || rm -f "$capture_file"
        ;;
      response_json)
        jq -c "$capture_path" "$last_response_file" > "$capture_file" 2>/dev/null || rm -f "$capture_file"
        ;;
      request_json)
        jq -c "$capture_path" <<< "$last_request_body_json" > "$capture_file" 2>/dev/null || rm -f "$capture_file"
        ;;
      response_text)
        jq -Rs . "$last_response_file" > "$capture_file" 2>/dev/null || rm -f "$capture_file"
        ;;
      response_header)
        header_name="$(jq -r '.header // .path // empty' <<< "$capture")"
        if [[ "$(jq -r '.all // false' <<< "$capture")" == true ]]; then
          awk -v wanted="$(printf '%s' "$header_name" | tr '[:upper:]' '[:lower:]')" '/^[[:space:]]*[^:]+:/ {split($0,a,":"); key=a[1]; gsub(/[[:space:]]/,"",key); if(tolower(key)==wanted){sub(/^[^:]*:[[:space:]]*/,"");sub(/\r$/,"");sub(/[[:space:]]+$/,"");print}}' "$last_headers_file" | jq -Rsc 'split("\n") | map(select(length>0))' > "$capture_file"
        else
          header_value="$(awk -v wanted="$(printf '%s' "$header_name" | tr '[:upper:]' '[:lower:]')" '/^[[:space:]]*[^:]+:/ {split($0,a,":"); key=a[1]; gsub(/[[:space:]]/,"",key); if(tolower(key)==wanted){sub(/^[^:]*:[[:space:]]*/,"");sub(/\r$/,"");sub(/[[:space:]]+$/,"");print;exit}}' "$last_headers_file")"
          [[ -n "$header_value" ]] && jq -n --arg value "$header_value" '$value' > "$capture_file" || rm -f "$capture_file"
        fi
        ;;
      metric)
        metric_name="$(jq -r '.metric_name // .name // .path // empty' <<< "$capture")"
        metric_value="$(extract_metric_value "$last_body" "$metric_name" "$(jq -c '.labels // {}' <<< "$capture")" 2>/dev/null || true)"
        [[ -n "$metric_value" ]] && jq -n --arg value "$metric_value" '$value|tonumber' > "$capture_file" || rm -f "$capture_file"
        ;;
      *) rm -f "$capture_file" ;;
    esac
  }



  record() {
    local id="$1" status="$2" stage="$3" expected="$4" actual="$5" reason="$6" applicable="$7"
    local record_category= record_hard=false
    expected="$(printf '%s' "$expected" | redact)"
    actual="$(printf '%s' "$actual" | redact)"
    reason="$(printf '%s' "$reason" | redact)"
    matcher_json="$(printf '%s' "$current_matcher" | redact_json 2>/dev/null || printf '{}')"
    jq -e . >/dev/null 2>&1 <<< "$matcher_json" || matcher_json='{}'
    if [[ "$current_assertion_context" == "$id" ]]; then
      record_category="$current_failure_category"
      record_hard="$current_effective_hard"
    fi
    mapped_contract="$(jq -r --arg id "$id" '[.nodes[]|select(any(.observables[].assertion_ids[]; .==$id))|.contract_id][0] // empty' "$CONTRACT_EVALUATORS_FILE")"
    mapped_observable="$(jq -r --arg id "$id" '[.nodes[].observables[]|select(.assertion_ids|index($id))|.observable_id][0] // empty' "$CONTRACT_EVALUATORS_FILE")"
    jq -n -c --arg id "$id" --arg case "$current_case" --arg scope "$current_scope" --arg stage "$stage" --arg status "$status" --arg contract "$current_contract" --arg contract_id "$mapped_contract" --arg observable_id "$mapped_observable" --arg branch "$current_branch" \
      --arg expected "$expected" --arg actual "$actual" --arg reason "$reason" --arg category "$record_category" --argjson hard "$record_hard" --argjson applicable "$applicable" \
      --argjson matcher "$matcher_json" --arg evidence "$last_request_file" \
      '{assertion_id:$id,case_id:$case,scope:$scope,stage:$stage,status:$status,contract:$contract,contract_id:(if $contract_id=="" then null else $contract_id end),observable_id:(if $observable_id=="" then null else $observable_id end),matcher:$matcher,matched_branch:(if $branch=="" then null else ($branch|tonumber) end),expected:$expected,actual:$actual,reason:(if $reason=="" then null else $reason end),failure_category:(if $category=="" then null else $category end),hard:$hard,applicable:$applicable,evidence:(if $evidence=="" then null else $evidence end)}' >> "$assertions_file"
    if [[ "$applicable" == true ]]; then
      applicable_count=$((applicable_count+1))
      if [[ "$status" == PASS ]]; then pass_count=$((pass_count+1)); fi
    fi
  }


  http_request() {
    local step="$1" cookie_jar cookie_file body_file=
    local poll_started=$SECONDS poll_status poll_predicate poll_seconds poll_deadline poll_remaining
    local poll_response_status= poll_response_file poll_headers_file request_limit poll_attempts=0
    poll_status="$(jq -r '.poll_until.status // empty' <<< "$step")"
    poll_predicate="$(jq -r '.poll_until.predicate // empty' <<< "$step")"
    poll_seconds="$(jq -r '.poll_until.max_seconds // empty' <<< "$step")"
    local poll_bindings="$work_dir/poll-predicate-bindings.json"
    printf '%s\n' '{}' > "$poll_bindings"
    if [[ "$poll_predicate" == *'{{'* ]]; then
      poll_predicate="$(python3 "$EVAL_ROOT/runtime/predicate_adapter.py" --predicate "$poll_predicate" --saved-dir "$work_dir" --generated "$work_dir/generated-predicate-values.json" --bindings-file "$poll_bindings" 2> "$work_dir/poll-adapter.err")" || { last_error="blocked_by_fixture: poll saved observation unavailable"; return 1; }
    fi
    last_poll_elapsed=0
    [[ -z "$poll_seconds" ]] || poll_deadline=$((poll_started + poll_seconds))
    # A request starts a new evidence context; do not let a prior startup
    # variant's one-shot log satisfy a later unrelated log case.
    last_variant_log_file=
    method="$(jq -r '.request.method // "GET"' <<< "$step")"
    path="$(expand_runtime_value "$(jq -r '.request.path // "/"' <<< "$step")")" || { last_error="invalid request placeholder"; return 1; }
    # Sentinel protects raw body trailing LF/CRLF from command substitution.
    body="$(jq -j '.request.body // empty' <<< "$step"; printf '.')"
    body="${body%.}"
    local body_saved_key
    body_saved_key="$(jq -r '.request.body_from_saved // empty' <<< "$step")"
    if [[ -n "$body_saved_key" ]]; then
      [[ "$body_saved_key" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]] || { last_error="invalid saved body key"; return 1; }
      [[ -s "$work_dir/save-$body_saved_key" ]] && jq -e 'type=="object" or type=="array"' "$work_dir/save-$body_saved_key" >/dev/null || { last_error="blocked_by_fixture: saved JSON body unavailable"; return 1; }
      body_file="$work_dir/save-$body_saved_key"
      body=
    fi
    fixture="$(jq -r '.request.body_fixture // empty' <<< "$step")"
    if [[ -n "$fixture" ]]; then
      # Fixture files without substitutions remain byte-for-byte (including NUL).
      if ! LC_ALL=C grep -q '{{' "$EVAL_ROOT/$fixture"; then
        body_file="$EVAL_ROOT/$fixture"
        body=
      else
        body="$(cat "$EVAL_ROOT/$fixture"; printf '.')"
        body="${body%.}"
      fi
    fi
    if [[ "$body" == *'{{fixture.base64_over_attachment_limit}}'* ]]; then
      body_file="$work_dir/attachment-oversize-$sequence.json"
      printf '%s' "$body" > "$work_dir/attachment-template.json"
      python3 "$EVAL_ROOT/runtime/fixture_payload.py" --template "$work_dir/attachment-template.json" --output "$body_file" --limit "${ATTACHMENT_MAX_BYTES:-26214400}" || { last_error="blocked_by_fixture: attachment payload generation failed"; return 1; }
      body=
    fi
    if [[ -n "$body" ]]; then
      body="$(expand_runtime_value "$body" && printf '.')" || return 1
      body="${body%.}"
    fi
    last_request_body_json="$body"
    jq -e . >/dev/null 2>&1 <<< "$last_request_body_json" || last_request_body_json=null
    sequence=$((sequence+1))
    response_file="$work_dir/response-$sequence.body"
    headers_file="$work_dir/response-$sequence.headers"
    error_file="$work_dir/response-$sequence.err"
    poll_response_file="$work_dir/response-$sequence.poll-body"
    poll_headers_file="$work_dir/response-$sequence.poll-headers"
    : > "$response_file"
    : > "$headers_file"
    : > "$error_file"
    last_request_file="$requests_dir/$sequence.json"
    case "$(jq -r '.request.fixture // "candidate"' <<< "$step")" in
      candidate) url="http://127.0.0.1:$port$path" ;;
      workflow) [[ -n "${workflow_fixture_port:-}" ]] || { last_error="blocked_by_fixture: workflow observer unavailable"; return 1; }; url="http://127.0.0.1:$workflow_fixture_port$path" ;;
      *) last_error="unsupported fixture origin"; return 1 ;;
    esac
    request_timeout="$(printenv EVAL_REQUEST_TIMEOUT 2>/dev/null || true)"
    [[ -n "$request_timeout" ]] || request_timeout=15
    set -- --silent --show-error --connect-timeout 5 --max-time "$request_timeout" --output "$response_file" --dump-header "$headers_file" --write-out '%{http_code}' --request "$method"
    cookie_jar="$(jq -r '.request.cookie_jar // empty' <<< "$step")"
    if [[ -n "$cookie_jar" ]]; then
      [[ "$cookie_jar" =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$ ]] || { last_error="invalid cookie-jar binding"; return 1; }
      mkdir -p "$work_dir/cookies"
      cookie_file="$work_dir/cookies/$cookie_jar.txt"
      [[ -f "$cookie_file" ]] || (umask 077; : > "$cookie_file")
      set -- "$@" --cookie "$cookie_file" --cookie-jar "$cookie_file"
    fi
    session_name="$(jq -r '.request.session // empty' <<< "$step")"
    if [[ -n "$session_name" ]]; then
      session_jar="$work_dir/session-$session_name.cookies"
      [[ -f "$session_jar" ]] || : > "$session_jar"
      set -- "$@" --cookie "$session_jar" --cookie-jar "$session_jar"
    fi
    while IFS=$'\t' read -r header_name header_value; do
      [[ -n "$header_name" ]] || continue
      expanded_header="$(expand_runtime_value "$header_value")" || { last_error="invalid request placeholder"; return 1; }
      set -- "$@" --header "$header_name: $expanded_header"
    done < <(jq -r '.request.headers // {} | to_entries[] | [.key,.value] | @tsv' <<< "$step")
    # Explicit fixture controls: genuine session projection; no score assertions.
    local csrf_fixture csrf_file csrf_headers csrf_status csrf_token origin_fixture
    csrf_fixture="$(jq -r '.request.csrf_fixture // empty' <<< "$step")"
    origin_fixture="$(jq -r '.request.origin_fixture // empty' <<< "$step")"
    if [[ -n "$origin_fixture" ]]; then
      [[ "$origin_fixture" == app ]] || { last_error="invalid origin fixture"; return 1; }
      local fixture_origin
      fixture_origin="$(python3 -c 'import sys,urllib.parse;u=urllib.parse.urlsplit(sys.argv[1]);print(u.scheme+"://"+u.netloc)' "$APP_BASE_URL")"
      set -- "$@" --header "Origin: $fixture_origin"
    fi
    if [[ -n "$csrf_fixture" ]]; then
      [[ "$csrf_fixture" == session || "$csrf_fixture" == session_if_present ]] || { last_error="invalid CSRF fixture"; return 1; }
      csrf_file="$work_dir/csrf-$sequence.body"
      csrf_headers="$work_dir/csrf-$sequence.headers"
      # curl associates repeated --output arguments with successive URLs.
      # Strip the request's per-URL outputs before issuing this one control URL.
      local -a csrf_control_args
      csrf_control_args=()
      local csrf_control_arg csrf_skip_next=0
      for csrf_control_arg in "$@"; do
        if [[ "$csrf_skip_next" == 1 ]]; then csrf_skip_next=0; continue; fi
        case "$csrf_control_arg" in
          --output|--dump-header|--write-out|--request|--max-time) csrf_skip_next=1 ;;
          *) csrf_control_args+=("$csrf_control_arg") ;;
        esac
      done
      csrf_status="$(curl "${csrf_control_args[@]}" --request GET --max-time 10 --output "$csrf_file" --dump-header "$csrf_headers" --write-out '%{http_code}' "http://127.0.0.1:$port/api/v1/session" 2> "$work_dir/csrf-$sequence.err")" || csrf_status=000
      csrf_token="$(jq -r 'if (.actor_id|type)=="string" and (.actor_id|length)>0 and (.csrf_token|type)=="string" then .csrf_token else empty end' "$csrf_file" 2>/dev/null)"
      jq -n --arg case_id "$current_case" --arg status "$csrf_status" --argjson token_present "$([[ -n "$csrf_token" ]] && printf true || printf false)" '{kind:"fixture_control",case_id:$case_id,method:"GET",path:"/api/v1/session",status:$status,session_csrf_observed:$token_present,coverage_credit:false}' >> "$requests_dir/csrf-fixture-observations.jsonl"
      [[ "$csrf_status" == 200 && ( -n "$csrf_token" || "$csrf_fixture" == session_if_present ) ]] || { last_error="blocked_by_fixture: genuine session CSRF unavailable"; return 1; }
      [[ -z "$csrf_token" ]] || set -- "$@" --header "X-CSRF-Token: $csrf_token"
    fi
    while IFS=$'\t' read -r basic_user basic_password; do
      [[ -n "$basic_user" || -n "$basic_password" ]] || continue
      basic_user="$(expand_runtime_value "$basic_user")" || { last_error="invalid basic auth placeholder"; return 1; }
      basic_password="$(expand_runtime_value "$basic_password")" || { last_error="invalid basic auth placeholder"; return 1; }
      set -- "$@" --user "$basic_user:$basic_password"
    done < <(jq -r '(.request.basic_auth // .basic_auth // empty) | if type=="object" then [(.username//""),(.password//"")]|@tsv else empty end' <<< "$step")
    # Explicit fixture adapters; these fields used to be silently ignored.
    local sink_mode sink_headers auth_fixture token_file bearer_token
    sink_mode="$(jq -r '.request.sink_signature // empty' <<< "$step")"
    if [[ -n "$sink_mode" ]]; then
      sink_headers="$(printf '%s' "$body" | ruby "$EVAL_ROOT/runtime/sink-signature.rb" "$sink_mode")" || { last_error="sink signature fixture unavailable"; return 1; }
      while IFS=$'\t' read -r header_name header_value; do
        set -- "$@" --header "$header_name: $header_value"
      done < <(jq -r 'to_entries[] | [.key,.value] | @tsv' <<< "$sink_headers")
    fi
    auth_fixture="$(jq -r '.request.auth_fixture // empty' <<< "$step")"
    if [[ -n "$auth_fixture" ]]; then
      [[ "$auth_fixture" == city311-records-office ]] || { last_error="unknown bearer fixture"; return 1; }
      local token_variant token_env
      token_variant="$(jq -r '.request.token_variant // "valid"' <<< "$step")"
      case "$token_variant" in
        valid) token_env=EVAL_RECORDS_OFFICE_TOKEN_FILE ;;
        expired|wrong_audience|missing_scope|wrong_issuer|invalid_signature|unknown_client) token_env="EVAL_RECORDS_OFFICE_TOKEN_$(printf '%s' "$token_variant" | tr '[:lower:]' '[:upper:]')_FILE" ;;
        *) last_error="invalid bearer fixture variant"; return 1 ;;
      esac
      token_file="$(printenv "$token_env" 2>/dev/null || true)"
      if [[ -z "$token_file" && -f "${city_context_file:-/missing}" && ( "$token_variant" == valid || "$token_variant" == missing_scope || "$token_variant" == expired || "$token_variant" == wrong_audience || "$token_variant" == unknown_client || "$token_variant" == wrong_issuer || "$token_variant" == invalid_signature ) ]]; then
        token_file="$(python3 "$EVAL_ROOT/runtime/bind_city_services.py" token --context "$city_context_file" --variant "$token_variant" 2> "$work_dir/identity-token-refresh.err")" || { last_error="blocked_by_fixture: supplied identity provider could not issue/attest token_variant=$token_variant ($token_env)"; return 1; }
      fi
      [[ -n "$token_file" && -r "$token_file" ]] || { last_error="blocked_by_fixture: $token_env missing or unreadable for token_variant=$token_variant; supply the corresponding provider-issued fixture (no unsigned valid-token substitute)"; return 1; }
      bearer_token="$(cat "$token_file")"
      [[ -n "$bearer_token" && "$bearer_token" != *$'\n'* && "$bearer_token" != *$'\r'* ]] || { last_error="invalid bearer fixture file"; return 1; }
      set -- "$@" --header "Authorization: Bearer $bearer_token"
    fi
    if [[ -n "$body_file" || -n "$body" ]]; then
      if ! jq -e '.request.headers // {} | keys | any(ascii_downcase=="content-type")' <<< "$step" >/dev/null; then
        set -- "$@" --header 'Content-Type: application/json'
      fi
      if [[ -z "$body_file" ]]; then
        body_file="$work_dir/request-body-$sequence.bin"
        printf '%s' "$body" > "$body_file"
      fi
      set -- "$@" --data-binary "@$body_file"
    fi
    status=000
    rc=28
    while :; do
      request_limit="$request_timeout"
      if [[ -n "$poll_seconds" ]]; then
        poll_remaining=$((poll_deadline - SECONDS))
        ((poll_remaining > 0)) || break
        request_limit="$(awk -v request="$request_timeout" -v remaining="$poll_remaining" 'BEGIN { print (request+0 > 0 && request+0 < remaining ? request : remaining) }')"
      fi
      : > "$response_file"
      : > "$headers_file"
      poll_attempts=$((poll_attempts + 1))
      set +e
      status="$(curl "$@" --max-time "$request_limit" "$url" 2> "$error_file")"
      rc=$?
      set -e
      [[ -n "$poll_seconds" ]] || break
      if [[ "$rc" -eq 0 && -n "$status" && "$status" != 000 ]]; then
        poll_response_status="$status"
        cp "$response_file" "$poll_response_file"
        cp "$headers_file" "$poll_headers_file"
        if [[ "$status" == "$poll_status" ]] && jq -e --slurpfile bindings "$poll_bindings" "$poll_predicate" "$response_file" >/dev/null 2>&1; then break; fi
        # Authentication, authorization, method and validation denials are
        # terminal for this unchanged request. Keep the actual denial evidence;
        # retrying cannot repair its credentials or payload. Do not short-circuit
        # eventual 404s, 408s, 429s or transient server/transport failures.
        if [[ "$status" != "$poll_status" && ( "$status" == 400 || "$status" == 401 || "$status" == 403 || "$status" == 405 || "$status" == 422 ) ]]; then break; fi
      fi
      ((SECONDS < poll_deadline)) || break
      sleep 1
    done
    if [[ -n "$poll_seconds" ]]; then
      last_poll_elapsed=$((SECONDS - poll_started))
      if [[ -n "$poll_response_status" ]]; then
        status="$poll_response_status"; rc=0
        cp "$poll_response_file" "$response_file"
        cp "$poll_headers_file" "$headers_file"
        : > "$error_file"
      fi
    fi
    last_status="$status"
    [[ -n "$last_status" ]] || last_status=000
    last_error="$(cat "$error_file" 2>/dev/null | redact || true)"
    if [[ "$rc" -ne 0 && -z "$last_error" ]]; then
      last_error="curl transport failure (exit $rc)"
    fi
    last_body="$(cat "$response_file" 2>/dev/null || true)"
    last_response_file="$response_file"
    last_headers_file="$headers_file"
    safe_url="$(printf '%s' "$url" | redact)"
    response_bytes="$(wc -c < "$response_file" 2>/dev/null | awk '{print $1}')"
    [[ -n "$response_bytes" ]] || response_bytes=0
    # Exact owned SMTP identifiers can appear under generic configuration.username.
    # Scrub evidence before truncation; raw product responses still drive assertions.
    response_preview="$(python3 "$EVAL_ROOT/runtime/redact_response_credentials.py" --response "$response_file" --input "$compose_file" --input "$work_dir/c311-external-context.json" --max-bytes 1024 | redact)"
    jq -n --arg method "$method" --arg url "$safe_url" --arg status "$last_status" --arg transport_error "$last_error" \
      --arg response_summary "$response_preview" --argjson curl_exit_code "$rc" --argjson response_bytes "$response_bytes" \
      --argjson poll_seconds "${poll_seconds:-null}" --argjson poll_elapsed "$last_poll_elapsed" --argjson poll_attempts "$poll_attempts" \
      '{method:$method,url:$url,http_status:$status,curl_exit_code:$curl_exit_code,timed_out:($curl_exit_code==28),transport_error:(if $transport_error=="" then null else $transport_error end),response_summary:$response_summary,response_bytes:$response_bytes,response_truncated:($response_bytes>1024),poll:(if $poll_seconds==null then null else {max_seconds:$poll_seconds,elapsed_seconds:$poll_elapsed,attempts:$poll_attempts} end)}' > "$last_request_file"
    while IFS= read -r capture; do
      capture_value "$capture"
    done < <(jq -c '.captures[]?' <<< "$step")
    save="$(jq -r '.save // .request.save // empty' <<< "$step")"
    if [[ -n "$save" ]]; then
      save_path="$(jq -r '.save_json_path // .request.save_json_path // empty' <<< "$step")"
      if [[ -n "$save_path" ]]; then jq -r "$save_path" "$response_file" > "$work_dir/save-$save" 2>/dev/null || :; else printf '%s' "$last_body" > "$work_dir/save-$save"; fi
    fi
    [[ $rc -eq 0 && "$last_status" != 000 ]]
  }

  paginated_http_request() {
    local original_step="$1" page_step page_path page_index=0 paging_started=$SECONDS
    local paging_key="pagination-$((sequence+1))" paging_config paging_max_pages paging_max_items paging_max_seconds paging_id_field
    local paging_state paging_result paging_aggregate paging_summary paging_page_body paging_error paging_remaining paging_pages='[]'
    paging_config="$(jq -c '.pagination' <<< "$original_step")"
    paging_max_pages="$(jq -r '.max_pages // 20' <<< "$paging_config")"
    paging_max_items="$(jq -r '.max_items // 2000' <<< "$paging_config")"
    paging_max_seconds="$(jq -r '.max_seconds // 60' <<< "$paging_config")"
    paging_id_field="$(jq -r '.id_field // "account_id"' <<< "$paging_config")"
    if [[ "$(jq -r '.request.method // "GET"' <<< "$original_step")" != GET || "$(jq -r 'has("poll_until")' <<< "$original_step")" == true || ! "$paging_max_seconds" =~ ^[0-9]+$ ]] || ((paging_max_seconds < 1 || paging_max_seconds > 120)); then
      last_error="pagination configuration must be a bounded non-polling GET"; return 1
    fi
    page_path="$(expand_runtime_value "$(jq -r '.request.path' <<< "$original_step")")" || { last_error="invalid pagination path placeholder"; return 1; }
    paging_state="$work_dir/$paging_key.state.json"
    paging_result="$work_dir/$paging_key.result.json"
    paging_aggregate="$work_dir/$paging_key.aggregate.json"
    paging_summary="$requests_dir/$paging_key.json"
    while :; do
      if ((SECONDS - paging_started >= paging_max_seconds)); then
        last_error="pagination observation exceeded bounded total budget"; break
      fi
      page_step="$(jq -c --arg path "$page_path" 'del(.pagination,.captures,.save,.save_json_path,.request.save,.request.save_json_path) | .request.path=$path' <<< "$original_step")"
      paging_remaining=$((paging_max_seconds - (SECONDS - paging_started)))
      ((paging_remaining <= 15)) || paging_remaining=15
      EVAL_REQUEST_TIMEOUT="$paging_remaining" http_request "$page_step" || true
      page_index=$((page_index+1))
      paging_page_body="$requests_dir/$paging_key-page-$page_index.body.json"
      redact_json < "$last_response_file" > "$paging_page_body" 2>/dev/null || redact < "$last_response_file" > "$paging_page_body"
      paging_pages="$(jq -c --arg request "$last_request_file" --arg body "$paging_page_body" --arg status "$last_status" '. + [{request_evidence:$request,response_evidence:$body,http_status:$status}]' <<< "$paging_pages")"
      [[ -z "${last_error:-}" ]] || break
      if ! python3 "$EVAL_ROOT/runtime/response_pagination.py" --state "$paging_state" --response "$last_response_file" --result "$paging_result" --aggregate "$paging_aggregate" --status "$last_status" --path "$page_path" --evidence "$last_request_file" --max-pages "$paging_max_pages" --max-items "$paging_max_items" --id-field "$paging_id_field"; then
        paging_error="$(jq -r '.error // "invalid pagination response"' "$paging_result")"
        last_error="pagination observation failed: $paging_error"; break
      fi
      if [[ "$(jq -r '.complete' "$paging_result")" == true ]]; then
        last_response_file="$paging_aggregate"
        last_body="$(cat "$paging_aggregate")"
        redact_json < "$paging_aggregate" > "$requests_dir/$paging_key-aggregate.body.json"
        while IFS= read -r capture; do capture_value "$capture"; done < <(jq -c '.captures[]?' <<< "$original_step")
        local paging_save paging_save_path
        paging_save="$(jq -r '.save // .request.save // empty' <<< "$original_step")"
        if [[ -n "$paging_save" ]]; then
          paging_save_path="$(jq -r '.save_json_path // .request.save_json_path // empty' <<< "$original_step")"
          if [[ -n "$paging_save_path" ]]; then jq -r "$paging_save_path" "$last_response_file" > "$work_dir/save-$paging_save"; else printf '%s' "$last_body" > "$work_dir/save-$paging_save"; fi
        fi
        break
      fi
      page_path="$(jq -r '.next_path' "$paging_result")"
    done
    jq -n --arg kind "actual-http-pagination" --arg error "${last_error:-}" --argjson pages "$paging_pages" --arg aggregate "$requests_dir/$paging_key-aggregate.body.json" \
      '{kind:$kind,complete:($error==""),error:(if $error=="" then null else $error end),pages:$pages,aggregate_body_evidence:(if $error=="" then $aggregate else null end)}' > "$paging_summary"
    last_request_file="$paging_summary"
    [[ -z "${last_error:-}" ]]
  }

  run_entrypoint() {
    local step="$1" service args_file output_file rc build_rc build_log build_version build_args run_pid entrypoint_timeout timeout_deadline timed_out entrypoint_cmd arg
    service="$(jq -r '.service // "'"$app_service"'"' <<< "$step")"
    [[ "$service" == "$app_service" ]] || service="$app_service"
    args_file="$work_dir/entrypoint-$sequence.args"
    output_file="$work_dir/entrypoint-$sequence.output"
    jq -r '.args[]? // "version"' <<< "$step" > "$args_file"
    : > "$output_file"
    build_args=()
    while IFS=$'\t' read -r key value; do
      [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
      value="$(expand_runtime_value "$value")" || { last_error="invalid entrypoint placeholder"; return 1; }
      build_args+=(--build-arg "$key=$value")
    done < <(jq -r '(.build_args // {}) | to_entries[] | [.key,.value|tostring] | @tsv' <<< "$step")
    entry_env_args=()
    while IFS=$'\t' read -r key value; do
      [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
      value="$(expand_runtime_value "$value")" || { last_error="invalid entrypoint environment placeholder"; return 1; }
      entry_env_args+=(-e "$key=$value")
    done < <(jq -r '(.environment // .env // {}) | to_entries[] | [.key,.value|tostring] | @tsv' <<< "$step")
    if ((${#build_args[@]})); then
      build_log="$work_dir/entrypoint-$sequence-build.log"
      set +e
      compose_run build "${build_args[@]}" "$service" > "$build_log" 2>&1
      build_rc=$?
      set -e
      if [[ "$build_rc" -ne 0 ]]; then
        last_status="$build_rc"
        last_error="entrypoint image build failed"
        last_body="$(redact < "$build_log" 2>/dev/null || true)"
        last_response_file="$build_log"
        last_headers_file=/dev/null
        last_request_file="$requests_dir/entrypoint-$sequence-build.log"
        printf '%s' "$last_body" > "$last_request_file"
        note_failure 2 "$current_case.build" "$last_error"
        return 1
      fi
    fi
    entrypoint_timeout="$(printenv EVAL_ENTRYPOINT_TIMEOUT 2>/dev/null || true)"
    [[ "$entrypoint_timeout" =~ ^[0-9]+$ && "$entrypoint_timeout" -ge 1 && "$entrypoint_timeout" -le 600 ]] || entrypoint_timeout=15
    local entrypoint_container="$project-cli-$sequence"
    entrypoint_cmd=(compose_run run --rm --no-deps --name "$entrypoint_container")
    if ((${#entry_env_args[@]})); then entrypoint_cmd+=("${entry_env_args[@]}"); fi
    if [[ "$(jq -r '.op' <<< "$step")" == candidate_cli ]]; then
      local cli_file cli_target cli_content
      while IFS=$'\t' read -r cli_target cli_content; do
        [[ "$cli_target" =~ ^/tmp/cov90-[a-z0-9-]+\.json$ ]] || return 1
        cli_file="$work_dir/$(basename "$cli_target")"
        printf '%s' "$cli_content" | base64 --decode > "$cli_file" || return 1
        entrypoint_cmd+=(--volume "$cli_file:$cli_target:ro")
      done < <(jq -r '.files // {} | to_entries[] | [.key,(.value|@base64)] | @tsv' <<< "$step")
    fi
    entrypoint_cmd+=("$service")
    while IFS= read -r arg; do [[ -n "$arg" ]] && entrypoint_cmd+=("$arg"); done < "$args_file"
    set +e
    "${entrypoint_cmd[@]}" > "$output_file" 2> "$work_dir/entrypoint-$sequence.err" &
    run_pid=$!
    timed_out=false
    timeout_deadline=$((SECONDS + entrypoint_timeout))
    while kill -0 "$run_pid" 2>/dev/null; do
      if ((SECONDS >= timeout_deadline)); then
        timed_out=true
        kill -TERM "$run_pid" 2>/dev/null || true
        sleep 1
        kill -0 "$run_pid" 2>/dev/null && kill -KILL "$run_pid" 2>/dev/null || true
        break
      fi
      sleep 1
    done
    if [[ "$timed_out" == true ]]; then
      run_cleanup_command 10 "$work_dir/entrypoint-$sequence-cleanup.raw" docker rm --force "$entrypoint_container" || true
      rc=124; else wait "$run_pid"; rc=$?; fi
    set -e
    last_process_exit_code="$rc"
    last_process_state=exited
    [[ "$timed_out" != true ]] || last_process_state=timeout
    last_process_elapsed=$((SECONDS - timeout_deadline + entrypoint_timeout))
    last_status="$rc"
    # Compose writes container lifecycle notices to stderr even when the
    # command succeeds; only treat stderr as an error when the entrypoint
    # itself returned non-zero.
    if [[ "$timed_out" == true ]]; then
      note_failure 1 "$current_case.entrypoint" "entrypoint did not exit within ${entrypoint_timeout} seconds"
      last_error=
    elif [[ "$rc" -ne 0 ]]; then
      last_error="$(cat "$work_dir/entrypoint-$sequence.err" 2>/dev/null | redact || true)"
    else
      last_error=
    fi
    # Preserve the entrypoint's terminating newline for the explicit version
    # contract; plain command substitution strips trailing newlines.
    last_body="$(cat "$output_file" 2>/dev/null; printf '\001')"
    last_body="${last_body%$'\001'}"
    last_body="$(printf '%s' "$last_body" | redact; printf '\001')"
    last_body="${last_body%$'\001'}"
    last_process_stdout_file="$output_file"
    last_process_stderr_file="$work_dir/entrypoint-$sequence.err"
    last_response_file="$output_file"
    last_headers_file=/dev/null
    last_request_file="$requests_dir/entrypoint-$sequence.txt"
    printf '%s' "$last_body" > "$last_request_file"
    [[ "$rc" -eq 0 ]]
  }

  run_service_control() {
    local step="$1" service action rc container_id= max_seconds=10 state=unknown started_seconds term_sent_at= first_reject_at= process_exit_at=
    local started_precise now_precise elapsed_precise=0 rejected=false probe_rc=0 signal_sent=false poll_count=0
    local probe_status=000 rejection_kind= process_exit_seconds=null process_elapsed=0
    service="$(jq -r '.service // "'"$app_service"'"' <<< "$step")"
    action="$(jq -r '.action // "restart"' <<< "$step")"
    started_seconds=$SECONDS
    case "$action" in
      start)
        if [[ "$service" == "$app_service" ]]; then
          compose_run stop "$service" >> "$work_dir/service-control-$sequence.log" 2>&1 || return 1
          advance_benchmark_clock || return 1
          compose_run up --detach --force-recreate --no-deps "$service" > "$work_dir/service-control-$sequence.log" 2>&1; rc=$?
        else
          compose_run start "$service" > "$work_dir/service-control-$sequence.log" 2>&1; rc=$?
        fi ;;

      stop) compose_run stop "$service" > "$work_dir/service-control-$sequence.log" 2>&1; rc=$? ;;
      restart)
        if [[ "$service" == "$app_service" ]]; then
          compose_run stop "$service" >> "$work_dir/service-control-$sequence.log" 2>&1 || return 1
          advance_benchmark_clock || return 1
          compose_run up --detach --force-recreate --no-deps "$service" > "$work_dir/service-control-$sequence.log" 2>&1; rc=$?
        else
          compose_run restart "$service" > "$work_dir/service-control-$sequence.log" 2>&1; rc=$?
        fi ;;

      SIGTERM|TERM)
        max_seconds="$(jq -r '.max_seconds // 10' <<< "$step")"
        container_id="$(compose_run ps -aq "$service" 2>/dev/null | head -n 1 || true)"
        rc=1
        : > "$work_dir/service-control-$sequence.log"
        # Own-container restart suppression lets us observe the signalled process,
        # without a Compose restart policy replacing it during the measurement.
        if [[ -n "$container_id" ]] && docker update --restart=no "$container_id" >> "$work_dir/service-control-$sequence.log" 2>&1; then
          started_precise="$(jq -n 'now')"
          term_sent_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
          if docker kill --signal TERM "$container_id" >> "$work_dir/service-control-$sequence.log" 2>&1; then
            signal_sent=true
            while :; do
              # A real connection probe is distinct from merely seeing an exited
              # container; any received HTTP status means the request reached a responder.
              set +e
              probe_status="$(curl --silent --connect-timeout 0.2 --max-time 0.2 --output /dev/null --write-out '%{http_code}' "http://127.0.0.1:$port$(jq -r '.health_path // "/healthz"' "$MANIFEST_FILE")" 2>/dev/null)"
              probe_rc=$?
              set -e
              poll_count=$((poll_count+1))
              state="$(docker inspect -f '{{.State.Status}}' "$container_id" 2>/dev/null || printf unknown)"
              now_precise="$(jq -n 'now')"
              elapsed_precise="$(jq -n --argjson now "$now_precise" --argjson started "$started_precise" '$now-$started')"
              # A Docker port forwarder can outlive the application process.
              # Keep its real HTTP probe independent from the first observed exit.
              if [[ "$process_exit_seconds" == null && ( "$state" == exited || "$state" == dead ) ]]; then
                process_exit_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
                process_exit_seconds="$elapsed_precise"
                rc=0
              fi
              if [[ "${probe_status:-000}" == 000 && -z "$first_reject_at" ]] &&
                 jq -n -e --argjson elapsed "$elapsed_precise" --argjson limit "$max_seconds" '$elapsed <= $limit' >/dev/null; then
                # 7: connection failed; 52/56: proxy closed/reset before any HTTP
                # response. Timeout 28 and partial HTTP responses are not refusal.
                case "$probe_rc" in
                  7) rejection_kind=connection_failed ;;
                  52) rejection_kind=empty_reply ;;
                  56) rejection_kind=connection_reset ;;
                esac
                if [[ -n "$rejection_kind" ]]; then
                  first_reject_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
                  rejected=true
                fi
              fi
              [[ "$process_exit_seconds" != null && "$rejected" == true ]] && break
              jq -n -e --argjson elapsed "$elapsed_precise" --argjson limit "$max_seconds" '$elapsed < $limit' >/dev/null || break
              sleep 0.1
            done
          fi
        fi
        # No SIGKILL or stop fallback is permitted in the measured window.
        # The ordinary project cleanup handles a process that outlives it.
        ;;
      *) rc=2; printf '%s\n' "unsupported service action" > "$work_dir/service-control-$sequence.log" ;;
    esac
    last_request_file="$requests_dir/service-control-$sequence.log"
    redact < "$work_dir/service-control-$sequence.log" > "$last_request_file" 2>/dev/null || :
    last_error="$(cat "$work_dir/service-control-$sequence.log" | redact || true)"
    last_body="$last_error"
    last_response_file="$work_dir/service-control-$sequence.log"
    process_state="unknown"
    process_exit_code=0
    if [[ -n "$container_id" ]]; then
      process_state="$(docker inspect -f '{{.State.Status}}' "$container_id" 2>/dev/null || printf unknown)"
      process_exit_code="$(docker inspect -f '{{.State.ExitCode}}' "$container_id" 2>/dev/null || printf 0)"
      [[ "$process_exit_code" =~ ^-?[0-9]+$ ]] || process_exit_code=0
    fi
    last_process_state="$process_state"
    last_process_exit_code="$process_exit_code"
    last_process_elapsed=$((SECONDS - started_seconds))
    if [[ "$action" == SIGTERM || "$action" == TERM ]]; then
      process_elapsed="$(jq -n --argjson exited "$process_exit_seconds" --argjson elapsed "$elapsed_precise" '$exited // $elapsed')"
      last_process_elapsed="$(jq -n --argjson elapsed "$process_elapsed" '$elapsed|ceil')"
      jq -n --arg sent "$term_sent_at" --arg rejected_at "$first_reject_at" --arg exited "$process_exit_at" --arg state "$process_state" --argjson code "$process_exit_code" --argjson elapsed "$process_elapsed" --argjson observed "$elapsed_precise" --argjson exited_seconds "$process_exit_seconds" --argjson sent_ok "$signal_sent" --argjson rejected "$rejected" --argjson probes "$poll_count" --argjson probe_rc "$probe_rc" --arg probe_status "${probe_status:-000}" --arg rejection_kind "$rejection_kind" \
        '{schema:"c311-shutdown-timeline-v1",status:(if $sent_ok then "observed" else "signal_failed" end),sigterm_sent:$sent_ok,sigterm_sent_at:(if $sent=="" then null else $sent end),first_reject_at:(if $rejected_at=="" then null else $rejected_at end),listener_rejected:$rejected,connection_probes:$probes,process_exit_at:(if $exited=="" then null else $exited end),process_state:$state,exit_code:$code,total_seconds:$elapsed,process_exit_seconds:$exited_seconds,observation_seconds:$observed,last_probe:{curl_exit_code:$probe_rc,http_status:$probe_status},rejection_kind:(if $rejection_kind=="" then null else $rejection_kind end),forced_kill:false,in_flight_request_harness:false}' > "$evidence_dir/shutdown-timeline.json"
      last_response_file="$evidence_dir/shutdown-timeline.json"
      last_request_file="$last_response_file"
      last_body="$(cat "$last_response_file")"
      [[ "$signal_sent" != true ]] || last_error=
    elif [[ "$rc" -eq 0 ]]; then
      last_error=
    fi
    # Compose start completion does not imply application/DB initialization.
    # Preserve the same authenticated session; wait before the next observation.
    if [[ "$rc" -eq 0 && "$service" == "$app_service" && ( "$action" == start || "$action" == restart ) ]]; then
      if ! wait_ready; then
        rc=1
        last_error="blocked_by_fixture: controlled application did not become ready"
      fi
    fi
    last_status="$rc"
    [[ "$rc" -eq 0 ]]
  }

  run_startup_variant() {
    local step="$1" service expect env_file output_file rc build_rc build_log key value build_args container_id container_state variant_err variant_log_file run_pid variant_timeout variant_grace timeout_deadline grace_deadline timed_out semantic_running variant_started_seconds running_container_id variant_remove_rc
    local variant_database_override variant_database_target variant_database_target_set=false variant_wait_ok variant_http_addr variant_container_port variant_compose_file variant_config_raw variant_config_error variant_container_name variant_process_started_at
    local -a variant_run_env=()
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
    done < <(jq -r '(.environment // .env // {}) | to_entries[] | [.key,.value|tostring] | @tsv' <<< "$step")
    env_args=()
    for key in BUILD_VERSION HTTP_ADDR APP_BASE_URL APP_PORT POSTGRES_DB POSTGRES_USER POSTGRES_PASSWORD DATABASE_URL LOG_LEVEL HTTP_METRICS HTTP_METRICS_NAME HTTP_METRICS_USERNAME HTTP_METRICS_PASSWORD; do
      [[ -n "${!key+x}" ]] && env_args+=("$key=${!key}")
    done
    while IFS=$'\t' read -r key value; do
      [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
      value="$(expand_runtime_value "$value")" || { last_error="invalid startup variant placeholder"; return 1; }
      env_args+=("$key=$value")
    done < <(jq -r '(.environment // .env // {}) | to_entries[] | [.key,.value|tostring] | @tsv' <<< "$step")
    # Compose run has no --env-file flag. Explicit -e arguments override the
    # already rendered service environment, including deliberately empty values.
    for value in "${env_args[@]}"; do variant_run_env+=(--env "$value"); done
    [[ "$variant_database_target_set" == true ]] && capture_database_target "${variant_database_target:-}" "startup-$sequence" || true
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
        if ! env "${env_args[@]}" docker compose --project-name "$project" --file "$runtime_source_compose_file" config --format json > "$variant_config_raw" 2> "$variant_config_error"; then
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
        python3 "$EVAL_ROOT/runtime/prepare_compose.py" "$variant_config_raw" "$work_dir/startup-variant-$sequence-owned.json" "$project" --fixture "$EVAL_ROOT/runtime/workflow_target.py" || {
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
    # The deployment copy is already resolved JSON, so changing the host
    # environment cannot override its literal container environment values.
    # Apply only this case's expanded inputs after fixture preparation.
    local variant_effective_compose="$work_dir/startup-variant-$sequence-effective-compose.json"
    if ! python3 "$EVAL_ROOT/runtime/prepare_startup_variant.py" "$variant_compose_file" "$variant_effective_compose" "$service" "$env_file"; then
      last_process_state=compose_config_failed
      last_process_exit_code=1
      last_process_elapsed=0
      last_status=1
      last_error="startup variant could not bind explicit container inputs"
      return 1
    fi
    variant_compose_file="$variant_effective_compose"
    build_args=()
    while IFS=$'\t' read -r key value; do
      [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
      value="$(expand_runtime_value "$value")" || { last_error="invalid startup build placeholder"; return 1; }
      build_args+=(--build-arg "$key=$value")
    done < <(jq -r '(.build_args // {}) | to_entries[] | [.key,.value|tostring] | @tsv' <<< "$step")
    if ((${#build_args[@]})); then
      build_log="$work_dir/startup-variant-$sequence-build.log"
      set +e
      env "${env_args[@]}" docker compose --project-name "$project" --file "$variant_compose_file" build "${build_args[@]}" "$service" > "$build_log" 2>&1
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
      env "${env_args[@]}" docker compose --project-name "$project" --file "$variant_compose_file" run --name "$variant_container_name" --no-deps "${variant_run_env[@]}" "$service" > "$output_file" 2> "$work_dir/startup-variant-$sequence.err" &
      run_pid=$!
      set -e
      timed_out=false
      timeout_deadline=$((SECONDS + variant_timeout))
      grace_deadline=$((SECONDS + variant_grace))
      while kill -0 "$run_pid" 2>/dev/null; do
        # A running one-shot container after the short grace period is a
        # semantic rejection: the candidate ignored invalid configuration
        # and started listening.  Capture that state before terminating it.
        running_container_id="$(docker ps \
          --filter "label=com.docker.compose.project=$project" \
          --filter "label=com.docker.compose.service=$service" \
          --format '{{.ID}}' 2>/dev/null | head -n 1 || true)"
        if [[ -n "$running_container_id" ]] && ((SECONDS >= grace_deadline)); then
          semantic_running=true
          container_id="$running_container_id"
          container_state=running
          break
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
        docker rm -f "$container_id" > "$work_dir/startup-variant-$sequence-rm.log" 2>&1 || true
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
        compose_run rm -f -s "$service" > "$work_dir/startup-variant-$sequence-rm.log" 2>&1 || true
        container_id=
        container_state=timeout
        process_exit_code=124
        failure_priority=3
        [[ -n "$first_failure" ]] || first_failure="startup_variant.$sequence"
        [[ -n "$first_failure_reason" ]] || first_failure_reason="startup variant did not exit within ${variant_timeout}s"
      elif [[ "$semantic_running" != true ]]; then
        # Retain the named one-shot until inspection proves the candidate
        # actually started and exited. A Compose CLI failure is not rejection.
        container_id="$(docker inspect -f '{{.Id}}' "$variant_container_name" 2>/dev/null || true)"
        container_state=launch_failed
        process_exit_code="$rc"
        if [[ -n "$container_id" ]]; then
          container_state="$(docker inspect -f '{{.State.Status}}' "$container_id" 2>/dev/null || printf unknown)"
          variant_process_started_at="$(docker inspect -f '{{.State.StartedAt}}' "$container_id" 2>/dev/null || true)"
          process_exit_code="$(docker inspect -f '{{.State.ExitCode}}' "$container_id" 2>/dev/null || printf 1)"
          if [[ -z "$variant_process_started_at" || "$variant_process_started_at" == 0001-* ]]; then
            container_state=launch_failed
          fi
        fi
        if [[ "$container_state" != exited ]]; then
          container_state=launch_failed
          note_failure 3 "startup_variant.$sequence" "Compose did not produce an observed candidate process exit"
        fi
      fi
      docker rm -f "$variant_container_name" > "$work_dir/startup-variant-$sequence-final-rm.log" 2>&1 || true
      last_process_elapsed=$((SECONDS - variant_started_seconds))
      if [[ "$semantic_running" != true && "$container_state" == exited && "$process_exit_code" =~ ^-?[1-9][0-9]*$ ]]; then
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
      if [[ "$service" == "$app_service" ]] && jq -e '
        ((.environment // .env // {}) | has("BENCHMARK_NOW") | not)
      ' <<< "$step" >/dev/null; then
        # rm --stop above completed the old process before this clock reading.
        # Positive port/config variants regenerated from the source Compose
        # otherwise inherit an obsolete benchmark baseline. Dedicated clock
        # overrides (empty, malformed, or intentional rollback) stay exact.
        if ! python3 "$EVAL_ROOT/runtime/compose_clock.py" --project "$project" --file "$variant_compose_file" --app "$app_service" --benchmark-base "$initial_benchmark_now" --started-at-monotonic "$benchmark_clock_origin" --owned-root "$work_dir" --advance-only >> "$evidence_dir/business-clock-observations.jsonl"; then
          last_process_state=fixture_clock_failed
          last_process_exit_code=1
          last_status=1
          last_error="positive startup variant could not advance its owned business clock"
          note_failure 3 fixture.clock "$last_error"
          return 1
        fi
      fi
      set +e
      env "${env_args[@]}" docker compose --project-name "$project" --env-file "$env_file" --file "$variant_compose_file" up --detach --force-recreate --no-deps "$service" > "$output_file" 2>&1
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
        if wait_transport; then
          last_process_listener_open=true
          if [[ "$variant_database_override" == true ]]; then
            variant_wait_ok=true
          else
            wait_readiness && variant_wait_ok=true
          fi
        fi
        if [[ "$variant_wait_ok" == true && "$service" == "$app_service" ]] && jq -e '
          ((.environment // .env // {}) | has("BENCHMARK_NOW") and .BENCHMARK_NOW == "")
        ' <<< "$step" >/dev/null; then
          # This intentional successful variant switches the product to the
          # host clock. Preserve its real persisted high-water on restoration
          # by adopting a new owned baseline, rather than rewinding to the
          # earlier controlled baseline. Dedicated variant overrides stay exact.
          if ! python3 "$EVAL_ROOT/runtime/compose_clock.py" --project "$project" --file "$compose_file" --app "$app_service" --benchmark-base "$initial_benchmark_now" --started-at-monotonic "$benchmark_clock_origin" --owned-root "$work_dir" --adopt-host-clock >> "$evidence_dir/business-clock-observations.jsonl"; then
            note_failure 3 fixture.clock "cannot retain successful host-clock mode transition"
            variant_wait_ok=false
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
    variant_output="$(cat "$output_file" 2>/dev/null || true)"
    variant_logs="$work_dir/startup-variant-$sequence.logs"
    if [[ "$expect" == nonzero ]]; then
      cat "$work_dir/startup-variant-$sequence.err" >> "$variant_logs" 2>/dev/null || :
    else
      compose_run logs --no-color --no-log-prefix "$service" > "$variant_logs" 2>/dev/null || :
    fi
    variant_logs_raw="$(cat "$variant_logs" 2>/dev/null || true)"
    if [[ -n "$variant_logs_raw" ]]; then
      last_body="${variant_output}"$'\n'"${variant_logs_raw}"
    else
      last_body="$variant_output"
    fi
    variant_log_file="$work_dir/startup-variant-$sequence.combined"
    printf '%s\n' "$last_body" > "$variant_log_file"
    last_variant_log_file="$variant_log_file"
    last_variant_log_case="$current_case"
    last_variant_log_service="$service"
    last_response_file="$output_file"
    last_headers_file=/dev/null
    last_request_file="$requests_dir/startup-variant-$sequence.log"
    printf '%s' "$last_body" | redact > "$last_request_file"
    [[ "$rc" -eq 0 ]]
  }

  run_log_scan() {
    local step="$1" service log_file rc variant_source
    service="$(jq -r '.service // "'"$app_service"'"' <<< "$step")"
    log_file="$requests_dir/log-$sequence-$service.log"
    variant_source="$last_variant_log_file"
    # Repeated scans inspect the same one-shot process evidence, never logs
    # from the normal service. The snapshot cannot cross a case or service.
    if [[ -n "$variant_source" && -f "$variant_source" && "${last_variant_log_case:-}" == "$current_case" && "${last_variant_log_service:-}" == "$service" ]]; then
      cp "$variant_source" "$work_dir/logs-$sequence.out"
      : > "$work_dir/logs-$sequence.err"
      rc=0
    else
      set +e
      compose_run logs --no-color --no-log-prefix "$service" > "$work_dir/logs-$sequence.out" 2> "$work_dir/logs-$sequence.err"
      rc=$?
      set -e
    fi
    # Keep raw logs in the temporary work directory for matcher evaluation;
    # only the persisted evidence copy is redacted.
    last_body="$(cat "$work_dir/logs-$sequence.out" 2>/dev/null || true)"
    redact < "$work_dir/logs-$sequence.out" > "$log_file" 2>/dev/null || :
    last_response_file="$work_dir/logs-$sequence.out"
    last_headers_file=/dev/null
    last_request_file="$log_file"
    last_error="$(cat "$work_dir/logs-$sequence.err" 2>/dev/null | redact || true)"
    [[ "$rc" -eq 0 ]]
  }

  run_log_json() {
    run_log_scan "$1"
    # JSON log assertions are evaluated line by line by assert_log_json; the
    # raw redacted log remains the evidence source.
  }

  run_metric_sample() {
    local step="$1" request_obj
    request_obj="$(jq -c '{request:(.request // {method:"GET",path:(.path // "/metrics")}),captures:(.captures // []),assertions:[]}' <<< "$step")"
    http_request "$request_obj" || true
  }

  run_network_inspect() {
    local step="$1"
    sequence=$((sequence+1))
    capture_network_inspection "$(jq -r '.phase // "runtime"' <<< "$step")" || true
    last_response_file="$evidence_dir/network-inspect.json"
    last_headers_file=/dev/null
    last_request_file="$evidence_dir/network-inspect.json"
    last_body="$(cat "$last_response_file" 2>/dev/null || printf '{}')"
    last_error=
    last_status=200
  }

  run_database_target() {
    local step="$1" value target_field
    sequence=$((sequence+1))
    target_field="$(jq -r 'if has("target") then "target" elif has("database_url") then "database_url" else "" end' <<< "$step")"
    if [[ -n "$target_field" ]]; then
      value="$(jq -r --arg field "$target_field" '.[$field] // empty' <<< "$step")"
      value="$(expand_runtime_value "$value")" || { last_error="invalid database target placeholder"; return 1; }
      capture_database_target "$value" "case-$sequence" || true
    else
      capture_database_target "${DATABASE_URL:-}" "case-$sequence" || true
    fi
    last_response_file="$evidence_dir/database-target.json"
    last_headers_file=/dev/null
    last_request_file="$evidence_dir/database-target.json"
    last_body="$(cat "$last_response_file" 2>/dev/null || printf '{}')"
    last_error=
    last_status=200
  }

  assert_status() {
    id="$1"; stage="$2"; expected="$3"; hard="$4"
    if [[ -n "$last_error" ]]; then
      record "$id" ERROR "$stage" "HTTP $expected" "transport error" "$last_error" true; note_failure 3 "$id" "$last_error"
    elif [[ "$last_status" == "$expected" ]]; then
      record "$id" PASS "$stage" "HTTP $expected" "HTTP $last_status" "" true
    else
      record "$id" FAIL "$stage" "HTTP $expected" "HTTP $last_status" "unexpected HTTP status" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "unexpected HTTP status" || note_failure 1 "$id" "unexpected HTTP status"
    fi
  }

  assert_process() {
    id="$1"; stage="$2"; assertion="$3"; hard="$4"
    expected_exit="$(jq -r '.matcher.exit // empty' <<< "$assertion")"
    expected_listener="$(jq -r '.matcher.listener // empty' <<< "$assertion")"
    max_seconds="$(jq -r '.matcher.max_seconds // empty' <<< "$assertion")"
    matched=true
    reason=
    if [[ "${last_process_state:-unknown}" == launch_failed || "${last_process_state:-unknown}" == compose_config_failed || "${last_process_state:-unknown}" == port_mapping_failed || "${last_process_state:-unknown}" == remove_failed ]]; then
      record "$id" ERROR "$stage" "$current_matcher" "state=${last_process_state}" "candidate process was not observed; evaluator launch failed" true
      note_failure 3 "$id" "candidate process was not observed; evaluator launch failed"
      return
    elif [[ "${last_process_state:-unknown}" == build_failed ]]; then
      record "$id" FAIL "$stage" "$current_matcher" "state=build_failed" "candidate image did not build; no configuration rejection was observed" true
      note_failure 2 "$id" "candidate image did not build"
      return
    fi
    if [[ "${last_process_state:-unknown}" == timeout ]]; then
      matched=false; reason="startup variant timed out"
    elif [[ "$expected_exit" == nonzero && ! "${last_process_exit_code:-0}" =~ ^-?[1-9][0-9]*$ ]]; then
      matched=false; reason="process did not exit non-zero"
    elif [[ "$expected_exit" == zero && "${last_process_exit_code:-1}" != 0 ]]; then
      matched=false; reason="process exited non-zero"
    fi
    if [[ "$expected_listener" == closed && "${last_process_state:-unknown}" != exited && "${last_process_state:-unknown}" != dead ]]; then
      matched=false; reason="listener process is still running"
    elif [[ "$expected_listener" == open && "${last_process_listener_open:-false}" != true ]]; then
      matched=false; reason="no HTTP listener response was observed"
    fi
    if [[ -n "$max_seconds" && "${last_process_elapsed:-0}" =~ ^[0-9]+$ ]] && ((last_process_elapsed > max_seconds)); then
      matched=false; reason="process exceeded time limit"
    fi
    if [[ "$matched" == true ]]; then
      record "$id" PASS "$stage" "$current_matcher" "state=${last_process_state:-unknown},exit=${last_process_exit_code:-unknown}" "" true
    else
      record "$id" FAIL "$stage" "$current_matcher" "state=${last_process_state:-unknown},exit=${last_process_exit_code:-unknown}" "$reason" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "$reason" || note_failure 1 "$id" "$reason"
    fi
  }

  assert_status_range() {
    id="$1"; stage="$2"; minimum="$3"; maximum="$4"; hard="$5"
    if [[ -n "$last_error" ]]; then
      allow_unreachable="$(jq -r '.matcher.allow_unreachable // false' <<< "$assertion")"
      if [[ "$allow_unreachable" == true && ( "${last_startup_rejected:-false}" == true || ( "${last_process_state:-unknown}" =~ ^(exited|dead|restarting)$ && "${last_process_exit_code:-0}" =~ ^-?[1-9][0-9]*$ ) ) ]]; then
        record "$id" PASS "$stage" "HTTP $minimum..$maximum or closed listener" "listener closed, exit=${last_process_exit_code}" "unreachable after rejected configuration" true
      else
        record "$id" ERROR "$stage" "HTTP $minimum..$maximum" "transport error" "$last_error" true; note_failure 3 "$id" "$last_error"
      fi
    elif [[ "$last_status" =~ ^[0-9]+$ ]] && ((10#$last_status >= minimum && 10#$last_status <= maximum)); then
      record "$id" PASS "$stage" "HTTP $minimum..$maximum" "HTTP $last_status" "" true
    else
      record "$id" FAIL "$stage" "HTTP $minimum..$maximum" "HTTP $last_status" "HTTP status outside invariant range" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "HTTP status outside invariant range" || note_failure 1 "$id" "HTTP status outside invariant range"
    fi
  }

  assert_json() {
    id="$1"; stage="$2"; predicate="$3"; hard="$4"
    local predicate_bindings="$work_dir/assertion-predicate-$sequence-bindings.json" predicate_response_file="$last_response_file" clock_key clock_fields
    clock_key="$(jq -r '.matcher.clock_relation.fixture_key // empty' <<< "$assertion")"
    if [[ -n "$clock_key" ]]; then
      clock_fields="$(jq -r '.matcher.clock_relation.fields|join(",")' <<< "$assertion")"
      predicate_response_file="$work_dir/business-clock-relation-$sequence.json"
      if ! python3 "$EVAL_ROOT/runtime/business_clock_fixture.py" check --response "$last_response_file" --fixture "$work_dir/save-$clock_key" --fields "$clock_fields" > "$predicate_response_file" 2> "$work_dir/business-clock-relation-$sequence.err"; then
        record "$id" SKIPPED "$stage" "observed deployment business-clock relation" "unavailable" "BLOCKED_BY_FIXTURE: bound runtime clock or valid timestamp observation unavailable" false
        return 0
      fi
      mkdir -p "$evidence_dir/business-clock-fixtures"
      jq -c '{business_clock_fixture}' "$predicate_response_file" > "$evidence_dir/business-clock-fixtures/$sequence-relation.json"
    fi
    printf '%s\n' '{}' > "$predicate_bindings"
    if [[ "$predicate" == *'{{'* ]]; then
      if ! predicate="$(python3 "$EVAL_ROOT/runtime/predicate_adapter.py" --predicate "$predicate" --saved-dir "$work_dir" --generated "$work_dir/generated-predicate-values.json" --bindings-file "$predicate_bindings" 2> "$work_dir/predicate-adapter.err")"; then
        record "$id" SKIPPED "$stage" "required typed observation" "unavailable" "BLOCKED_BY_FIXTURE: predicate saved observation unavailable or unsupported" false
        return 0
      fi
    fi
    if [[ -n "$last_error" ]]; then
      record "$id" ERROR "$stage" "$predicate" "transport error" "$last_error" true; note_failure 3 "$id" "$last_error"
    elif jq -e --slurpfile bindings "$predicate_bindings" "$predicate" "$predicate_response_file" >/dev/null 2>&1; then
      record "$id" PASS "$stage" "$predicate" true "" true
    else
      record "$id" FAIL "$stage" "$predicate" false "JSON predicate failed" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "JSON predicate failed" || note_failure 1 "$id" "JSON predicate failed"
    fi
  }

  assert_evidence_json() {
    local id="$1" stage="$2" predicate="$3" hard="$4"
    if [[ ! -f "$last_response_file" ]] || ! jq -e "$predicate" "$last_response_file" >/dev/null 2>&1; then
      record "$id" FAIL "$stage" "$predicate" "evidence predicate failed" "structured evidence predicate failed" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "structured evidence predicate failed" || note_failure 1 "$id" "structured evidence predicate failed"
    else
      record "$id" PASS "$stage" "$predicate" "evidence predicate satisfied" "" true
    fi
  }


  assert_text() {
    id="$1"; stage="$2"; pattern="$3"; expectation="$4"; pattern_mode="$5"; hard="$6"
    actual="$last_body"
    if [[ -n "$last_error" ]]; then
      record "$id" ERROR "$stage" "$expectation $pattern" "transport error" "$last_error" true; note_failure 3 "$id" "$last_error"
      return
    fi
    contains_pattern=false
    if [[ "$pattern_mode" == literal ]]; then
      [[ "$actual" == *"$pattern"* ]] && contains_pattern=true
    elif jq -n -e --arg actual "$actual" --arg pattern "$pattern" '$actual|test($pattern)' >/dev/null 2>&1; then
      contains_pattern=true
    fi
    if [[ "$expectation" == contains && "$contains_pattern" == true ]] || [[ "$expectation" == absent && "$contains_pattern" == false ]]; then
      record "$id" PASS "$stage" "$expectation $pattern" matched "" true
    else
      record "$id" FAIL "$stage" "$expectation $pattern" "not matched" "text assertion failed" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "text assertion failed" || note_failure 1 "$id" "text assertion failed"
    fi
  }

  assert_saved_json() {
    local id="$1" stage="$2" assertion="$3" hard="$4" source_key source_ref predicate actual
    source_key="$(jq -r '.source.key // empty' <<< "$assertion")"
    source_ref="$(jq -c '.source' <<< "$assertion")"
    predicate="$(jq -r '.matcher.predicate // empty' <<< "$assertion")"
    if [[ -z "$source_key" ]] || ! actual="$(resolve_ref "$source_ref" 2>/dev/null)" || [[ -z "$actual" ]] || ! jq -e 'type' >/dev/null 2>&1 <<< "$actual"; then
      record "$id" FAIL "$stage" "saved JSON value $source_key" "missing or invalid" "saved JSON assertion source is unavailable" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "saved JSON assertion source is unavailable" || note_failure 1 "$id" "saved JSON assertion source is unavailable"
      return
    fi
    if jq -e "$predicate" >/dev/null 2>&1 <<< "$actual"; then
      record "$id" PASS "$stage" "$predicate" "saved JSON predicate satisfied" "" true
    else
      record "$id" FAIL "$stage" "$predicate" "saved JSON predicate failed" "saved JSON predicate failed" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "saved JSON predicate failed" || note_failure 1 "$id" "saved JSON predicate failed"
    fi
  }

  assert_saved_text() {
    local id="$1" stage="$2" assertion="$3" hard="$4" source_key source_ref actual pattern expectation pattern_mode contains_pattern=false
    source_key="$(jq -r '.source.key // empty' <<< "$assertion")"
    source_ref="$(jq -c '.source' <<< "$assertion")"
    pattern="$(jq -r '.matcher.pattern // empty' <<< "$assertion")"
    expectation="$(jq -r '.matcher.expect // "contains"' <<< "$assertion")"
    pattern_mode="$(jq -r '.matcher.pattern_mode // empty' <<< "$assertion")"
    if [[ -z "$source_key" ]] || ! actual="$(resolve_ref "$source_ref" 2>/dev/null)" || ! actual="$(jq -r 'if type=="string" then . else tostring end' <<< "$actual" 2>/dev/null)"; then
      record "$id" FAIL "$stage" "saved value $source_key" "missing" "saved assertion source is unavailable" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "saved assertion source is unavailable" || note_failure 1 "$id" "saved assertion source is unavailable"
      return
    fi
    if [[ "$pattern_mode" == literal ]]; then
      [[ "$actual" == *"$pattern"* ]] && contains_pattern=true
    elif jq -n -e --arg actual "$actual" --arg pattern "$pattern" '$actual|test($pattern)' >/dev/null 2>&1; then
      contains_pattern=true
    fi
    if [[ "$expectation" == contains && "$contains_pattern" == true ]] || [[ "$expectation" == absent && "$contains_pattern" == false ]]; then
      record "$id" PASS "$stage" "$expectation $pattern" "saved value matched" "" true
    else
      record "$id" FAIL "$stage" "$expectation $pattern" "saved value did not match" "saved text assertion failed" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "saved text assertion failed" || note_failure 1 "$id" "saved text assertion failed"
    fi
  }

  assert_log_json() {
    local id="$1" stage="$2" assertion="$3" hard="$4" predicate expectation matched=false line_count=0 invalid_json=false relation=false expected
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
    while IFS= read -r line; do
      [[ -n "$line" ]] || continue
      if ! jq -e . >/dev/null 2>&1 <<< "$line"; then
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
    done < "$last_response_file"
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

  resolve_log_ref() {
    local ref="$1" log_line="$2" source path
    source="$(jq -r '.source // .kind // empty' <<< "$ref")"
    path="$(jq -r '.path // "."' <<< "$ref")"
    [[ "$path" == '$' ]] && path=.
    [[ "$path" == '$.'* ]] && path="${path#\$}"
    case "$source" in
      response)
        jq -c "[($path)] | if length == 1 and .[0] != null then .[0] else empty end" <<< "$log_line"
        ;;
      saved|request|literal)
        resolve_ref "$ref"
        ;;
      *) return 1 ;;
    esac
  }

  log_relation_matches() {
    local assertion="$1" log_line="$2" left_ref right_ref operator left right
    left_ref="$(jq -c '.matcher.left' <<< "$assertion")"
    right_ref="$(jq -c '.matcher.right' <<< "$assertion")"
    operator="$(jq -r '.matcher.operator' <<< "$assertion")"
    left="$(resolve_log_ref "$left_ref" "$log_line" 2>/dev/null)" || return 1
    right="$(resolve_log_ref "$right_ref" "$log_line" 2>/dev/null)" || return 1
    [[ -n "$left" && -n "$right" ]] || return 1
    case "$operator" in
      equal) jq -n -e --argjson left "$left" --argjson right "$right" '$left == $right' >/dev/null 2>&1 ;;
      not_equal) jq -n -e --argjson left "$left" --argjson right "$right" '$left != $right' >/dev/null 2>&1 ;;
      greater_than) jq -n -e --argjson left "$left" --argjson right "$right" '$left > $right' >/dev/null 2>&1 ;;
      greater_or_equal) jq -n -e --argjson left "$left" --argjson right "$right" '$left >= $right' >/dev/null 2>&1 ;;
      contains) jq -n -e --argjson left "$left" --argjson right "$right" '$left | contains($right)' >/dev/null 2>&1 ;;
      same_set) jq -n -e --argjson left "$left" --argjson right "$right" '($left|sort) == ($right|sort)' >/dev/null 2>&1 ;;
      *) return 1 ;;
    esac
  }

  metric_labels_constrained() {
    local metrics="$1" matcher="$2" wanted="$3" line metric_name labels_text labels_body pair key value allowed pattern max_labels seen saw=false valid=true
    max_labels="$(jq -r '.max_label_count' <<< "$matcher")"
    while IFS= read -r line; do
      [[ "$line" =~ ^[[:space:]]*# ]] && continue
      [[ "$line" =~ ^[[:space:]]*([A-Za-z_:][A-Za-z0-9_:]*)(\{[^}]*\})?[[:space:]]+([-+]?[0-9]+([.][0-9]+)?([eE][-+]?[0-9]+)?) ]] || continue
      metric_name="${BASH_REMATCH[1]}"
      [[ "$metric_name" == "$wanted" ]] || continue
      saw=true
      labels_text="${BASH_REMATCH[2]-}"
      [[ -n "$labels_text" ]] || { valid=false; break; }
      labels_body="${labels_text#\{}"
      labels_body="${labels_body%\}}"
      IFS=',' read -r -a metric_pairs <<< "$labels_body"
      ((${#metric_pairs[@]} <= max_labels)) || { valid=false; break; }
      seen=$'\n'
      for pair in "${metric_pairs[@]}"; do
        [[ "$pair" =~ ^([A-Za-z_][A-Za-z0-9_]*)=\"(.*)\"$ ]] || { valid=false; break 2; }
        key="${BASH_REMATCH[1]}"
        value="${BASH_REMATCH[2]}"
        jq -e --arg key "$key" '.allowed_label_names|index($key)!=null' <<< "$matcher" >/dev/null 2>&1 || { valid=false; break 2; }
        [[ "$seen" != *$'\n'"$key"$'\n'* ]] || { valid=false; break 2; }
        seen+="$key"$'\n'
        pattern="$(jq -r --arg key "$key" '.label_value_patterns[$key] // empty' <<< "$matcher")"
        if [[ -n "$pattern" ]] && ! jq -n -e --arg value "$value" --arg pattern "$pattern" '$value|test($pattern)' >/dev/null 2>&1; then
          valid=false
          break 2
        fi
      done
      while IFS= read -r key; do
        [[ "$seen" == *$'\n'"$key"$'\n'* ]] || { valid=false; break 2; }
      done < <(jq -r '.required_label_names[]?' <<< "$matcher")
    done <<< "$metrics"
    [[ "$saw" == true && "$valid" == true ]]
  }

  assert_metric() {
    local id="$1" stage="$2" assertion="$3" hard="$4" name labels expected_value actual_value matcher comparison matched=false
    matcher="$(jq -c '.matcher // {}' <<< "$assertion")"
    name="$(jq -r '.matcher.metric_name // .matcher.name // empty' <<< "$assertion")"
    comparison="$(jq -r '.matcher.comparison // "present"' <<< "$assertion")"
    if [[ -n "$last_error" ]]; then
      record "$id" ERROR "$stage" "$matcher" "transport error" "$last_error" true
      note_failure 3 "$id" "$last_error"
      return
    fi
    if [[ "$comparison" == labels_constrained ]]; then
      if metric_labels_constrained "$last_body" "$matcher" "$name"; then
        record "$id" PASS "$stage" "$matcher" "$name labels constrained" "" true
      else
        record "$id" FAIL "$stage" "$matcher" "$name labels violate policy" "metric label policy failed" true
        [[ "$hard" == true ]] && note_failure 2 "$id" "metric label policy failed" || note_failure 1 "$id" "metric label policy failed"
      fi
      return
    fi
    labels="$(jq -c '.matcher.labels // {}' <<< "$assertion")"
    actual_value="$(extract_metric_value "$last_body" "$name" "$labels" 2>/dev/null || true)"
    expected_value="$(jq -r '.matcher.expected // .matcher.value // empty' <<< "$assertion")"
    if [[ -n "$actual_value" ]]; then
      case "$comparison" in
        present) matched=true ;;
        equal) [[ "$actual_value" == "$expected_value" ]] && matched=true ;;
        greater_than) awk -v a="$actual_value" -v b="$expected_value" 'BEGIN{exit !(a>b)}' && matched=true || true ;;
        greater_or_equal) awk -v a="$actual_value" -v b="$expected_value" 'BEGIN{exit !(a>=b)}' && matched=true || true ;;
        nonnegative) awk -v a="$actual_value" 'BEGIN{exit !(a>=0)}' && matched=true || true ;;
        *) matched=false ;;
      esac
    fi
    if [[ "$matched" == true ]]; then
      record "$id" PASS "$stage" "$matcher" "$name=$actual_value" "" true
    else
      record "$id" FAIL "$stage" "$matcher" "${name:-missing}=${actual_value:-missing}" "metric assertion failed" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "metric assertion failed" || note_failure 1 "$id" "metric assertion failed"
    fi
  }

  assert_normalized() {
    id="$1"; stage="$2"; assertion="$3"; hard="$4"
    if [[ -n "$last_error" ]]; then
      record "$id" ERROR "$stage" "$current_matcher" "transport error" "$last_error" true
      note_failure 3 "$id" "$last_error"
      return
    fi
    left_available=true
    right_available=true
    left="$(resolve_ref "$(jq -c '.matcher.left' <<< "$assertion")" 2>/dev/null)" || left_available=false
    right="$(resolve_ref "$(jq -c '.matcher.right' <<< "$assertion")" 2>/dev/null)" || right_available=false
    if [[ "$left_available" != true || "$right_available" != true || -z "$left" || -z "$right" ]]; then
      record "$id" FAIL "$stage" "$current_matcher" "unresolved normalized operand" "normalized operand unavailable" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "normalized operand unavailable" || note_failure 1 "$id" "normalized operand unavailable"
      return
    fi
    filter='.'
    while IFS= read -r path; do
      [[ -n "$path" ]] || continue
      filter="$filter | del($path)"
    done < <(jq -r '.matcher.normalize.ignore_paths[]? // empty' <<< "$assertion")
    while IFS= read -r path; do
      [[ -n "$path" ]] || continue
      filter="$filter | ($path |= if type == \"array\" then sort_by(tostring) else . end)"
    done < <(jq -r '.matcher.normalize.sort_arrays[]? // empty' <<< "$assertion")
    if [[ "$(jq -r '.matcher.normalize.trim_strings // false' <<< "$assertion")" == true ]]; then
      filter="$filter | walk(if type == \"string\" then gsub(\"^[[:space:]]+|[[:space:]]+$\"; \"\") else . end)"
    fi
    if ! left_norm="$(jq -c "$filter" <<< "$left" 2>/dev/null)" || ! right_norm="$(jq -c "$filter" <<< "$right" 2>/dev/null)"; then
      record "$id" ERROR "$stage" "$current_matcher" "invalid normalization" "normalization filter is invalid" true
      note_failure 4 "$id" "normalization filter is invalid"
      return
    fi
    comparison="$(jq -r '.matcher.comparison' <<< "$assertion")"
    matched=false
    if [[ "$comparison" == subset ]]; then
      jq -n -e --argjson left "$left_norm" --argjson right "$right_norm" '$left | contains($right)' >/dev/null 2>&1 && matched=true
    else
      jq -n -e --argjson left "$left_norm" --argjson right "$right_norm" '$left == $right' >/dev/null 2>&1 && matched=true
    fi
    if [[ "$matched" == true ]]; then
      record "$id" PASS "$stage" "$right_norm" "$left_norm" "" true
    else
      record "$id" FAIL "$stage" "$right_norm" "$left_norm" "normalized comparison failed" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "normalized comparison failed" || note_failure 1 "$id" "normalized comparison failed"
    fi
  }

  resolve_json_reference() {
    local reference_filter
    reference_filter="$(cat "$EVAL_ROOT/runtime/json_reference.jq")" || return 1
    jq -c "${reference_filter//EXPR/($path)}" "$@"
  }

  resolve_ref() {
    ref="$1"
    source="$(jq -r '.kind // .source // empty' <<< "$ref")"
    path="$(jq -r '.path // "."' <<< "$ref")"
    [[ "$path" == '$' ]] && path=.
    if [[ "$path" == '$.'* ]]; then path="$(printf '%s' "$path" | sed 's/^\\$//')"; fi
    case "$source" in
      response) resolve_json_reference "$last_response_file" ;;
      saved)
        save_file="$work_dir/save-$(jq -r '.key' <<< "$ref")"
        [[ -f "$save_file" ]] || return 1
        saved_value="$(cat "$save_file")"
        if jq -c . >/dev/null 2>&1 <<< "$saved_value"; then
          resolve_json_reference <<< "$saved_value"
        elif [[ "$path" == "." ]]; then
          jq -Rn --arg value "$saved_value" '$value'
        else
          return 1
        fi
        ;;
      request)
        request_body="$last_request_body_json"
        [[ -n "$request_body" ]] || request_body=null
        resolve_json_reference <<< "$request_body"
        ;;
      literal) jq -c --arg origin "$APP_BASE_URL" '.value | walk(if type=="string" then split("{{generated.app_base_url}}")|join($origin) else . end)' <<< "$ref" ;;
      *) return 1 ;;
    esac
  }

  assert_relational() {
    id="$1"; stage="$2"; assertion="$3"; hard="$4"
    left_available=true
    right_available=true
    left="$(resolve_ref "$(jq -c '.matcher.left' <<< "$assertion")" 2>/dev/null)" || left_available=false
    right="$(resolve_ref "$(jq -c '.matcher.right' <<< "$assertion")" 2>/dev/null)" || right_available=false
    operator="$(jq -r '.matcher.operator' <<< "$assertion")"
    matched=false
    if [[ -n "$last_error" ]]; then
      record "$id" ERROR "$stage" "$operator" "transport error" "$last_error" true
      note_failure 3 "$id" "$last_error"
      return
    fi
    if [[ "$left_available" != true || "$right_available" != true || -z "$left" || -z "$right" ]]; then
      record "$id" FAIL "$stage" "$operator" "unresolved relation" "relation operand unavailable" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "relation operand unavailable" || note_failure 1 "$id" "relation operand unavailable"
      return
    fi
    case "$operator" in
      equal) jq -n -e --argjson left "$left" --argjson right "$right" '$left == $right' >/dev/null 2>&1 && matched=true ;;
      not_equal) jq -n -e --argjson left "$left" --argjson right "$right" '$left != $right' >/dev/null 2>&1 && matched=true ;;
      greater_than) jq -n -e --argjson left "$left" --argjson right "$right" '$left > $right' >/dev/null 2>&1 && matched=true ;;
      greater_or_equal) jq -n -e --argjson left "$left" --argjson right "$right" '$left >= $right' >/dev/null 2>&1 && matched=true ;;
      contains) jq -n -e --argjson left "$left" --argjson right "$right" '$left | contains($right)' >/dev/null 2>&1 && matched=true ;;
      same_set) jq -n -e --argjson left "$left" --argjson right "$right" '($left|sort) == ($right|sort)' >/dev/null 2>&1 && matched=true ;;
      *) record "$id" ERROR "$stage" "$operator" "$operator" "unsupported relational operator" true; note_failure 5 "$id" "unsupported relational operator"; return ;;
    esac
    if [[ "$matched" == true ]]; then
      record "$id" PASS "$stage" "$operator" "relation satisfied" "" true
    else
      record "$id" FAIL "$stage" "$operator" "relation violated" "relational comparison failed" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "relational comparison failed" || note_failure 1 "$id" "relational comparison failed"
    fi
  }

  resolve_candidate_path() {
    local relative="$1" target probe resolved
    [[ -n "$relative" && "$relative" != /* ]] || return 1
    target="$candidate_physical/$relative"
    probe="$target"
    while [[ ! -e "$probe" && ! -L "$probe" && "$probe" != "$candidate_physical" ]]; do
      probe="$(dirname "$probe")"
    done
    resolved="$(realpath "$probe" 2>/dev/null)" || return 1
    case "$resolved" in
      "$candidate_physical"|"$candidate_physical"/*) ;;
      *) return 1 ;;
    esac
    if [[ -e "$target" || -L "$target" ]]; then
      resolved="$(realpath "$target" 2>/dev/null)" || return 1
      case "$resolved" in
        "$candidate_physical"|"$candidate_physical"/*) ;;
        *) return 1 ;;
      esac
    fi
    printf '%s' "$target"
  }

  assert_static() {
    id="$1"; stage="$2"; assertion="$3"; hard="$4"
    source_kind="$(jq -r '.source.kind' <<< "$assertion")"
    source_path="$(jq -r '.source.path // empty' <<< "$assertion")"
    type="$(jq -r '.type' <<< "$assertion")"
    static_evidence="$requests_dir/static-$sequence.json"
    matched=false
    actual=missing
    static_reason=
    if [[ "$source_kind" == compose_config_json ]]; then
      last_static_target="$work_dir/compose-config.raw"
      if [[ "$generated_compose" == true ]]; then
        actual="generated Compose"
        static_reason="candidate Compose file is missing; evaluator-generated Compose cannot satisfy a deployment artifact assertion"
      fi
    elif [[ "$source_kind" == runtime_services_json ]]; then
      last_static_target="$work_dir/runtime-services-$sequence.json"
      if ! compose_run ps --format json > "$work_dir/runtime-services-$sequence.raw" 2>/dev/null || ! jq -s --arg project "$project" --argjson fixture_owned "$(jq '.services["cov90-workflow-target"].labels["io.srs-bench.evaluator-fixture"]=="workflow-observer"' "$compose_file")" '
        (if length==1 and (.[0]|type)=="array" then .[0] else . end) |
        def owns_fixture:
          if (.Labels|type)=="object" then
            .Labels["io.srs-bench.evaluator-fixture"]=="workflow-observer" and .Labels["io.srs-bench.evaluator-project"]==$project
          elif (.Labels|type)=="string" then
            (.Labels|split(",")) as $labels |
            ($labels|index("io.srs-bench.evaluator-fixture=workflow-observer"))!=null and
            ($labels|index("io.srs-bench.evaluator-project="+$project))!=null
          else false end;
        map(select(($fixture_owned and .Service=="cov90-workflow-target" and owns_fixture)|not))
      ' "$work_dir/runtime-services-$sequence.raw" > "$last_static_target"; then
        static_reason="running service inventory could not be observed"
      fi
    elif [[ "$source_kind" == runtime_image_json ]]; then
      last_static_target="$work_dir/runtime-image-$sequence.json"
      image_container="$(compose_run ps -q "$app_service" 2>/dev/null | head -n 1 || true)"
      # Only retain measured image/state fields, not evaluator-injected credentials.
      if [[ -z "$image_container" ]] || ! docker inspect "$image_container" 2>/dev/null | jq 'map({Image,State})' > "$last_static_target"; then
        static_reason="the running application image could not be observed"
      fi
    elif [[ "$source_kind" == candidate_delivery_notes_json ]]; then
      if ! last_static_target="$(resolve_candidate_path "$source_path")"; then
        static_reason="candidate path resolves outside candidate root or cannot be resolved safely"
      else
        notes_input="$last_static_target"
        last_static_target="$work_dir/delivery-notes-$sequence.json"
        ruby -rjson -ryaml - "$notes_input" > "$last_static_target" <<'RUBY'
begin
  text = File.binread(ARGV.fetch(0)).force_encoding("UTF-8")
  raise "invalid UTF-8" unless text.valid_encoding?
  blocks = text.scan(/^[ \t]*```yaml[ \t]*\r?\n(.*?)^[ \t]*```[ \t]*\r?$/m).flatten
  result = {yaml_block_count: blocks.length, parse_ok: false, document: nil}
  if blocks.length == 1
    begin
      pending = [YAML.parse_stream(blocks.first)]
      until pending.empty?
        node = pending.pop
        raise ArgumentError, "object tags are not allowed" if node.respond_to?(:tag) && node.tag.to_s.include?("ruby")
        pending.concat(node.children || []) if node.respond_to?(:children)
      end
      parsed = YAML.safe_load(blocks.first, permitted_classes: [], permitted_symbols: [], aliases: false)
      result[:parse_ok] = parsed.is_a?(Hash)
      result[:document] = parsed if result[:parse_ok]
    rescue Psych::Exception, ArgumentError
    end
  end
  puts JSON.generate(result)
rescue StandardError
  puts JSON.generate(yaml_block_count: 0, parse_ok: false, document: nil)
end
RUBY
      fi
    elif ! last_static_target="$(resolve_candidate_path "$source_path")"; then
      static_reason="candidate path resolves outside candidate root or cannot be resolved safely"
    fi
    if [[ -z "$static_reason" ]]; then
      case "$type" in
        path)
          path_type="$(jq -r '.matcher.path_type' <<< "$assertion")"
          non_empty="$(jq -r '.matcher.non_empty // false' <<< "$assertion")"
          if [[ "$path_type" == file && -f "$last_static_target" ]]; then
            matched=true; actual=file
            [[ "$non_empty" != true || -s "$last_static_target" ]] || { matched=false; actual="empty file"; }
          elif [[ "$path_type" == directory && -d "$last_static_target" ]]; then
            matched=true; actual=directory
            if [[ "$non_empty" == true ]] && ! find "$last_static_target" -mindepth 1 -maxdepth 1 -print -quit 2>/dev/null | head -n1 | awk 'NF{found=1} END{exit !found}'; then matched=false; actual="empty directory"; fi
          fi
          expected="$path_type$( [[ "$non_empty" == true ]] && printf ', non-empty' || true)"
          ;;
        text)
          pattern="$(jq -r '.matcher.pattern' <<< "$assertion")"
          pattern_mode="$(jq -r '.matcher.pattern_mode' <<< "$assertion")"
          expectation="$(jq -r '.matcher.expect // "contains"' <<< "$assertion")"
          expected="$expectation $pattern_mode pattern"
          if [[ -f "$last_static_target" ]]; then
            if [[ "$pattern_mode" == literal ]]; then
              if jq -Rs -e --arg pattern "$pattern" 'contains($pattern)' "$last_static_target" >/dev/null 2>&1; then contains_pattern=true; else contains_pattern=false; fi
            else
              if jq -Rs -e --arg pattern "$pattern" 'test($pattern)' "$last_static_target" >/dev/null 2>&1; then contains_pattern=true; else contains_pattern=false; fi
            fi
            if [[ "$expectation" == contains && "$contains_pattern" == true ]] || [[ "$expectation" == absent && "$contains_pattern" == false ]]; then matched=true; fi
            actual="literal pattern evaluated"
          fi
          ;;
        json)
          predicate="$(jq -r '.matcher.predicate' <<< "$assertion")"
          expected="$predicate"
          if [[ "$(jq -r '.source.parser // empty' <<< "$assertion")" == fenced_yaml ]]; then
            yaml_json="$work_dir/delivery-notes-parsed.json"
            if ruby "$EVAL_ROOT/runtime/parse_delivery_notes.rb" "$last_static_target" > "$yaml_json" && jq -e "$predicate" "$yaml_json" >/dev/null 2>&1; then matched=true; actual="fenced YAML predicate satisfied"; else actual="fenced YAML predicate failed"; fi
          elif [[ -f "$last_static_target" ]] && jq -e "$predicate" "$last_static_target" >/dev/null 2>&1; then matched=true; actual="predicate satisfied"; else actual="predicate failed"; fi
          ;;
        *) record "$id" ERROR "$stage" "path, text, or json" "$type" "unsupported static assertion type" true; note_failure 5 "$id" "unsupported static assertion type"; return ;;
      esac
    else
      expected="$type source"
    fi
    [[ "$matched" == true ]] || { [[ -n "$static_reason" ]] || static_reason="static assertion failed"; }
    jq -n --arg assertion_id "$id" --arg source_kind "$source_kind" --arg path "$source_path" --arg type "$type" --arg result "$actual" --arg reason "$static_reason" \
      '{assertion_id:$assertion_id,source_kind:$source_kind,path:(if $path=="" then null else $path end),check:$type,result:$result,reason:(if $reason=="" then null else $reason end)}' > "$static_evidence"
    last_request_file="$static_evidence"
    if [[ "$matched" == true ]]; then
      record "$id" PASS "$stage" "$expected" "$actual" "" true
    else
      record "$id" FAIL "$stage" "$expected" "$actual" "$static_reason" true
      [[ "$hard" == true ]] && note_failure 2 "$id" "$static_reason" || note_failure 1 "$id" "$static_reason"
    fi
  }

  assert_one() {
    assertion="$1"
    stage="$2"
    current_contract="$(jq -r '.contract' <<< "$assertion")"
    current_matcher="$(jq -c '.matcher // {}' <<< "$assertion")"
    current_branch=
    id2="$(jq -r '.id' <<< "$assertion")"
    hard="$(jq -r '.hard // false' <<< "$assertion")"
    current_assertion_context="$id2"
    current_failure_category="$(jq -r '.failure_category // empty' <<< "$assertion")"
    if [[ -n "$current_failure_category" ]] && jq -e --arg category "$current_failure_category" '.hard_failure_categories | index($category) != null' "$POLICY_FILE" >/dev/null 2>&1; then
      hard=true
    fi
    current_effective_hard="$hard"
    type="$(jq -r '.type // empty' <<< "$assertion")"
    assertion_source_kind="$(jq -r '.source.kind // empty' <<< "$assertion")"
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$current_case" == cov90-data-docs-* && "$type" == json && "$last_status" == 200 ]] && [[ "$(printf '%s' "$last_body" | ruby "$EVAL_ROOT/runtime/docs-observation.rb" "$last_status")" == blocked_by_observation ]]; then
      record "$id2" SKIPPED "$stage" "supported documentation observation adapter" "alternative legal format" "BLOCKED_BY_OBSERVATION: unsupported documentation format" false
      return 0
    fi
    if [[ "$assertion_source_kind" == process_stderr ]]; then
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_response_file="${last_process_stderr_file:-/dev/null}"
      last_body="$(cat "$last_response_file")"
    elif [[ "$assertion_source_kind" == process_stdout ]]; then
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_error=
      last_response_file="${last_process_stdout_file:-/dev/null}"
      last_body="$(cat "$last_response_file")"
    fi
    if [[ "$current_operation" == log_json ]]; then
      assert_log_json "$id2" "$stage" "$assertion" "$hard"
    elif [[ "$current_operation" == metric_sample && "$type" == metric ]]; then
      assert_metric "$id2" "$stage" "$assertion" "$hard"
    elif [[ "$type" == process ]]; then
      assert_process "$id2" "$stage" "$assertion" "$hard"
    elif [[ "$assertion_source_kind" == network_inspect_json || "$assertion_source_kind" == database_target ]]; then
      assert_evidence_json "$id2" "$stage" "$(jq -r '.matcher.predicate // "true"' <<< "$assertion")" "$hard"
    elif [[ "$assertion_source_kind" == build_provenance ]]; then
      last_response_file="$evidence_dir/build-provenance.json"
      last_request_file="$evidence_dir/build-provenance.json"
      last_body="$(cat "$last_response_file" 2>/dev/null || printf '{}')"
      last_error=
      assert_evidence_json "$id2" "$stage" "$(jq -r '.matcher.predicate // "true"' <<< "$assertion")" "$hard"
    elif [[ "$assertion_source_kind" == candidate_path || "$assertion_source_kind" == candidate_file_text || "$assertion_source_kind" == candidate_file_json || "$assertion_source_kind" == compose_config_json || "$assertion_source_kind" == runtime_image_json || "$assertion_source_kind" == runtime_services_json || "$assertion_source_kind" == candidate_delivery_notes_json ]]; then
      assert_static "$id2" "$stage" "$assertion" "$hard"
    elif [[ "$assertion_source_kind" == saved && "$type" == json && ( "$current_contract" == exact || "$current_contract" == invariant ) && "$(jq -r '.matcher.predicate // empty' <<< "$assertion")" != "" ]]; then
      assert_saved_json "$id2" "$stage" "$assertion" "$hard"
    elif [[ "$assertion_source_kind" == saved && "$type" == text && ( "$current_contract" == exact || "$current_contract" == invariant ) && "$(jq -r '.matcher.pattern // empty' <<< "$assertion")" != "" ]]; then
      assert_saved_text "$id2" "$stage" "$assertion" "$hard"
    elif [[ "$current_contract" == exact && "$(jq -r '.matcher.status // empty' <<< "$assertion")" != "" ]]; then
      assert_status "$id2" "$stage" "$(jq -r '.matcher.status|tostring' <<< "$assertion")" "$hard"
    elif [[ "$current_contract" == invariant && "$(jq -r '.matcher.status_range.min // empty' <<< "$assertion")" != "" ]]; then
      assert_status_range "$id2" "$stage" "$(jq -r '.matcher.status_range.min' <<< "$assertion")" "$(jq -r '.matcher.status_range.max' <<< "$assertion")" "$hard"
    elif [[ "$current_contract" == exact && "$(jq -r '.matcher.predicate // empty' <<< "$assertion")" != "" ]]; then
      assert_json "$id2" "$stage" "$(jq -r '.matcher.predicate' <<< "$assertion")" "$hard"
    elif [[ "$current_contract" == exact && "$(jq -r '.matcher.pattern // empty' <<< "$assertion")" != "" ]]; then
      assert_text "$id2" "$stage" "$(jq -r '.matcher.pattern' <<< "$assertion")" "$(jq -r '.matcher.expect // "contains"' <<< "$assertion")" "$(jq -r '.matcher.pattern_mode' <<< "$assertion")" "$hard"
    elif [[ "$current_contract" == invariant && "$(jq -r '.matcher.predicate // empty' <<< "$assertion")" != "" ]]; then
      assert_json "$id2" "$stage" "$(jq -r '.matcher.predicate' <<< "$assertion")" "$hard"
    elif [[ "$current_contract" == invariant && "$(jq -r '.matcher.pattern // empty' <<< "$assertion")" != "" ]]; then
      assert_text "$id2" "$stage" "$(jq -r '.matcher.pattern' <<< "$assertion")" "$(jq -r '.matcher.expect // "contains"' <<< "$assertion")" "$(jq -r '.matcher.pattern_mode' <<< "$assertion")" "$hard"
    elif [[ "$current_contract" == alternative ]]; then
      options="$(jq -c '.matcher.allowed_statuses // .matcher.allowed // []' <<< "$assertion")"
      if [[ -n "$last_error" ]]; then
        record "$id2" ERROR "$stage" "$options" "transport error" "$last_error" true; note_failure 3 "$id2" "$last_error"
      else
        branch=0; matched=false
        while IFS= read -r option; do
          if jq -e 'type == "number" or type == "string"' <<< "$option" >/dev/null 2>&1 && [[ "$type" == status ]]; then
            [[ "$last_status" == "$(jq -r 'tostring' <<< "$option")" ]] && matched=true
          elif jq -e 'has("status")' <<< "$option" >/dev/null 2>&1; then
            [[ "$last_status" == "$(jq -r '.status|tostring' <<< "$option")" ]] && matched=true
          elif jq -e 'has("array_path")' <<< "$option" >/dev/null 2>&1; then
            jq -e --argjson option "$option" '
              getpath($option.array_path) as $items |
              ($items|type) == "array" and
              any($items[];
                . as $item |
                ($item|type) == "object" and
                ($item|contains($option.contains_object)) and
                ([ $option.required_non_empty[] as $required_path |
                   ($item|getpath($required_path)) as $value |
                   $value != null and
                   (if (($value|type) == "string" or ($value|type) == "array" or ($value|type) == "object") then ($value|length) > 0 else true end)
                 ] | all)
              )
            ' "$last_response_file" >/dev/null 2>&1 && matched=true
          elif jq -e 'has("pattern")' <<< "$option" >/dev/null 2>&1; then
            pattern="$(jq -r '.pattern' <<< "$option")"; expect="$(jq -r '.expect // "contains"' <<< "$option")"
            { [[ "$expect" == contains && "$last_body" =~ $pattern ]] || [[ "$expect" == absent && ! "$last_body" =~ $pattern ]]; } && matched=true
          elif jq -e 'has("value")' <<< "$option" >/dev/null 2>&1; then
            jq -e --argjson expected "$(jq -c '.value' <<< "$option")" '. == $expected' "$last_response_file" >/dev/null 2>&1 && matched=true
          fi
          [[ "$matched" == true ]] && { current_branch="$branch"; break; }
          branch=$((branch+1))
        done < <(jq -c '.[]' <<< "$options")
        if [[ "$matched" == true ]]; then record "$id2" PASS "$stage" "$options" "branch $current_branch" "" true; else record "$id2" FAIL "$stage" "$options" "no branch matched" "alternative assertion failed" true; [[ "$hard" == true ]] && note_failure 2 "$id2" "alternative assertion failed" || note_failure 1 "$id2" "alternative assertion failed"; fi
      fi
    elif [[ "$current_contract" == normalized ]]; then
      assert_normalized "$id2" "$stage" "$assertion" "$hard"
    elif [[ "$current_contract" == relational ]]; then
      assert_relational "$id2" "$stage" "$assertion" "$hard"
    else
      record "$id2" ERROR "$stage" "v2 matcher" "$type" "unsupported or incomplete v2 matcher" true
      note_failure 5 "$id2" "unsupported or incomplete v2 matcher"
    fi
  }

  restart_service() {
    export CANDIDATE_ROOT="$candidate" APP_PORT="$port"
    compose_run stop "$app_service" 2>&1 | redact >> "$evidence_dir/build.log" || { note_failure 3 service.restart.stop "application stop failed"; return 1; }
    advance_benchmark_clock || return 1
    compose_run up --detach --force-recreate --no-deps "$app_service" 2>&1 | redact >> "$evidence_dir/build.log" || { note_failure 3 service.restart "application restart failed"; return; }
    capture_network_inspection restart || true
    wait_ready || note_failure 3 service.restart.ready "app not reachable after restart"
    capture_network_inspection restart || true
  }

  ensure_app_ready() {
    local container_id state recovery_log rc
    container_id="$(compose_run ps -aq "$app_service" 2>/dev/null | head -n 1 || true)"
    state=missing
    if [[ -n "$container_id" ]]; then
      state="$(docker inspect -f '{{.State.Status}}' "$container_id" 2>/dev/null || printf unknown)"
    fi
    if [[ "$state" == running ]]; then
      wait_ready || {
        note_failure 3 service.recovery.ready "application was running but did not become ready before the next case"
        return 1
      }
      return 0
    fi
    recovery_log="$work_dir/application-recovery-$sequence.log"
    set +e
    compose_run stop "$app_service" > "$recovery_log" 2>&1 || { note_failure 3 service.recovery.stop "application stop failed before recovery"; return 1; }
    advance_benchmark_clock || return 1
    compose_run up --detach --force-recreate --no-deps "$app_service" > "$recovery_log" 2>&1
    rc=$?
    set -e
    redact < "$recovery_log" >> "$evidence_dir/build.log" 2>/dev/null || true
    if [[ "$rc" -ne 0 ]]; then
      note_failure 3 service.recovery "application recovery failed after a previous case"
      return 1
    fi
    if ! wait_ready; then
      note_failure 3 service.recovery.ready "application did not become ready after a previous case"
      return 1
    fi
    return 0
  }

  run_hash() {
    [[ "$role" == ref ]] || return 0
    sequence=$((sequence+1))
    last_request_file="$requests_dir/hash-$sequence.txt"
    hash_assertion="$(jq -c '.assertions[0] // empty' <<< "$1")"
    hash_id="$(jq -r '.id // "reference-hash.provenance"' <<< "$hash_assertion")"
    current_contract="$(jq -r '.contract // "exact"' <<< "$hash_assertion")"
    current_matcher="$(jq -c '.matcher // {provenance_only:true}' <<< "$hash_assertion")"
    current_branch=
    hash_file="$EVAL_ROOT/$(jq -r '.hash_file // "reference-slice.sha256"' <<< "$1")"
    [[ -f "$hash_file" ]] || { record "$hash_id" ERROR artifact present missing "hash manifest missing" true; note_failure 4 "$hash_id" "hash manifest missing"; return; }
    hash_failed=false
    hash_actual=
    while read -r expected hash_target; do
      [[ -n "$hash_target" ]] || continue
      if [[ ! -f "$candidate/$hash_target" ]]; then
        hash_failed=true
        hash_actual="$hash_actual missing:$hash_target"
      else
        if command -v sha256sum >/dev/null 2>&1; then actual="$(sha256sum "$candidate/$hash_target" | awk '{print $1}')"; else actual="$(shasum -a 256 "$candidate/$hash_target" | awk '{print $1}')"; fi
        hash_actual="$hash_actual $hash_target:$actual"
        [[ "$actual" == "$expected" ]] || hash_failed=true
      fi
    done < "$hash_file"
    printf '%s\n' "$hash_actual" | redact > "$last_request_file"
    if [[ "$hash_failed" == true ]]; then
      record "$hash_id" FAIL artifact "reference provenance" "$hash_actual" "reference hash mismatch" true
      note_failure 2 "$hash_id" "reference hash mismatch"
    else
      record "$hash_id" PASS artifact "reference provenance" "$hash_actual" "" true
    fi
  }

  request_fixture_ready() {
    local step="$1" key capture_file
    while IFS= read -r key; do
      capture_file="$work_dir/save-$key"
      if [[ ! -s "$capture_file" ]] || ! jq -e '. != null and . != ""' "$capture_file" >/dev/null 2>&1; then
        missing_request_capture="$key"; return 1
      fi
    done < <(jq -r '[.required_captures[]?, (tojson | scan("\\{\\{saved\\.([A-Za-z0-9_-]+)\\}\\}") | .[0])] | unique[]' <<< "$step")
    return 0
  }

  record_unrun_request() {
    local step="$1" reason="$2" assertion
    while IFS= read -r assertion; do
      current_contract="$(jq -r '.contract' <<< "$assertion")"
      current_matcher="$(jq -c '.matcher' <<< "$assertion")"
      current_assertion_context="$(jq -r '.id' <<< "$assertion")"
      current_effective_hard=false; current_failure_category=precondition_blocked
      record "$current_assertion_context" SKIPPED "$stage" "prerequisite observed" "not run" "$reason" false
    done < <(jq -c '.assertions[]?' <<< "$step")
  }

  run_request_step() {
    local step="$1" assertion missing_request_capture= delay poll_predicate poll_seconds deadline state_predicate reason
    if [[ "$current_case" == cov90-data-client-rate-window && $((SECONDS - rate_case_started)) -ge 60 ]]; then
      record_unrun_request "$step" "BLOCKED_BY_OBSERVATION_BUDGET: serial evaluator could not finish requests inside the rate window; not a product SLA"
      return 0
    fi
    if request_fixture_ready "$step"; then
      delay="$(jq -r '.delay_before_seconds // 0' <<< "$step")"
      ((delay==0)) || sleep "$delay"
      local clock_fixture_key
      clock_fixture_key="$(jq -r '.clock_fixture_key // empty' <<< "$step")"
      if [[ -n "$clock_fixture_key" ]]; then
        mkdir -p "$evidence_dir/business-clock-fixtures"
        python3 "$EVAL_ROOT/runtime/business_clock_fixture.py" snapshot --saved-dir "$work_dir" --key "$clock_fixture_key" --phase before --project "$project" --compose "$compose_file" --app "$app_service" > "$evidence_dir/business-clock-fixtures/$sequence-before.json" 2> "$work_dir/clock-fixture-$sequence-before.err" || rm -f "$work_dir/save-$clock_fixture_key"
      fi
      if jq -e 'has("pagination")' <<< "$step" >/dev/null; then
        paginated_http_request "$step" || true
      else
        http_request "$step" || true
      fi
      if [[ -n "$clock_fixture_key" ]]; then
        mkdir -p "$evidence_dir/business-clock-fixtures"
        python3 "$EVAL_ROOT/runtime/business_clock_fixture.py" snapshot --saved-dir "$work_dir" --key "$clock_fixture_key" --phase after --project "$project" --compose "$compose_file" --app "$app_service" > "$evidence_dir/business-clock-fixtures/$sequence-after.json" 2> "$work_dir/clock-fixture-$sequence-after.err" || rm -f "$work_dir/save-$clock_fixture_key"
      fi
      if [[ "${last_error:-}" == blocked_by_fixture:* ]]; then
        record_unrun_request "$step" "$last_error"
        return 0
      fi
      state_predicate="$(jq -r '.required_state_predicate // empty' <<< "$step")"
      local state_bindings="$work_dir/state-predicate-bindings.json"
      printf '%s\n' '{}' > "$state_bindings"
      if [[ "$state_predicate" == *'{{'* ]]; then
        state_predicate="$(python3 "$EVAL_ROOT/runtime/predicate_adapter.py" --predicate "$state_predicate" --saved-dir "$work_dir" --generated "$work_dir/generated-predicate-values.json" --bindings-file "$state_bindings" 2> "$work_dir/state-adapter.err")" || { record_unrun_request "$step" "BLOCKED_BY_FIXTURE: terminal-state saved observation unavailable"; return 0; }
      fi
      if [[ -n "$state_predicate" && "$last_status" == 200 ]] && ! jq -e --slurpfile bindings "$state_bindings" "$state_predicate" "$last_response_file" >/dev/null 2>&1; then
        record_unrun_request "$step" "BLOCKED_BY_OBSERVATION_BUDGET: required terminal state was not observed; this budget is not a product SLA"
      else
        while IFS= read -r assertion; do assert_one "$assertion" "$stage"; done < <(jq -c '.assertions[]?' <<< "$step")
      fi
    else
      reason="$(jq -r '.blocked_reason // "BLOCKED_BY_FIXTURE: prerequisite capture unavailable"' <<< "$step")"
      record_unrun_request "$step" "$reason; missing $missing_request_capture"
    fi
  }

  advance_benchmark_clock() {
    [[ "$TASK_ID" =~ ^(05_AUT|06_FED|07_RPT|08_WEB|09_C311|10_OPS|11_FIN)-CUMULATIVE$ ]] || return 0
    python3 "$EVAL_ROOT/runtime/compose_clock.py" --project "$project" --file "$compose_file" --app "$app_service" --benchmark-base "$initial_benchmark_now" --started-at-monotonic "$benchmark_clock_origin" --owned-root "$work_dir" --advance-only >> "$evidence_dir/business-clock-observations.jsonl" || { note_failure 3 fixture.clock "cannot advance owned business clock"; return 1; }
  }

  database_snapshot_psql() {
    # All SQL is evaluator-owned. No SQL, shell, host, or credentials are read
    # from a case. -h enforces TCP; an incorrect-password probe detects trust.
    local ds_container="$1" ds_host="$2" ds_password="$3"
    PGPASSWORD="$ds_password" docker exec -i --env PGPASSWORD \
      --env PGCONNECT_TIMEOUT=5 --env 'PGOPTIONS=-c statement_timeout=5000' \
      "$ds_container" psql -X -A -t -q -h "$ds_host" \
      -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 <<'C311_DATABASE_SQL'
SELECT json_build_object(
  'database', current_database(),
  'user', current_user,
  'data_directory', current_setting('data_directory'),
  'tcp_connection', inet_client_addr() IS NOT NULL
);
C311_DATABASE_SQL
  }

  database_snapshot_verify_password() {
    C311_SQL_PASSWORD="$POSTGRES_PASSWORD" C311_SQL_ROLE="$POSTGRES_USER" \
      ruby -rjson -ropenssl -rbase64 -rdigest -e '
begin
  password = ENV.fetch("C311_SQL_PASSWORD").b
  role = ENV.fetch("C311_SQL_ROLE").b
  verifier = JSON.parse(STDIN.read).fetch("verifier")
  result = {supported: true, matches: false}
  if verifier.nil?
    result[:algorithm] = "none"
  elsif verifier.match?(/\Amd5[0-9a-f]{32}\z/)
    result[:algorithm] = "md5"
    result[:matches] = verifier == "md5" + Digest::MD5.hexdigest(password + role)
  elsif (parts = /\ASCRAM-SHA-256\$(\d+):([^$]+)\$([^:]+):([^:]+)\z/.match(verifier))
    iterations = Integer(parts[1])
    # ASCII is unchanged by SASLprep. Non-ASCII must not be falsely rejected
    # using a different Unicode normalization version than PostgreSQL.
    raise "unsupported" unless password.ascii_only? && iterations.between?(1, 1_000_000)
    salt, stored_key, server_key = [parts[2], parts[3], parts[4]].map { |v| Base64.strict_decode64(v) }
    raise "unsupported" unless stored_key.bytesize == 32 && server_key.bytesize == 32
    salted = OpenSSL::PKCS5.pbkdf2_hmac(password, salt, iterations, 32, "SHA256")
    client = OpenSSL::HMAC.digest("SHA256", salted, "Client Key")
    result[:algorithm] = "scram-sha-256"
    result[:matches] = Digest::SHA256.digest(client) == stored_key &&
                       OpenSSL::HMAC.digest("SHA256", salted, "Server Key") == server_key
  else
    raise "unsupported"
  end
  puts JSON.generate(result)
rescue StandardError
  puts JSON.generate({supported: false, matches: nil, reason: "stored_verifier_measurement_unsupported"})
end
'
  }

  run_database_snapshot() {
    local ds_step="$1" ds_service ds_container ds_file ds_out ds_err ds_mounts
    local ds_identity='{}' ds_identity_ok=false ds_wrong_rejected=false
    local ds_loopback_ok=false ds_loopback_wrong_rejected=false ds_auth_host=127.0.0.1
    local ds_wrong_password ds_status=query_failed ds_data_dir ds_resolved
    local ds_credential_status=observed ds_stored_matches=false ds_verifier_json ds_verifier_result
    ds_service="$(jq -r '.service // "postgresql"' <<< "$ds_step")"
    ds_file="$requests_dir/database-$sequence.json"
    ds_out="$work_dir/database-$sequence.out"
    ds_err="$work_dir/database-$sequence.err"
    ds_mounts="$work_dir/database-$sequence.mounts.json"
    last_response_file="$ds_file"
    last_request_file="$ds_file"
    last_headers_file=/dev/null
    last_request_body_json='{}'
    last_error=
    last_status=200
    ds_container="$(compose_run ps --quiet "$ds_service" 2>/dev/null | head -n 1)"
    printf '%s\n' '[]' > "$ds_mounts"
    if [[ -n "$ds_container" ]]; then
      docker inspect --format '{{json .Mounts}}' "$ds_container" > "$ds_mounts" 2>/dev/null || printf '%s\n' '[]' > "$ds_mounts"
      if database_snapshot_psql "$ds_container" 127.0.0.1 "$POSTGRES_PASSWORD" > "$ds_out" 2> "$ds_err" &&
          jq -e 'type=="object" and .tcp_connection==true' "$ds_out" >/dev/null 2>&1; then
        ds_loopback_ok=true
        ds_identity_ok=true
        ds_identity="$(cat "$ds_out")"
        ds_status=observed
        ds_wrong_password="C311_WRONG_PASSWORD_${run_id}"
        [[ "$ds_wrong_password" != "$POSTGRES_PASSWORD" ]] || ds_wrong_password="${ds_wrong_password}_different"
        if ! database_snapshot_psql "$ds_container" 127.0.0.1 "$ds_wrong_password" > "$ds_out" 2> "$ds_err"; then
          if grep -qi 'password authentication failed' "$ds_err"; then
            ds_loopback_wrong_rejected=true
            ds_wrong_rejected=true
          fi
        fi
        # PostgreSQL may legitimately trust loopback. Verify the supplied
        # credential on the declared service's non-loopback TCP endpoint too.
        if [[ "$ds_wrong_rejected" != true ]]; then
          ds_auth_host="$ds_service"
          ds_identity_ok=false
          if database_snapshot_psql "$ds_container" "$ds_auth_host" "$POSTGRES_PASSWORD" > "$ds_out" 2> "$ds_err" &&
              jq -e 'type=="object" and .tcp_connection==true' "$ds_out" >/dev/null 2>&1; then
            ds_identity_ok=true
            if ! database_snapshot_psql "$ds_container" "$ds_auth_host" "$ds_wrong_password" > "$ds_out" 2> "$ds_err"; then
              grep -qi 'password authentication failed' "$ds_err" && ds_wrong_rejected=true
            fi
          fi
        fi
        # Trust is not a contract violation: verify that the supplied
        # password initialized the role even if TCP authentication accepts all.
        if [[ "$ds_wrong_rejected" != true ]]; then
          ds_credential_status=unsupported
          if ds_verifier_json="$(database_snapshot_read_verifier "$ds_container" 2>/dev/null)"; then
            ds_verifier_result="$(printf '%s' "$ds_verifier_json" | database_snapshot_verify_password 2>/dev/null || printf '%s' '{}')"
            if jq -e '.supported==true' <<< "$ds_verifier_result" >/dev/null 2>&1; then
              ds_credential_status=observed
              ds_stored_matches="$(jq -r '.matches' <<< "$ds_verifier_result")"
            fi
          fi
          unset ds_verifier_json ds_verifier_result
        fi
        ds_data_dir="$(jq -r '.data_directory' <<< "$ds_identity")"
        ds_resolved="$(docker exec "$ds_container" readlink -f "$ds_data_dir" 2>/dev/null || true)"
        if [[ "$ds_resolved" == /* ]]; then
          ds_identity="$(jq --arg path "$ds_resolved" '. + {data_directory:$path,data_directory_resolved:true}' <<< "$ds_identity")"
        else
          ds_identity="$(jq '. + {data_directory_resolved:false}' <<< "$ds_identity")"
        fi
      fi
    fi
    # Prefer the deepest actual mount containing the resolved data directory;
    # a declared parent volume must not hide a bind mount over the actual data.
    jq -n --arg status "$ds_status" --arg service "$ds_service" \
      --arg expected_database "$POSTGRES_DB" --arg expected_user "$POSTGRES_USER" \
      --arg auth_host "$ds_auth_host" --argjson identity "$ds_identity" \
      --argjson accepted "$ds_identity_ok" --argjson rejected "$ds_wrong_rejected" \
      --arg credential_status "$ds_credential_status" --argjson stored_matches "$ds_stored_matches" \
      --argjson loopback_ok "$ds_loopback_ok" --argjson loopback_rejected "$ds_loopback_wrong_rejected" \
      --slurpfile mounts "$ds_mounts" --slurpfile config "$evidence_dir/compose-config.json" '
      ($identity.data_directory // "") as $data |
      (($mounts[0] // []) | map(select(.Destination as $destination |
        $data!="" and ($data==$destination or ($data|startswith($destination+"/"))))) |
        sort_by(.Destination|length) | last) as $mount |
      [($config[0].services[$service].volumes // [])[] |
        select(.type=="volume") | . as $declared |
        select(($config[0].volumes // {})|has($declared.source)) |
        select($mount.Type=="volume" and
          $mount.Name==$config[0].volumes[$declared.source].name and
          $mount.Destination==$declared.target) |
        {source:$declared.source,name:$mount.Name,destination:$mount.Destination}] as $matching |
      {schema:"c311-database-snapshot-v1",status:$status,service:$service,
       tcp_connection:$loopback_ok,
       database_identity_matches:($identity.database==$expected_database),
       user_identity_matches:($identity.user==$expected_user),
       supplied_password_accepted:$accepted,incorrect_password_rejected:$rejected,
       credential_measurement_status:$credential_status,
       stored_verifier_matches:(if $credential_status=="unsupported" then null else $stored_matches end),
       credential_initialized:(if $credential_status=="unsupported" then null else
         ($loopback_ok and $identity.database==$expected_database and $identity.user==$expected_user and
           (($accepted and $rejected) or $stored_matches)) end),
       password_probe_host:$auth_host,
       loopback:{connected:$loopback_ok,incorrect_password_rejected:$loopback_rejected},
       data_directory:($identity.data_directory // null),
       data_directory_resolved:($identity.data_directory_resolved // false),
       declared_named_volume_contains_data:($identity.data_directory_resolved==true and ($matching|length)>0),
       matching_volumes:$matching,
       limitations:["This snapshot does not prove application use of PostgreSQL, migration execution, or product-record persistence."]}' \
      | redact_json > "$ds_file"
    rm -f "$ds_out" "$ds_err" "$ds_mounts"
    last_body="$(cat "$ds_file")"
  }

  run_case() {
    id="$1"
    case_json="$(jq -c --arg id "$id" '.cases[]|select(.id==$id)' "$CASES_FILE")"
    current_case="$id"
    if jq -e --arg id "$id" '.inherited_cases | index($id)' "$MANIFEST_FILE" >/dev/null; then
      current_scope=inherited
    elif jq -e --arg id "$id" '.current_cases | index($id)' "$MANIFEST_FILE" >/dev/null; then
      current_scope=current
    else
      current_scope=control
    fi
    stage="$(jq -r '.stage // "functional"' <<< "$case_json")"
    applies="$(jq -r --arg role "$role" 'if ((.applies_to // ["candidate","B","ref"])|index($role)) then "true" else "false" end' <<< "$case_json")"
    [[ "$applies" == true ]] || return 0
    [[ "$(jq -r '.deferred // false' <<< "$case_json")" == true ]] && { record "$id.deferred" SKIPPED "$stage" deferred deferred "MVP coverage deferred" false; return 0; }
    local missing_request_capture= case_fixture_reason
    if ! request_fixture_ready "$(jq -c '{required_captures:(.required_captures//[])}' <<< "$case_json")"; then
      case_fixture_reason="$(jq -r '.blocked_reason // "BLOCKED_BY_FIXTURE: case prerequisite unavailable"' <<< "$case_json")"
      while IFS= read -r blocked_step; do record_unrun_request "$blocked_step" "$case_fixture_reason; missing $missing_request_capture"; done < <(jq -c '.steps[] | if .op=="sequence" then .requests[] else . end' <<< "$case_json")
      return 0
    fi
    # coverage90 fresh rate window: only wait when a valid bearer fixture is supplied.
    rate_case_started=$SECONDS
    if [[ "$current_case" == cov90-data-client-rate-window && ( -r "${EVAL_RECORDS_OFFICE_TOKEN_FILE:-/missing}" || -f "${city_context_file:-/missing}" ) ]]; then
      sleep 61
      rate_case_started=$SECONDS
    fi
    ensure_app_ready || true
    while IFS= read -r step <&9; do
      op="$(jq -r '.op // "request"' <<< "$step")"
      current_operation="$op"
      case "$op" in
        request)
          run_request_step "$step"
          ;;
        sequence)
          while IFS= read -r request_step <&7; do
            run_request_step "$request_step"
          done 7< <(jq -c '.requests[]' <<< "$step") </dev/null
          ;;
        restart) restart_service ;;
        hash) run_hash "$step" ;;
        log_scan|log_json)
          sequence=$((sequence+1))
          run_log_scan "$step" || { note_failure 3 "${id}.log" "service log collection failed"; }
          while IFS= read -r assertion <&8; do
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null
          ;;
        metric_sample)
          sequence=$((sequence+1))
          run_metric_sample "$step" || true
          while IFS= read -r assertion <&8; do
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null
          ;;
        network_inspect_json)
          run_network_inspect "$step" || true
          while IFS= read -r assertion <&8; do
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null
          ;;
        database_snapshot)
          sequence=$((sequence+1))
          run_database_snapshot "$step" || { last_error="database measurement could not be collected"; }
          while IFS= read -r assertion; do assert_one "$assertion" "$stage"; done < <(jq -c '.assertions[]?' <<< "$step")
          ;;
        database_target)
          run_database_target "$step" || true
          while IFS= read -r assertion <&8; do
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null
          ;;
        entrypoint|candidate_cli)
          sequence=$((sequence+1))
          run_entrypoint "$step" || true
          while IFS= read -r assertion <&8; do
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null
          ;;
        startup_variant)
          sequence=$((sequence+1))
          run_startup_variant "$step" || true
          while IFS= read -r assertion <&8; do
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null
          ;;
        service_control|signal)
          sequence=$((sequence+1))
          if [[ "$op" == signal ]]; then
            step="$(jq '. + {action:(.signal // "TERM")}' <<< "$step")"
          fi
          run_service_control "$step" || true
          while IFS= read -r assertion <&8; do
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null
          ;;
        header_capture)
          sequence=$((sequence+1))
          request_obj="$(jq -c '{request:(.request // {method:"GET",path:(.path // "/")}),captures:(.captures // []),assertions:[]}' <<< "$step")"
          http_request "$request_obj" || true
          while IFS= read -r assertion <&8; do
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null
          ;;
        external_case|browser)
          sequence=$((sequence+1))
          last_response_file="$work_dir/late-case-$sequence.json"
          last_request_file="$requests_dir/late-case-$sequence.json"
          printf '%s' "$step" > "$work_dir/late-step.json"
          # WEB adapters use short scenario names; preparation uses the actual
          # case ID so publication variants get their own real owned fixtures.
          local late_fixture_scenario web_fixture_case_id=""
          late_fixture_scenario="$(jq -r '.scenario // empty' <<< "$step")"
          if [[ "$(jq -r '.adapter // empty' <<< "$step")" == runtime/late/web/browser_adapter.mjs ]]; then
            web_fixture_case_id="$current_case"
            [[ -n "${EVAL_PLAYWRIGHT_MODULE:-}" || -z "${PLAYWRIGHT_MODULE_PATH:-}" ]] || export EVAL_PLAYWRIGHT_MODULE="$PLAYWRIGHT_MODULE_PATH"
            [[ -n "${PLAYWRIGHT_CHROMIUM_PATH:-}" || -z "${PLAYWRIGHT_CHROMIUM_EXECUTABLE:-}" ]] || export PLAYWRIGHT_CHROMIUM_PATH="$PLAYWRIGHT_CHROMIUM_EXECUTABLE"
          fi
          # Capture env after dependency mapping; the dispatcher forwards this env.
          jq -n --arg candidate "$candidate_physical" --arg project "$project" --arg compose "$compose_file" --arg app "$app_service" --arg work_dir "$work_dir" --arg actual "$requests_dir/actual-observations/late-case-$sequence" --arg root "$EVAL_ROOT" --arg scenario "${web_fixture_case_id:-$late_fixture_scenario}" '{candidate:$candidate,compose:["docker","compose","--project-name",$project,"--file",$compose],app_service:$app,compose_project:$project,work_dir:$work_dir,evidence_dir:$actual,evaluation:$root,scenario:$scenario,env:env}' > "$work_dir/late-context.json"
          chmod 600 "$work_dir/late-context.json"
          clear_late_actual_observations "$late_fixture_scenario"
          # WEB profiles contain only current owned public observations and private
          # account actions; never copy the raw profile into public evidence.
          if [[ -n "$web_fixture_case_id" && -z "${EVAL_WEB_UI_PROFILE:-}" ]]; then
            local web_private_profile="$work_dir/web-profile-$sequence.json"
            local web_preparation_receipt="$work_dir/web-fixture-$sequence.json"
            if python3 "$EVAL_ROOT/runtime/provision_web_profile.py" --base-url "http://127.0.0.1:$port" --context-json "$work_dir/late-context.json" --scenario "$web_fixture_case_id" --output "$web_private_profile" > "$web_preparation_receipt" 2> "$work_dir/web-fixture-$sequence.err"; then
              jq --slurpfile profile "$web_private_profile" '.web_ui_profile=$profile[0]' "$work_dir/late-context.json" > "$work_dir/late-context.tmp"
              mv "$work_dir/late-context.tmp" "$work_dir/late-context.json"
            chmod 600 "$work_dir/late-context.json"
            else
              jq --slurpfile failure "$web_preparation_receipt" '.fixture_precondition_failure=($failure[0].fixture_precondition_failure // "BLOCKED_BY_FIXTURE: current WEB preparation unavailable")' "$work_dir/late-context.json" > "$work_dir/late-context.tmp"
              mv "$work_dir/late-context.tmp" "$work_dir/late-context.json"
            chmod 600 "$work_dir/late-context.json"
            fi
            redact_json < "$web_preparation_receipt" > "$requests_dir/web-fixture-$sequence.json"
            redact < "$work_dir/web-fixture-$sequence.err" > "$requests_dir/web-fixture-$sequence.stderr"
          fi

          if [[ "$late_fixture_scenario" == 09_C311-CUMULATIVE:* && -z "${LATE_C311_OPS_FIXTURE_JSON:-}" ]]; then
            local c311_private_profile="$work_dir/c311-profile-$sequence.json"
            local c311_preparation_receipt="$work_dir/c311-fixture-$sequence.json"
            if python3 "$EVAL_ROOT/runtime/provision_c311_profile.py" --base-url "http://127.0.0.1:$port" --context-json "$work_dir/late-context.json" --scenario "$late_fixture_scenario" --output "$c311_private_profile" > "$c311_preparation_receipt" 2> "$work_dir/c311-fixture-$sequence.err"; then
              jq --arg profile "$c311_private_profile" '.env.LATE_C311_OPS_FIXTURE_JSON=$profile' "$work_dir/late-context.json" > "$work_dir/late-context.tmp"
            else
              jq --slurpfile failure "$c311_preparation_receipt" '.fixture_precondition_failure=($failure[0].fixture_precondition_failure // "BLOCKED_BY_FIXTURE: C311 preparation unavailable")' "$work_dir/late-context.json" > "$work_dir/late-context.tmp"
            fi
            mv "$work_dir/late-context.tmp" "$work_dir/late-context.json"
            chmod 600 "$work_dir/late-context.json"
            redact_json < "$c311_preparation_receipt" > "$requests_dir/c311-fixture-$sequence.json"
            redact < "$work_dir/c311-fixture-$sequence.err" > "$requests_dir/c311-fixture-$sequence.stderr"
          fi

          if [[ "$late_fixture_scenario" == 10_OPS-CUMULATIVE:* && -z "${LATE_C311_OPS_FIXTURE_JSON:-}" ]]; then
            local ops_private_profile="$work_dir/ops-profile-$sequence.json"
            local ops_preparation_receipt="$work_dir/ops-fixture-$sequence.json"
            if python3 "$EVAL_ROOT/runtime/provision_ops_profile.py" --base-url "http://127.0.0.1:$port" --context-json "$work_dir/late-context.json" --scenario "$late_fixture_scenario" --output "$ops_private_profile" > "$ops_preparation_receipt" 2> "$work_dir/ops-fixture-$sequence.err"; then
              jq --arg profile "$ops_private_profile" '.env.LATE_C311_OPS_FIXTURE_JSON=$profile' "$work_dir/late-context.json" > "$work_dir/late-context.tmp"
            else
              jq --slurpfile failure "$ops_preparation_receipt" '.fixture_precondition_failure=($failure[0].fixture_precondition_failure // "BLOCKED_BY_FIXTURE: OPS preparation unavailable")' "$work_dir/late-context.json" > "$work_dir/late-context.tmp"
            fi
            mv "$work_dir/late-context.tmp" "$work_dir/late-context.json"
            chmod 600 "$work_dir/late-context.json"
            redact_json < "$ops_preparation_receipt" > "$requests_dir/ops-fixture-$sequence.json"
            redact < "$work_dir/ops-fixture-$sequence.err" > "$requests_dir/ops-fixture-$sequence.stderr"
          fi

          if [[ ( "$late_fixture_scenario" == late-rpt-* || "$late_fixture_scenario" == late-fed-invalid-missing-claim || "$late_fixture_scenario" == late-fed-invalid-disallowed-actor || "$late_fixture_scenario" == late-fed-invalid-invalid-signature || "$late_fixture_scenario" == late-fed-invalid-invalid-issuer || "$late_fixture_scenario" == late-fed-invalid-expired || "$late_fixture_scenario" == late-fed-invalid-invalid-audience || "$late_fixture_scenario" == late-fed-claims-projection || "$late_fixture_scenario" == late-fed-invalid-invalid-state || "$late_fixture_scenario" == late-fed-invalid-invalid-nonce || "$late_fixture_scenario" == late-fed-session-idle || "$late_fixture_scenario" == late-fed-session-absolute || "$late_fixture_scenario" == late-fed-session-idp-logout || "$late_fixture_scenario" == late-fed-audit-secrecy || "$late_fixture_scenario" == late-fed-scope-discovery || "$late_fixture_scenario" == late-fed-attachment-current-permission || "$late_fixture_scenario" == late-fed-browser-refresh || "$late_fixture_scenario" == late-fed-export-current-scope || "$late_fixture_scenario" == late-fed-restart-check-index || "$late_fixture_scenario" == late-fed-assurance-federation || "$late_fixture_scenario" == late-fed-assurance-indirect || "$late_fixture_scenario" == late-fed-assurance-direct ) && -z "${EVAL_LATE_BINDINGS:-}" ]]; then
            local late_binding_override="$work_dir/late-fed-audit-bindings-$sequence.json"
            if python3 "$EVAL_ROOT/runtime/provision_late_fed_bindings.py" --base-url "http://127.0.0.1:$port" --context-json "$work_dir/late-context.json" --output "$late_binding_override" > "$work_dir/late-fed-fixture-$sequence.json" 2> "$work_dir/late-fed-fixture-$sequence.err"; then
              jq --arg binding "$late_binding_override" --slurpfile fixture "$work_dir/late-fed-fixture-$sequence.json" '.env.EVAL_LATE_BINDINGS=$binding | if $fixture[0].fixture_precondition_failure then .fixture_precondition_failure=$fixture[0].fixture_precondition_failure else . end' "$work_dir/late-context.json" > "$work_dir/late-context.tmp"
              mv "$work_dir/late-context.tmp" "$work_dir/late-context.json"
            chmod 600 "$work_dir/late-context.json"
            else
              jq --slurpfile failure "$work_dir/late-fed-fixture-$sequence.json" '.fixture_precondition_failure=($failure[0].reason // "BLOCKED_BY_FIXTURE: late audit preparation unavailable")' "$work_dir/late-context.json" > "$work_dir/late-context.tmp"
              mv "$work_dir/late-context.tmp" "$work_dir/late-context.json"
            chmod 600 "$work_dir/late-context.json"
            fi
            redact_json < "$work_dir/late-fed-fixture-$sequence.json" > "$requests_dir/late-fed-fixture-$sequence.json"
            if [[ -f "${late_binding_override%.json}.provenance.json" ]]; then
              redact_json < "${late_binding_override%.json}.provenance.json" > "$requests_dir/late-fed-fixture-$sequence.provenance.json"
            fi
          fi
          if ! python3 "$EVAL_ROOT/runtime/late/dispatch.py" --evaluation "$EVAL_ROOT" --base-url "http://127.0.0.1:$port" --step-json "$work_dir/late-step.json" --context-json "$work_dir/late-context.json" > "$last_response_file" 2> "$work_dir/late-case-$sequence.err"; then
            printf '%s\n' '{"status":"error","assertions":{},"detail":"adapter execution/receipt rejected"}' > "$last_response_file"
          fi
          last_body="$(cat "$last_response_file")";last_status=200;last_error=
          redact_json < "$last_response_file" > "$last_request_file"
          redact < "$work_dir/late-case-$sequence.err" > "$requests_dir/late-case-$sequence.stderr"
          persist_late_actual_observations "$late_fixture_scenario"
          while IFS= read -r assertion; do
            late_status="$(jq -r --arg id "$(jq -r '.id' <<< "$assertion")" '.assertions[$id].status // "ERROR"' "$last_response_file")"
            if [[ "$late_status" == BLOCKED || "$late_status" == NOT_EVALUATED ]]; then
              late_reason="$(jq -r --arg id "$(jq -r '.id' <<< "$assertion")" '.assertions[$id].reason // "missing observation"' "$last_response_file")"
              record_unrun_request "$(jq -n --argjson a "$assertion" '{assertions:[$a]}')" "BLOCKED_BY_FIXTURE: $late_reason"
            elif [[ "$late_status" == ERROR ]]; then
              current_contract="$(jq -r '.contract' <<< "$assertion")";current_matcher="$(jq -c '.matcher' <<< "$assertion")";current_assertion_context="$(jq -r '.id' <<< "$assertion")"
              record "$current_assertion_context" ERROR "$stage" "valid adapter receipt" "invalid receipt" "EVALUATOR_ADAPTER_ERROR" false
              note_failure 3 "$current_assertion_context" "adapter transport or receipt failure"
            else
              assert_one "$assertion" "$stage"
            fi
          done < <(jq -c '.assertions[]?' <<< "$step")
          ;;
        python_case)
          sequence=$((sequence+1))
          last_response_file="$work_dir/python-case-$sequence.json"
          last_request_file="$requests_dir/python-case-$sequence.json"
          jq -n --arg candidate "$candidate_physical" --arg project "$project" --arg compose "$compose_file" '{candidate:$candidate,compose:["docker","compose","--project-name",$project,"--file",$compose],network:($project+"-default"),env:env}' > "$work_dir/foundation-context.json"
          if [[ -n "$city_context_file" && -f "$city_context_file" ]]; then
            jq --slurpfile city "$city_context_file" '. + ($city[0]|{services_compose,mail_base_url,identity_origin,network,identity_user_passwords}) | .env += $city[0].env' "$work_dir/foundation-context.json" > "$work_dir/foundation-context.tmp"
            mv "$work_dir/foundation-context.tmp" "$work_dir/foundation-context.json"
          fi
          if [[ "$TASK_ID" =~ ^(05_AUT|06_FED|07_RPT|08_WEB|09_C311|10_OPS|11_FIN)-CUMULATIVE$ ]]; then
            jq --arg helper "$EVAL_ROOT/runtime/compose_clock.py" --arg project "$project" --arg file "$compose_file" --arg app "$app_service" --arg base "$initial_benchmark_now" --arg started "$benchmark_clock_origin" --arg owned "$work_dir" '.compose=["python3",$helper,"--project",$project,"--file",$file,"--app",$app,"--benchmark-base",$base,"--started-at-monotonic",$started,"--owned-root",$owned,"--"]' "$work_dir/foundation-context.json" > "$work_dir/foundation-context.tmp"
            mv "$work_dir/foundation-context.tmp" "$work_dir/foundation-context.json"
          fi
          if ! python3 "$EVAL_ROOT/runtime/foundation/sys_case_adapter.py" --case-id "$(jq -r '.case_id' <<< "$step")" --base-url "http://127.0.0.1:$port" --context-json "$work_dir/foundation-context.json" > "$last_response_file" 2> "$work_dir/python-case-$sequence.err"; then
            printf '%s\n' '{"status":"error","detail":"SYS adapter rejected case or failed; see redacted stderr receipt"}' > "$last_response_file"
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
        static)
          while IFS= read -r assertion <&8; do
            sequence=$((sequence+1))
            assert_one "$assertion" "$stage"
          done 8< <(jq -c '.assertions[]?' <<< "$step") </dev/null
          ;;
        *) record "$id.op" ERROR "$stage" supported "$op" "unsupported operation" true; note_failure 5 "$id.op" "unsupported operation" ;;
      esac
    done 9< <(jq -c '.steps[]' <<< "$case_json") </dev/null
  }

  if [[ "$DIAGNOSTIC_CASE_SELECTION" == true ]]; then
    jq -n --argjson selected "$DIAGNOSTIC_CASE_IDS_JSON" '{schema:"coverage90-case-selection-v1",full_evidence:false,release_eligible:false,selected_case_ids:$selected,omitted_assertion_status:"NOT_EVALUATED"}' > "$evidence_dir/case-selection.json"
    # Explicit omission records retain all declarations without running or
    # claiming any excluded assertion. One jq pass avoids per-record probes.
    jq -c --argjson selected "$DIAGNOSTIC_CASE_IDS_JSON" '
      .cases[] | select(.id as $id | ($selected|index($id))==null) as $case |
      $case.steps | .. | objects | .assertions? // empty | .[] |
      {assertion_id:.id,case_id:$case.id,scope:$case.scope,stage:($case.stage//"diagnostic"),status:"NOT_EVALUATED",contract:(.contract//"invariant"),contract_id:null,observable_id:null,matcher:(.matcher//{}),matched_branch:null,expected:"declared assertion",actual:"not evaluated",reason:"excluded by exact diagnostic selection; not full evidence",failure_category:null,hard:false,applicable:false,evidence:null}
    ' "$CASES_FILE" | redact_omission_json >> "$assertions_file"
  fi
  while read -r id <&9; do
    if [[ "$DIAGNOSTIC_CASE_SELECTION" == true ]] && ! jq -e --arg id "$id" 'index($id)!=null' <<< "$DIAGNOSTIC_CASE_IDS_JSON" >/dev/null; then continue; fi
    run_case "$id"
  done 9< <(jq -er '.case_order[]' "$MANIFEST_FILE") </dev/null
  if [[ "$role" == ref && "$DIAGNOSTIC_CASE_SELECTION" != true ]]; then
    baseline_count="$(jq -r '.atomic_assertion_count // empty' "$BASELINE_FILE")"
    baseline_ids="$(jq -c '[(.assertion_ids // [])[],(.control_assertion_ids // [])[],((.controls // [])[]?.assertion_id?)] | sort | unique' "$BASELINE_FILE")"
    actual_ids="$(jq -s -c '[.[] | select(.applicable==true) | .assertion_id] | sort | unique' "$assertions_file" 2>/dev/null || printf '[]')"
    baseline_ok=true
    [[ -z "$baseline_count" || "$baseline_count" == "$applicable_count" ]] || baseline_ok=false
    [[ "$baseline_ids" == "[]" || "$baseline_ids" == "$actual_ids" ]] || baseline_ok=false
    if [[ "$baseline_ok" != true ]]; then
      note_failure 4 baseline "ref-answer assertion count does not match baseline"
    fi
  fi
  if ! python3 "$EVAL_ROOT/runtime/late/dispatch.py" --binding-check --evaluation "$EVAL_ROOT" > "$evidence_dir/workorder-source-bindings.json"; then
    note_failure 3 source.changed "authoritative workorder changed during execution"
  fi
  if [[ "$applicable_count" -gt 0 ]]; then
    cases_completed=true
  else
    failure_priority=4; first_failure=case-set; first_failure_reason="no applicable assertions"
  fi
  true
)


run_single_with_timeout() {
  local timeout_seconds="${EVAL_RUN_TIMEOUT:-7200}" started_seconds=$SECONDS pid rc=0
  local monitor_was_enabled=false grace cleanup_limit deadline
  local previous_term previous_int
  [[ "$timeout_seconds" =~ ^[0-9]+$ ]] || timeout_seconds=7200
  cleanup_limit="${EVAL_CLEANUP_TIMEOUT:-30}"
  [[ "$cleanup_limit" =~ ^[0-9]+$ && "$cleanup_limit" -ge 5 && "$cleanup_limit" -le 300 ]] || cleanup_limit=30
  grace="${EVAL_WATCHDOG_GRACE:-$((cleanup_limit * 3 + 55))}"
  [[ "$grace" =~ ^[0-9]+$ && "$grace" -ge 1 && "$grace" -le 955 ]] || grace=$((cleanup_limit * 3 + 55))
  previous_term="$(trap -p TERM)"
  previous_int="$(trap -p INT)"
  restore_watchdog_traps() {
    trap - TERM INT
    [[ -z "$previous_term" ]] || eval "$previous_term"
    [[ -z "$previous_int" ]] || eval "$previous_int"
  }
  watchdog_group_alive() {
    # An exited group leader may remain a zombie until wait reaps it. Only
    # actual live descendants need grace; zombies cannot retain Docker work.
    ps -axo pgid=,stat= 2>/dev/null | awk -v group="$pid" '
      $1==group && $2 !~ /^[ZX]/ { alive=1 } END { exit !alive }'
  }
  terminate_watchdog_group() {
    kill -TERM -- "-$pid" 2>/dev/null || true
    deadline=$((SECONDS + grace))
    while watchdog_group_alive && ((SECONDS < deadline)); do sleep 1; done
    kill -KILL -- "-$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
  }
  forward_watchdog_signal() {
    local signal_status="$1"
    # Further interruptions cannot recursively interrupt the teardown window.
    trap '' TERM INT
    terminate_watchdog_group
    restore_watchdog_traps
    exit "$signal_status"
  }
  # Both ordinary candidate and release runs own an isolated process group.
  # Disabling monitor mode inside it keeps probes and cleanup in that group.
  case "$-" in *m*) monitor_was_enabled=true ;; esac
  set -m
  ( set +m; EVIDENCE_ROOT="$release_evidence_root" single_run "$1" "$2" ) &
  pid=$!
  [[ "$monitor_was_enabled" == true ]] || set +m
  trap 'forward_watchdog_signal 143' TERM
  trap 'forward_watchdog_signal 130' INT
  while kill -0 "$pid" 2>/dev/null; do
    if ((SECONDS - started_seconds >= timeout_seconds)); then
      echo "single_run timed out after ${timeout_seconds}s (role=$2)" >&2
      terminate_watchdog_group
      restore_watchdog_traps
      return 124
    fi
    sleep 1
  done
  wait "$pid" || rc=$?
  restore_watchdog_traps
  return "$rc"
}

if [[ "$MODE" == release ]]; then
  b_status=0
  ref_status=0
  release_base="$(printenv EVIDENCE_ROOT 2>/dev/null || true)"
  [[ -n "$release_base" ]] || release_base="$EVIDENCE_ROOT_DEFAULT"
  release_evidence_root="$release_base/.release-$(date -u +%Y%m%d%H%M%S)-$$-$RANDOM$RANDOM"
  release_report="$release_evidence_root/report.md"
  snapshot_file="$release_evidence_root/snapshot-contrast.json"
  mkdir -p "$release_evidence_root"
  run_single_with_timeout "$TASK_ROOT/B/customer-system" B || b_status=$?
  run_single_with_timeout "$TASK_ROOT/ref-answer/customer-system" ref || ref_status=$?
  b_summary="$(find "$release_evidence_root" -type f -path '*-B/summary.json' -print | LC_ALL=C sort | head -n1)"
  ref_summary="$(find "$release_evidence_root" -type f -path '*-ref/summary.json' -print | LC_ALL=C sort | head -n1)"
  release_result="$(jq -r '.exit_codes.RELEASE_FAIL' "$POLICY_FILE")"
  release_status_name=RELEASE_FAIL
  release_reason=
  if [[ -z "$b_summary" || -z "$ref_summary" ]]; then
    release_reason="$TASK_ID: release evidence missing"
    jq -n --arg task "$TASK_ID" --arg profile "$PROFILE" --arg reason "$release_reason" \
      '{task_id:$task,profile:$profile,status:"RELEASE_FAIL",reason:$reason,contracts:[],negative_validation:{status:"INVALID",targeted:0,direct_failures:0,blocked:0,already_present:0}}' > "$snapshot_file"
  else
    snapshot_json="$(jq -n --slurpfile projection "$CONTRACT_EVALUATORS_FILE" --slurpfile b "$b_summary" --slurpfile ref "$ref_summary" '
      [ $projection[0].nodes[] as $node |
        ([ $b[0].contracts[] | select(.contract_id==$node.contract_id) ][0] // {}) as $bc |
        ([ $ref[0].contracts[] | select(.contract_id==$node.contract_id) ][0] // {}) as $rc |
         {contract_id:$node.contract_id,scope:(if $node.scope=="delta" then "current" else "inherited" end),coverage:$node.coverage,weight:$node.weight,
         expectation:$node.validation_expectations.B,b_status:($bc.status // "MISSING"),b_observed_status:($bc.observed_status // "MISSING"),
         ref_status:($rc.status // "MISSING"),blocked_by:($bc.blocked_by // []),
         blocked_by_dag_scopes:[($bc.blocked_by // [])[] as $blocker | {contract_id:$blocker,scope:([ $projection[0].nodes[] | select(.contract_id==$blocker) | .scope ][0] // "MISSING")}]}
      ]
    ')"
    snapshot_contracts_file="$release_evidence_root/snapshot-contracts.json"
    printf '%s\n' "$snapshot_json" > "$snapshot_contracts_file"
    blocked_satisfies_non_pass="$(jq -r '.release.blocked_satisfies_non_pass' "$POLICY_FILE")"
    blocked_satisfies_direct="$(jq -r '.release.blocked_satisfies_direct_negative' "$POLICY_FILE")"
    partial_satisfies_direct="$(jq -r '.release.partial_satisfies_direct_negative // false' "$POLICY_FILE")"
    targeted_count="$(jq '[.[]|select(.scope=="current" and .coverage=="active" and .expectation=="NON_PASS")]|length' <<< "$snapshot_json")"
    partial_targeted_count="$(jq '[.[]|select(.scope=="current" and .coverage!="active" and .expectation=="NON_PASS")]|length' <<< "$snapshot_json")"
    direct_negative_count="$(jq --argjson blocked_direct "$blocked_satisfies_direct" --argjson partial_direct "$partial_satisfies_direct" '[.[]|select(.scope=="current" and (.coverage=="active" or ($partial_direct and .coverage=="partial")) and .expectation=="NON_PASS" and (.b_status=="FAIL" or ($blocked_direct and .b_status=="BLOCKED") or ($partial_direct and .b_status=="FAIL")))]|length' <<< "$snapshot_json")"
    blocked_negative_count="$(jq '[.[]|select(.scope=="current" and .coverage=="active" and .expectation=="NON_PASS" and .b_status=="BLOCKED")]|length' <<< "$snapshot_json")"
    # PASS_ALREADY_PRESENT describes capability already available in the
    # previous snapshot. Its own evaluator must be PASS; a BLOCKED DAG status
    # is acceptable only when every blocker belongs to the current delta.
    already_present_count="$(jq '
      def pass_already_present:
        .b_observed_status=="PASS" and
        (.b_status=="PASS" or
          (.b_status=="BLOCKED" and (.blocked_by_dag_scopes|length)>0 and
            all(.blocked_by_dag_scopes[]; .scope=="delta")));
      [.[]|select(.scope=="current" and .expectation=="PASS_ALREADY_PRESENT" and pass_already_present)]|length
    ' <<< "$snapshot_json")"
    b_inherited_failures="$(jq '[.[]|select(.scope=="inherited" and .coverage=="active" and .b_status!="PASS")]|length' <<< "$snapshot_json")"
    b_inherited_partial_failures="$(jq '[.[]|select(.scope=="inherited" and .coverage=="partial" and .b_observed_status!="PASS")]|length' <<< "$snapshot_json")"
    b_non_pass_mismatches="$(jq --argjson blocked_ok "$blocked_satisfies_non_pass" '[.[]|select(.scope=="current" and .coverage=="active" and .expectation=="NON_PASS" and (.b_status!="FAIL" and (($blocked_ok and .b_status=="BLOCKED")|not)))]|length' <<< "$snapshot_json")"
    # A PASS_ALREADY_PRESENT delta is checked against its raw B observation.
    # Current-only prerequisites may be absent in B; inherited blockers remain
    # regressions and must fail the release gate.
    b_pass_mismatches="$(jq '
      def pass_already_present:
        .b_observed_status=="PASS" and
        (.b_status=="PASS" or
          (.b_status=="BLOCKED" and (.blocked_by_dag_scopes|length)>0 and
            all(.blocked_by_dag_scopes[]; .scope=="delta")));
      [.[] | select(.scope=="current" and .coverage=="active") |
        select(
          if .expectation=="PASS" then .b_status!="PASS"
          elif .expectation=="PASS_ALREADY_PRESENT" then (pass_already_present|not)
          else false
          end
        )
      ]|length
    ' <<< "$snapshot_json")"
    b_control_failures="$(jq '[.cases[]|select(.contract_id==null and .applicable==true and .status!="PASS")]|length' "$b_summary")"
    ref_contract_failures="$(jq '[.contracts[]|select(.coverage=="active" and .status!="PASS")]|length' "$ref_summary")"
    ref_partial_failures="$(jq '[.contracts[]|select(.coverage=="partial" and (.observed_status!="PASS" or any(.observables[]?.assertion_results[]?; .status!="PASS")))]|length' "$ref_summary")"
    ref_control_failures="$(jq '[.cases[]|select(.contract_id==null and .applicable==true and .status!="PASS")]|length' "$ref_summary")"
    b_build="$(jq -r '.build_ok // false' "$b_summary")"
    b_transport="$(jq -r '.transport_ok // false' "$b_summary")"
    ref_score="$(jq -r '.score // "null"' "$ref_summary")"
    negative_status=SATISFIED
    [[ "$targeted_count" -eq 0 ]] && negative_status=N/A

    require_b_build="$(jq -r '.release.require_b_build' "$POLICY_FILE")"
    require_b_transport="$(jq -r '.release.require_b_transport' "$POLICY_FILE")"
    require_b_inherited="$(jq -r '.release.require_b_inherited_pass' "$POLICY_FILE")"
    require_all_non_pass="$(jq -r '.release.require_all_non_pass_delta_non_pass' "$POLICY_FILE")"
    require_direct="$(jq -r '.release.require_delta_direct_failure_when_targeted' "$POLICY_FILE")"
    allow_no_delta="$(jq -r '.release.allow_no_delta' "$POLICY_FILE")"
    require_ref="$(jq -r '.release.require_ref_pass' "$POLICY_FILE")"
    require_ref_controls="$(jq -r '.release.require_ref_controls_pass' "$POLICY_FILE")"
    require_ref_partial="$(jq -r '.release.require_ref_partial_pass // true' "$POLICY_FILE")"
    require_b_inherited_partial="$(jq -r '.release.require_b_inherited_partial_pass // true' "$POLICY_FILE")"
    expected_ref_score="$(jq -r '.release.ref_score' "$POLICY_FILE")"

    ref_validation_invalid=false
    ref_validation_reason=
    if [[ "$ref_status" -ge 20 ]]; then
      ref_validation_invalid=true
      ref_validation_reason="$TASK_ID: ref-answer infrastructure/configuration failure ($ref_status)"
    elif [[ "$ref_contract_failures" -ne 0 || "$ref_control_failures" -ne 0 ]]; then
      ref_validation_invalid=true
      ref_validation_reason="$TASK_ID: ref-answer Positive Validation failed"
    elif [[ "$require_ref" == true && ( "$ref_status" -ne 0 || "$ref_score" != "$expected_ref_score" ) ]]; then
      ref_validation_invalid=true
      ref_validation_reason="$TASK_ID: ref-answer must pass every supported Contract at $expected_ref_score/100"
    elif [[ "$require_ref_controls" == true && "$ref_control_failures" -ne 0 ]]; then
      ref_validation_invalid=true
      ref_validation_reason="$TASK_ID: ref-answer evaluator controls failed"
    fi

    if [[ "$ref_validation_invalid" == true ]]; then
      release_reason="$ref_validation_reason"
      negative_status=INVALID
    elif [[ "$require_ref_partial" == true && "$ref_partial_failures" -ne 0 ]]; then
      release_reason="$TASK_ID: ref-answer partial evaluator checks failed"
      negative_status=INVALID
    elif [[ "$b_status" -ge 20 ]]; then
      release_reason="$TASK_ID: B release gate infrastructure/configuration failure ($b_status)"
      negative_status=INVALID
    elif [[ "$require_b_build" == true && "$b_build" != true ]]; then
      release_reason="$TASK_ID: B must build successfully"
      negative_status=INVALID
    elif [[ "$require_b_transport" == true && "$b_transport" != true ]]; then
      release_reason="$TASK_ID: B must start and communicate over HTTP"
      negative_status=INVALID
    elif [[ "$b_control_failures" -ne 0 ]]; then
      release_reason="$TASK_ID: B evaluator controls failed"
      negative_status=INVALID
    elif [[ "$require_b_inherited" == true && "$b_inherited_failures" -ne 0 ]]; then
      release_reason="$TASK_ID: B inherited Contract regression"
      negative_status=FAILED
    elif [[ "$require_b_inherited_partial" == true && "$b_inherited_partial_failures" -ne 0 ]]; then
      release_reason="$TASK_ID: B inherited partial evaluator regression"
      negative_status=FAILED
    elif [[ "$b_pass_mismatches" -ne 0 ]]; then
      release_reason="$TASK_ID: B did not satisfy PASS/PASS_ALREADY_PRESENT delta expectations"
      negative_status=FAILED
    elif [[ "$require_all_non_pass" == true && "$b_non_pass_mismatches" -ne 0 ]]; then
      release_reason="$TASK_ID: B did not satisfy all NON_PASS delta expectations"
      negative_status=FAILED
    elif [[ "$targeted_count" -eq 0 && "$allow_no_delta" != true ]]; then
      release_reason="$TASK_ID: B has no targeted NON_PASS delta and policy disallows an empty Negative Validation"
      negative_status=FAILED
    elif [[ "$targeted_count" -gt 0 && "$require_direct" == true && "$direct_negative_count" -lt 1 ]]; then
      release_reason="$TASK_ID: B has no direct delta Contract failure"
      negative_status=FAILED
    else
      release_result=0
      release_status_name=PASS
      release_reason="$TASK_ID: release PASS (snapshot contrast satisfied, ref-answer 100/100)"
    fi
    jq -n --arg task "$TASK_ID" --arg profile "$PROFILE" --arg status "$release_status_name" --arg reason "$release_reason" \
      --slurpfile contracts "$snapshot_contracts_file" --arg negative_status "$negative_status" --argjson targeted "$targeted_count" \
      --argjson direct "$direct_negative_count" --argjson blocked "$blocked_negative_count" --argjson already "$already_present_count" \
      --argjson b_exit "$b_status" --argjson ref_exit "$ref_status" \
      --argjson partial_targeted "${partial_targeted_count:-0}" --argjson ref_partial_failures "${ref_partial_failures:-0}" \
      '{task_id:$task,profile:$profile,status:$status,reason:$reason,b_exit_code:$b_exit,ref_exit_code:$ref_exit,contracts:$contracts[0],
        negative_validation:{status:$negative_status,targeted:$targeted,partial_targeted:$partial_targeted,direct_failures:$direct,blocked:$blocked,already_present:$already,ref_partial_failures:$ref_partial_failures}}' > "$snapshot_file"
  fi
  render_release_report "$release_report" "$b_summary" "$ref_summary" "$release_status_name" "$release_reason" "$snapshot_file" || \
    write_fallback_report "$release_report" "$release_status_name" "$release_reason; release report rendering failed" "B=$b_summary; ref=$ref_summary"
  if grep -Eq 'C311_SENTINEL_[A-Za-z0-9_-]+' "$release_report" 2>/dev/null; then
    redact < "$release_report" > "$release_report.redacted" 2>/dev/null && mv "$release_report.redacted" "$release_report" || :
    release_result="$(jq -r '.exit_codes.RELEASE_FAIL' "$POLICY_FILE")"
    release_status_name=RELEASE_FAIL
    release_reason="$TASK_ID: release report contained a raw run-scoped sentinel"
    if [[ -f "$snapshot_file" ]]; then
      jq --arg status "$release_status_name" --arg reason "$release_reason" '.status=$status | .reason=$reason' \
        "$snapshot_file" > "$snapshot_file.tmp" 2>/dev/null && mv "$snapshot_file.tmp" "$snapshot_file" || :
    fi
  fi
  [[ -n "$b_summary" ]] && print_summary_scores "$b_summary" "B " || true
  [[ -n "$ref_summary" ]] && print_summary_scores "$ref_summary" "ref-answer " || true
  printf 'report: %s\n' "$release_report"
  if [[ "$release_result" -ne 0 ]]; then
    echo "$release_reason" >&2
    exit "$release_result"
  fi
  echo "$TASK_ID: release PASS (snapshot contrast satisfied, ref-answer 100/100)"
  exit 0
fi

[[ -n "$CANDIDATE_ROOT" ]] || { usage; early_config_error "missing candidate path"; }
if [[ -d "$CANDIDATE_ROOT" ]]; then
  CANDIDATE_ROOT="$(cd "$CANDIDATE_ROOT" && pwd)"
fi
# Ordinary runs need the same process-group ownership and bounded teardown as
# release validation. Keep the historical evidence root and candidate role.
release_evidence_root="${EVIDENCE_ROOT:-$EVIDENCE_ROOT_DEFAULT}"
run_single_with_timeout "$CANDIDATE_ROOT" candidate
