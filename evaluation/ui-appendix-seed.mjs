import { readFile } from 'node:fs/promises'
import { resolve } from 'node:path'

const file = resolve(import.meta.dirname, '../external-customer-mock/fixtures/appendix-15.2.json')
const seed = JSON.parse(await readFile(file, 'utf8'))
if (seed.seed !== 'appendix-15.2' || seed.users.length < 2 || seed.requests.length < 1 || seed.locales.join(',') !== 'en,es,vi') {
  throw new Error('invalid Appendix 15.2 seed')
}
console.log(JSON.stringify({ status: 'PASS', seed: seed.seed, users: seed.users.length, requests: seed.requests.length, locales: seed.locales }, null, 2))
