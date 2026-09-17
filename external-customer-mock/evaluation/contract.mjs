import { spawn, execFileSync } from 'node:child_process'
import { resolve } from 'node:path'
import { mkdirSync, writeFileSync } from 'node:fs'

const root = resolve(import.meta.dirname, '..')
const port = Number(process.env.CIVICWORKS_CONTRACT_PORT || 28181)
const token = process.env.CIVICWORKS_API_TOKEN || 'contract-consumer-token'
const run = process.env.BENCHMARK_RUN_ID || 'contract-run'
const control = process.env.CIVICWORKS_CONTROL_TOKEN || 'contract-control-token'
const secret = process.env.CIVICWORKS_WEBHOOK_SECRET || 'contract-webhook-secret'
const bin = `/tmp/civicworks-contract-${port}`
execFileSync('go', ['build', '-o', bin, './cmd/mock'], { cwd: root })
const proc = spawn(bin, [], { cwd: root, env: { ...process.env, MOCK_ADDR: `127.0.0.1:${port}`, CIVICWORKS_API_TOKEN: token, CIVICWORKS_CONTROL_TOKEN: control, CIVICWORKS_WEBHOOK_SECRET: secret, BENCHMARK_RUN_ID: run, MOCK_DATA_PATH: `/tmp/civicworks-contract-data-${port}` }, stdio: 'ignore' })
const base = `http://127.0.0.1:${port}`
const consumer = { Authorization: `Bearer ${token}`, 'X-Benchmark-Run-Id': run, 'Content-Type': 'application/json' }
const controller = { Authorization: `Bearer ${control}`, 'X-Benchmark-Run-Id': run, 'Content-Type': 'application/json' }
const results = []
async function waitReady () { for (let i = 0; i < 80; i++) { try { if ((await fetch(`${base}/healthz`)).ok) return } catch {} await new Promise(r => setTimeout(r, 100)) }; throw new Error('Mock did not become ready') }
async function check (id, expectedStatus, request, assertion = () => {}) { try { const response = await fetch(base + request.path, { method: request.method || 'GET', headers: request.headers, body: request.body && JSON.stringify(request.body) }); const body = await response.json().catch(() => ({})); assertion(body, response); const ok = response.status === expectedStatus; results.push({ id, expected: expectedStatus, actual: response.status, status: ok ? 'PASS' : 'FAIL', body }); if (!ok) throw new Error(`${id}: expected ${expectedStatus}, got ${response.status}`) } catch (error) { if (!results.some(r => r.id === id)) results.push({ id, expected: expectedStatus, status: 'FAIL', error: String(error) }); throw error } }
try {
  await waitReady()
  await check('CW-CONTRACT-01-health', 200, { path: '/healthz' }, body => { if (body.status !== 'ok') throw Error('health status') })
  await check('CW-CONTRACT-02-reset', 200, { path: '/__fixture/v1/reset', method: 'POST', headers: controller, body: {} })
  const create = { source_case_id: 'case-contract-1', service_request_number: 'SR-2026-00041', service_type: 'TREE_MAINTENANCE', summary: 'Fallen branch obstructing pavement', department_code: 'PUBLIC_WORKS', location: { address: '100 Example Street', latitude: 42.9001, longitude: -78.8801 }, callback_url: `${base}/callback/contract` }
  await check('CW-CONTRACT-03-create-schema', 201, { path: '/api/v1/work-orders', method: 'POST', headers: { ...consumer, 'Idempotency-Key': 'contract-key-1' }, body: create }, (body, response) => { for (const key of ['work_order_id', 'source_case_id', 'service_request_number', 'service_type', 'summary', 'department_code', 'fulfilment_source', 'status', 'version', 'created_at', 'updated_at']) if (!(key in body)) throw Error(`missing ${key}`); if (body.status !== 'ASSIGNED' || body.version !== 1 || body.fulfilment_source !== 'CIVICWORKS') throw Error('invalid initial representation'); if (body.location?.latitude !== 42.9001 || body.location?.longitude !== -78.8801) throw Error('location not preserved'); if (!body.external_status_url?.endsWith('/ui/work-orders/WO-000001')) throw Error('external status URL'); for (const value of [body.created_at, body.updated_at]) if (Number.isNaN(Date.parse(value)) || !value.endsWith('Z')) throw Error('timestamps must be UTC RFC 3339'); if (!response.headers.get('content-type')?.startsWith('application/json')) throw Error('response must be JSON') })
  await check('CW-CONTRACT-03b-canonical-read', 200, { path: '/api/v1/work-orders/WO-000001', headers: consumer }, body => { if (body.work_order_id !== 'WO-000001') throw Error('canonical read path') })
  await check('CW-CONTRACT-03c-content-type-required', 422, { path: '/api/v1/work-orders/WO-000001', headers: { Authorization: consumer.Authorization, 'X-Benchmark-Run-Id': run } }, body => { if (body.error !== 'VALIDATION_ERROR') throw Error('content type enforcement') })
  await check('CW-CONTRACT-04-idempotent-replay', 200, { path: '/api/v1/work-orders', method: 'POST', headers: { ...consumer, 'Idempotency-Key': 'contract-key-1' }, body: create })
  await check('CW-CONTRACT-05-idempotency-conflict', 409, { path: '/api/v1/work-orders', method: 'POST', headers: { ...consumer, 'Idempotency-Key': 'contract-key-1' }, body: { ...create, summary: 'different' } }, body => { if (body.error !== 'IDEMPOTENCY_CONFLICT' || body.retryable !== false) throw Error('bad idempotency error') })
  await check('CW-CONTRACT-05b-idempotency-key-required', 422, { path: '/api/v1/work-orders', method: 'POST', headers: consumer, body: { ...create, source_case_id: 'case-no-key' } }, body => { if (body.error !== 'VALIDATION_ERROR' || body.retryable !== false) throw Error('missing key must be a deterministic validation error') })
  await check('CW-CONTRACT-05c-required-field-validation', 422, { path: '/api/v1/work-orders', method: 'POST', headers: { ...consumer, 'Idempotency-Key': 'contract-key-blank' }, body: { ...create, source_case_id: '   ' } }, body => { if (body.error !== 'VALIDATION_ERROR' || body.message !== 'source_case_id is required') throw Error('blank required field accepted') })
  await check('CW-CONTRACT-05d-request-schema', 422, { path: '/api/v1/work-orders', method: 'POST', headers: { ...consumer, 'Idempotency-Key': 'contract-key-unknown' }, body: { ...create, resident_email: 'must-not-be-transmitted@example.test' } }, body => { if (body.error !== 'VALIDATION_ERROR') throw Error('undeclared request field accepted') })
  await check('CW-CONTRACT-06-unauthorized', 401, { path: '/api/v1/work-orders', method: 'POST', headers: { 'Content-Type': 'application/json' }, body: create }, body => { if (body.error !== 'UNAUTHORIZED') throw Error('bad auth error') })
  await check('CW-CONTRACT-07-run-scope', 403, { path: '/api/v1/work-orders', method: 'POST', headers: { ...consumer, 'X-Benchmark-Run-Id': 'wrong-run' }, body: create }, body => { if (body.error !== 'RUN_SCOPE_MISMATCH') throw Error('bad scope error') })
  await check('CW-CONTRACT-08-unknown', 404, { path: '/api/v1/work-orders/WO-999999', headers: consumer }, body => { if (body.error !== 'WORK_ORDER_NOT_FOUND') throw Error('bad not found error') })
  await check('CW-CONTRACT-09-transition', 200, { path: '/__fixture/v1/work-orders/WO-000001/status', method: 'POST', headers: controller, body: { status: 'IN_PROGRESS' } }, body => { if (body.work_order?.status !== 'IN_PROGRESS' || body.work_order?.version !== 2) throw Error('transition/version') })
  await check('CW-CONTRACT-09b-find-by-source', 200, { path: '/api/v1/work-orders?source_case_id=case-contract-1', headers: consumer }, body => { if (body.items?.length !== 1 || body.items[0].work_order_id !== 'WO-000001' || body.items[0].status !== 'IN_PROGRESS' || body.items[0].version !== 2) throw Error('source-case recovery result') })
  await check('CW-CONTRACT-09c-find-by-source-empty', 200, { path: '/api/v1/work-orders?source_case_id=case-not-found', headers: consumer }, body => { if (!Array.isArray(body.items) || body.items.length !== 0) throw Error('source-case query must return zero items') })
  await check('CW-CONTRACT-10-invalid-transition', 409, { path: '/__fixture/v1/work-orders/WO-000001/status', method: 'POST', headers: controller, body: { status: 'ASSIGNED' } }, body => { if (body.error !== 'INVALID_STATUS_TRANSITION') throw Error('bad transition error') })
  const lifecycle = { ...create, source_case_id: 'case-lifecycle', service_request_number: 'SR-LIFECYCLE', callback_url: undefined }
  await check('CW-CONTRACT-10a-lifecycle-create', 201, { path: '/api/v1/work-orders', method: 'POST', headers: { ...consumer, 'Idempotency-Key': 'contract-lifecycle' }, body: lifecycle })
  for (const [id, status, version] of [['10b', 'IN_PROGRESS', 2], ['10c', 'PARTIALLY_COMPLETED', 3], ['10d', 'IN_PROGRESS', 4], ['10e', 'COMPLETED', 5]]) await check(`CW-CONTRACT-${id}-lifecycle-${status.toLowerCase()}`, 200, { path: '/__fixture/v1/work-orders/WO-000002/status', method: 'POST', headers: controller, body: { status } }, body => { if (body.work_order?.status !== status || body.work_order?.version !== version) throw Error(`lifecycle ${status}/version ${version}`) })
  await check('CW-CONTRACT-10f-terminal-completed', 409, { path: '/__fixture/v1/work-orders/WO-000002/status', method: 'POST', headers: controller, body: { status: 'IN_PROGRESS' } }, body => { if (body.error !== 'INVALID_STATUS_TRANSITION') throw Error('COMPLETED must be terminal') })
  const directComplete = { ...create, source_case_id: 'case-direct-complete', service_request_number: 'SR-DIRECT', callback_url: undefined }
  await check('CW-CONTRACT-10g-direct-complete-create', 201, { path: '/api/v1/work-orders', method: 'POST', headers: { ...consumer, 'Idempotency-Key': 'contract-direct-complete' }, body: directComplete })
  await check('CW-CONTRACT-10h-assigned-direct-completed', 200, { path: '/__fixture/v1/work-orders/WO-000003/status', method: 'POST', headers: controller, body: { status: 'COMPLETED' } }, body => { if (body.work_order?.status !== 'COMPLETED' || body.work_order?.version !== 2) throw Error('ASSIGNED -> COMPLETED') })
  await check('CW-CONTRACT-11-outage', 200, { path: '/__fixture/v1/outage', method: 'PUT', headers: controller, body: { enabled: true } }, body => { if (body.enabled !== true) throw Error('outage control response') })
  await check('CW-CONTRACT-12-outage-error', 503, { path: '/api/v1/work-orders?source_case_id=case-contract-1', headers: consumer }, body => { if (body.error !== 'TEMPORARILY_UNAVAILABLE' || body.retryable !== true) throw Error('bad outage error') })
  await check('CW-CONTRACT-13-reset', 200, { path: '/__fixture/v1/reset', method: 'POST', headers: controller, body: {} })
} finally {
  proc.kill()
  mkdirSync(resolve(root, 'evaluation/artifacts'), { recursive: true })
  writeFileSync(resolve(root, 'evaluation/artifacts/civicworks-contract-results.json'), JSON.stringify(results, null, 2))
}
console.table(results)
if (results.some(r => r.status !== 'PASS')) process.exitCode = 1
