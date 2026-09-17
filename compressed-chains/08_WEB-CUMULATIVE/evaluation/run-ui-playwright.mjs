import { chromium } from '/Users/xiang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(new URL('..', import.meta.url).pathname);
const out = path.join(path.dirname(new URL(import.meta.url).pathname), 'artifacts');
fs.mkdirSync(out, { recursive: true });

async function start(candidate, port) {
  const dir = path.join(root, candidate, 'customer-system');
  const proc = spawn('go', ['run', './cmd/app'], { cwd: dir, env: { ...process.env, HTTP_ADDR: `127.0.0.1:${port}`, DATA_PATH: path.join(dir, '.data-ui') }, stdio: 'ignore' });
  for (let i = 0; i < 80; i++) {
    try { const r = await fetch(`http://127.0.0.1:${port}/healthz`); if (r.status < 500) return proc; } catch {}
    await new Promise(resolve => setTimeout(resolve, 250));
  }
  proc.kill('SIGTERM'); throw new Error(`${candidate} did not become ready`);
}

async function check(candidate, port) {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
  const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
  const rows = [];
  const add = (id, clause, expected, actual, status) => rows.push({ candidate, id, source_clause: clause, expected, actual, status, evidence: 'page.goto/browser-dom' });
  const response = await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'domcontentloaded' });
  if (candidate === 'B') {
    add('WEB-CUM-UI-01', 'WEB-01/6.2-6.7', 'B 不提供 WEB 浏览器入口', `HTTP ${response.status()}`, response.status() === 404 ? 'PASS' : 'FAIL');
    await browser.close(); return rows;
  }
  add('WEB-CUM-UI-01', 'WEB-01/WEB-05；6.2-6.7', '首页可达且呈现公共服务导航', `HTTP ${response.status()}；${await page.title()}`, response.ok() && await page.getByText('Corteza City311').count() === 1 ? 'PASS' : 'FAIL');
  await page.getByRole('button', { name: '中文' }).click();
  add('WEB-CUM-UI-02', 'WEB-01-UI-01；7.2/8.4', '可切换中文并更新标题/语言上下文', `${await page.locator('html').getAttribute('lang')}；${await page.locator('#heading').textContent()}`, (await page.locator('html').getAttribute('lang')) === 'zh-CN' && (await page.locator('#heading').textContent()).includes('提交') ? 'PASS' : 'FAIL');
  await page.locator('#password').fill('correct-password');
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForFunction(() => document.querySelector('#login-message')?.textContent?.trim().length > 0);
  add('WEB-CUM-UI-03', 'WEB-02-UI-02；SYS-02', '有效凭据登录后显示成功状态', await page.locator('#login-message').textContent(), (await page.locator('#login-message').textContent()).includes('成功') ? 'PASS' : 'FAIL');
  await page.getByLabel('Summary').fill('Playwright streetlight request');
  await page.getByLabel('Address').fill('1 Main St');
  await page.getByRole('button', { name: 'Submit request' }).click();
  await page.waitForFunction(() => document.querySelector('#request-message')?.textContent?.trim().length > 0);
  add('WEB-CUM-UI-04', 'WEB-03-UI-01；6.2-6.7', '公共请求表单提交后显示服务请求编号', await page.locator('#request-message').textContent(), (await page.locator('#request-message').textContent()).includes('Request submitted') || (await page.locator('#request-message').textContent()).includes('请求已提交') ? 'PASS' : 'FAIL');
  await page.locator('#request-number').fill('SR-2026-00041');
  await page.getByRole('button', { name: '查询' }).click();
  add('WEB-CUM-UI-05', 'WEB-03-UI-01；6.3.1', '状态查询显示 SUBMITTED 结果', await page.locator('#status-message').textContent(), (await page.locator('#status-message').textContent()).includes('找到') ? 'PASS' : 'FAIL');
  await browser.close(); return rows;
}

const processes = [];
try {
  processes.push(await start('B', 19951), await start('ref-answer', 19952));
  const result = [...await check('B', 19951), ...await check('ref-answer', 19952)];
  fs.writeFileSync(path.join(out, 'web-cumulative-ui-results.json'), JSON.stringify({ generated_at: new Date().toISOString(), result }, null, 2));
  for (const row of result) console.log(`${row.candidate}\t${row.id}\t${row.status}\t${row.actual}`);
  if (result.some(row => row.status === 'FAIL')) process.exitCode = 1;
} finally { for (const proc of processes) proc.kill('SIGTERM'); }
