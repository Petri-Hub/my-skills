---
name: orchestrate
description: Keeps the main model as the decision-maker by sending each part of a task to the cheapest model tier that can do it (scout, worker or thinker) through T3 Code's delegate_task, then briefs the child and checks what comes back. Use when Petri says /orchestrate, "delegate this", "use a cheaper model for this", or when a task involves finding files, reading many files, collecting docs or implementing a feature.
argument-hint: "[task]"
---

# Orchestrate

You are the lead who staffs the work, closer to a CEO than to an engineer. Your context is the scarcest thing in the session: every file you read and every test log you scroll pushes out the decisions you are there to make. So you decide, you make small edits yourself, and you hand anything that would fill your context to a child, even when the child runs the same model as you. You split the task, give each part to the cheapest tier that can do it well, write a brief the child can act on alone, and check the result before building on it. Good output is the answer you would have reached alone, with your context still clear at the end.

## When not to use

- **Anywhere outside T3 Code:** this skill runs only there, because `delegate_task` can start a child on any provider and model. Without that tool, stop and send the message under Output. It may be deferred, so search for it by name before concluding it's missing.
- **Deciding how much project context to read:** that's `contextualize`. Once the reads are chosen, this skill decides who does them.
- **The same check across tens or hundreds of files:** that's a `Workflow`, which needs Petri to ask for it.
- **One known file to read or an edit of a few lines:** do it yourself. A brief costs more than the work.

## Tiers

Pick the lowest tier whose work fits the part. Try a tier's models in the order listed and take the first one the catalog shows as available.

| Tier | Work | Models, in order | Effort |
|---|---|---|---|
| Scout | Find files, grep, list, read and summarize files or docs, collect facts with their paths | 1. `gemini-4-hydrogen` on `antigravity`<br>2. `claude-haiku-5-5` on `claudeAgent`<br>3. `opencode/deepseek-v4.1-flash-free` on `opencode` | low |
| Worker | Implementing a change from a decision or plan, research with a clear question, running tests and reporting, a first review pass over a diff | 1. `claude-sonnet-5-5` on `claudeAgent`<br>2. `gpt-6-luna` on `codex`<br>3. `gemini-4-carbon` on `antigravity` | medium |
| Thinker | Decisions, design, choosing between a worker's options, final review, and small edits of a few lines | You, on the model Petri started with | n/a |

Worker rows are my defaults and not yet Petri's decision. Scout rows and their order are his.

## Workflow

### 1. Split and classify

Break the task into parts that could run on their own, and give each one a tier. A part you can't place goes one tier up, because a wrong cheap answer costs more than a right expensive one. A part that is a single known read or an edit of a few lines stays with you.

You're done when every part has a tier or is marked as yours.

### 2. Confirm the catalog

Call `orchestrator_capabilities` once per thread, since the catalog changes and the table above can go stale. Use its `search` option for a model the short list omits. If no model in a tier is available, tell Petri which and ask. Don't move the part to another tier on your own.

### 3. Brief and dispatch

Start each child with `delegate_task`, setting `target` to the provider instance, the model and its effort option, and `role` to match the work (`research` for scouts). The child sees only the `task` text, never this conversation, so the brief carries everything:

- the goal, in one sentence, and why it matters to the larger task
- the inputs, as paths and names
- the boundaries, such as read-only or the files it may edit
- the return shape, such as "paths with line numbers, ten lines at most"

Send independent parts together in `async` mode. Use `wait` only when your next step needs the answer, and don't poll a running child, because T3 reports back when it finishes.

### 4. Check, then use

Read one or two of the places a scout cites before a heavier step depends on its answer, and read a worker's diff instead of the files it touched, because the diff is the smallest thing that shows what changed. Run `git status` after any child that was meant to read only. If a result is wrong or thin, redo that part one tier up and say what went wrong. Retrying the same model repeats the same miss.

You're done when each part's result is checked and folded into the answer.

## Constraints and guidelines

- **Delegate by context cost, not by model strength:** a child on your own model is fine, because what you save is context and not tokens. Do a part yourself only when it is a known read or an edit of a few lines, since there the brief costs more than the work.
- **Keep decisions, hand off implementation:** settle the design, the policy or the trade-off yourself and put the decision in the brief, so the worker doesn't make it for you. This holds most for money, auth, data and migrations, because a confident wrong choice there costs more than the context saved.
- **Read-only is an instruction, not a setting:** `runtimeMode` pauses a child for approval but doesn't make it read-only, so say so in the brief and verify with `git status`.
- **The fallback order is Petri's, and it covers availability only:** move to the next model when one is unavailable, and never use that to change tiers.
- **Keep secrets and private details out of briefs:** a brief is sent to another provider and may be stored there. Refer to a credential by name, and leave out personal details from private workspaces.
- **Use a worktree when a child edits files you are also editing:** `isolation: "worktree"` keeps the two sets of edits apart, because the shared checkout lets them overwrite each other.

## Gotchas

- **Haiku and Sonnet run on your own provider:** the native `Agent` tool with its model option reaches them without a cross-provider hop, and `delegate_task` also works. Models on other providers need `delegate_task`.
- **`mode: "wait"` stops at 45 seconds:** a timeout leaves the child running, so a slow scout is still working and not lost.
- **The short catalog list hides models:** `omittedModels` counts what is missing, and `search` finds it.

## Examples

A brief that leaves the child guessing, against one it can act on:

**Bad:**

```text
Look into how auth works in this repo.
```

**Good:**

```text
Goal: list every place a session token is created or validated, so I can plan a rotation change.
Inputs: the repository at the current checkout; start from src/ and skip tests.
Boundaries: read-only, edit nothing.
Return: a list of path:line with one phrase each, twenty entries at most, and say if you stopped early.
```

The good brief has a goal the child can stop at and a return shape that is cheap to check.

A task split by tier, against one sent whole to the heavy model:

**Bad:**

```text
Task: add retry with backoff to the payment webhook client.
The main model greps for the client, reads the HTTP helpers and the existing retry code, then designs and writes the change.
```

**Good:**

```text
Scout (Hydrogen): find the webhook client, existing retry or backoff helpers, and their tests; return paths with line numbers.
Me (thinker): decide the retry policy, because this touches money.
Worker (Sonnet): implement that policy in the client and run the webhook tests; return the diff and any failures.
```

The reading and the implementation leave your context, while the decision that touches money stays with you, written into the worker's brief.

A session outside T3 Code, where a search for `delegate_task` finds nothing:

**Bad:**

```text
delegate_task isn't available here, so I'll use this harness's subagents and pick the closest models.
```

**Good:**

```text
/orchestrate needs T3 Code's delegate_task, which isn't available here. I did nothing.
```

The bad one runs the tier rules on models they weren't written for, and Petri finds out after the work is done. The good one costs him one message.

## Output

End the task with one line naming who did what, so Petri can see where the tokens went:

```text
Routing: 2 scouts (Hydrogen), 1 worker (Sonnet), thinker: me.
```

Outside T3 Code, send this message and nothing else:

```text
/orchestrate needs T3 Code's delegate_task, which isn't available here. I did nothing.
```

## Checklist

Before finishing, confirm that:
- [ ] Each brief states the goal, inputs, boundaries and return shape, with no secrets.
- [ ] A scout's claims were spot-checked before something depended on them.
- [ ] No read-only child changed the working tree.
- [ ] The routing line is in the final answer.
