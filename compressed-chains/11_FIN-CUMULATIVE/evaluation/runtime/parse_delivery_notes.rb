#!/usr/bin/env ruby
# Extract the contractual YAML document. Source content is data, never commands.
require 'yaml'
require 'json'
begin
  text = File.binread(ARGV.fetch(0)).force_encoding("UTF-8")
  raise "invalid UTF-8" unless text.valid_encoding?
  blocks = text.scan(/^```yaml[ \t]*\r?\n(.*?)^```[ \t]*$/m)
  raise 'expected exactly one fenced YAML block' unless blocks.length == 1
  raw = blocks.first.first
  ast = Psych.parse_stream(raw)
  visit = lambda do |node|
    if node.is_a?(Psych::Nodes::Mapping)
      keys = node.children.each_slice(2).map { |key, _value| key.value }
      raise 'duplicate YAML mapping key' unless keys.uniq.length == keys.length
    end
    node.children&.each { |child| visit.call(child) }
  end
  visit.call(ast)
  doc = YAML.safe_load(raw, permitted_classes: [], permitted_symbols: [], aliases: false)
  raise 'top-level document must be a mapping' unless doc.is_a?(Hash)
  puts JSON.generate(doc)
rescue StandardError
  # Never print potentially sensitive source text or exception diagnostics.
  puts 'null'
  exit 1
end
