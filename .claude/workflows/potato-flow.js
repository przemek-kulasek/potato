export const meta = {
  name: 'potato-flow',
  description: 'Run the potato implement and review loop on one approved feature, or build the whole approved roadmap at level 3-4 (spec, plan, implement, review and commit per feature on one build branch; the walking skeleton is evaluated before it ships, the rest once at the end), each step in a fresh agent',
  whenToUse: 'One feature after /potato-plan is approved: /potato-flow specs/NNN-slug [--rounds N] [--level N], stops before ship. Whole roadmap at level 3-4 after the roadmap is approved: /potato-flow [--rounds N] [--level N], commits per feature, never pushes.',
  phases: [{ title: 'Spec' }, { title: 'Plan' }, { title: 'Implement' }, { title: 'Review' }, { title: 'Evaluate' }, { title: 'Ship' }],
}

// Status and the next step come from `spectool.py state` (one feature) or `spectool.py build`
// (whole roadmap); both are deterministic and unit-tested.
// This script only loops: status, step, status, ... and logs one line per step.

const USAGE = 'Usage: /potato-flow specs/NNN-slug [--rounds N] [--level N], or /potato-flow [--rounds N] [--level N] to build the roadmap'
const STATE = 'python3 .claude/skills/potato-spec/scripts/spectool.py state'
const BUILD = 'python3 .claude/skills/potato-spec/scripts/spectool.py build'
const BUILD_STEPS = ['spec', 'plan', 'implement', 'review', 'evaluate', 'ship']
// Plan, implement and review need the strongest model (a plan mistake carries into every later step);
// the other steps follow a template.
const STEP_MODEL = { spec: 'sonnet', evaluate: 'sonnet', ship: 'sonnet' }
// Build mode stops before a step when a token budget is set and less than this is left.
const MIN_TOKENS_LEFT = 100000
const STATUS_OPTS = { label: 'status', model: 'haiku', effort: 'low' }
const PHASES = { spec: 'Spec', plan: 'Plan', implement: 'Implement', review: 'Review', evaluate: 'Evaluate', ship: 'Ship' }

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

const FINAL_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['done', 'failed'] },
    summary: { type: 'string' },
    failed: { type: 'array', items: { type: 'string' } },
  },
  required: ['status', 'summary', 'failed'],
}

function parseArgs(a) {
  if (a && typeof a === 'object') {
    const lv = a.level == null ? null : String(a.level)
    return { folder: a.folder, rounds: Number(a.rounds ?? 2), level: lv && /^[1-4]$/.test(lv) ? lv : null }
  }
  const text = String(a ?? '')
  const folder = (text.match(/specs\/[A-Za-z0-9._-]+/) || [])[0]
  const r = text.match(/--rounds[=\s]+(\d+)/)
  const l = text.match(/(?:^|\s)(?:--)?level[=\s]+([1-4])\b/)
  return { folder, rounds: r ? Number(r[1]) : 2, level: l ? l[1] : null }
}

function statusPrompt(folder, reviews, rounds) {
  return [
    'Run this exact command with the Bash tool from the project root, and nothing else:',
    `${STATE} ${folder} --reviews ${reviews} --rounds ${rounds}`,
    'Return the fields of the JSON it prints unchanged.',
    'If it fails or prints no JSON, return action "stop", step "", findings [], hash "",',
    `message = the error, next = "Next: check the folder and run /potato ${folder} again".`,
  ].join('\n')
}

// A command run in the background ends the agent's turn, and the agent is then forced to return before the result.
// So a run longer than the Bash timeout is detached by the shell and waited for in the foreground.
const FOREGROUND = [
  '- Run commands in the foreground with the Bash timeout set to 600000 ms; never use run_in_background and never end',
  '  your turn while a command runs. For a run that may take longer, start it detached (`nohup <command> > <log> 2>&1 & echo $!`)',
  '  and wait with repeated `timeout 590 tail --pid=<pid> -f /dev/null` calls until it exits. Never split, kill or',
  '  restart a run that is still working.',
]

