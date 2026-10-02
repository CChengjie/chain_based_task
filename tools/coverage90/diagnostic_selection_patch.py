"""Exact case selection for diagnostic runs; never valid release evidence."""

def patch_diagnostic_selection(text):
    text=text.replace('$case.steps[]? | .assertions[]? |', '$case.steps | .. | objects | .assertions? // empty | .[] |')
    if 'coverage90 diagnostic selection' in text:
        return text
    text=text.replace('    [[ -z "${EVAL_CASE_PREFIX:-}" || "$id" == "$EVAL_CASE_PREFIX"* ]] || continue\n','')
    marker='[[ "$MODE" == candidate || "$MODE" == release || "$MODE" == validate ]] || early_config_error "unsupported mode: $MODE"'
    assert marker in text
    text=text.replace(marker,marker+'''\n# coverage90 diagnostic selection is forbidden at the release boundary.
[[ -z "${EVAL_CASE_PREFIX:-}" ]] || early_config_error "EVAL_CASE_PREFIX is unsupported; use explicit diagnostic EVAL_CASE_IDS"
[[ "$MODE" != release || -z "${EVAL_CASE_IDS:-}" ]] || early_config_error "EVAL_CASE_IDS is diagnostic only; release requires the complete case set"
''',1)
    marker='if [[ "$MODE" == validate ]]; then\n  printf'
    selection='''DIAGNOSTIC_CASE_SELECTION=false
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

'''
    assert marker in text
    text=text.replace(marker,selection+marker,1)
    marker='''  while read -r id <&9; do
    run_case "$id"
  done 9< <(jq -er '.case_order[]' "$MANIFEST_FILE") </dev/null'''
    loop='''  if [[ "$DIAGNOSTIC_CASE_SELECTION" == true ]]; then
    jq -n --argjson selected "$DIAGNOSTIC_CASE_IDS_JSON" '{schema:"coverage90-case-selection-v1",full_evidence:false,release_eligible:false,selected_case_ids:$selected,omitted_assertion_status:"NOT_EVALUATED"}' > "$evidence_dir/case-selection.json"
    # Explicit omission records retain all declarations without running or
    # claiming any excluded assertion. One jq pass avoids per-record probes.
    jq -c --argjson selected "$DIAGNOSTIC_CASE_IDS_JSON" '
      .cases[] | select(.id as $id | ($selected|index($id))==null) as $case |
      $case.steps | .. | objects | .assertions? // empty | .[] |
      {assertion_id:.id,case_id:$case.id,scope:$case.scope,stage:($case.stage//"diagnostic"),status:"NOT_EVALUATED",contract:(.contract//"invariant"),contract_id:null,observable_id:null,matcher:(.matcher//{}),matched_branch:null,expected:"declared assertion",actual:"not evaluated",reason:"excluded by exact diagnostic selection; not full evidence",failure_category:null,hard:false,applicable:false,evidence:null}
    ' "$CASES_FILE" >> "$assertions_file"
  fi
  while read -r id <&9; do
    if [[ "$DIAGNOSTIC_CASE_SELECTION" == true ]] && ! jq -e --arg id "$id" 'index($id)!=null' <<< "$DIAGNOSTIC_CASE_IDS_JSON" >/dev/null; then continue; fi
    run_case "$id"
  done 9< <(jq -er '.case_order[]' "$MANIFEST_FILE") </dev/null'''
    assert marker in text
    text=text.replace(marker,loop,1)
    text=text.replace('  if [[ "$role" == ref ]]; then\n    baseline_count=', '  if [[ "$role" == ref && "$DIAGNOSTIC_CASE_SELECTION" != true ]]; then\n    baseline_count=',1)
    marker='    rm -rf "$work_dir"\n    if [[ "$role" == candidate ]]; then'
    assert marker in text
    text=text.replace(marker,'''    if [[ "$DIAGNOSTIC_CASE_SELECTION" == true && -f "$summary_file" ]]; then
      jq --argjson selected "$DIAGNOSTIC_CASE_IDS_JSON" '
        . + {execution_scope:"diagnostic_subset",full_evidence:false,release_eligible:false,selected_case_ids:$selected,diagnostic_original_status:.status,diagnostic_assertion_score:.assertion_score} |
        .status="DIAGNOSTIC_NOT_FULL_EVIDENCE" | .score=null | .assertion_score=null |
        .score_breakdown.inherited.score=null | .score_breakdown.current.score=null |
        .limitations=((.limitations//[])+["Exact diagnostic case subset; excluded assertions are NOT_EVALUATED; cannot certify full coverage or release."])
      ' "$summary_file" > "$summary_file.selection" && mv "$summary_file.selection" "$summary_file"
    fi
'''+marker,1)
    return text
