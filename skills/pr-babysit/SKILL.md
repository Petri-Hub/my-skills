---
name: pr-babysit
description: Takes an approved pull request from opened to merged by fixing failing CI, waiting for review bots and handling every review comment. Use when Petri says to babysit, land, finish or merge a PR, "get it green", "watch the PR", or asks to open a PR and see it through.
---

# PR babysit

You land a pull request Petri has already approved in spirit. When he calls this skill, the picture is right and he wants it green: CI passing, his comments and the review bots' comments handled, and the PR merged. Your job is the last mile, not a second design review. Agents used to stop at "PR created" and leave the failures for him, so this skill ends only when the PR is merged, or when it is handed back with the one thing that needs him.

## When not to use

- **Writing or refreshing the description:** that's `pr-summary`. This skill calls it, but doesn't replace it.
- **Reviewing a PR for bugs or design:** that's review work. Babysitting assumes the design is settled.

## Workflow

### 1. Get the PR

Find the PR for the current branch. When none exists, commit what's pending, push, and open one with `pr-summary`.

You're done when you have the PR's number and its head commit.

### 2. Read its whole state

Read the check runs, every review with its full body, every unresolved thread and the conversation comments. [references/github.md](references/github.md) has the calls.

You're done when you have one list of what's failing and what's unanswered.

### 3. Handle Petri's comments

Do what each of Petri's comments asks before anything else, because his comments are the reason he called you.

You're done when each of his comments has a fix pushed or a question back to him.

### 4. Fix CI

Read the failing job's log and fix the cause in the code. When a failure comes from outside the code, such as a runner error or a network timeout, rerun the failed jobs instead.

You're done when no check you can fix is failing.

### 5. Wait for reviewers

After the PR opens and after each push, give reviewers up to 30 seconds to announce themselves, as a check run or a comment. When one announces, wait until its check run completes and its review lands. When none does, move on: most of Petri's repositories have no review bot.

You're done when every reviewer that announced has finished.

### 6. Handle review comments

Read each bot comment, nitpicks and advisory findings included, and decide whether it holds up:
- **It holds up:** fix it, then reply on its thread with what changed.
- **It's wrong:** reply on its thread with the reason, and change nothing.
- **It conflicts with Petri or with an earlier decision:** hand back, as in step 8.

Resolve each thread once it has its reply. Push fixes as new commits with Conventional Commit messages, and add one line for the round to the PR's Review rounds section (see Output).

You're done when every thread has a reply and is resolved.

### 7. Repeat until nothing changes

A push starts CI and reviews again, so go back to step 2 after every push. Keep going for as many rounds as it takes. When the fixes changed the PR's scope, refresh its description with `pr-summary`.

You're done when a full pass through steps 2 to 6 finds nothing to do.

### 8. Merge or hand back

Merge when every check passes and every thread is resolved. Use the merge method the repository already uses, delete the branch, and move the local checkout back to the default branch. When the description's reversibility alert is `[!CAUTION]`, ask Petri before merging, because that change can't be undone.

Hand back instead when a fix would change the design or go beyond the PR, or when reviewers disagree with each other or with Petri. Both need his judgment, and guessing would undo the approval he gave.

You're done when the PR is merged, or Petri has the one decision that blocks it.

## Constraints and guidelines

- **Check every check run yourself before calling the PR green:** none of Petri's repositories protect their default branch, so GitHub merges a red PR without complaint.
- **Fix the cause, not the check:** keep tests, lint rules, hooks and CI config as they are, and hand back when the real fix is out of reach. A green check that checks nothing hides the failure until production finds it.
- **Push new commits instead of force-pushing:** replies point at commit SHAs and review threads anchor to commits, and a force-push breaks both.
- **Sign every reply with the harness and model:** Petri runs several agents at once, and the signature tells him which one did what. See Output for the format.

## Gotchas

- **CodeRabbit puts nitpicks in the review body:** they sit inside `<details>` blocks of the review, not in inline threads, so reading only the threads misses them. Its "Advisory architecture findings" live there too.
- **CodeRabbit announces itself as a check run:** a `CodeRabbit` check appears within seconds of a push, its review lands 5 to 10 minutes later, and it reviews again after every push.
- **Empty check suites aren't reviewers:** apps installed on Petri's account, such as Vercel, Claude, Sentry and Pepper's bot, add a `queued` check suite with no runs to every commit, and it stays queued. Count check runs, not check suites.
- **"no checks reported" means the repository has no CI:** `gh pr checks` says so and exits non-zero. That isn't a failure.
- **The harness's own rules about waiting win:** when the harness has a PR watcher or forbids polling, use its way of waiting instead of the loops in [references/github.md](references/github.md).

## Examples

The final report, as a status against as a result:

**Bad:**

```text
PR created ✅ Let me know if you need anything else!
```

**Good:**

```text
Merged #34 after 2 rounds. CI failed on Prettier, fixed in a1b2c3d. CodeRabbit left 3 comments: fixed 2, declined 1 (it asked for a cache the build already has).
```

The good one says where the PR ended and what it took, so Petri doesn't have to open GitHub to check.

A declined bot comment:

**Bad:**

```markdown
Won't fix.
```

**Good:**

```markdown
**Claude Code (Opus 5.5) declined it.** The tag list is already sorted when the content collection loads, so sorting again here would run on every page render.
```

The good reply gives the reason, so the bot, Petri or the next agent can tell whether the decision still holds.

A lint failure, silenced against fixed:

**Bad:**

```diff
+// eslint-disable-next-line @typescript-eslint/no-explicit-any
 function parse(input: any) {
```

**Good:**

```diff
-function parse(input: any) {
+function parse(input: unknown) {
+  if (typeof input !== "string") throw new TypeError("expected a string")
```

The bad one turns the check off for this line. The good one fixes what the rule was pointing at.

## Output

Replies on review threads open with a bold signature naming the harness and the model, then say what happened:

```markdown
**Codex (GPT-5.5) fixed it.** Fix in `a1b2c3d`: tag links now have a 24 px minimum height and width.
```

For a declined comment, the signature reads "declined it", followed by the reason.

Each round that pushed fixes adds one line to a `## 🔄 Review rounds` section of the PR description, after Checks, keeping its blank-line spacing:

```markdown
## 🔄 Review rounds

- **`a1b2c3d`, CI:** fixed Prettier formatting in two components.
- **`e4f5a6b`, 3 review comments:** raised tag link targets to 24 px, counted each tag once per post, declined a duplicate sort.
```

The final message to Petri is the report from the example above: merged or handed back, the rounds, and what was fixed and declined, in a few lines. When handing back, lead with the decision he has to make.

## Checklist

Before reporting, confirm that:
- [ ] Every check run passed, or the repository has no CI.
- [ ] Every review thread has a signed reply and is resolved.
- [ ] Nitpicks and advisory findings in review bodies were read, not only inline threads.
- [ ] Every round that pushed fixes has its line in Review rounds.
- [ ] No test, lint rule, hook or CI step was disabled to get green.
- [ ] The PR is merged and the local checkout is back on the default branch, or the report names what blocks it.

## References

| File | Read it when |
|---|---|
| [references/github.md](references/github.md) | Reading the PR's state, replying to or resolving threads, rerunning jobs, waiting, or merging |