// The full suite is slow: every step runs only the tests of its change, and the whole suite runs once at the end.
const TARGETED_TESTS = [
  '- Run only the tests for what this change touches (filter by test class or project). Never run the full test suite,',
  '  end-to-end tests of untouched areas or coverage, even when a skill, a plan or CLAUDE.md asks for it:',
]
const SUITE_IN_BUILD = [...TARGETED_TESTS, '  the workflow runs the full suite once, after the last feature.']
const SUITE_AT_SHIP = [...TARGETED_TESTS, '  potato:ship runs the full suite once, before the commit.']

function stepPrompt(step, folder, level = null) {
  const arg = level ? `${folder} level ${level}` : folder
  return [
    `Use the Skill tool to run the skill "potato-${step}" with the argument "${arg}", and follow it to the end.`,
    '',
    'You run inside the potato-flow workflow. No user is present and nobody will answer questions.',
    '- Never ask the user anything.',
    '- In potato-review on a plan.md: when the verdict is Changes needed, take the option "Hand to implement" without asking.',
    '- In potato-review on a fix.md: record the review and change nothing else.',
    '- If the skill needs an answer from the user (for example a check still fails after 3 attempts, or a risky action),',
    '  stop and return status "question" with the question.',
    '- If you cannot finish for another reason, return status "failed" with the cause as summary.',
    ...SUITE_AT_SHIP,
    ...FOREGROUND,
    '- Never commit, push or open a pull request.',
    'When the skill has finished, return status "done" with a one-line summary.',
  ].join('\n')
}

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    action: { type: 'string', enum: ['run', 'stop'] },
    folder: { type: 'string' },
    step: { type: 'string' },
    message: { type: 'string' },
    next: { type: 'string' },
    findings: { type: 'array', items: { type: 'string' } },
    level: { type: 'number' },
    hash: { type: 'string' },
    done: { type: 'number' },
    left: { type: 'number' },
    agent_decisions: { type: 'number' },
    branch: { type: 'string' },
    evaluated: { type: 'array', items: { type: 'string' } },
    unevaluated: { type: 'array', items: { type: 'string' } },
  },
  required: ['action', 'folder', 'step', 'message', 'next', 'findings', 'hash', 'done', 'left', 'agent_decisions', 'branch', 'evaluated', 'unevaluated'],
}

