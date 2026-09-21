import { request } from 'playwright'
import { execFileSync, spawn } from 'node:child_process'
import { mkdirSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'

// FND behavior-contract checks. Set FND_BASE_URL to test an already running
// compose deployment; otherwise the script builds and starts ref-answer.
const chain = resolve(import.meta.dirname, '..')
const appDir = resolve(chain, 'ref-answer/customer-system')
const port = Number(process.env.FND_API_PORT || 19961)
const base = process.env.FND_BASE_URL || `http://127.0.0.1:${port}`
const supplied = Boolean(process.env.FND_BASE_URL)
const env = {
  ...process.env,
  HTTP_ADDR: `127.0.0.1:${port}`,
  APP_BASE_URL: `http://127.0.0.1:${port}`,
  APP_ENV: process.env.APP_ENV || 'test',
  BUILD_VERSION: process.env.BUILD_VERSION || 'fnd-evaluation',
  DATABASE_URL: process.env.DATABASE_URL || 'postgres://fnd:fnd@127.0.0.1:5432/fnd?sslmode=disable',
  DATA_PATH: process.env.DATA_PATH || '/tmp/c311-fnd-evaluation',
  METRICS_USER: process.env.METRICS_USER || process.env.HTTP_METRICS_USERNAME || 'metrics',
  METRICS_PASSWORD: process.env.METRICS_PASSWORD || process.env.HTTP_METRICS_PASSWORD || 'metrics-test',
  HTTP_METRICS: 'true',
  HTTP_METRICS_NAME: 'city311-test',
  HTTP_METRICS_USERNAME: process.env.METRICS_USER || 'metrics',
  HTTP_METRICS_PASSWORD: process.env.METRICS_PASSWORD || 'metrics-test',
  LOG_LEVEL: 'info',
}

const sleep = ms => new Promise(resolveSleep => setTimeout(resolveSleep, ms))
async function waitReady(ctx) {
  for (let i = 0; i < 100; i += 1) {
    try {
      if ((await ctx.get(`${base}/healthz`, { timeout: 300 })).status() < 500) return
    } catch {}
    await sleep(100)
  }
  throw new Error(`service is not ready: ${base}`)
}

async function main() {
  let child
  if (!supplied) {
    const bin = `/tmp/c311-fnd-api-${process.pid}`
    execFileSync('go', ['build', '-o', bin, './cmd/app'], { cwd: appDir })
    child = spawn(bin, [], { cwd: appDir, env, stdio: 'ignore' })
  }
  const ctx = await request.newContext()
  const rows = []
  const check = async (id, provision, method, path, expected, options = {}, assertion = () => true) => {
    try {
      const response = await ctx.fetch(`${base}${path}`, { method, ...options })
      const text = await response.text()
      let body
      try { body = JSON.parse(text) } catch { body = text }
      const ok = response.status() === expected && assertion(body, response)
      rows.push({ id, provision, expected, actual: response.status(), status: ok ? 'PASS' : 'FAIL', body })
    } catch (error) {
      rows.push({ id, provision, expected, actual: 'ERROR', status: 'FAIL', error: String(error) })
    }
  }
  try {
    await waitReady(ctx)
    await check('FND-API-01', '5.1-5.4', 'GET', '/healthz', 200, {}, body => body?.status === 'ok' && body?.database === 'ok')
    await check('FND-API-02', '5.5-5.12', 'GET', '/readyz', 200, {}, body => body?.status === 'ready' || body?.database === 'configured' || body?.database === 'ok')
    await check('FND-API-03', '2.2-2.6', 'GET', '/api/v1/system/info', 200, {}, body => Boolean(body?.build || body?.version))
    await check('FND-API-04', '4.1-4.7', 'GET', '/api/v1/runtime/config/check', 200, {}, body => body?.status === 'valid')
    await check('FND-API-05', '6.1-6.4', 'POST', '/api/v1/runtime/error', 422, {}, body => Boolean(body?.error && body?.message && typeof body?.retryable === 'boolean'))
    await check('FND-API-06', '7.1-7.6', 'GET', '/healthz', 200, { headers: { 'X-Request-ID': '11111111-1111-4111-8111-111111111111' } }, (_, response) => response.headers()['x-request-id'] === '11111111-1111-4111-8111-111111111111')
    await check('FND-API-07', '8.1-8.9', 'GET', '/metrics', 401, {}, body => typeof body === 'string' || body?.error === 'UNAUTHORIZED')
    const basic = `Basic ${Buffer.from(`${env.METRICS_USER}:${env.METRICS_PASSWORD}`).toString('base64')}`
    await check('FND-API-08', '8.1-8.9', 'GET', '/metrics', 200, { headers: { Authorization: basic } }, body => String(body).includes('chi_requests_total'))
    await check('FND-API-09', '10.1-10.3', 'POST', '/api/v1/runtime/sentinel', 201, { data: {} }, body => body?.status === 'stored' || body?.status === 'present')
    await check('FND-API-10', '10.1-10.3', 'GET', '/api/v1/runtime/sentinel/status', 200, {}, body => body?.status === 'present')
    await check('FND-API-11', '11.1-11.9', 'POST', '/api/v1/store/migrations', 200, { data: {} }, body => body?.status === 'idempotent' || body?.status === 'applied')
    await check('FND-API-12', '11.1-11.9', 'POST', '/api/v1/store/migrations', 200, { data: {} }, body => body?.status === 'idempotent' || body?.status === 'applied')
    await check('FND-API-13', '11.2-11.9', 'POST', '/api/v1/store/transaction/fail', 409, { data: {} }, body => body?.error === 'TRANSACTION_ROLLED_BACK')
    for (const language of ['EN', 'ES', 'VI']) await check(`FND-API-HELP-${language}`, '12.1-12.18', 'GET', `/api/v1/public/help/public_request_submission?language=${language}`, 200, {}, body => body?.help_key === 'public_request_submission' && body?.content_language === 'EN')
    await check('FND-API-VOCABULARIES', '12.8-12.13', 'GET', '/api/v1/public/vocabularies?language=ES', 200, {}, body => body?.language === 'ES' && Object.keys(body?.vocabularies || {}).length === 8)
    await check('FND-API-LANGUAGE', '12.19-12.23', 'PATCH', '/api/v1/preferences/language', 200, { data: { language: 'ES' }, headers: { 'Content-Type': 'application/json' } }, body => body?.language === 'ES')
    await check('FND-API-LANGUAGE-INVALID', '12.22-12.23', 'PATCH', '/api/v1/preferences/language', 422, { data: {}, headers: { 'Content-Type': 'application/json' } }, body => body?.error === 'VALIDATION_ERROR' && body?.retryable === false)
    await check('FND-API-14', '12.1-12.23', 'POST', '/api/v1/build/codegen', 200, { data: {} }, body => body?.digest || body?.status === 'deterministic')
  } finally {
    await ctx.dispose()
    if (child) child.kill('SIGTERM')
  }
  const artifactDir = resolve(chain, 'evaluation/artifacts')
  mkdirSync(artifactDir, { recursive: true })
  writeFileSync(resolve(artifactDir, 'fnd-api-results.json'), JSON.stringify({ base, rows }, null, 2))
  console.table(rows.map(({ id, provision, status, actual }) => ({ id, provision, status, actual })))
  if (rows.some(row => row.status === 'FAIL')) process.exitCode = 1
}

main().catch(error => { console.error(error); process.exitCode = 1 })
