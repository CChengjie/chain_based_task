import { execFileSync, spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const root = resolve(import.meta.dirname, '..');
const repo = resolve(root, '../..');
const productPort = Number(process.env.CHAIN_EVAL_PORT || 20061);
const mockPort = productPort + 1;
const scratch = mkdtempSync(join(tmpdir(), 'aut-external-'));
const mockBin = join(scratch, 'mock');
const productBin = join(scratch, 'product');
execFileSync('go', ['build', '-o', mockBin, './cmd/mock'], { cwd: resolve(repo, 'external-customer-mock') });
execFileSync('go', ['build', '-o', productBin, './cmd/app'], { cwd: resolve(root, 'ref-answer/customer-system') });
const mock = spawn(mockBin, { env: { ...process.env, MOCK_ADDR: `127.0.0.1:${mockPort}`, MOCK_DATA_PATH: join(scratch, 'mock-state.json') }, stdio: 'ignore' });
const product = spawn(productBin, { env: { ...process.env, HTTP_ADDR: `127.0.0.1:${productPort}`, WORKFLOW_OAUTH_TOKEN_URL: `http://127.0.0.1:${mockPort}/workflow/oauth/token`, WORKFLOW_API_BASE_URL: `http://127.0.0.1:${mockPort}`, WORKFLOW_CLIENT_ID: 'mock-client', WORKFLOW_CLIENT_SECRET: 'mock-secret', SCHEDULER_TICK_SECONDS: '5', MAIL_API_BASE_URL: `http://127.0.0.1:${mockPort}/mail`, MAIL_API_TOKEN: 'mock-consumer-token', CUSTOMER_MOCK_RUN_ID: 'city311-local', BENCHMARK_NOW: '2026-09-17T10:00:00Z' }, stdio: 'ignore' });
const wait = async url => { for (let i = 0; i < 50; i++) { try { if ((await fetch(url)).ok) return; } catch {} await new Promise(r => setTimeout(r, 100)); } throw new Error(`not ready: ${url}`); };
const call = (path, body) => fetch(`http://127.0.0.1:${productPort}${path}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
try {
  await wait(`http://127.0.0.1:${mockPort}/healthz`);
  await wait(`http://127.0.0.1:${productPort}/healthz`);
  if ((await call('/api/v1/automation/workflows', { id: 'external-wf', trigger: 'service-request.created' })).status !== 201) throw new Error('workflow create failed');
  if (!(await call('/api/v1/automation/workflows/external-wf/activate')).ok) throw new Error('workflow activate failed');
  const trigger = await call('/api/v1/automation/workflows/external-wf/trigger'); const triggerBody = await trigger.json();
  if (!trigger.ok || triggerBody.target_status !== 200) throw new Error(`workflow target failed: ${JSON.stringify(triggerBody)}`);
  const reminder = await call('/api/v1/automation/reminders', { id: 'external-mail', due_at: '2026-09-17T10:00:00Z', channel: 'EMAIL' }); const reminderBody = await reminder.json();
  if (reminder.status !== 201 || reminderBody.delivery_status !== 'DELIVERED') throw new Error(`mail reminder failed: ${JSON.stringify(reminderBody)}`);
  const messages = await fetch(`http://127.0.0.1:${mockPort}/mail/v1/messages`, { headers: { Authorization: 'Bearer mock-consumer-token', 'X-Benchmark-Run-Id': 'city311-local' } }); const messagesBody = await messages.json();
  if (messagesBody.items?.length !== 1) throw new Error('mail side effect was not captured');
  await new Promise(resolve => setTimeout(resolve, 5500));
  const afterTick = await fetch(`http://127.0.0.1:${mockPort}/mail/v1/messages`, { headers: { Authorization: 'Bearer mock-consumer-token', 'X-Benchmark-Run-Id': 'city311-local' } });
  if ((await afterTick.json()).items?.length !== 1) throw new Error('scheduler duplicated the due email');
  console.log('PASS AUT workflow OAuth target and mail integration');
} finally { product.kill(); mock.kill(); rmSync(scratch, { recursive: true, force: true }); }