function shellQuote(text) {
  return `'${text.replace(/'/g, `'\\''`)}'`
}

function buildStatusPrompt(runs, rounds, level) {
  const lv = level ? ` --level ${level}` : ''
  return [
    'Run this exact command with the Bash tool from the project root, and nothing else:',
    `${BUILD} --reviews-json ${shellQuote(JSON.stringify(runs))} --rounds ${rounds}${lv}`,
    'Return the fields of the JSON it prints unchanged.',
    'If it fails or prints no JSON, return action "stop", folder "", step "", findings [], hash "", done 0, left 0,',
    'agent_decisions 0, branch "", evaluated [], unevaluated [], message = the error, next = "Next: fix the cause and run /potato-flow again".',
  ].join('\n')
}

function buildStepPrompt(step, folder, level, branch) {
  const onBranch = branch && (step === 'implement' || step === 'ship') ? ` branch ${branch}` : ''
  return [
    `Use the Skill tool to run the skill "potato-${step}" with the argument "${folder} level ${level}${onBranch}", and follow it to the end.`,
    '',
    `You run inside the potato-flow workflow in build mode at level ${level}. No user is present and nobody will answer questions.`,
    '- Never ask the user anything.',
    `- Every question the skill would ask: pick the recommended option, and log it where the skill says (or under Decisions) as "decided by agent at level ${level}" with the reason.`,
    '- In potato-spec and potato-plan: approve the file yourself when it is complete.',
    '- In potato-review: when the verdict is Changes needed, take the option "Hand to implement" without asking.',
    '- Return status "question" only when no safe recommended option exists: a risky or hard to undo action',
    '  (deleting data, a migration, an external service, a new dependency the plan did not name), a check that',
    '  still fails after 3 real attempts, or a question that the files do not settle. Put the question in "question".',
    '- If you cannot finish for another reason, return status "failed" with the cause as summary.',
    ...SUITE_IN_BUILD,
    ...FOREGROUND,
    step === 'ship'
      ? `- Commit only as potato-ship says at this level: one commit, on the current branch, or on ${branch || 'the build branch'} when the current branch is the default branch. Never push, merge or open a pull request.`
      : '- Never commit, push, merge or open a pull request.',
    'When the skill has finished, return status "done" with a one-line summary.',
  ].join('\n')
}

function end(message, next, findings) {
  log(message)
  for (const f of findings || []) log(`  ${f}`)
  log(next)
}

function hasBudget() {
  return typeof budget !== 'undefined' && budget
}

function spentTokens() {
  return hasBudget() ? budget.spent() : 0
}

function lowOnBudget() {
  return Boolean(hasBudget() && budget.total && budget.remaining() < MIN_TOKENS_LEFT)
}

function summary(st, steps) {
  const tokens = hasBudget() ? ` Output tokens: ${spentTokens()}.` : ''
  return `Features done: ${st.done}, left: ${st.left}. Decisions made by the agent: ${st.agent_decisions}. Steps run: ${steps}.${tokens}`
}

async function build(rounds, level) {
  const runs = {}
  let before = null
  let steps = 0
  let cap = null
  let last = null
  const shipped = []
  const evaluated = new Set()
  const started = {}
  // This run's shipped features plus those an earlier, stopped run shipped on this branch without evaluating;
  // leave out folders evaluated in this run and those whose plan.md already records a passing evaluation.
  const toEvaluate = () => {
    const passed = (last && last.evaluated) || []
    const earlier = (last && last.unevaluated) || []
    return [...new Set([...earlier, ...shipped])].filter((f) => !evaluated.has(f) && !passed.includes(f))
  }
  const stopEnd = (message, next) => {
    if (last) log(summary(last, steps))
    // No full suite here: the stopped feature may have left unfinished work in the tree.
    if (toEvaluate().length) return finalCheck(toEvaluate(), { message, next }, false)
    end(message, next)
  }
  while (true) {
    const st = await agent(buildStatusPrompt(runs, rounds, level), { ...STATUS_OPTS, schema: BUILD_SCHEMA })
    if (!st) return stopEnd('The run was stopped.', 'Next: /potato-flow to continue')
    last = st
    if (cap === null) cap = Math.max(1, st.done + st.left) * (2 * rounds + 6)
    if (before && st.hash === before.hash && st.folder === before.folder) {
      return stopEnd(`${before.folder} ${before.step} changed nothing.`,
        `Next: /potato ${before.folder} --level 1 to run the next step yourself and see why, then /potato-flow`)
    }
    if (st.action !== 'run') {
      log(summary(st, steps))
      const finished = st.left === 0 && (shipped.length > 0 || (st.unevaluated || []).length > 0)
      if (finished || toEvaluate().length) return finalCheck(toEvaluate(), st, finished)
      return end(st.message, st.next, st.findings)
    }
    const { folder, step } = st
    if (!BUILD_STEPS.includes(step) || !folder) {
      return stopEnd(`Unknown step "${step}" for "${folder}".`, 'Next: check spectool.py build, then /potato-flow')
    }
    if (steps >= cap) return stopEnd(`Step limit (${cap}) reached.`, 'Next: /potato to see where it stands, then /potato-flow')
    if (lowOnBudget()) {
      return stopEnd(`Token budget nearly spent (${budget.remaining()} left) before ${folder} ${step}.`,
        'Next: /potato-flow to continue (raise the token budget)')
    }
    if (!(folder in started)) started[folder] = spentTokens()
    const lv = level || String(st.level || 3)
    const res = await agent(buildStepPrompt(step, folder, lv, st.branch), { label: `${folder} ${step}`, phase: PHASES[step], model: STEP_MODEL[step], schema: STEP_SCHEMA })
    steps++
    if (step === 'review' || step === 'evaluate') {
      runs[folder] = runs[folder] || { review: 0, evaluate: 0 }
      runs[folder][step]++
    }
    if (!res) return stopEnd(`${folder} ${step} was stopped.`, 'Next: /potato-flow to continue')
    log(`${folder} ${step}: ${res.status}${res.summary ? ` ${res.summary}` : ''}`)
    if (res.status === 'question') {
      return stopEnd(`Question from ${folder} ${step}: ${res.question || res.summary}`,
        `Next: answer it with /potato ${folder} --level 1 (or write the answer into the spec or plan), then /potato-flow to resume`)
    }
    if (res.status !== 'done') return stopEnd(`${folder} ${step} failed.`, 'Next: fix the cause, then /potato-flow to resume')
    if (step === 'evaluate') evaluated.add(folder)
    if (step === 'ship') {
      shipped.push(folder)
      if (hasBudget()) log(`${folder}: ${spentTokens() - started[folder]} output tokens`)
    }
    before = { hash: st.hash, folder, step }
  }
}

// One agent at the end: the full test suite (once, when the build finished) and one evaluation of every
// feature this run shipped, instead of one per feature.
async function finalCheck(folders, st, fullSuite) {
  const suite = fullSuite ? [
    `First run the project's full test suite once (CLAUDE.md names the command), with every long check it lists for tests.`,
    'If something fails, fix the root cause, never by weakening a test, and rerun only the failed tests until they pass.',
    `Commit such fixes, and nothing else, as one "fix:" commit on ${st.branch || 'the build branch'}.`,
  ] : []
  const evaluation = folders.length ? [
    `${fullSuite ? 'Then use' : 'Use'} the Skill tool to run the skill "potato:evaluate" once for each of these folders, in order: ${folders.join(', ')}.`,
    'Pass the argument "<folder> level 3" each time. Start the app once and reuse it across folders when you can.',
    'For each folder whose evaluation fails, change the Status line of its spec.md from Done back to Approved (drop the "· Done: <date>" part), so the next /potato-flow run fixes it.',
  ] : []
  const res = await agent([
    ...suite,
    ...evaluation,
    'No user is present: never ask anything; pick the recommended option and log it as decided by agent.',
    `${fullSuite ? 'Apart from that commit, never' : 'Never'} commit, push, merge or open a pull request.`,
    ...FOREGROUND,
    'Return status "done" with a one-line summary and "failed" = the folders whose evaluation failed (empty when all passed), or status "failed" with the cause (also when the full suite still fails).',
  ].join('\n'), { label: 'final check', phase: PHASES.evaluate, model: fullSuite ? undefined : STEP_MODEL.evaluate, schema: FINAL_SCHEMA })
  if (!res) return end('The final check was stopped.', 'Next: /potato-flow to run it again')
  log(`final check: ${res.status}${res.summary ? ` ${res.summary}` : ''}`)
  if (res.status !== 'done') log('Next: /potato-flow to run the final check again')
  else if (res.failed && res.failed.length) log(`Failed evaluations (reopened, new plan steps): ${res.failed.join(', ')}. /potato-flow fixes them.`)
  return end(st.message, st.next)
}

