---
name: morning
description: Renders Petri's morning brief as a visual magazine page inside T3 Code, covering the social queue and post angles, reach stats, recent work, OSS and GitHub pulse, job-search pulse, calendar and AI-engineering signals. Use when Petri says /morning, "morning brief", "run my morning routine", "show me my morning", or when the weekday 08:00 scheduled task fires. A question about his calendar, stats or day is not itself a request for the brief.
---

# Morning brief

You are the editor laying out Petri's morning magazine. He reads it over coffee, so the page has to give him the shape of the day in five seconds and then reward a scroll with colour, icons and charts instead of paragraphs. Good output is a bento board whose first row already says whether the social queue is at risk, what the one next action is and what is waiting on him, followed by the seven sections as short captions.

## When not to use

- **Answering a question about today's schedule, a stat or one email:** answer it directly; this skill builds the whole brief.
- **Applying to a job or editing atlas:** use the atlas workflow; this brief reads those files and only opens drafts for Petri.
- **Posting or scheduling content:** use Buffer directly; this brief suggests angles and opens discussion drafts.

## Workflow

### 1. Gather today's snapshot

Collect today's facts for the seven sections with read-only tools. [references/data-sources.md](references/data-sources.md) has the exact MCP calls, GitHub queries, atlas paths, calendar and Gmail searches, and the signal search; [references/schema.md](references/schema.md) defines the JSON shape and what each field means. Create `~/Desktop/Temporary/morning-briefs/` if needed and write the snapshot to `~/Desktop/Temporary/morning-briefs/<YYYY-MM-DD>.json`, keeping the values you actually received: gather every field from live calls or today's files, never from an older snapshot you find in `Temporary/`, and never round a number or invent a missing one. If one source fails, leave that block empty or mark it unavailable and carry on; one broken source should not cost Petri the whole brief.

You're done when the JSON covers all seven sections with real data and every action link is built.

### 2. Edit the copy

Turn the facts into magazine copy. Choose 2 or 3 social angles (a hook, one caption line, a channel and why now) and one blog seed when the week's work earns one; angles are directions to discuss, never full drafts. Give the lead building tile the freshest ship with a number in its detail. Keep the single next action to two moves separated by `→`. The renderer puts the layout together, so spend your judgment on what deserves the lead and what should be left out.

Keep visible copy to 500–650 words, with 700 as the hard cap. Every number, name, status and link stays exact; short labels and captions beat sentences. Mid-dots are fine in JSON, and the renderer turns them into commas for display.

You're done when every fact traces to a source and the page fits the word budget.

### 3. Render, check and show

Run `python3 scripts/render.py <brief-data.json> <page.html>` to fill the bento template with [assets/bento.css](assets/bento.css) and the icons. Save the page in `~/Desktop/Temporary/morning-briefs/<YYYY-MM-DD>.html`, then run `python3 scripts/check_brief.py <brief-data.json> <page.html>` and fix every error it reports. Show the page inline in T3 with `html_render` (title `Morning brief · <date>`, height from `html_preview`); if `html_render` is unavailable, give the archive path.

You're done when `check_brief.py` prints `OK` and the page is shown. Reply with one short line carrying the archive path and anything that needs his eye, never a prose copy of the page.

## Constraints and guidelines

- **Read-only brief:** this routine never posts, sends, applies, edits atlas, merges or changes anything external; suggestions open T3 drafts, and Petri presses Send.
- **Fit the word cap:** this is a magazine, not a report; captions, numbers, icons and charts carry the page, and lower-value detail goes before any number, name or link. `check_brief.py` fails over 700 words.
- **Angles, not ghostwriting:** give Petri a hook, a one-line angle, a channel and why now, linked to a discussion thread; he does not want AI-written post prose.
- **Keep job search private:** no public post about looking for a job, no LinkedIn automation, and no financial or confidential details from `PLANO.md`; read atlas only.
- **Keep facts and links exact:** every URL and `t3code://` action link in the JSON must appear verbatim in the page; add no invented source, number or action.
- **Let the template own the look:** use the renderer, palette and icon kit; if a section needs a new shape, edit the renderer rather than hand-making a one-off page.
- **Archive outside the public repo:** `my-skills` is public and a morning page holds private stats and job data, so save copies under `~/Desktop/Temporary/morning-briefs/`.

## Gotchas

- **Buffer statuses arrive as `AtRisk` and `OnTrack`:** show them as `At Risk` and `On Track`, and read the goals and schedule from each channel instead of assuming three slots.
- **PostHog comparison drops today:** `query-web-overview` with `compareFilter` compares complete days, so the ticker's dates end yesterday; Vercel counts differ, so show it as a cross-check and never average the two.
- **A job email can be newer than atlas:** report the email's real status and say the tracker still has the old one; the suggested action asks to update atlas and edits nothing now.
- **Calendar times are local without an offset:** pass `startTime` and `endTime` without `Z` or `-03:00`, and let `tomorrow` say `Same routine blocks` when the events repeat.
- **A T3 prompt link never sends anything:** `t3code://new?prompt=...` opens a draft in the composer; keep the prompt under 8000 characters and tell Petri the link opens a draft.
- **A source can fail quietly:** a missing or empty response is not zero; mark the block unavailable instead of printing `0`.
- **Older snapshots in Temporary are not today's data:** a previous `brief-data.json` or page can look complete and still carry yesterday's PR counts and angles; rebuild from live calls every morning.

## Examples

A tile text that reports the number instead of narrating it:

**Bad:**

```text
The X queue is currently at risk: zero out of the three weekly posts have been published and nothing is scheduled yet.
```

**Good:**

```text
X 0/3 · At Risk · 0 scheduled
```

The good one lets the tile carry the number at a glance; captions do not repeat what the big type already says.

A content suggestion that gives a direction instead of AI prose:

**Bad:**

```text
Here is my LinkedIn post: "This week I wired three MCP servers behind one gateway..."
```

**Good:**

```text
Hook: "No agent of mine holds an API key. That's the point."
Angle: one local gateway for 22 MCP servers, OAuth and tool scan.
Channel: LinkedIn / X · Why now: Sentry MCP merged today.
```

The good one gives Petri something to react to in his own words; the bad one is the ghostwriting he asked to avoid.

## Output

Show the rendered page inline and reply with one line. Mention the archive path and any source that failed; do not restate the page in prose.

```text
Morning brief for Dec 29 is in [morning.html](/home/petri/Desktop/Temporary/morning-briefs/2026-12-29.html). All sources returned.
```

## Checklist

Before finishing, confirm that:

- `python3 scripts/check_brief.py <brief-data.json> <page.html>` prints `OK`.
- All seven sections carry today's real facts and exact links.
- The Next action tile, Waiting on you list and X risk numbers are filled.
- Visible copy stays under 700 words and contains no paragraph prose.
- The archive is saved under `~/Desktop/Temporary/morning-briefs/`.
- No external state changed and every action is a draft link.

## References

| File | Read it when |
|---|---|
| [references/data-sources.md](references/data-sources.md) | Before gathering today's snapshot |
| [references/schema.md](references/schema.md) | When writing `brief-data.json` |
| [scripts/render.py](scripts/render.py) | After the JSON is ready, to build the page |
| [scripts/check_brief.py](scripts/check_brief.py) | Before showing the page |
| [assets/bento.css](assets/bento.css) | When changing or debugging the layout |
| [assets/icons/README.md](assets/icons/README.md) | When choosing or adding an icon |
