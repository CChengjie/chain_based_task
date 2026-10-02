#!/usr/bin/env ruby
# Parse delivered text as data; never execute a command named by the notes.
require 'yaml'
require 'json'
text = File.read(ARGV.fetch(0))
blocks = text.scan(/^```yaml[ \t]*\r?\n(.*?)^```[ \t]*\r?$/m).map(&:first)
output = { 'yaml_block_count' => blocks.length, 'parse_ok' => false, 'data' => nil }
if blocks.length == 1
  begin
    data = YAML.safe_load(blocks.first, permitted_classes: [], permitted_symbols: [], aliases: false)
    output['parse_ok'] = data.is_a?(Hash)
    output['data'] = data
  rescue Psych::Exception => e
    output['parse_error_type'] = e.class.name
  end
end
puts JSON.generate(output)
