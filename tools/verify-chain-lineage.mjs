import { createHash } from 'node:crypto'
import { readdirSync, readFileSync, readlinkSync, lstatSync } from 'node:fs'
import { dirname, join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const repo = dirname(dirname(fileURLToPath(import.meta.url)))
const chainsRoot = join(repo, 'compressed-chains')
const stages = readdirSync(chainsRoot, { withFileTypes: true })
  .filter(entry => entry.isDirectory() && /^\d{2}_.+-CUMULATIVE$/.test(entry.name))
  .map(entry => entry.name)
  .sort()

function inventory(root) {
  const files = new Map()
  function visit(directory) {
    for (const entry of readdirSync(directory, { withFileTypes: true })) {
      if (entry.name === '.DS_Store') continue
      const path = join(directory, entry.name)
      if (entry.isDirectory()) {
        visit(path)
      } else {
        const content = entry.isSymbolicLink() ? readlinkSync(path) : readFileSync(path)
        const kind = lstatSync(path).isSymbolicLink() ? 'link' : 'file'
        files.set(relative(root, path), `${kind}:${createHash('sha256').update(content).digest('hex')}`)
      }
    }
  }
  visit(root)
  return files
}

function difference(expected, actual) {
  const missing = [...expected.keys()].filter(path => !actual.has(path)).sort()
  const extra = [...actual.keys()].filter(path => !expected.has(path)).sort()
  const changed = [...expected.keys()].filter(path => actual.has(path) && expected.get(path) !== actual.get(path)).sort()
  return { missing, extra, changed }
}

let failed = false
for (let index = 0; index < stages.length; index++) {
  const stage = stages[index]
  const base = inventory(join(chainsRoot, stage, 'B', 'customer-system'))
  const answer = inventory(join(chainsRoot, stage, 'ref-answer', 'customer-system'))
  const dropped = [...base.keys()].filter(path => !answer.has(path)).sort()
  if (dropped.length) failed = true
  console.log(JSON.stringify({ stage, check: 'B files retained by ref-answer', missing: dropped }))

  if (index + 1 < stages.length) {
    const successor = stages[index + 1]
    const nextBase = inventory(join(chainsRoot, successor, 'B', 'customer-system'))
    const delta = difference(answer, nextBase)
    if (delta.missing.length || delta.extra.length || delta.changed.length) failed = true
    console.log(JSON.stringify({ from: stage, to: successor, check: 'ref-answer equals successor B', ...delta }))
  }
}

if (failed) process.exitCode = 1
