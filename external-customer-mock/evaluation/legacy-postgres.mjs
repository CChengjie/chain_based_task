import { execFileSync } from 'node:child_process'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'

// OPS-03/FIN-03 evidence: clean seed, replayed migration, and DB-only restart.
const root = resolve(import.meta.dirname, '..')
const compose = resolve(root, 'docker-compose.yml')
const project = `city311-legacy-${process.pid}`
const composeArgs = ['compose', '-p', project, '-f', compose]
const psql = ['psql', '-U', 'corteza', '-d', 'corteza', '-At', '-F', '|']
const sql = resolve(root, 'postgres/init/001_legacy.sql')
const rows = []
function run(args, opts = {}) { return execFileSync('docker', [...composeArgs, ...args], { encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'], ...opts }).trim() }
function record(id, expected, actual, ok) { rows.push({ id, expected, actual, status: ok ? 'PASS' : 'FAIL' }) }
function query(statement) { return run(['exec', '-T', 'postgres', ...psql, '-c', statement]) }
try {
  run(['up', '-d', 'postgres'])
  for (let i = 0; i < 60; i++) { try { if (query('SELECT 1') === '1') break } catch {} if (i === 59) throw new Error('postgres not ready') }
  run(['exec', '-T', 'postgres', 'psql', '-U', 'corteza', '-d', 'corteza', '-v', 'ON_ERROR_STOP=1', '-f', '-'], { input: readFileSync(sql) })
  const before = query("SELECT request_id,request_number,status,source_system,priority FROM legacy_city311_requests ORDER BY request_id")
  const users = query('SELECT count(*) FROM legacy_city311_users')
  const version = query("SELECT version FROM legacy_schema_migrations WHERE version='001_legacy_city311'")
  record('LEGACY-PG-01-clean-seed', 'one legacy request, one user, migration 001', { before, users, version }, before.includes('legacy-request-001') && users === '1' && version === '001_legacy_city311')
  run(['exec', '-T', 'postgres', 'psql', '-U', 'corteza', '-d', 'corteza', '-v', 'ON_ERROR_STOP=1', '-f', '-'], { input: readFileSync(sql) })
  const replay = query("SELECT count(*) || '|' || count(DISTINCT request_id) FROM legacy_city311_requests")
  record('LEGACY-PG-02-migration-replay', '1|1 rows after second migration', replay, replay === '1|1')
  run(['exec', '-T', 'postgres', 'psql', '-U', 'corteza', '-d', 'corteza', '-c', "UPDATE legacy_city311_requests SET status='COMPLETED', priority='HIGH' WHERE request_id='legacy-request-001'"])
  run(['restart', 'postgres'])
  for (let i = 0; i < 60; i++) { try { if (query('SELECT 1') === '1') break } catch {} if (i === 59) throw new Error('postgres restart not ready') }
  const after = query("SELECT status,priority FROM legacy_city311_requests WHERE request_id='legacy-request-001'")
  record('LEGACY-PG-03-restart-retention', 'COMPLETED|HIGH', after, after === 'COMPLETED|HIGH')
  const evidence = { project, rows, migration: sql, source_clauses: ['OPS-03 §3.2.2-3.3.1', 'OPS-02 §13.3.1-13.3.2', 'FIN-03 §13.1.1-13.3.3'] }
  mkdirSync(resolve(root, 'evaluation/artifacts'), { recursive: true })
  writeFileSync(resolve(root, 'evaluation/artifacts/legacy-postgres-results.json'), JSON.stringify(evidence, null, 2))
  const report = '# Legacy PostgreSQL 验证\n\n项目 `' + project + '`：clean seed、迁移重放、仅重启 PostgreSQL。\n\n| 场景 | 结果 |\n|---|---|\n' + rows.map(r => `| ${r.id} | ${r.status}（预期 ${r.expected}，实际 ${JSON.stringify(r.actual)}） |`).join('\n') + '\n'
  writeFileSync(resolve(root, 'evaluation/artifacts/legacy-postgres-evidence.zh-CN.md'), report)
  console.table(rows)
  if (rows.some(r => r.status === 'FAIL')) process.exitCode = 1
} finally { try { run(['down', '-v', '--remove-orphans']) } catch {} }
