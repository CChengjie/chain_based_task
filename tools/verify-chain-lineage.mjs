import { createHash } from 'node:crypto'
import { readdirSync, readFileSync, readlinkSync, lstatSync } from 'node:fs'
import { dirname, join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const repo = dirname(dirname(fileURLToPath(import.meta.url)))
const chainsRoot = join(repo, 'compressed-chains')
const lineage = JSON.parse(readFileSync(join(chainsRoot, 'lineage', 'ref-b-lineage.json'), 'utf8'))
const stages = lineage.stages.map(entry => entry.stage)
if (!stages.length || new Set(stages).size !== stages.length ||
    stages.some((stage, index) => !/^\d{2}_.+-CUMULATIVE$/.test(stage) || Number(stage.slice(0, 2)) !== index + 1)) {
  throw new Error('Lineage must declare a unique, consecutive ordered chain')
}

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
  // A node ref may replace internal files while preserving the inherited behavior; successor B is the hard byte-level contract.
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
