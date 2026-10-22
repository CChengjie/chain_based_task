#!/usr/bin/env ruby
# Test observation adapter: sign the transmitted bytes, never parsed JSON.
require 'openssl'; require 'json'
mode=ARGV.fetch(0); body=STDIN.read;secret=ENV.fetch('GATEWAY_SINK_SECRET')
raise 'sink signing fixture unavailable' if secret.empty?
# Keep the invalid future request outside the server's 300-second window even
# after ordinary transport/transaction-queue delay. Boundary probes are separate.
offset={'valid'=>0,'invalid'=>0,'expired'=>-301,'future'=>600,'near-past'=>-299,'near-future'=>299,'tampered'=>0}.fetch(mode)
timestamp=(Time.now.to_i+offset).to_s
signed_body=mode=='tampered' ? body+' ' : body
signature=OpenSSL::HMAC.hexdigest('SHA256',secret,timestamp+'.'+signed_body)
signature='0'*64 if mode=='invalid'
puts JSON.generate({'X-Sink-Timestamp'=>timestamp,'X-Sink-Signature'=>signature})
