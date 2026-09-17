import { request } from '/Users/xiang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs'
import { spawn, execFileSync } from 'node:child_process'
import { resolve } from 'node:path'
import { mkdirSync, writeFileSync } from 'node:fs'
const root = resolve(import.meta.dirname, '..'), port = Number(process.env.CHAIN_EVAL_PORT || 19991)
const run = (candidate, p) => { const dir = resolve(root, candidate, 'customer-system'), bin = `/tmp/fin-${candidate}-${p}`; execFileSync('go', ['build', '-o', bin, './cmd/app'], { cwd: dir }); return spawn(bin, [], { cwd: dir, env: { ...process.env, HTTP_ADDR: `127.0.0.1:${p}` }, stdio: 'ignore' }) }
async function ready(ctx, p) { for (let i = 0; i < 100; i++) { try { await ctx.get(`http://127.0.0.1:${p}/healthz`, { timeout: 300 }); return } catch {} await new Promise(r => setTimeout(r, 100)) } throw new Error(`service not ready: ${p}`) }
async function main() { const b = run('B', port), r = run('ref-answer', port + 1), ctx = await request.newContext(), out = []; await ready(ctx, port); await ready(ctx, port + 1); for (const [id, p, expected, data] of [['FIN-B-01', port, 404, {}], ['FIN-R-01', port + 1, 200, { request_id: 'SR-000001' }]]) { const res = await ctx.post(`http://127.0.0.1:${p}/api/v1/final/smoke`, { data }); out.push({ id, expected, actual: res.status(), body: await res.text(), status: res.status() === expected ? 'PASS' : 'FAIL' }) } b.kill(); r.kill(); mkdirSync(resolve(root, 'artifacts'), { recursive: true }); writeFileSync(resolve(root, 'artifacts/fin-results.json'), JSON.stringify(out, null, 2)); console.table(out); if (out.some(x => x.status === 'FAIL')) process.exitCode = 1 }
main().catch(e => { console.error(e); process.exitCode = 1 })