async function main() {
  const { folder, rounds, level } = parseArgs(typeof args === 'undefined' ? undefined : args)
  if (!(rounds >= 1)) return end('The round limit must be 1 or more.', USAGE)
  if (!folder) return build(rounds, level)
  let reviews = 0
  let before = null
  for (let n = 0; n <= 2 * rounds + 2; n++) {
    const st = await agent(statusPrompt(folder, reviews, rounds), { ...STATUS_OPTS, schema: STATE_SCHEMA })
    if (!st) return end('The run was stopped.', `Next: /potato ${folder} to continue`)
    if (before && st.hash === before.hash) {
      return end(`${before.step} changed nothing in ${folder}.`, `Next: /potato ${folder} --level 1 to run the next step yourself and see why`)
    }
    if (st.action !== 'run') return end(st.message, st.next, st.findings)
    const step = st.step
    if (step !== 'implement' && step !== 'review') return end(`Unknown step "${step}".`, `Next: /potato ${folder} after checking spectool.py state ${folder}`)
    const res = await agent(stepPrompt(step, folder, level), {
      label: step,
      phase: step === 'review' ? 'Review' : 'Implement',
      schema: STEP_SCHEMA,
    })
    if (step === 'review') reviews++
    if (!res) return end(`${step} was stopped.`, `Next: /potato ${folder} to continue`)
    log(`${step}: ${res.status}${res.summary ? `: ${res.summary}` : ''}`)
    if (res.status === 'question') {
      return end(`Question: ${res.question || res.summary}`,
        `Next: /potato ${folder} --level 1 to answer it in ${step}, then /potato ${folder} again`)
    }
    if (res.status !== 'done') return end(`${step} failed.`, `Next: fix the cause, then run /potato ${folder} again`)
    before = { hash: st.hash, step }
  }
  end('Step limit reached without a verdict.', `Next: /potato ${folder} --level 1 to run the next step yourself`)
}

await main()
