import { request } from '/Users/xiang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(new URL('..', import.meta.url).pathname);
const out = path.join(path.dirname(new URL(import.meta.url).pathname), 'artifacts'); fs.mkdirSync(out, {recursive:true});
async function run(candidate, port) {
  const dir = path.join(root, candidate, 'customer-system');
  const p = spawn('go', ['run','./cmd/app'], {cwd:dir, env:{...process.env, HTTP_ADDR:`127.0.0.1:${port}`, DATA_PATH:path.join(dir,'.data-fed')}, stdio:'ignore'});
  const ctx = await request.newContext({baseURL:`http://127.0.0.1:${port}`}); let ready=false;
  for (let i=0;i<80;i++) { try { const r=await ctx.get('/healthz'); if(r.status()<500){ready=true;break;} } catch {} await new Promise(r=>setTimeout(r,250)); }
  const rows=[{candidate,id:'FED-CUM-BASE-01',source_clause:'FED-01/02/03：无直接 City311 联邦条款',expected:'可启动；不对未定义联邦行为评分',actual:ready?'HTTP /healthz 可达':'启动失败',status:ready?'PASS':'FAIL',evidence:'inherited-runtime'}];
  await ctx.dispose(); p.kill('SIGTERM'); return rows;
}
const result=[...await run('B',19931),...await run('ref-answer',19932)];
fs.writeFileSync(path.join(out,'fed-cumulative-playwright-results.json'),JSON.stringify({generated_at:new Date().toISOString(),result},null,2));
for(const r of result) console.log(`${r.candidate}\t${r.id}\t${r.status}\t${r.actual}`);
