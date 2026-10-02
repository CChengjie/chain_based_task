#!/usr/bin/env ruby
# frozen_string_literal: true

require 'digest'
require 'date'
require 'json'
require 'optparse'
require 'yaml'

ROOT = File.expand_path('..', __dir__)
options = { sources: {} }
OptionParser.new do |parser|
  parser.banner = 'Usage: ruby tools/trace-evaluator.rb --task TASK_DIR [--source TASK_ID=WORK_ORDER] [--json PATH] [--markdown PATH]'
  parser.on('--task PATH', 'Compressed chain task directory') { |value| options[:task] = value }
  parser.on('--source VALUE', 'Override a work order location: TASK_ID=PATH') do |value|
    task_id, path = value.split('=', 2)
    abort "invalid --source: #{value}" if task_id.to_s.empty? || path.to_s.empty?
    options[:sources][task_id] = File.expand_path(path)
  end
  parser.on('--json PATH', 'Write machine-readable result') { |value| options[:json] = value }
  parser.on('--markdown PATH', 'Write provision coverage matrix') { |value| options[:markdown] = value }
end.parse!
abort 'missing --task' unless options[:task]

task_dir = File.expand_path(options[:task])
dag_path = File.join(task_dir, 'R/contract-dag.yaml')
evaluation_dir = File.join(task_dir, 'evaluation')
layout_file = File.join(evaluation_dir, 'config/layout.json')
layout = File.file?(layout_file) ? JSON.parse(File.read(layout_file)).fetch('paths') : {}
read_json = ->(name) { JSON.parse(File.read(File.join(evaluation_dir, layout.fetch(name, name)))) }
dag = YAML.safe_load(File.read(dag_path), permitted_classes: [Date, Time], aliases: true)
manifest = read_json.call('manifest.json')
projection = read_json.call('contract-evaluators.json')
cases = read_json.call('cases.json')
errors = []
warnings = []
task_id = dag.fetch('task_id')
errors << "manifest task_id differs from DAG: #{manifest['task_id']}" unless manifest['task_id'] == task_id
errors << "projection task_id differs from DAG: #{projection['task_id']}" unless projection['task_id'] == task_id
errors << "cases task_id differs from DAG: #{cases['task_id']}" unless cases['task_id'] == task_id

sources = {}
dag.fetch('behavior_sources').each do |source|
  id = source.fetch('task_id')
  stage = id[/\A\d+_([A-Z]+)-CUMULATIVE\z/, 1]
  default = stage && File.join(ROOT, 'specification-first/episodes', "C311-REF-#{stage}", 'R/work-order.md')
  declared = source['resolved_path'] || source['path']
  declared = File.expand_path(declared, ROOT) if declared
  local = File.join(ROOT, 'compressed-chains', id, 'R/work-order.md')
  path = options[:sources][id] || declared || (File.file?(local) ? local : default)
  unless path && File.file?(path)
    errors << "missing source work order for #{id}: #{path || 'unknown path'}"
    next
  end
  actual = Digest::SHA256.file(path).hexdigest
  errors << "stale DAG source #{id}: expected #{source['sha256']}, actual #{actual} (#{path})" unless source['sha256'] == actual
  text = File.read(path)
  provisions = {}
  current_clause = nil
  addressable_table = false
  first_table_row = false
  text.each_line.with_index(1) do |line, number|
    match = line.match(/^\*\*(\d+\.\d+(?:\([a-z]\))?)\*\*/)
    if match
      current_clause = match[1]
      addressable_table = line.include?('Each row is independently addressable')
      first_table_row = addressable_table
      provisions[current_clause] = { line: number, text: line.strip }
      next
    end
    next unless addressable_table && current_clause && line.start_with?('|')
    if first_table_row
      first_table_row = false
      next
    end
    cells = line.split('|').map(&:strip).reject(&:empty?)
    next if cells.length < 2 || cells[0] == 'Input' || cells[0] == 'Family' || cells[0] == 'Vocabulary' || cells[0].match?(/\A-+\z/)
    key = cells[0].delete('`')
    provisions["#{current_clause}[#{key}]"] = { line: number, text: line.strip }
  end
  # Lettered clauses commonly start on their own line under a numbered provision.
  text.each_line.with_index(1) do |line, number|
    match = line.match(/^\*\*\(([a-z])\)\*\*/)
    next unless match
    preceding = provisions.keys.reverse.find { |key| provisions[key][:line] < number && key.match?(/\A\d+\.\d+\z/) }
    provisions["#{preceding}(#{match[1]})"] = { line: number, text: line.strip } if preceding
  end
  source_lines = text.lines
  starts = provisions.values.map { |clause| clause[:line] }.sort.uniq
  provisions.each_value do |clause|
    finish = starts.find { |line| line > clause[:line] }
    clause[:end_line] = (finish || source_lines.length + 1) - 1
    clause[:source_text] = source_lines[(clause[:line] - 1)..(clause[:end_line] - 1)].join
    clause[:text_sha256] = Digest::SHA256.hexdigest(clause[:source_text])
  end
  sources[id] = { path: path, sha256: actual, provisions: provisions }
