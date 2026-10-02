# frozen_string_literal: true

require 'digest'
require 'fileutils'
require 'json'
require 'minitest/autorun'
require 'open3'
require 'tmpdir'
require 'yaml'

class TraceEvaluatorTest < Minitest::Test
  ROOT = File.expand_path('..', __dir__)
  TOOL = File.join(ROOT, 'tools/trace-evaluator.rb')

  def test_current_sys_rejects_stale_source
    task = File.join(ROOT, 'compressed-chains/02_SYS-CUMULATIVE')
    _out, err, status = Open3.capture3('ruby', TOOL, '--task', task)
    refute status.success?
    assert_includes err, 'stale DAG source 02_SYS-CUMULATIVE'
    assert_includes err, Digest::SHA256.file(File.join(ROOT, 'specification-first/episodes/C311-REF-SYS/R/work-order.md')).hexdigest
  end

  def test_independently_addressable_row_is_reported_as_orphan
    Dir.mktmpdir do |directory|
      task = File.join(directory, '01_TEST-CUMULATIVE')
      work_order = File.join(directory, 'work-order.md')
      FileUtils.mkdir_p(File.join(task, 'R'))
      FileUtils.mkdir_p(File.join(task, 'evaluation'))
      File.write(work_order, "**1.1** Ordinary rule.\n\n**1.2** Each row is independently addressable by key.\n\n| Key | Value |\n| --- | --- |\n| `one` | A |\n")
      hash = Digest::SHA256.file(work_order).hexdigest
      dag = {
        'task_id' => '01_TEST-CUMULATIVE', 'behavior_file' => 'R/work-order.md',
        'behavior_sha256' => hash,
        'behavior_sources' => [{ 'task_id' => '01_TEST-CUMULATIVE', 'sha256' => hash }],
        'source_obligations' => %w[1.1 1.2].map do |locator|
          { 'obligation_id' => "01_TEST-CUMULATIVE##{locator}",
            'source' => { 'task_id' => '01_TEST-CUMULATIVE', 'locator' => locator },
            'normative' => false, 'disposition' => 'authoring_constraint', 'target_ids' => [] }
        end,
        'nodes' => []
      }
      dag['source_obligations'] << {
        'obligation_id' => '01_TEST-CUMULATIVE#1.2[missing]',
        'source' => { 'task_id' => '01_TEST-CUMULATIVE', 'locator' => '1.2[missing]' },
        'normative' => false, 'disposition' => 'authoring_constraint', 'target_ids' => []
      }
      dag_path = File.join(task, 'R/contract-dag.yaml')
      File.write(dag_path, YAML.dump(dag))
      File.write(File.join(task, 'evaluation/manifest.json'), JSON.generate({ task_id: dag['task_id'], case_order: [] }))
      File.write(File.join(task, 'evaluation/cases.json'), JSON.generate({ task_id: dag['task_id'], cases: [] }))
      File.write(File.join(task, 'evaluation/contract-evaluators.json'), JSON.generate({ task_id: dag['task_id'], sources: { dag: { sha256: Digest::SHA256.file(dag_path).hexdigest } }, nodes: [] }))
      report = File.join(directory, 'trace.json')
      _out, err, status = Open3.capture3('ruby', TOOL, '--task', task, '--source', "01_TEST-CUMULATIVE=#{work_order}", '--json', report)
      refute status.success?
      assert_includes err, '01_TEST-CUMULATIVE#1.2[one]'
      assert_includes err, '01_TEST-CUMULATIVE#1.2[missing] references absent clause'
      result = JSON.parse(File.read(report))
      assert_equal 'not_executed', result['runtime_status']
      assert result['matrix'].any? { |row| row['locator'] == '1.2[one]' && row['disposition'] == 'missing_from_dag' }

      dag['source_obligations'].reject! { |obligation| obligation['source']['locator'] == '1.2[missing]' }
      dag['source_obligations'] << {
        'obligation_id' => '01_TEST-CUMULATIVE#1.2[one]',
        'source' => { 'task_id' => '01_TEST-CUMULATIVE', 'locator' => '1.2[one]' },
        'normative' => false, 'disposition' => 'authoring_constraint', 'target_ids' => []
      }
      File.write(dag_path, YAML.dump(dag))
      File.write(File.join(task, 'evaluation/contract-evaluators.json'), JSON.generate({ task_id: dag['task_id'], sources: { dag: { sha256: Digest::SHA256.file(dag_path).hexdigest } }, nodes: [] }))
      _out, err, status = Open3.capture3('ruby', TOOL, '--task', task, '--source', "01_TEST-CUMULATIVE=#{work_order}", '--json', report)
      assert status.success?, err
      assert_equal 'valid', JSON.parse(File.read(report))['status']
    end
  end
  def test_sequence_assertion_and_unique_source_denominator
    Dir.mktmpdir do |directory|
      task = File.join(directory, 'OTHER-NODE')
      FileUtils.mkdir_p(File.join(task, 'R'))
      FileUtils.mkdir_p(File.join(task, 'evaluation'))
      source_path = File.join(directory, 'source.md')
      File.write(source_path, "**1.1** A response MUST be boolean.\n\n**1.2** A stored value MUST survive restart.\n")
      source_hash = Digest::SHA256.file(source_path).hexdigest
      dag = { 'task_id' => 'OTHER-NODE', 'behavior_file' => 'R/work-order.md',
        'behavior_sha256' => source_hash,
        'behavior_sources' => [{ 'task_id' => 'OTHER-NODE', 'resolved_path' => source_path, 'sha256' => source_hash }],
        'source_obligations' => %w[1.1 1.2].map { |locator| {
          'obligation_id' => "OTHER-NODE##{locator}", 'source' => { 'task_id' => 'OTHER-NODE', 'locator' => locator },
          'normative' => true, 'disposition' => 'supported_contract', 'target_ids' => ["N-#{locator}"] } },
        'nodes' => %w[1.1 1.2].map { |locator| { 'contract_id' => "N-#{locator}",
          'behavior_refs' => [{ 'task_id' => 'OTHER-NODE', 'provisions' => [locator] }] } } }
      dag_path = File.join(task, 'R/contract-dag.yaml')
      File.write(dag_path, YAML.dump(dag))
      File.write(File.join(task, 'evaluation/manifest.json'), JSON.generate({ task_id: 'OTHER-NODE', case_order: ['case'] }))
      assertion = { id: 'a', contract: 'invariant', rule: 'Boolean response', matcher: { predicate: '.valid|type=="boolean"' }, workorder_refs: [{ task_id: 'OTHER-NODE', provisions: ['1.1'] }] }
      File.write(File.join(task, 'evaluation/cases.json'), JSON.generate({ task_id: 'OTHER-NODE', cases: [
        { id: 'case', steps: [{ op: 'sequence', requests: [{ assertions: [assertion] }] }] }] }))
      projection = { task_id: 'OTHER-NODE', sources: { dag: { sha256: Digest::SHA256.file(dag_path).hexdigest } }, nodes: [
        { contract_id: 'N-1.1', coverage: 'active', observables: [{ observable_id: 'o', assertion_ids: ['a'] }] },
        { contract_id: 'N-1.2', coverage: 'deferred', observables: [] }] }
      File.write(File.join(task, 'evaluation/contract-evaluators.json'), JSON.generate(projection))
      report = File.join(directory, 'trace.json')
      _out, err, status = Open3.capture3('ruby', TOOL, '--task', task, '--json', report)
      assert status.success?, err
      result = JSON.parse(File.read(report))
      assert_equal 1, result.dig('summary', 'assertions')
      assert_equal 2, result.dig('summary', 'source_locator_metrics', 'total')
      assert_equal 100.0, result.dig('summary', 'source_locator_metrics', 'source_inclusion_percent')
      assert_equal 50.0, result.dig('summary', 'source_locator_metrics', 'executable_link_percent')
      assert_equal 50.0, result.dig('summary', 'source_locator_metrics', 'direct_source_assertion_percent')
      assert_equal 'not_verified', result.dig('summary', 'semantic_completeness')
      dag['source_obligations'][0]['source']['line'] = 99
      File.write(dag_path, YAML.dump(dag))
      _out, err, status = Open3.capture3('ruby', TOOL, '--task', task)
      refute status.success?
      assert_includes err, 'source line differs'
    end
  end

end
