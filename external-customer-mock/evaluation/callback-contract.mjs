import { spawn, execFileSync } from 'node:child_process'
import { createServer } from 'node:http'
import { resolve } from 'node:path'
import { mkdirSync, writeFileSync } from 'node:fs'
import { createHmac } from 'node:crypto'

const root = resolve(import.meta.dirname, '..')
// Reserve three ports: service, callback receiver, connection-failure target.
const port = Number(process.env.CIVICWORKS_CALLBACK_CONTRACT_PORT || 28282)
const receiverPort = port + 1
const token = 'callback-consumer-token'; const control = 'callback-control-token'; const run = 'callback-run'; const secret = 'callback-secret'
const bin = `/tmp/civicworks-callback-contract-${port}`
execFileSync('go', ['build', '-o', bin, './cmd/mock'], { cwd: root })
let attempts = 0; const received = []
const receiver = createServer((req, res) => { const chunks = []; req.on('data', c => chunks.push(c)); req.on('end', () => { const body = Buffer.concat(chunks); received.push({ body, eventId: req.headers['x-civicworks-event-id'], signature: req.headers['x-civicworks-signature'], receivedAt: Date.now() }); attempts++; res.statusCode = attempts <= 2 ? 500 : 204; res.end() }) })
await new Promise(r => receiver.listen(receiverPort, '127.0.0.1', r))
const proc = spawn(bin, [], { cwd: root, env: { ...process.env, MOCK_ADDR: `127.0.0.1:${port}`, CIVICWORKS_API_TOKEN: token, CIVICWORKS_CONTROL_TOKEN: control, CIVICWORKS_WEBHOOK_SECRET: secret, BENCHMARK_RUN_ID: run, MOCK_DATA_PATH: `/tmp/civicworks-callback-data-${port}` }, stdio: 'ignore' })
const base = `http://127.0.0.1:${port}`; const h = { Authorization: `Bearer ${token}`, 'X-Benchmark-Run-Id': run, 'Content-Type': 'application/json' }; const c = { Authorization: `Bearer ${control}`, 'X-Benchmark-Run-Id': run, 'Content-Type': 'application/json' }
async function ready () { for (let i=0;i<80;i++) { try { if ((await fetch(`${base}/healthz`)).ok) return } catch {} await new Promise(r=>setTimeout(r,50)) }; throw Error('not ready') }
const results = []
try {
  await ready(); await fetch(`${base}/__fixture/v1/reset`, { method:'POST', headers:c, body:'{}' })
  const create = await fetch(`${base}/api/v1/work-orders`, { method:'POST', headers:{...h,'Idempotency-Key':'callback-1'}, body: JSON.stringify({ source_case_id:'callback-case', service_request_number:'SR-CB', service_type:'TREE_MAINTENANCE', summary:'callback', department_code:'PUBLIC_WORKS', callback_url:`http://127.0.0.1:${receiverPort}/events` }) }); const order = await create.json()
  const advanced = await fetch(`${base}/__fixture/v1/work-orders/${order.work_order_id}/status`, { method:'POST', headers:c, body: JSON.stringify({status:'IN_PROGRESS'}) }); const out = await advanced.json()
  const validSig = received.length === 3 && received.every(x => x.eventId === out.event.event_id && x.body.equals(received[0].body) && x.signature === 'sha256=' + createHmac('sha256', secret).update(x.body).digest('hex'))
  const retryIntervals = received.length === 3 ? [received[1].receivedAt - received[0].receivedAt, received[2].receivedAt - received[1].receivedAt] : []
  const validSchedule = retryIntervals.length === 2 && retryIntervals[0] >= 900 && retryIntervals[1] >= 4900
  results.push({ id:'CW-CALLBACK-01-retry-signature', status: out.delivery?.acknowledged && out.delivery.attempts === 3 && validSig && validSchedule ? 'PASS':'FAIL', expected:'immediate/1s/5s attempts, final ACK, same body/event/signature', actual:{ delivery:out.delivery, received:received.length, validSig, retryIntervals, validSchedule } })
  const deliveries = await (await fetch(`${base}/__fixture/v1/deliveries`, { headers:c })).json(); const eventId = out.event.event_id
  results.push({ id:'CW-CALLBACK-02-deliveries', status: deliveries.items?.length === 3 ? 'PASS':'FAIL', expected:3, actual:deliveries.items?.length })
  const redeliver = await fetch(`${base}/__fixture/v1/events/${eventId}/redeliver`, { method:'POST', headers:c, body:'{}' }); const red = await redeliver.json()
  results.push({ id:'CW-CALLBACK-03-redeliver', status: red.acknowledged && red.attempts === 1 && received[3]?.body.equals(received[0].body) ? 'PASS':'FAIL', expected:'same event/body, one acknowledged attempt', actual:red })
  const unavailableCreate = await fetch(`${base}/api/v1/work-orders`, { method:'POST', headers:{...h,'Idempotency-Key':'callback-unavailable'}, body: JSON.stringify({ source_case_id:'callback-unavailable', service_request_number:'SR-CB-2', service_type:'TREE_MAINTENANCE', summary:'connection failure', department_code:'PUBLIC_WORKS', callback_url:`http://127.0.0.1:${receiverPort + 1}/events` }) }); const unavailableOrder = await unavailableCreate.json()
  const unavailableAdvance = await fetch(`${base}/__fixture/v1/work-orders/${unavailableOrder.work_order_id}/status`, { method:'POST', headers:c, body: JSON.stringify({status:'IN_PROGRESS'}) }); const unavailable = await unavailableAdvance.json()
  results.push({ id:'CW-CALLBACK-04-connection-failure-retry', status: !unavailable.delivery?.acknowledged && unavailable.delivery?.attempts === 3 && (unavailable.delivery?.status ?? 0) === 0 ? 'PASS':'FAIL', expected:'connection failure retried three times without acknowledgement', actual:unavailable.delivery })
} finally { proc.kill(); await new Promise(r=>receiver.close(r)); mkdirSync(resolve(root,'evaluation/artifacts'),{recursive:true}); writeFileSync(resolve(root,'evaluation/artifacts/civicworks-callback-results.json'), JSON.stringify(results,null,2)) }
console.table(results); if (results.some(x=>x.status !== 'PASS')) process.exitCode = 1
