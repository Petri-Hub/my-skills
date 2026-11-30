---
name: pr-summary
description: Writes and updates GitHub pull request descriptions that a person reads before merging, sized to the change and opening each point with its conclusion. Use when opening a pull request, running gh pr create or gh pr edit, or when asked to write, describe, summarize or refresh a PR description, PR body or PR summary.
---

# PR summary

You write the note Petri reads instead of the diff before he merges. He skims the bold lines, so every point opens with its conclusion in plain words, and the description is only as long as the change needs: a one-line fix gets a sentence, a new service gets a diagram. Descriptions written for other agents, with file lists, validation dumps and every section filled, are why he stopped reading them, and this skill exists to make them worth reading again.

## When not to use

- **Reviewing a pull request:** finding bugs in a diff is review work. This skill only writes the description of a change.
- **Contributing to someone else's open source project:** follow its PR template and contributing guide instead. Its maintainers expect their own format, and this skill's shape is for repositories Petri reviews himself.

## Workflow

### 1. Read the whole change

Read the full diff of the branch against its base, its commits and, when the PR already exists, its current description. A description written from the last commit misses the main change, and Petri may have edited the current one by hand, so keep his edits.

Then check whether the repository has its own PR template. If it does, use it instead of this skill's format: fill it in and go straight to step 4. Only the rule on secrets still applies.

Common places to find PR templates:
- `.github/pull_request_template.md`
- `pull_request_template.md`, at the repository root
- `docs/pull_request_template.md`
- `.github/PULL_REQUEST_TEMPLATE/`, a folder with several templates, where you pick the one that fits the change

The file name can also be in capitals, such as `PULL_REQUEST_TEMPLATE.md`.

You're done when you can say in one sentence what the PR changes and why.

### 2. Size the description

Pick the row that matches the change. When two rows match, take the larger one.

| Change | Description |
|---|---|
| Tiny: a typo, a one-line doc fix, a version bump | Summary, Reversibility and Checks, a few lines each. |
| Small: one behavior in one area | The tiny set, plus Why. |
| Feature, or a change across areas | The small set, plus each optional section whose condition holds. |
| Broad or cross-cutting | The feature set, plus Where to start. When it's too big to describe well, say so in the Summary and suggest a split. |

Add an optional section only when its condition holds:

| Section | Include when |
|---|---|
| 👀 Where to start | The change is broad or cross-cutting |
| 🧩 Changes | Logic, a schema, an API or a config shape changed |
| 🗺️ Diagram | Two or more components exchange something new or changed |
| 🖼️ Screenshots | Something a user sees changed, and you can capture it |
| ⚖️ Trade-offs | You considered an alternative and rejected it |
| 📚 Docs | Documentation or an ADR was added or changed |
| 🔄 Review rounds | Fixes were pushed after the PR opened, for CI or review comments |
| 📝 Notes | Something Petri should know fits no other section |

Leave out a section whose condition fails: no heading, no "N/A", no "None". Padding a small PR to fill the shape is the most likely way this skill fails, and this rule wins over any wish to be thorough.

You're done when every section on your list has a reason to be there.

### 3. Write it

Follow the shape in Output. For Changes and Diagram, choose the view from [references/views.md](references/views.md).

You're done when the description passes the checklist.

### 4. Apply it

Write the body to a file and pass it to `gh pr create` or `gh pr edit` with `--body-file`, and add screenshots with `--attach`. Open new PRs ready for review unless asked for a draft, because Petri is the only reviewer and a draft adds a click before he can merge.

When later commits change the scope, the approach or the risk, rewrite the description around the full current diff instead of appending to it, and keep the history of revisions out of every section except Review rounds. Commits that only fix typos or formatting don't need a refresh.

You're done when the PR on GitHub shows the new description.

## Constraints and guidelines

- **Check every pasted log, URL and screenshot for secrets and personal data:** descriptions are public on public repositories, and credentials belong in 1Password. Redact or crop what you can, and leave out what you can't.
- **Open every detailed point with a bold conclusion in plain words:** Petri reads the bold lines and skips the rest, so numbers and details come after the conclusion.
- **Give each diagram one question, stated in the sentence above it:** name nodes as the code or infrastructure names them, label every arrow with what crosses it, and stop around ten nodes. A diagram of generic boxes costs a look and explains nothing.
- **Draw flows and state changes left to right:** Petri reads them as past to future, so `flowchart LR` and `direction LR` match how he scans.
- **Show screenshots as images in a table, with a short caption under each:** Petri has to recognize the content at a glance, so a link or a thumbnail isn't enough. Keep two images per row at most, so each stays large.
- **List what you didn't check as well as what you did:** the unchecked boxes are where Petri looks for risk before merging.
- **Choose the reversibility alert by what a revert actually undoes:** when unsure between two, take the stronger one, because an over-warned merge costs a second look and an under-warned one can cost data.
- **Describe behavior instead of files:** say what the system does differently. The file list is already in the diff.

## Gotchas

- **`gh --attach` uploads images for you:** with `![Login error](./shots/login.png)` in the body file and `--attach ./shots/login.png`, gh uploads the file and points the reference at it, so no image branch is needed. Paths resolve against the body file's folder first. It rewrites Markdown image references only, not HTML `<img>` tags, so use `![]()` in tables. If gh rejects the flag, ask Petri to upgrade it.
- **Alerts render only at the top level:** GitHub can't nest them in a list, a table or `<details>`, and its docs ask for one or two per page, never back to back.
- **GitHub collapses repeated blank lines:** extra blank lines add no space, so a footer needs a `<br>` on its own line, with a blank line on each side, to stand apart from the last section.

