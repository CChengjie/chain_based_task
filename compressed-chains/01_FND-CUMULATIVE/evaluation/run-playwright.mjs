import { chromium } from 'playwright'
import { execFileSync, spawn } from 'node:child_process'
import { mkdirSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'

// Browser checks for the public responsive portal. FND_UI_BASE_URL can point
// to compose; local runs build ref-answer and use an ephemeral HTTP port.
const chain = resolve(import.meta.dirname, '..')
const appDir = resolve(chain, 'ref-answer/customer-system')
const port = Number(process.env.FND_UI_PORT || 19962)
const base = process.env.FND_UI_BASE_URL || `http://127.0.0.1:${port}`
const supplied = Boolean(process.env.FND_UI_BASE_URL)
const rows = []
const sleep = ms => new Promise(resolveSleep => setTimeout(resolveSleep, ms))

async function main() {
  let child
  if (!supplied) {
    const bin = `/tmp/c311-fnd-ui-${process.pid}`
    execFileSync('go', ['build', '-o', bin, './cmd/app'], { cwd: appDir })
    child = spawn(bin, [], { cwd: appDir, env: { ...process.env, HTTP_ADDR: `127.0.0.1:${port}`, APP_BASE_URL: base, APP_ENV: 'test', BUILD_VERSION: 'fnd-evaluation', DATABASE_URL: process.env.DATABASE_URL || 'postgres://fnd:fnd@127.0.0.1:5432/fnd?sslmode=disable', HTTP_METRICS: 'true', HTTP_METRICS_NAME: 'city311-test', HTTP_METRICS_USERNAME: 'metrics', HTTP_METRICS_PASSWORD: 'metrics-test', LOG_LEVEL: 'info' }, stdio: 'ignore' })
    for (let i = 0; i < 40; i += 1) { try { const probe = await fetch(`${base}/healthz`); if (probe.status < 500) break } catch {} await sleep(100) }
  }
  const browser = await chromium.launch({ headless: true, executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH })
  try {
    for (const viewport of [{ name: 'mobile', width: 390, height: 844 }, { name: 'tablet', width: 820, height: 1180 }, { name: 'desktop', width: 1440, height: 900 }]) {
      const page = await browser.newPage({ viewport: { width: viewport.width, height: viewport.height } })
      try {
        await page.goto(base, { waitUntil: 'domcontentloaded', timeout: 8000 })
        const controls = await page.locator('input,select,textarea,button').count()
        const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)
        rows.push({ id: `FND-UI-${viewport.name.toUpperCase()}`, provision: '6.2.1-6.2.5', status: controls > 0 && !overflow ? 'PASS' : 'FAIL', controls, horizontalOverflow: overflow })
        const locale = page.locator('[data-c311-locale], select[name="locale"], select[name="language"], [aria-label*="language" i]')
        rows.push({ id: `FND-UI-LOCALE-${viewport.name.toUpperCase()}`, provision: '12.1-12.23', status: await locale.count() > 0 ? 'PASS' : 'FAIL' })
        const form = page.locator('form').first()
        rows.push({ id: `FND-UI-FORM-${viewport.name.toUpperCase()}`, provision: '6.4.1-6.4.4, 12.1-12.23', status: await form.count() > 0 ? 'PASS' : 'FAIL' })
      } catch (error) {
        rows.push({ id: `FND-UI-${viewport.name.toUpperCase()}`, provision: '6.2.1-6.2.5', status: 'FAIL', error: String(error) })
      } finally { await page.close() }
    }
  } finally {
    await browser.close()
    if (child) { child.kill('SIGTERM'); await sleep(100) }
  }
  const artifactDir = resolve(chain, 'evaluation/artifacts')
  mkdirSync(artifactDir, { recursive: true })
  writeFileSync(resolve(artifactDir, 'fnd-playwright-results.json'), JSON.stringify({ base, rows }, null, 2))
  console.table(rows)
  if (rows.some(row => row.status === 'FAIL')) process.exitCode = 1
}

main().catch(error => { console.error(error); process.exitCode = 1 })
