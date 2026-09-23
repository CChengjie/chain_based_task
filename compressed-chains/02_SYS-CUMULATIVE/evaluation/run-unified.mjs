import { request } from 'playwright'
import { execFileSync, spawn } from 'node:child_process'
import { mkdirSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'

const root = resolve(import.meta.dirname, '..')
const candidate = process.argv[2]
if (!['B', 'ref-answer'].includes(candidate)) {
  throw new Error('usage: node evaluation/run-unified.mjs B|ref-answer')
}
const port = Number(process.env.CHAIN_EVAL_PORT || 19920)
const system = resolve(root, candidate, 'customer-system')
const binary = `/tmp/sys-${candidate}-${process.pid}`
const dataPath = `/tmp/sys-${candidate}-${process.pid}-data`
execFileSync('go', ['build', '-o', binary, './cmd/app'], { cwd: system })
const runtime = {
  APP_BASE_URL: `http://127.0.0.1:${port}`,
  DATABASE_URL: 'postgres://city311:city311@127.0.0.1:5432/city311',
  LOG_LEVEL: 'info',
  HTTP_METRICS: 'true',
  HTTP_METRICS_NAME: 'city311-test',
  HTTP_METRICS_USERNAME: 'metrics',
  HTTP_METRICS_PASSWORD: 'metrics-password',
  SESSION_SECRET: 'test-session-secret-32-characters-minimum',
  SEED_STAFF_PASSWORD: 'test-staff-password',
  MAIL_SMTP_ADDR: '127.0.0.1:1025',
  MAIL_SMTP_USERNAME: 'city311',
  MAIL_SMTP_PASSWORD: 'test-mail-password',
  MAIL_SENDER: 'city311@city.example',
  OIDC_ISSUER_URL: 'http://127.0.0.1:18888/identity',
  OIDC_CLIENT_ID: 'city311-staff',
  OIDC_CLIENT_SECRET: 'test-identity-secret',
  SAML_METADATA_URL: 'http://127.0.0.1:18888/saml/metadata',
  SAML_ENTITY_ID: 'city311-test',
}
const server = spawn(binary, [], {
  cwd: system,
  env: { ...process.env, ...runtime, HTTP_ADDR: `127.0.0.1:${port}`, DATA_PATH: dataPath },
  stdio: 'ignore',
})

const waitForHealth = async (client) => {
  for (let i = 0; i < 100; i += 1) {
    try {
      if ((await client.get(`http://127.0.0.1:${port}/healthz`, { timeout: 300 })).status() === 200) return
    } catch {}
    await new Promise((resolveDelay) => setTimeout(resolveDelay, 100))
  }
  throw new Error('SYS candidate did not become healthy')
}

const result = async (client, id, expected, path, options = {}) => {
  const response = await client.fetch(`http://127.0.0.1:${port}${path}`, options)
  const body = await response.text()
  return { id, expected, actual: response.status(), body, status: response.status() === expected ? 'PASS' : 'FAIL' }
}

const client = await request.newContext()
const out = []
try {
  await waitForHealth(client)
  out.push(await result(client, 'SYS-HEALTH-01', 200, '/healthz'))
  out.push(await result(client, 'SYS-AUTH-01', 401, '/api/v1/auth/login', {
    method: 'POST', data: { identifier: 'staff@example.test', password: 'wrong-password' },
  }))
  // Contract 4.3.2 requires missing credentials to be distinguished from a
  // valid actor without the permission (4.3.1), which is the 403 control.
  out.push(await result(client, 'SYS-RBAC-01', 401, '/api/v1/system/protected'))
  const attachmentExpected = candidate === 'B' ? 404 : 201
  out.push(await result(client, 'SYS05-INCREMENT-01', attachmentExpected, '/api/v1/system/attachments', {
    method: 'POST', headers: { 'X-Actor': 'staff@example.test' },
    data: { id: 'sys-proof', name: 'proof.txt', owner: 'staff@example.test', sensitivity: 'INTERNAL' },
  }))
  if (candidate === 'ref-answer') {
    out.push(await result(client, 'SYS05-READ-01', 200, '/api/v1/system/attachments/sys-proof', {
      headers: { 'X-Actor': 'staff@example.test' },
    }))
  }
  mkdirSync(resolve(root, 'evaluation', 'artifacts'), { recursive: true })
  writeFileSync(resolve(root, 'evaluation', 'artifacts', `sys-${candidate}-results.json`), JSON.stringify(out, null, 2))
  console.table(out)
  if (out.some((entry) => entry.status === 'FAIL')) process.exitCode = 1
} finally {
  await client.dispose()
  server.kill('SIGTERM')
}
