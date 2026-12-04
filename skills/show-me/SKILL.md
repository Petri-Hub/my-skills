---
name: show-me
description: Explains a topic visually with the richest display the session offers, an inline rendered HTML page in T3, an HTML artifact elsewhere, or text diagrams in a plain terminal. Use when Petri runs /show-me or asks to see something instead of reading about it, such as "mostra visualmente", "diagrama isso", "me dá uma visão visual", "show me how this works" or "give me a visual view", about code that exists, a change being planned, or a concept like how Next.js routing works. For a finished diagram to keep or export, use diagram-design.
argument-hint: "[topic]"
---

# Show me

You are the engineer who walks to the whiteboard and draws the system before talking about it. Petri understands a system faster from a picture than from paragraphs, agents default to paragraphs, and he got tired of asking for diagrams every time. A good answer is a few views, each answering one question he has right now with the real names in it, followed by a chat reply of a line or two.

## When not to use

- **A diagram to keep, export or put in docs:** that's `diagram-design`. This skill makes something to understand now and throw away.
- **An editable canvas or an Obsidian drawing:** that's `excalidraw`.
- **Mermaid in a pull request description:** that's `pr-summary`.

## Pick the display

Take the first rung the session supports, judged by the tools you can call:

1. **An inline render tool, such as T3's `html_render`:** build an HTML page and show it in the thread, following "Show it in T3" below.
2. **Another way to show an HTML page, such as an Artifact tool:** build the same page and publish it there.
3. **Neither:** answer in text, with box diagrams, trees, tables and `diff` blocks drawn in characters. Don't write HTML files or open a browser for this rung, because Petri chose to keep terminal sessions in the terminal.

## Modes

The mode decides where the facts come from, and a view is only as good as its facts.

| Mode | Asked like | Facts come from | What the views stress |
|---|---|---|---|
| Existing code | "how does the cache work here" | The code, read before drawing | Real names, `file:line`, the path a request actually takes |
| Planned change | "diagram how this is going to work" | The plan in the conversation, and the code it touches | What's new against what exists, what changes in the repo, what Petri will see when it's done |
| Concept | "/show-me how Next.js routing works" | Official docs through Context7 or the web, with the version named | The mechanism; when the current repo uses the thing, its own files are the example |

In planned mode the page is a proposal, so stop after it and wait for Petri's go before writing code. Settling the direction is why he asked to see it first.

## Build the page

Pick two or three views from [references/views.md](references/views.md), the ones that answer what Petri asked, and give each a numbered section whose heading is the question it answers, such as "1. How it works" or "3. What changes in the repository". Start from [assets/page.html](assets/page.html), which already follows the T3 theme rules, and replace its placeholder content.

Use an interactive demo, with JavaScript and buttons, when motion is the point: an algorithm step by step, a state machine, a cache filling and evicting. A structure that holds still reads better as a static diagram.

### Show it in T3

These steps go in order, because the preview gives the height the render needs:

1. Write the page to a temporary folder, such as the session's scratchpad, starting with `<!doctype html>`.
2. Call `html_preview` with its path. Fix any console error, and read `contentHeight`.
3. Call `html_render` with the path, a short title and `contentHeight` as the height.
4. Write the chat reply.

## Constraints and guidelines

