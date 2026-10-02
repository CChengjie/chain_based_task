"""Runtime/static sources must read measured internal data, never HTTP leftovers."""
import re

def patch_runtime_observation(text, source):
    # Persistent snapshots stay redacted. Equality predicates need internal raw
    # values; their receipts contain only predicate outcome, never secret bytes.
    text=text.replace('last_static_target="$evidence_dir/compose-config.json"','last_static_target="$work_dir/compose-config.raw"')
    if 'elif [[ "$source_kind" == runtime_services_json ]]' not in text:
        branch=re.search(r'    elif \[\[ "\$source_kind" == runtime_services_json \]\]; then\n.*?(?=    elif \[\[ "\$source_kind" == candidate_delivery_notes_json)',source,re.S).group()
        marker='    elif ! last_static_target="$(resolve_candidate_path "$source_path")"; then'
        assert marker in text
        text=text.replace(marker,branch+marker,1)
    if 'elif [[ "$source_kind" == candidate_delivery_notes_json ]]' not in text:
        notes=re.search(r'    elif \[\[ "\$source_kind" == candidate_delivery_notes_json \]\]; then\n.*?(?=    else\n      if ! last_static_target=)',source,re.S).group()
        fallback='    elif ! last_static_target="$(resolve_candidate_path "$source_path")"; then'
        assert fallback in text
        text=text.replace(fallback,notes+fallback,1)
    old='''jq -s 'if length==1 and (.[0]|type)=="array" then .[0] else . end' "$work_dir/runtime-services-$sequence.raw"'''
    new='''jq -s --arg project "$project" --argjson fixture_owned "$(jq '.services["cov90-workflow-target"].labels["io.srs-bench.evaluator-fixture"]=="workflow-observer"' "$compose_file")" '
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
      ' "$work_dir/runtime-services-$sequence.raw"'''
    text=text.replace(old,new)
    marker='|| "$assertion_source_kind" == compose_config_json ]]; then'
    text=text.replace(marker,'|| "$assertion_source_kind" == compose_config_json || "$assertion_source_kind" == runtime_image_json || "$assertion_source_kind" == runtime_services_json || "$assertion_source_kind" == candidate_delivery_notes_json ]]; then')
    return text
