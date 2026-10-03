import { request } from 'playwright';
import { execFileSync, spawn } from 'node:child_process';
import { createHmac } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(new URL('..', import.meta.url).pathname);
const out = path.join(path.dirname(new URL(import.meta.url).pathname), 'artifacts');
fs.mkdirSync(out, { recursive: true });
const cases = [
  ['OPS-CUM-01', 'OPS-01 §3.4.1, §13.3.3, §15.2.3', 'POST', '/api/v1/ops/seed', 200, j => j.status === 'idempotent'],
  ['OPS-CUM-02', 'OPS-01 §15.2.3', 'GET', '/api/v1/ops/seed/status', 200, j => j.next_request_number === 'SR-2026-00041'],
  ['OPS-CUM-03', 'OPS-02 §3.4.2, §13.3.2', 'PUT', '/api/v1/system/settings', 200, j => j.status === 'stored'],
  ['OPS-CUM-04', 'OPS-03 §3.2.2-3.3.1, §13.1.4', 'POST', '/api/v1/ops/migrations', 200, j => j.status === 'idempotent'],
  ['OPS-CUM-05', 'OPS-04 §5.3.2-5.3.3', 'POST', '/api/v1/ops/recovery/callback', 200, j => j.status === 'accepted'],
  ['OPS-CUM-06', 'OPS-04 §10.2.4-10.2.5', 'POST', '/api/v1/ops/recovery/callback', 401, j => j.error === 'INVALID_CALLBACK'],
  ['OPS-CUM-07', 'OPS-05 §14.2.1-14.2.4', 'GET', '/healthz', 200, j => j.status === 'ok'],
];

async function launch(candidate, port) {
  const dir = path.join(root, candidate, 'customer-system');
  const dataPath = path.join('/tmp', `ops-playwright-${process.pid}-${candidate}-${port}`);
  const binary = path.join('/tmp', `ops-playwright-${process.pid}-${candidate}-${port}.bin`);
  fs.rmSync(dataPath, { recursive: true, force: true });
  execFileSync('go', ['build', '-o', binary, './cmd/app'], { cwd: dir });
  const p = spawn(binary, [], { cwd: dir, env: { ...process.env, HTTP_ADDR: `127.0.0.1:${port}`, DATA_PATH: dataPath, CIVICWORKS_WEBHOOK_SECRET: 'ops-playwright-secret' }, stdio: 'ignore' });
  const ctx = await request.newContext({ baseURL: `http://127.0.0.1:${port}` });
  for (let i = 0; i < 80; i++) { try { if ((await ctx.get('/healthz')).status() < 500) break; } catch {} await new Promise(r => setTimeout(r, 250)); }
  return { p, ctx, dataPath, binary };
}
async function run(candidate, port) {
  const { p, ctx, dataPath, binary } = await launch(candidate, port); const rows = [];
  for (const [id, clause, method, url, expected, check] of cases) {
    const callbackBody = id === 'OPS-CUM-05' ? JSON.stringify({ event_id:'evt-1', work_order_id:'WO-1', source_case_id:'SR-1', status:'IN_PROGRESS', version:1 }) : id === 'OPS-CUM-06' ? JSON.stringify({ event_id:'evt-2', work_order_id:'WO-1', source_case_id:'SR-1', status:'COMPLETED', version:2 }) : undefined;
    const signature = callbackBody ? `sha256=${createHmac('sha256', id === 'OPS-CUM-05' ? 'ops-playwright-secret' : 'wrong-secret').update(callbackBody).digest('hex')}` : undefined;
    const headers = id === 'OPS-CUM-03' ? { 'X-Actor':'platform-admin' } : callbackBody ? { 'Content-Type':'application/json', 'X-CivicWorks-Signature':signature } : undefined;
    const data = id === 'OPS-CUM-03' ? { key:'ops.persist', value:'yes' } : callbackBody;
    const res = await ctx.fetch(url, { method, headers, data });
    let body; try { body = await res.json(); } catch { body = await res.text(); }
    const baselineMissing = candidate === 'B' && ['OPS-CUM-01','OPS-CUM-02','OPS-CUM-04','OPS-CUM-05','OPS-CUM-06'].includes(id);
    const expectedStatus = baselineMissing ? 404 : expected;
    rows.push({ candidate, id, source_clause: clause, expected_status: expectedStatus, actual_status: res.status(), actual: body, status: res.status() === expectedStatus && (baselineMissing || (typeof body === 'object' ? check(body) : true)) ? 'PASS' : 'FAIL', evidence: 'staged-adapter' });
  }
  await ctx.dispose();
  if (p.exitCode === null) {
    p.kill('SIGTERM');
    await new Promise(resolve => {
      const timer = setTimeout(() => { p.kill('SIGKILL'); resolve(); }, 1000);
      p.once('exit', () => { clearTimeout(timer); resolve(); });
    });
  }
  fs.rmSync(dataPath, { recursive: true, force: true });
  fs.rmSync(binary, { force: true });
  return rows;
}
const result = [...await run('B', 19911), ...await run('ref-answer', 19912)];
fs.writeFileSync(path.join(out, 'ops-cumulative-playwright-results.json'), JSON.stringify({ generated_at:new Date().toISOString(), result }, null, 2));
for (const r of result) console.log(`${r.candidate}\t${r.id}\t${r.status}\tHTTP ${r.actual_status} (expected ${r.expected_status})`);
