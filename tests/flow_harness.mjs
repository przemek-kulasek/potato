// Runs .claude/workflows/potato-flow.js with stubbed workflow globals, so its loop logic can be tested
// without any model call. Usage: node tests/flow_harness.mjs SCENARIO.json
// SCENARIO: {args, statuses: [status JSON returned in order to each status agent], steps: {"<folder> <step>":
// result}, budget: {total, perCall} | null}. Prints {calls: [{label, model, prompt}], logs: [...]} as JSON.
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const scenario = JSON.parse(readFileSync(process.argv[2], 'utf8'))
const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const source = readFileSync(join(root, '.claude', 'workflows', 'potato-flow.js'), 'utf8')
  .replace('export const meta', 'const meta')

const calls = []
const logs = []
let spent = 0
const statuses = [...scenario.statuses]
const budget = scenario.budget
  ? { total: scenario.budget.total, spent: () => spent, remaining: () => Math.max(0, scenario.budget.total - spent) }
  : { total: null, spent: () => spent, remaining: () => Infinity }

async function agent(prompt, opts = {}) {
  spent += scenario.budget ? scenario.budget.perCall : 1000
  calls.push({ label: opts.label || '', model: opts.model || null, prompt })
  if (opts.label === 'status') {
    if (!statuses.length) throw new Error('scenario ran out of statuses')
    return statuses.shift()
  }
  return (scenario.steps || {})[opts.label] || { status: 'done', summary: 'ok', failed: [] }
}

const run = new Function('agent', 'log', 'args', 'budget', `return (async () => {\n${source}\n})()`)
await run(agent, (m) => logs.push(m), scenario.args, budget)
console.log(JSON.stringify({ calls, logs }))