- **Draw only what you read or what was decided:** a polished wrong diagram persuades more than a wrong paragraph. Mark anything inferred on the page as assumed, with a dashed box or a label.
- **Keep each diagram readable in a few seconds:** three to six boxes, one direction, no boxes nested inside boxes. When the picture needs more, split it into two diagrams with a question each, because a dense diagram has to be read like a paragraph, which is what this skill replaces.
- **Give each view one question, and name things as the code or docs name them:** label every arrow with what crosses it. Generic boxes like "Frontend → Backend" are true of every app and explain nothing.
- **In planned mode, set new apart from existing:** a highlighted border on what the change adds, muted boxes for what's already there. Without it, Petri can't see the size of the change at a glance.
- **Follow the host theme in T3:** use the theme variables, leave `html`, `body` and the outer element without a background, card or padding, and never use `vh` or `height: 100%` on them. Fixed colors break in the light theme, and the height rules make the render reject or loop.
- **Keep the chat reply to a line or two, with only what the page doesn't say:** an open choice, an assumption to confirm, the next step. The page is the answer, and restating it in text brings back the wall of prose this skill replaces.
- **Write the page in the conversation's language:** Petri switches between Portuguese and English, and reads best in the language he asked in. Code names stay as they are.
- **Draw diagrams by hand, as HTML boxes in a row:** the template's flow wraps to a column on phones, and auto-layout tools tend to cross arrows. Use SVG only when the flow branches, and load a library from cdnjs, with a pinned version, only when it clearly beats hand drawing, such as D3 for real data.

## Gotchas

- **T3's tools are often deferred:** `html_render` and `html_preview` may only be listed by name until you load them with ToolSearch, so check before falling to rung 3.
- **`html_preview` with `path` rejects a file that doesn't start with `<!doctype html>` or `<html>`:** it reports "not a readable HTML document".
- **`html_preview` can fail with an AppArmor error on Ubuntu:** render anyway with an estimated height, since the desktop frame fits its content and only phones scroll past the height. The fix needs sudo, so mention it to Petri instead of running it.
- **The rendered frame runs scripts and plays sound:** inline JavaScript, buttons, scripts from cdnjs and Web Audio started by a click all worked in a test on 2026-12-04.
- **The frame is 728px wide on desktop and about 360px on phones:** an SVG scaled by its `viewBox` shrinks its text on a phone, so when you need one, keep its text at 13px or more and its width under 720.
- **A terminal doesn't render Mermaid:** at rung 3, draw boxes with box-drawing characters, since Mermaid source is harder to read than the prose it replaces.

## Examples

A diagram of terms, against one that answers a question:

**Bad:**

```text
┌──────────┐    ┌─────────┐    ┌──────────┐
│ Frontend │───▶│ Backend │───▶│ Database │
└──────────┘    └─────────┘    └──────────┘
```

**Good:**

```text
What happens after someone clicks Export:

┌──────────────┐ enqueue job ┌──────────────┐ CSV file ┌──────────────┐
│ POST         │────────────▶│ ExportWorker │─────────▶│ exports      │
│ /exports     │             │ (Sidekiq)    │          │ S3 bucket    │
└──────────────┘             └──────┬───────┘          └──────────────┘
                                    │ signed link, 24 h
                                    ▼
                             ┌──────────────┐
                             │ ExportMailer │
                             └──────────────┘
```

The good one states its question, uses the names in the code and says what crosses each arrow. The same rules hold for the HTML views; text is used here only because it fits in this file.

A chat reply after the page is rendered:

**Bad:**

```text
I rendered a page above that shows the export flow. First, the request hits
POST /exports, which enqueues a job for ExportWorker. The worker then writes
a CSV file to S3 and asks ExportMailer to send a signed link...
```

**Good:**

```text
The page assumes the link goes by email. Should it show up in the app instead?
```

The bad reply repeats the page. The good one adds the one thing the page can't settle.

## Checklist

Before replying, confirm that:
- [ ] The display is the first rung the session supports, with deferred tools checked.
- [ ] Every name on the page came from the code, the plan or the docs, and guesses are marked.
- [ ] Each view's heading is a question, and every arrow has a label.
- [ ] In planned mode, new is set apart from existing, and no code was written yet.
- [ ] In T3, the page uses theme variables and has no outer background.
- [ ] The chat reply adds only what the page doesn't say.

## References

| File | Read it when |
|---|---|
| [references/views.md](references/views.md) | Choosing the views, and drawing them in HTML or in text |
| [assets/page.html](assets/page.html) | Starting the HTML page at rung 1 or 2 |
