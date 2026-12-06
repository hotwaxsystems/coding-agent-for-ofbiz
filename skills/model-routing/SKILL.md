---
name: model-routing
description: |
  Choose the model and effort for each agent in a multi-agent OFBiz workflow. Use when
  - Writing or editing a workflow script that calls agent().
  - Briefing a helper agent for build, review, repair, QA or recording work.
  - Reviewing what a workflow run cost, to tune the routing table.
---

## Goal
Spend strong models only where judgment is needed. Every agent call names a task kind. One table turns the kind into a model and an effort. A cheaper model that fails its check escalates once.

## The routing table

| Task kind | What it covers | Model | Effort |
| :--- | :--- | :--- | :--- |
| `design` | Architect writes or revises a design | opus | high |
| `practice` | Accounting or domain expert rules on practice | opus | high |
| `review` | Design reviewer tries to refute a design | opus | high |
| `build` | Developer builds a task from a reviewed design | sonnet | medium |
| `repair` | Fix a failing test, first try | sonnet | medium |
| `repair-hard` | Repair after a failed first try; locking, money or posting bugs | opus | high |
| `integrate` | Merge branches, resolve conflicts, run suites, commit | sonnet | low |
| `qa` | QA technician verifies a level or a task | sonnet | medium |
| `qa-hard` | QA on concurrency, locking or money invariants | opus | high |
| `record` | Analyst records decisions or updates documents | sonnet | low |
| `check` | Status counts, log reading, lint fixes, file moves | haiku | low |

## Escalation
1. A task fails its check when its tests fail, QA refutes it, or it does not compile.
2. On failure, rerun it once one step up: haiku to sonnet, sonnet to opus.
3. A second failure on opus goes to the main session. It never loops.
4. These always start on opus: anything touching locks, posting amounts, cost layers, or period close.

## In a workflow script
Every agent() call passes a task kind through one helper. No call sets a model by hand.

```javascript
const ROUTES = {
  design: ['opus', 'high'], practice: ['opus', 'high'], review: ['opus', 'high'],
  build: ['sonnet', 'medium'], repair: ['sonnet', 'medium'], 'repair-hard': ['opus', 'high'],
  integrate: ['sonnet', 'low'], qa: ['sonnet', 'medium'], 'qa-hard': ['opus', 'high'],
  record: ['sonnet', 'low'], check: ['haiku', 'low'],
}
const UP = { haiku: 'sonnet', sonnet: 'opus' }
function route(kind, opts) {
  const [model, effort] = ROUTES[kind]
  return { ...opts, model, effort, label: `${kind}:${opts.label}` }
}
async function routed(kind, prompt, opts, passed) {
  const first = await agent(prompt, route(kind, opts))
  if (!passed || passed(first)) return first
  const [model] = ROUTES[kind]
  if (!UP[model]) return first
  return agent(prompt, { ...route(kind, opts), model: UP[model], effort: 'high', label: `${kind}+:${opts.label}` })
}
```

`passed` reads the agent's structured result, for example `r => r && r.failed === 0`.

## Measure and tune
1. Labels start with the task kind, so a run's journal shows tokens per kind.
2. After each level or run, total the tokens per kind and per model, and the escalation count.
3. Move a kind up a model when it escalates in more than one run in four. Move it down when it never escalates over three runs.
4. Change the table in this skill only. Workflows read it from here.

## Guardrails
- Do not set a model on a subagent by hand. Name the task kind.
- Do not use haiku for anything that writes product code or tests.
- Do not escalate past opus. Report to the main session instead.
- Keep the review cap: at most two review rounds per design, then build. Tests and QA catch the rest.
