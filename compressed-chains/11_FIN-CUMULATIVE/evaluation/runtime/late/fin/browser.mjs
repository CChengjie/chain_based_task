import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
const [base, candidate, profilePath] = process.argv.slice(2);
const profile = JSON.parse(await readFile(profilePath, 'utf8'));
const bindings = profile.browser;
const translations = JSON.parse(await readFile(resolve(candidate, profile.artifacts.translations), 'utf8'));
const help = JSON.parse(await readFile(resolve(candidate, profile.artifacts.help), 'utf8'));
let browser, fixtureReady = false;
let result = {languages: false, translations: false, help: false};
let stage = 'fixture';
try {
  const pw = await import(process.env.EVAL_PLAYWRIGHT_MODULE || 'playwright');
  browser = await pw.chromium.launch({headless: true, ...(process.env.PLAYWRIGHT_CHROMIUM_PATH ? {executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH} : {})});
  fixtureReady = true;
  const context = await browser.newContext();
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  await page.goto(base + bindings.path);
  const offered = await page.locator(bindings.language + ' option').evaluateAll(options => options.map(o => o.value).sort());
  const defined = translations.public.languages.map(x => typeof x === 'string' ? x : x.value).sort();
  result.languages = JSON.stringify(offered) === JSON.stringify(defined);
  let correct = true, known = true;
  for (const language of ['EN', 'ES', 'VI']) {
    stage = 'locale-' + language;
    await page.locator(bindings.language).selectOption(language);
    const responsePromise = page.waitForResponse(response => response.url().includes('/api/v1/public/help/'));
    await page.locator(bindings.open).click();
    const response = await responsePromise;
    const url = new URL(response.url());
    const key = url.pathname.split('/').at(-1);
    const contextKey = help.contexts[key];
    const entry = help.help[contextKey];
    const body = await response.json();
    known = known && Boolean(contextKey && entry && translations.public.help[contextKey] && body.context_key === contextKey && body.help_key === key);
    const expected = body.content;
    stage = 'visible-help-' + language;
    await page.waitForFunction(({expected, selector}) => document.querySelector(selector)?.textContent === expected, {expected, selector: bindings.content});
    correct = correct && typeof expected === 'string' && expected.length > 0 && (await page.locator(bindings.content).innerText()) === expected && response.status() === 200 && body.language === language && [language, 'EN'].includes(body.content_language);
    await page.locator(bindings.close).click();
  }
  result.translations = correct; result.help = known;
  console.log(JSON.stringify({...result, raw_values_saved: false}));
} catch (error) {
  console.log(JSON.stringify({...result, stage, fixture_ready: fixtureReady, error_class: error?.name || 'Error', raw_values_saved: false}));
  process.exitCode = 1;
} finally {
  if (browser) await browser.close();
}