end

current = sources[task_id]
errors << 'DAG behavior_sha256 does not match current work order' if current && dag['behavior_sha256'] != current[:sha256]
errors << 'DAG behavior_file is not R/work-order.md' unless dag['behavior_file'] == 'R/work-order.md'

nodes = dag.fetch('nodes')
node_ids = nodes.map { |node| node.fetch('contract_id') }
errors << 'duplicate Contract Node ID in DAG' unless node_ids.uniq.length == node_ids.length
node_by_id = nodes.to_h { |node| [node.fetch('contract_id'), node] }
obligations = dag.fetch('source_obligations')
obligation_ids = obligations.map { |obligation| obligation.fetch('obligation_id') }
errors << 'duplicate source obligation ID in DAG' unless obligation_ids.uniq.length == obligation_ids.length
obligation_by_ref = {}
obligations.each do |obligation|
  source = obligation.fetch('source')
  id = source.fetch('task_id')
  locator = source.fetch('locator').to_s
  base = locator.sub(/#split-\d+\z/, '')
  errors << "source obligation #{obligation['obligation_id']} references absent clause #{id}##{locator}" if sources[id] && !sources[id][:provisions].key?(base)
  clause = sources.dig(id, :provisions, base)
  if clause
    errors << "source line differs for #{obligation['obligation_id']}" if source['line'] && source['line'] != clause[:line]
    errors << "source end_line differs for #{obligation['obligation_id']}" if source['end_line'] && source['end_line'] != clause[:end_line]
    errors << "source text differs for #{obligation['obligation_id']}" if source['text_sha256'] && source['text_sha256'] != clause[:text_sha256]
  end
  key = [id, locator]
  errors << "duplicate source obligation locator #{id}##{locator}" if obligation_by_ref.key?(key) && !obligation['obligation_id'].include?('#split-')
  obligation_by_ref[key] = obligation
  targets = obligation.fetch('target_ids')
  targets.each { |target| errors << "#{obligation['obligation_id']} targets absent contract #{target}" unless node_by_id.key?(target) }
  targets.each do |target|
    node = node_by_id[target]
    next unless node && obligation['disposition'] == 'supported_contract'
    cited = node.fetch('behavior_refs', []).any? do |reference|
      reference['task_id'] == id && reference.fetch('provisions', []).map(&:to_s).include?(locator)
    end
    errors << "#{obligation['obligation_id']} targets #{target} but the node does not cite that clause" unless cited
  end
  if obligation['normative'] && obligation['disposition'] == 'supported_contract' && targets.empty?
    errors << "supported obligation has no contract: #{obligation['obligation_id']}"
  end
end

sources.each do |id, source|
  source[:provisions].each_key do |locator|
    next if obligation_by_ref.key?([id, locator]) || obligation_by_ref.keys.any? { |task, value| task == id && value.start_with?("#{locator}#split-") }
    errors << "work order clause omitted from DAG inventory: #{id}##{locator}"
  end
end

nodes.each do |node|
  node.fetch('behavior_refs', []).each do |reference|
    reference.fetch('provisions').each do |locator|
      key = [reference.fetch('task_id'), locator.to_s]
      errors << "#{node['contract_id']} references missing obligation #{key.join('#')}" unless obligation_by_ref.key?(key) || obligation_by_ref.keys.any? { |id, value| id == key[0] && value.start_with?("#{key[1]}#split-") }
    end
  end
end

projection_nodes = projection.fetch('nodes')
projected_ids = projection_nodes.map { |node| node.fetch('contract_id') }
errors << 'duplicate Contract Node ID in evaluator projection' unless projected_ids.uniq.length == projected_ids.length
(node_ids - projected_ids).each { |id| errors << "DAG contract has no evaluator projection: #{id}" }
(projected_ids - node_ids).each { |id| errors << "evaluator projection has no DAG contract: #{id}" }
if projection.dig('sources', 'dag', 'sha256') != Digest::SHA256.file(dag_path).hexdigest
  errors << 'evaluator projection is bound to a different DAG SHA-256'
end

case_ids = cases.fetch('cases').map { |item| item.fetch('id') }
errors << 'duplicate case ID' unless case_ids.uniq.length == case_ids.length
errors << 'manifest case_order differs from cases.json' unless manifest.fetch('case_order').sort == case_ids.sort
assertion_to_case = {}
allowed_contracts = %w[exact invariant normalized alternative relational]
cases.fetch('cases').each do |item|
  item.fetch('steps').each do |step|
    steps = step['op'] == 'sequence' ? step.fetch('requests', []) : [step]
    steps.flat_map { |entry| entry.fetch('assertions', []) }.each do |assertion|
      id = assertion.fetch('id')
      errors << "duplicate assertion ID: #{id}" if assertion_to_case.key?(id)
      assertion_to_case[id] = { case_id: item['id'], contract: assertion['contract'], rule: assertion['rule'], matcher: assertion['matcher'], source_refs: assertion.fetch('workorder_refs', []) + (assertion.dig('source', 'provisions').is_a?(Array) ? assertion.dig('source', 'provisions') : []) }
      errors << "unknown assertion contract type: #{id}=#{assertion['contract']}" unless allowed_contracts.include?(assertion['contract'])
    end
  end
end

direct_assertion_refs = Hash.new { |hash, key| hash[key] = [] }
assertion_to_case.each do |assertion_id, entry|
  entry[:source_refs].each do |reference|
    next unless reference.is_a?(Hash)
    id = reference['task_id']
    locators = reference['provisions'] || [reference['locator']]
    locators.each do |locator|
      key = [id, locator.to_s]
      unless sources.dig(id, :provisions)&.key?(locator.to_s)
        errors << "assertion #{assertion_id} directly cites absent source #{key.join('#')}"
      end
      direct_assertion_refs[key] << assertion_id
    end
  end
end

projection_by_id = projection_nodes.to_h { |node| [node['contract_id'], node] }
assertion_users = Hash.new { |hash, key| hash[key] = [] }
projection_nodes.each do |node|
  runnable = false
  node.fetch('observables', []).each do |observable|
    if node['coverage'] == 'active' && observable.fetch('assertion_ids', []).empty?
      errors << "active contract #{node['contract_id']} has unasserted observable #{observable['observable_id']}"
    end
    observable.fetch('assertion_ids', []).each do |id|
      errors << "#{node['contract_id']} references absent assertion #{id}" unless assertion_to_case.key?(id)
      assertion_users[id] << node['contract_id']
      runnable = true if assertion_to_case.key?(id)
    end
  end
  errors << "active contract #{node['contract_id']} has no runnable case" if node['coverage'] == 'active' && !runnable
end
assertion_to_case.each_key do |id|
  warnings << "case assertion has no Contract Node: #{id}" if assertion_users[id].empty?
end

matrix = obligations.map do |obligation|
  id = obligation.dig('source', 'task_id')
  locator = obligation.dig('source', 'locator').to_s
  targets = obligation.fetch('target_ids')
  selected = targets.map { |target| projection_by_id[target] }.compact
  assertion_ids = selected.flat_map { |node| node.fetch('observables', []).flat_map { |observable| observable.fetch('assertion_ids', []) } }.uniq
  linked_cases = assertion_ids.map { |assertion| assertion_to_case[assertion]&.fetch(:case_id) }.compact.uniq
  {
    obligation_id: obligation['obligation_id'], source_task: id, locator: locator,
    source_line: sources.dig(id, :provisions, locator.sub(/#split-\d+\z/, ''), :line),
    source_end_line: sources.dig(id, :provisions, locator.sub(/#split-\d+\z/, ''), :end_line),
    source_text_sha256: sources.dig(id, :provisions, locator.sub(/#split-\d+\z/, ''), :text_sha256),
    disposition: obligation['disposition'], normative: obligation['normative'], contract_ids: targets,
    coverage: selected.map { |node| node['coverage'] }.uniq, assertion_ids: assertion_ids,
    case_ids: linked_cases, contract_types: assertion_ids.map { |assertion| assertion_to_case[assertion]&.fetch(:contract) }.compact.uniq,
    expected: selected.map { |node| node['validation_expectations'] }.uniq,
    expected_assertions: assertion_ids.map { |assertion| { id: assertion, rule: assertion_to_case.dig(assertion, :rule), matcher: assertion_to_case.dig(assertion, :matcher) } }
  }
end
sources.each do |id, source|
  source[:provisions].each do |locator, clause|
    next if obligation_by_ref.key?([id, locator]) || obligation_by_ref.keys.any? { |task, value| task == id && value.start_with?("#{locator}#split-") }
    matrix << {
      obligation_id: nil, source_task: id, locator: locator, source_line: clause[:line],
      disposition: 'missing_from_dag', normative: nil, contract_ids: [], coverage: [],
      assertion_ids: [], case_ids: [], contract_types: [], expected: [], expected_assertions: []
    }
  end
end

# Metrics are deduplicated against the actual source locator denominator.
# Neither linked assertions nor active declarations certify semantic completeness.
locator_rows = sources.flat_map do |id, source|
  source[:provisions].map do |locator, clause|
    rows = matrix.select { |row| row[:source_task] == id && row[:locator].sub(/#split-\d+\z/, '') == locator }
    targets = rows.flat_map { |row| row[:contract_ids] }.uniq
    selected = targets.map { |target| projection_by_id[target] }.compact
    { source_task: id, locator: locator, line: clause[:line], end_line: clause[:end_line],
      inventoried: rows.any? { |row| row[:disposition] != 'missing_from_dag' },
      normative: rows.any? { |row| row[:normative] == true },
      linked: rows.any? { |row| !row[:case_ids].empty? },
      direct_assertion_ids: direct_assertion_refs[[id, locator]].uniq,
      all_targets_declared_active: !selected.empty? && selected.all? { |node| node['coverage'] == 'active' } }
  end
end
percent = ->(count, total) { total.zero? ? nil : (100.0 * count / total).round(2) }
locator_metrics = ->(rows) do
  total = rows.length
  inventoried = rows.count { |row| row[:inventoried] }
  linked = rows.count { |row| row[:linked] }
  active = rows.count { |row| row[:all_targets_declared_active] }
  direct = rows.count { |row| !row[:direct_assertion_ids].empty? }
  { total: total, inventoried: inventoried, source_inclusion_percent: percent.call(inventoried, total),
    with_linked_assertions: linked, executable_link_percent: percent.call(linked, total),
    with_direct_source_assertions: direct, direct_source_assertion_percent: percent.call(direct, total),
    all_targets_declared_active: active, active_declaration_percent: percent.call(active, total) }
end
summary = {
  clauses: sources.transform_values { |source| source[:provisions].length },
  source_obligations: obligations.length, contracts: nodes.length, cases: case_ids.length,
  assertions: assertion_to_case.length,
  dispositions: matrix.group_by { |row| row[:disposition] }.transform_values(&:length),
  coverage: projection_nodes.group_by { |node| node['coverage'] }.transform_values(&:length),
  obligations_with_executable_assertions: matrix.count { |row| !row[:case_ids].empty? },
  source_locator_metrics: locator_metrics.call(locator_rows),
  normative_locator_metrics: locator_metrics.call(locator_rows.select { |row| row[:normative] }),
  per_source_locator_metrics: locator_rows.group_by { |row| row[:source_task] }.transform_values { |rows| locator_metrics.call(rows) },
  semantic_completeness: 'not_verified'
}
result = { schema: 'fde-workorder-evaluator-trace-v1', task_id: task_id, status: errors.empty? ? 'valid' : 'invalid', runtime_status: 'not_executed', sources: sources.transform_values { |source| source.slice(:path, :sha256) }, summary: summary, locator_matrix: locator_rows, limitations: ['Executable links and active registry declarations are not verified complete assertion coverage.', 'The inventory adapter parses numbered provisions, lettered subclauses and independently addressable table rows; unnumbered obligations and annexes require independent review.', 'Structural parent links do not transfer runtime evidence.', 'No candidate execution or negative discrimination is performed by this tool.'], errors: errors, warnings: warnings, matrix: matrix }

File.write(options[:json], JSON.pretty_generate(result) + "\n") if options[:json]
if options[:markdown]
  lines = ["# #{task_id} work order / evaluator trace", '', "Status: **#{result[:status]}**. Mapping is not proof that a runtime assertion passed.", '', "Clauses: #{summary[:clauses]}; contracts: #{summary[:contracts]}; cases: #{summary[:cases]}; assertions: #{summary[:assertions]}.", '', '| Source clause | Disposition | Contract coverage | Contract nodes | Case IDs | Assertion types |', '| --- | --- | --- | --- | --- | --- |']
  matrix.each do |row|
    lines << "| #{row[:source_task]}##{row[:locator]} | #{row[:disposition]} | #{row[:coverage].join(', ')} | #{row[:contract_ids].join(', ')} | #{row[:case_ids].join(', ')} | #{row[:contract_types].join(', ')} |"
  end
  lines.concat(['', '## Coverage metrics', '', 'Percentages use unique source locators, not Contract Node counts. Executable association is not semantic completeness.', '', "Source inclusion: #{summary[:source_locator_metrics][:source_inclusion_percent]}%; executable association: #{summary[:source_locator_metrics][:executable_link_percent]}%; active declarations: #{summary[:source_locator_metrics][:active_declaration_percent]}%.", '', '## Validation errors', '', *(errors.empty? ? ['None.'] : errors.map { |error| "- #{error}" })])
  File.write(options[:markdown], lines.join("\n") + "\n")
end
puts "#{task_id}: #{result[:status]}, #{errors.length} error(s), #{warnings.length} warning(s); #{summary[:obligations_with_executable_assertions]}/#{summary[:source_obligations]} obligations have linked cases"
errors.first(15).each { |error| warn "ERROR: #{error}" }
exit(errors.empty? ? 0 : 1)
