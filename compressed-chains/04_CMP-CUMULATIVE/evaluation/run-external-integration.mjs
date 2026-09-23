import { execFileSync, spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const root = resolve(import.meta.dirname, '..');
const repo = resolve(root, '../..');
const productPort = Number(process.env.CHAIN_EVAL_PORT || 20031);
const mockPort = productPort + 1;
const scratch = mkdtempSync(join(tmpdir(), 'cmp-external-'));
const mockBin = join(scratch, 'mock');
const productBin = join(scratch, 'product');
execFileSync('go', ['build', '-o', mockBin, './cmd/mock'], { cwd: resolve(repo, 'external-customer-mock') });
execFileSync('go', ['build', '-o', productBin, './cmd/app'], { cwd: resolve(root, 'ref-answer/customer-system') });
const mock = spawn(mockBin, { env: { ...process.env, MOCK_ADDR: `127.0.0.1:${mockPort}`, MOCK_DATA_PATH: join(scratch, 'mock-state.json') }, stdio: 'ignore' });
const product = spawn(productBin, { env: { ...process.env, HTTP_ADDR: `127.0.0.1:${productPort}`, ATTACHMENT_STORE_PATH: join(scratch, 'attachments'), ATTACHMENT_MAX_BYTES: '10485760', OBJECT_API_BASE_URL: `http://127.0.0.1:${mockPort}/object`, OBJECT_API_TOKEN: 'mock-consumer-token', CUSTOMER_MOCK_RUN_ID: 'city311-local' }, stdio: 'ignore' });
const wait = async url => { for (let i = 0; i < 50; i++) { try { if ((await fetch(url)).ok) return; } catch {} await new Promise(r => setTimeout(r, 100)); } throw new Error(`not ready: ${url}`); };
try {
  await wait(`http://127.0.0.1:${mockPort}/healthz`);
  await wait(`http://127.0.0.1:${productPort}/healthz`);
  const response = await fetch(`http://127.0.0.1:${productPort}/api/v1/service-requests`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Idempotency-Key': 'object-check' }, body: JSON.stringify({ service_type: 'POTHOLE', summary: 'Object integration', description: 'Object integration attachment test', attachments: [{ filename: 'note.txt', media_type: 'text/plain', content_base64: 'aGVsbG8=' }] }) });
  const body = await response.json();
  if (response.status !== 201 || body.attachments?.length !== 1) throw new Error(`object integration failed: HTTP ${response.status} ${JSON.stringify(body)}`);
  console.log('PASS CMP object API integration');
} finally { product.kill(); mock.kill(); rmSync(scratch, { recursive: true, force: true }); }
