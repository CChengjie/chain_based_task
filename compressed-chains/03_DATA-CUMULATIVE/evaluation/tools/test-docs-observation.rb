require 'minitest/autorun';require 'open3'
class DocumentationObservationTest < Minitest::Test
 def classify(status,body)
  out,result=Open3.capture2('ruby',File.join(__dir__,'../runtime/docs-observation.rb'),status.to_s,stdin_data:body)
  assert result.success?
  out.strip
 end
 def test_valid_alternative_formats_are_not_product_failures
  assert_equal 'blocked_by_observation',classify(200,'<html><p>GET /api/docs is public.</p></html>')
  assert_equal 'blocked_by_observation',classify(200,'{"operations":[{"route":"/api/docs","method":"GET","auth":"public"}]}')
 end
 def test_openapi_can_be_observed_but_missing_endpoint_is_not_excused
  assert_equal 'observable',classify(200,'{"openapi":"3.0.3","paths":{}}')
  assert_equal 'observable',classify(404,'{"error":"NOT_FOUND"}')
 end
end