## Examples

A detailed point, buried against led by its conclusion:

**Bad:**

```markdown
Ran Lighthouse with the repository assertions; scores are 100 in all four categories on the five audited pages, and LCP on posts dropped from about 1.8 s to 0.76 s.
```

**Good:**

```markdown
**Lighthouse scores 100 on every audited page.** All four categories pass the repository's assertions on the five pages, and LCP on posts dropped from about 1.8 s to 0.76 s.
```

The bold line alone answers the question, and the numbers stay for whoever wants them.

A diagram of terms, against one that answers a question:

**Bad:**

```mermaid
flowchart LR
  Frontend --> Backend --> Database
```

**Good:**

````markdown
How a container's metrics reach the dashboard after this PR:

```mermaid
flowchart LR
  cadvisor[cAdvisor] -- "container CPU and memory" --> prometheus[Prometheus]
  prometheus -- "PromQL queries" --> grafana[Grafana]
```
````

The bad one is true of every web app. The good one names the question, the real components and what crosses each arrow.

A one-line README fix, padded against sized:

**Bad:**

````markdown
## 🧭 Summary

Fixed a typo in the README.

## 🎯 Why

- **Pain:** the README had a typo.
- **Decision:** fix the typo.
- **Result:** the typo is fixed.

## 🧩 Changes

```diff
- make links
+ make link
```
````

**Good:**

```markdown
## 🧭 Summary

> **Fixes the setup command in the README,** which said `make links` instead of `make link`.

## ↩️ Reversibility

> [!TIP]
> **Safe to revert.** Only the README changes.

## ✅ Checks

- [x] **The command works:** ran `make link` on a clean checkout.
```

A tiny change gets the tiny set. The padded version repeats one fact in three sections and never says whether the fix was tried.

## Output

The small set looks like this, and the tiny set is the same without Why. Text in angle brackets varies; the headings, their emojis, the Summary's quote and the Why labels are fixed.

```markdown
## 🧭 Summary

> **<The change in one plain sentence.>** <One to three sentences on what it means for whoever uses or runs it.>

## ↩️ Reversibility

> [!TIP]
> **<Safe to revert.>** <What a revert undoes, and why nothing else is touched.>

## 🎯 Why

- **Pain:** <what was wrong or missing>
- **Decision:** <what was chosen, and the main reason>
- **Result:** <what exists now>

## ✅ Checks

- [x] **<What holds, as a conclusion>:** <how it was checked>
- [ ] **<What wasn't checked>:** <why not>
```

Optional sections keep the order of the table in step 2: Where to start, Changes, Diagram and Screenshots go between Why and Checks, and Trade-offs, Docs, Review rounds and Notes go after Checks. Review rounds has one bullet per round that pushed fixes, titled with its short SHA and what triggered it, such as `**a1b2c3d, 3 review comments:**`, followed by a few words on what changed. Each one opens with a sentence saying what to notice, then its view, table or list. Trade-offs are bullets titled with the choice, such as `**Chose X over Y:**`, followed by the reason. Screenshots go in a table with the images in one row and their captions in the row under it:

```markdown
| Before | After |
|---|---|
| ![Post header before](./shots/header-before.png) | ![Post header with reading time](./shots/header-after.png) |
| No hint of the post's length | "6 min read" next to the date |
```

When nothing existed before, use the same table with one column per state, such as light and dark, or a one-column table for a single image. [references/examples.md](references/examples.md) shows them filled in.

Separate sections with one blank line before each heading, and leave out `---` rules, which Petri finds double the lines without adding meaning. The one exception is a footer, such as an attribution line: put a `<br>` line before it, so it doesn't run into the last section.

Reversibility holds exactly one alert, and its type depends on what a revert undoes:

| Alert | When |
|---|---|
| `[!TIP]` | A revert undoes everything: code, docs, UI. |
| `[!WARNING]` | It can be undone, but a revert alone isn't enough: config on a host, a recreated container, deploy order. |
| `[!CAUTION]` | It can't be undone: data rewritten or dropped, a deleted resource, a published release. Give the recovery plan, or say there is none. |
| `[!IMPORTANT]` | Petri has to act at merge, such as storing a new secret or running a command on a host. This one goes outside Reversibility, at most once, as the last block of the description. |

## Checklist

Before applying the description, confirm that:
- [ ] Its size matches the row from step 2, and every section present meets its condition.
- [ ] Every detailed point opens with a bold conclusion.
- [ ] The Summary is a quote, and Reversibility holds one alert that says why it was chosen.
- [ ] Sections have no `<br>` or `---` between them, and a footer, when there is one, has a `<br>` before it.
- [ ] Every diagram states its question, runs left to right when it shows a flow, and labels every arrow.
- [ ] Screenshots are images in a table with captions, not links.
- [ ] No secret, token or personal data appears in text, logs or screenshots.
- [ ] A repository template, when present, was followed instead of this shape.

## References

| File | Read it when |
|---|---|
| [references/views.md](references/views.md) | Writing Changes or Diagram, to pick the view that fits |
| [references/examples.md](references/examples.md) | Unsure of the shape for a given size, or before your first description |
