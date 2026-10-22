require 'minitest/autorun';require 'open3';require 'json';require 'openssl'
class SinkSignatureAdapterTest < Minitest::Test
  SECRET='test-sink-fixture-secret-with-at-least-32-chars'
  BODY="{ \"message_id\":\"test\",\"value\":1 }\n"
  def sign(mode,body=BODY)
    output,status=Open3.capture2({'GATEWAY_SINK_SECRET'=>SECRET},'ruby',File.join(__dir__,'../runtime/sink-signature.rb'),mode,stdin_data:body)
    assert status.success?
    JSON.parse(output)
  end
  def verify(headers,body)
    expected=OpenSSL::HMAC.hexdigest('SHA256',SECRET,headers.fetch('X-Sink-Timestamp')+'.'+body)
    expected==headers.fetch('X-Sink-Signature')
  end
  def test_raw_body_binding_detects_tampering_and_json_normalization
    headers=sign('valid')
    assert verify(headers,BODY)
    refute verify(headers,JSON.generate(JSON.parse(BODY)))
    refute verify(headers,BODY+' ')
  end
  def test_expiry_and_future_partitions_preserve_valid_hmac
    {'expired'=>-301,'future'=>600,'near-past'=>-299,'near-future'=>299}.each do |mode,offset|
      before=Time.now.to_i;headers=sign(mode);after=Time.now.to_i
      assert verify(headers,BODY)
      assert_includes((before+offset)..(after+offset),headers['X-Sink-Timestamp'].to_i)
    end
  end
  def test_negative_signature_adapters_are_authentication_failures
    refute verify(sign('invalid'),BODY)
    refute verify(sign('tampered'),BODY)
  end
end
