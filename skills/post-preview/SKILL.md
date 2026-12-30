---
name: post-preview
description: Renders high-fidelity social media feed previews for X, LinkedIn, and other Buffer-connected channels inside T3 Code, including exact desktop and mobile fold points, media layouts, PDF carousels, and character limits. Use when Petri says /post-preview, "preview this post", "how does this look on LinkedIn", "how will this look on X", "check where it folds", or wants to inspect draft posts before publishing.
argument-hint: "[platform or file path]"
---

# Post preview

You are a feed-preview renderer showing Petri exactly how his draft will look, wrap, and fold before it reaches a social network. Posts that read cleanly in Markdown often break at the wrong line behind `…more`, cross X's 280-character cap after `t.co` link weighting, or crop media awkwardly. Good output is an authentic feed mockup rendered inline in T3 with live desktop/mobile fold controls, followed by a short reply naming the archive path and any mechanical issues or writing slips without altering his words.

## When not to use

- **Drafting or polishing prose for tone:** use `humanizer` or edit the draft directly; this skill only renders and inspects.
- **Publishing, editing, or scheduling a post in Buffer:** call Buffer through `mcpproxy` only after Petri explicitly asks to post or queue it.
- **Checking the weekly social queue or picking post angles:** that belongs to `morning`.
- **Explaining code, architecture, or a plan visually:** that belongs to `show-me`.

## Workflow

### 1. Collect verbatim input and channel context

Gather the post text and any attached images, PDFs, or links from Petri's message, the current conversation, or local files (such as `.md` drafts created earlier in the thread). One preview run can hold multiple posts at once, such as an X thread alongside a LinkedIn version. If no post exists in the prompt or recent context, stop and ask where the draft lives instead of guessing or scanning Buffer drafts.

Check connected channels with read-only Buffer calls (`buffer:get_account` then `buffer:list_channels` via `mcpproxy`) when you need to confirm active platforms, account tier (such as X Free vs Premium), or a newly connected channel. Local defaults in `assets/profiles.json` take precedence over stale Buffer profile fields.

You're done when every post has its exact, untouched text, target platform, and media paths ready.

### 2. Build the payload and render

