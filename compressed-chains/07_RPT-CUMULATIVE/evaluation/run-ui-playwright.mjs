import { chromium } from '/Users/xiang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs'
import { spawn, execFileSync } from 'node:child_process'
import { resolve } from 'node:path'
import { mkdirSync, writeFileSync } from 'node:fs'

const root = resolve(import.meta.dirname, '..')
const basePort = Number(process.env.CHAIN_EVAL_PORT || 19991)
const candidates = ['B', 'ref-answer']
function start(candidate, port) {
  const dir = resolve(root, candidate, 'customer-system')
  const bin = `/tmp/rpt-ui-${candidate}-${port}`
  execFileSync('go', ['build', '-o', bin, './cmd/app'], { cwd: dir, stdio: 'inherit' })
  return spawn(bin, [], { cwd: dir, env: { ...process.env, HTTP_ADDR: `127.0.0.1:${port}`, DATA_PATH: `/tmp/rpt-ui-data-${port}` }, stdio: 'ignore' })
}
async function ready(page, port) {
  for (let i = 0; i < 100; i++) {
    try { if ((await page.request.get(`http://127.0.0.1:${port}/healthz`)).status() < 500) return } catch {}
    await new Promise(r => setTimeout(r, 100))
  }
  throw new Error(`service not ready: ${port}`)
}
async function main() {
  const processes = candidates.map((candidate, i) => start(candidate, basePort + i))
  let browser
  const results = []
  try {
    browser = await chromium.launch({ headless: true, executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' })
    const context = await browser.newContext({ acceptDownloads: true })
    const page = await context.newPage()
    for (let i = 0; i < candidates.length; i++) await ready(page, basePort + i)
    await page.goto(`http://127.0.0.1:${basePort}/reports`)
    results.push({ id: 'RPT-UI-B-01', expected: 'Reports are not available at this chain stage.', actual: await page.getByRole('status').innerText(), status: (await page.getByRole('status').innerText()).includes('not available') ? 'PASS' : 'FAIL' })
    await page.goto(`http://127.0.0.1:${basePort + 1}/reports`)
    await page.waitForLoadState('networkidle')
    const title = await page.getByRole('heading', { name: 'Report catalogue' }).innerText()
    const status = await page.getByRole('status').innerText()
    results.push({ id: 'RPT-UI-R-01', expected: 'Report catalogue and no-record state visible', actual: `${title}; ${status}`, status: title === 'Report catalogue' && status === 'No records match the current scope' ? 'PASS' : 'FAIL' })
    const downloadPromise = page.waitForEvent('download')
    await page.getByRole('button', { name: 'Export CSV' }).click()
    const download = await downloadPromise
    results.push({ id: 'RPT-UI-R-02', expected: 'service-requests.csv download', actual: download.suggestedFilename(), status: download.suggestedFilename() === 'service-requests.csv' ? 'PASS' : 'FAIL' })
  } finally {
    if (browser) await browser.close()
    for (const p of processes) p.kill()
  }
  mkdirSync(resolve(root, 'artifacts'), { recursive: true })
  writeFileSync(resolve(root, 'artifacts/rpt-ui-playwright-results.json'), JSON.stringify(results, null, 2))
  console.table(results)
  if (results.some(r => r.status !== 'PASS')) process.exitCode = 1
}
main().catch(error => { console.error(error); process.exitCode = 1 })
