import { spawn, execFileSync } from 'node:child_process'
import { resolve } from 'node:path'
const root = resolve(import.meta.dirname, '..'); const port = Number(process.env.FEDERATION_CONTRACT_PORT || 28382); const bin = `/tmp/city311-federation-${port}`
execFileSync('go', ['build', '-o', bin, './cmd/mock'], { cwd: root })
const p = spawn(bin, [], { cwd: root, env: {...process.env, MOCK_ADDR:`127.0.0.1:${port}`, MOCK_DATA_PATH:`/tmp/city311-federation-${port}`}, stdio:'ignore' }); const base = `http://127.0.0.1:${port}`
for (let i=0;i<80;i++) { try { if ((await fetch(`${base}/healthz`)).ok) break } catch {} await new Promise(r=>setTimeout(r,50)) }
const results=[]; try { const metadata=await fetch(`${base}/identity/saml/metadata`); const assertion=await fetch(`${base}/identity/saml/sso?email=resident%40example.test`); const body=await assertion.json(); results.push({id:'FED-SAML-METADATA',status:metadata.status===200&&metadata.headers.get('content-type')?.includes('samlmetadata')?'PASS':'FAIL'}); results.push({id:'FED-SAML-ASSERTION',status:assertion.status===200&&body.saml_response&&body.email==='resident@example.test'?'PASS':'FAIL'}); } finally { p.kill() }
console.table(results); if (results.some(x=>x.status==='FAIL')) process.exitCode=1
