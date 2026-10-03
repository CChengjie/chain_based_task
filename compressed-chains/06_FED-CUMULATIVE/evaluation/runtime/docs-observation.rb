#!/usr/bin/env ruby
# A parser capability decision, never a product requirement for OpenAPI.
require 'json'
status=Integer(ARGV.fetch(0,'200'))
begin
  document=JSON.parse(STDIN.read)
  supported=document.is_a?(Hash) && document['openapi'].is_a?(String) && document['paths'].is_a?(Hash)
rescue JSON::ParserError
  supported=false
end
puts(status==200 && !supported ? 'blocked_by_observation' : 'observable')