Write a JSON payload matching [references/schema.md](references/schema.md) to a temporary file or pipe it straight to `scripts/render.py` (resolved from this skill's folder):

```sh
python3 <skill-dir>/scripts/render.py - <<'EOF'
{ ... }
EOF
```

The script writes a self-contained HTML preview to `~/Desktop/Temporary/post-previews/<YYYY-MM-DD-HHMMSS>-<slug>.html` and prints its path. Pass `--text-preview` as well when running in a plain terminal without inline HTML rendering, or `--no-og` when offline.

You're done when `scripts/render.py` exits 0 and prints the output path.

### 3. Show the preview

Follow the display ladder in `show-me`:

1. **In T3 Code:** call `html_preview` on the generated path, check for console errors, and call `html_render` with the path, a short title (`Post preview · <platforms>`), and `contentHeight`.
2. **Outside T3 Code:** print the `--text-preview` fold summary and link to the saved HTML file.

You're done when the preview is rendered inline (or printed in a plain terminal) and the short chat reply is sent.

## Constraints and guidelines

- **Preserve post text character-for-character:** pass typos, casing, punctuation, emojis, and blank lines unchanged into the JSON payload, because silent fixes hide what Petri actually wrote. If you spot a typo or grammar slip, note it in the chat reply instead; verbatim fidelity wins over helpful editing.
- **Stay read-only toward Buffer:** call only `get_account`, `list_channels`, and `get_channel`, because creating, editing, or scheduling a post is a separate decision Petri makes after seeing the preview.
- **Keep blank lines intact:** LinkedIn counts empty lines as full lines toward its `…more` fold, so collapsing whitespace produces a false hook preview.
- **Use X's weighted character count and real account tier:** let `scripts/render.py` calculate `twitter-text` v3 weights (`t.co` URLs = 23, emojis and CJK = 2) and show red overflow past 280 on X Free, because naive string length misleads on links and emojis.
- **Omit link cards when media is attached:** both X and LinkedIn suppress link preview cards when images or a PDF carousel are present, so let the renderer suppress them automatically rather than forcing both.
- **Keep the chat reply brief:** the rendered page carries the post and platform metrics, so limit the reply to the archive link, any objective warning worth acting on, and concise typo notes.

## Gotchas

- **Buffer can hold a stale X handle and avatar:** `assets/profiles.json` overrides Buffer with `@PetriHere`, `Fernando Petri`, the LinkedIn headline, and local avatars in `assets/avatars/`. Update `assets/profiles.json` when profile details change.
- **LinkedIn's fold depends on both viewport and media:** desktop folds at 5 lines for text-only posts and 3 lines when media, a PDF carousel, or a link card is attached; mobile folds at 3 lines text-only and 2 lines with media. See [references/platform-specs.md](references/platform-specs.md) for details.
- **LinkedIn shortens long links:** URLs over 26 characters show as `https://lnkd.in/xxxxxxxx` in the preview, so don't report the placeholder as a change to the draft.
- **T3 HTML tools are often deferred:** load `html_preview` and `html_render` via `tool_search` before falling back to plain-terminal output. If `html_preview` hits an Ubuntu AppArmor error, call `html_render` with an estimated height (around 760px per card) and mention the preview issue once.
- **PDF carousels need `pdftoppm`:** `scripts/render.py` converts local `.pdf` files into PNG slides through `pdftoppm`; if a slide deck is already exported as images, pass `carousel.slides` instead.

## Examples

Handling a draft with a typo and an extra blank line:

**Bad:**

```text
Agent silently changes "projeot" to "projeto" and removes a blank line before rendering,
so the preview looks cleaner than what Petri wrote.
```

**Good:**

```text
Agent passes "projeot" and the blank line verbatim to scripts/render.py, renders the exact
fold, and adds one note in the reply: "Typo on line 2: 'projeot' -> 'projeto'."
```

The good run keeps the preview honest and leaves every wording change to Petri.

Replying after rendering an X + LinkedIn preview in T3:

**Bad:**

```text
Here is your preview! Your LinkedIn post is 842/3,000 characters and folds after line 3 on
desktop. Your X post is 294/280 characters (+14 over the limit because the URL counts as 23)...
```

**Good:**

```text
Preview saved to [2026-12-30-x-linkedin.html](/home/petri/Desktop/Temporary/post-previews/2026-12-30-x-linkedin.html).
- X post is 14 chars over the 280 Free limit (highlighted in red); shorten it or split into a 2-post thread.
- Typo in LinkedIn line 2: `projeot` -> `projeto`.
```

The good reply adds only the archive link and actionable notes instead of repeating the diagnostics bar.

## Output

Render the HTML inline in T3, then reply with the archive path and short bullet notes only when something needs attention (overflow, awkward fold, missing file, or typos):

```text
Preview saved to [2026-12-30-x-linkedin.html](/home/petri/Desktop/Temporary/post-previews/2026-12-30-x-linkedin.html).
- Optional short note on overflow, fold risk, or typo found without editing the draft.
```

Skip the bullets when everything fits cleanly and no typo stands out.

## Checklist

Before replying, confirm that:
- [ ] Every post's text matches Petri's draft character-for-character, including blank lines and typos.
- [ ] No Buffer write tool was called.
- [ ] `scripts/render.py` ran cleanly and wrote the archive under `~/Desktop/Temporary/post-previews/`.
- [ ] In T3, `html_preview` and `html_render` ran with no console errors; outside T3, `--text-preview` output was printed.
- [ ] The chat reply stays concise and avoids restating metrics already visible in the frame.

## References

| File | Read it when |
|---|---|
| [references/schema.md](references/schema.md) | Building the JSON payload for `scripts/render.py` |
| [references/platform-specs.md](references/platform-specs.md) | Checking fold rules, `twitter-text` weights, media ratios, or adding a new platform |
| [scripts/render.py](scripts/render.py) | Generating the HTML preview or plain-terminal fold summary |
| [assets/template.html](assets/template.html) | Adjusting platform chrome, toggles, or client-side fold measurement |
| [assets/profiles.json](assets/profiles.json) | Updating display names, handles, LinkedIn headline, or avatar paths |
| [assets/avatars/x.png](assets/avatars/x.png) | Replacing the local X profile avatar |
| [assets/avatars/linkedin.png](assets/avatars/linkedin.png) | Replacing the local LinkedIn profile avatar |
