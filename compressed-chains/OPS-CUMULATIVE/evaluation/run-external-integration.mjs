import { request } from '/Users/xiang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs'
import { execFileSync, spawn } from 'node:child_process'
import { mkdtempSync, mkdirSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'

const chain = resolve(import.meta.dirname, '..')
const repo = resolve(chain, '../..')
const appDir = resolve(chain, 'ref-answer/customer-system')
const mockDir = resolve(repo, 'external-customer-mock')
const work = mkdtempSync(join(tmpdir(), 'c311-ops-integration-'))
const appPort = Number(process.env.OPS_APP_PORT || 19931)
const mockPort = Number(process.env.OPS_MOCK_PORT || 19932)
const runID = 'ops-external-integration'
const consumerToken = 'ops-consumer-token'
const controlToken = 'ops-control-token'
const secret = 'ops-webhook-secret'

function build(dir, name, pkg = './cmd/app') {
  const bin = join(work, name)
  execFileSync('go', ['build', '-o', bin, pkg], { cwd: dir })
  return bin
}
async function ready(ctx, url) {
  for (let i = 0; i < 100; i++) {
    try { if ((await ctx.get(url, { timeout: 300 })).status() === 200) return } catch {}
    await new Promise(r => setTimeout(r, 100))
  }
  throw new Error(`service not ready: ${url}`)
}
async function main() {
  const mock = spawn(build(mockDir, 'customer-mock', './cmd/mock'), [], { cwd: mockDir, env: { ...process.env, MOCK_ADDR:`127.0.0.1:${mockPort}`, MOCK_DATA_PATH:join(work, 'mock-data'), CIVICWORKS_API_TOKEN:consumerToken, CIVICWORKS_CONTROL_TOKEN:controlToken, BENCHMARK_RUN_ID:runID, CIVICWORKS_WEBHOOK_SECRET:secret }, stdio:'ignore' })
  const app = spawn(build(appDir, 'ops-app'), [], { cwd:appDir, env:{ ...process.env, HTTP_ADDR:`127.0.0.1:${appPort}`, CIVICWORKS_WEBHOOK_SECRET:secret }, stdio:'ignore' })
  const ctx = await request.newContext()
  try {
    await ready(ctx, `http://127.0.0.1:${mockPort}/healthz`)
    await ready(ctx, `http://127.0.0.1:${appPort}/healthz`)
    const consumerHeaders = { Authorization:`Bearer ${consumerToken}`, 'X-Benchmark-Run-Id':runID, 'Content-Type':'application/json' }
    const controlHeaders = { Authorization:`Bearer ${controlToken}`, 'X-Benchmark-Run-Id':runID, 'Content-Type':'application/json' }
    const created = await ctx.post(`http://127.0.0.1:${mockPort}/api/v1/work-orders`, { headers:{...consumerHeaders, 'Idempotency-Key':'ops-callback-1'}, data:{ source_case_id:'OPS-SR-1', service_request_number:'SR-2026-00041', service_type:'POTHOLE', summary:'Callback integration verification', department_code:'PW', callback_url:`http://127.0.0.1:${appPort}/api/v1/ops/recovery/callback` } })
    const order = await created.json()
    const advanced = await ctx.post(`http://127.0.0.1:${mockPort}/__fixture/v1/work-orders/${order.work_order_id}/advance`, { headers:controlHeaders, data:{status:'IN_PROGRESS'} })
    const advanceBody = await advanced.json()
    const deliveries = await ctx.get(`http://127.0.0.1:${mockPort}/__fixture/v1/deliveries`, { headers:controlHeaders })
    const deliveryBody = await deliveries.json()
    const redelivered = await ctx.post(`http://127.0.0.1:${mockPort}/__fixture/v1/events/${advanceBody.event.event_id}/redeliver`, { headers:controlHeaders, data:{} })
    const redeliveryBody = await redelivered.json()
    const rows = [
      { id:'OPS-EXT-01', expected:'CivicWorks create 201', actual:created.status(), status:created.status()===201?'PASS':'FAIL' },
      { id:'OPS-EXT-02', expected:'signed callback acknowledged', actual:advanceBody.delivery, status:advanceBody.delivery?.acknowledged===true?'PASS':'FAIL' },
      { id:'OPS-EXT-03', expected:'delivery observable in Mock', actual:deliveryBody, status:deliveryBody.items?.some(x=>x.acknowledged)?'PASS':'FAIL' },
      { id:'OPS-EXT-04', expected:'duplicate callback idempotently acknowledged', actual:redeliveryBody, status:redeliveryBody.acknowledged===true?'PASS':'FAIL' },
    ]
    mkdirSync(resolve(chain,'evaluation/artifacts'),{recursive:true})
    writeFileSync(resolve(chain,'evaluation/artifacts/ops-external-integration-results.json'),JSON.stringify({run_id:runID, rows},null,2))
    console.table(rows)
    if(rows.some(x=>x.status==='FAIL')) process.exitCode=1
  } finally { await ctx.dispose(); app.kill('SIGTERM'); mock.kill('SIGTERM') }
}
main().catch(e=>{console.error(e);process.exitCode=1})
