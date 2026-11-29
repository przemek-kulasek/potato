export const meta = {
  name: 'potato-flow',
  description: 'Run the potato implement and review loop on an approved spec and plan, each step in a fresh agent',
  whenToUse: 'After /potato-plan is approved: /potato-flow specs/NNN-slug [--rounds N]. Stops before ship.',
  phases: [{ title: 'Implement' }, { title: 'Review' }],
}

// Status and the next step come from `spectool.py state` (deterministic, unit-tested).
// This script only loops: status, step, status, ... and logs one line per step.

const USAGE = 'Usage: /potato-flow specs/NNN-slug [--rounds N]'
const STATE = 'python3 .claude/skills/potato-spec/scripts/spectool.py state'

const STATE_SCHEMA = {
  type: 'object',
  properties: {
    action: { type: 'string', enum: ['run', 'stop'] },
    step: { type: 'string' },
    message: { type: 'string' },
    next: { type: 'string' },
    findings: { type: 'array', items: { type: 'string' } },
    hash: { type: 'string' },
  },
  required: ['action', 'step', 'message', 'next', 'findings', 'hash'],
}

const STEP_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['done', 'question', 'failed'] },
    summary: { type: 'string' },
    question: { type: 'string' },
  },
  required: ['status', 'summary'],
}

function parseArgs(a) {
  if (a && typeof a === 'object') return { folder: a.folder, rounds: Number(a.rounds ?? 2) }
  const text = String(a ?? '')
  const folder = (text.match(/specs\/[A-Za-z0-9._-]+/) || [])[0]
  const r = text.match(/--rounds[=\s]+(\d+)/)
  return { folder, rounds: r ? Number(r[1]) : 2 }
}

function statusPrompt(folder, reviews, rounds) {
  return [
    'Run this exact command with the Bash tool from the project root, and nothing else:',
    `${STATE} ${folder} --reviews ${reviews} --rounds ${rounds}`,
    'Return the fields of the JSON it prints unchanged.',
    'If it fails or prints no JSON, return action "stop", step "", findings [], hash "",',
    'message = the error, next = "Next: check the folder and run /potato-flow again".',
  ].join('\n')
}

function stepPrompt(step, folder) {
  return [
    `Use the Skill tool to run the skill "potato-${step}" with the argument "${folder}", and follow it to the end.`,
    '',
    'You run inside the potato-flow workflow. No user is present and nobody will answer questions.',
    '- Never ask the user anything.',
    '- In potato-review on a plan.md: when the verdict is Changes needed, take the option "Hand to implement" without asking.',
    '- In potato-review on a fix.md: record the review and change nothing else.',
    '- If the skill needs an answer from the user (for example a check still fails after 3 attempts, or a risky action),',
    '  stop and return status "question" with the question.',
    '- If you cannot finish for another reason, return status "failed" with the cause as summary.',
    '- Never commit, push or open a pull request.',
    'When the skill has finished, return status "done" with a one-line summary.',
  ].join('\n')
}

function end(message, next, findings) {
  log(message)
  for (const f of findings || []) log(`  ${f}`)
  log(next)
}

async function main() {
  const { folder, rounds } = parseArgs(typeof args === 'undefined' ? undefined : args)
  if (!folder || !(rounds >= 1)) return end('No feature folder given.', USAGE)
  let reviews = 0
  let before = null
  for (let n = 0; n <= 2 * rounds + 2; n++) {
    const st = await agent(statusPrompt(folder, reviews, rounds), { label: 'status', effort: 'low', schema: STATE_SCHEMA })
    if (!st) return end('The run was stopped.', `Next: /potato-flow ${folder} to continue`)
    if (before && st.hash === before.hash) {
      return end(`${before.step} changed nothing in ${folder}.`, `Next: run /potato-${before.step} ${folder} yourself to see why`)
    }
    if (st.action !== 'run') return end(st.message, st.next, st.findings)
    const step = st.step
    if (step !== 'implement' && step !== 'review') return end(`Unknown step "${step}".`, `Next: run spectool.py state ${folder} to check`)
    const res = await agent(stepPrompt(step, folder), {
      label: step,
      phase: step === 'review' ? 'Review' : 'Implement',
      schema: STEP_SCHEMA,
    })
    if (step === 'review') reviews++
    if (!res) return end(`${step} was stopped.`, `Next: /potato-flow ${folder} to continue`)
    log(`${step}: ${res.status}${res.summary ? `: ${res.summary}` : ''}`)
    if (res.status === 'question') {
      return end(`Question: ${res.question || res.summary}`,
        `Next: answer it in /potato-${step} ${folder}, then run /potato-flow ${folder} again`)
    }
    if (res.status !== 'done') return end(`${step} failed.`, `Next: fix the cause, then run /potato-flow ${folder} again`)
    before = { hash: st.hash, step }
  }
  end('Step limit reached without a verdict.', `Next: /potato-review ${folder}`)
}

await main()
