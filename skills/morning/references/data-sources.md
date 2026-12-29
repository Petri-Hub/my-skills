# Data sources

Collect today's snapshot with read-only calls. MCP servers go through `mcpproxy` (see the `mcpproxy` skill); parse the JSON with `jq`. Every field comes from a live call or today's file, never from an older snapshot found in `Temporary/`. Anything this file does not cover for a section can be skipped, but never invented.

## Date and archive

Run `TZ=America/Sao_Paulo date '+%Y-%m-%d %A'` at the start. The day is `America/Sao_Paulo`; the archive files are `~/Desktop/Temporary/morning-briefs/<YYYY-MM-DD>.json` and `.html`.

## Buffer and social queue

```sh
mcpproxy call tool-read -t buffer:get_account -j '{}' -o json 2>/dev/null | jq -r '.content[].text' | jq .
mcpproxy call tool-read -t buffer:list_channels -j '{"organizationId":"<orgId>"}' -o json 2>/dev/null | jq -r '.content[].text' | jq .
mcpproxy call tool-read -t buffer:list_posts -j '{"organizationId":"<orgId>","status":["scheduled"],"first":10}' -o json 2>/dev/null | jq -r '.content[].text' | jq .
mcpproxy call tool-read -t buffer:list_posts -j '{"organizationId":"<orgId>","status":["sent"],"first":5,"includeMetrics":true}' -o json 2>/dev/null | jq -r '.content[].text' | jq .
mcpproxy call tool-read -t buffer:get_aggregated_post_metrics -j '{"organizationId":"<orgId>","startDateTime":"<7 days ago ISO with -03:00>","endDateTime":"<now ISO with -03:00>"}' -o json 2>/dev/null | jq -r '.content[].text' | jq .
```

- `get_account` returns the current `organizationId`. `list_channels` gives each channel's `postingGoal` (`goal`, `sentCount`, `scheduledCount`, `status`), `postingSchedule` times and timezone. Read those values directly instead of assuming a schedule.
- Buffer statuses are `AtRisk` / `OnTrack`; present them as `At Risk` / `On Track`. `status` in `list_posts` must be an array. The free plan accepts metrics ranges within 31 days.
- Map the newest sent post to `social.last_post`, the aggregate metrics to `social.engagement_7d`, and sum `scheduledCount` to `scheduled_total`. Keep the X handle and LinkedIn name from the channel records.

## Reach and analytics

PostHog has a skills-first rule. Run this one `exec` call alone, then load the matched skill (`posthog:investigating-web-traffic` recently) before querying:

```sh
mcpproxy call tool-read -t posthog:exec -j '{"command":"learn -s \"pageviews visitors top pages weekly trend\"","context":"morning brief web traffic"}' -o json
```

Projects are `plog` (780386) and `portfolio` (785001); confirm names with `call projects-get {}` if needed. Run the overview for each project, passing `project_id` at the top level of the `exec` call:

```sh
mcpproxy call tool-read -t posthog:exec -j '{"command":"call query-web-overview {\"kind\":\"WebOverviewQuery\",\"dateRange\":{\"date_from\":\"-7d\"},\"compareFilter\":{\"compare\":true},\"filterTestAccounts\":true}","context":"morning brief traffic","project_id":780386}' -o json
```

With `compareFilter: true` and no end date, the window is the last 7 complete days compared with the 7 before (today is dropped). The result rows are `visitors`, `views`, `sessions`, `session duration`, `bounce rate`, each with `value` and `previous`. Top pages come from:

```sh
mcpproxy call tool-read -t posthog:exec -j '{"command":"call query-web-stats {\"kind\":\"WebStatsTableQuery\",\"breakdownBy\":\"Page\",\"dateRange\":{\"date_from\":\"-7d\"},\"limit\":5,\"filterTestAccounts\":true}","context":"morning brief top pages","project_id":780386}' -o json
```

Each row is `[path, [visitors, previous], [views, previous], fill, crossSell]`. Use the last complete week's dates in `reach.window` and label top pages by path meaning (`Home, PT`, `Top post, EN`, and so on). Repeat with `project_id: 785001` for the portfolio.

Vercel is a cross-check only. Get project IDs from `list_projects` (or use `portfolio` and `plog`) and call `count_pageviews` for the same two 7-day windows, then fill the optional `vercel` objects. If the call fails or the data looks odd, omit `vercel`; the renderer hides that row. PostHog and Vercel counts differ because each filters bots and ad-blockers differently, so never average them.

## Building and content seeds

Use up to three sources and turn them into 4 to 6 short items:

- **T3 threads:** `t3_thread_list` with `allProjects: true, limit: 60`; keep top-level threads (`parentThreadId` absent) updated in the last 7 days and summarize the work, with the project/folder name and date.
- **Git:** loop over `~/Desktop/Personal/Projects/*/`: when `.git` exists, `git -C "<repo>" log --since='7 days ago' --oneline | head`. Keep repos with meaningful commits, not dependency bumps alone.
- **ai-memory:** `memory_recent` with `limit: 10` for recent sessions and pages; skip duplicate T3 work.

The first item becomes the large lead tile. Keep its `title` short, `detail` to one line, and add `highlight` (`stat`, `label`, `chips`) only when the source text already contains those values.

## OSS and GitHub pulse

`gh` is authenticated as `Petri-Hub`. Query own open PRs:

```sh
gh api graphql -f query='query { search(query: "is:pr is:open user:Petri-Hub", type: ISSUE, first: 100) { nodes { ... on PullRequest { number title url mergeable reviewDecision author { login } repository { nameWithOwner } statusCheckRollup { state } } } } }' --jq '.data.search.nodes'
```

Find external contributions and their details:

```sh
gh search prs --author=Petri-Hub --state=open --limit 100 --json repository,title,url --jq '.[] | select(.repository.nameWithOwner | startswith("Petri-Hub/") | not)'
gh pr view <number> --repo <owner>/<repo> --json state,mergeable,reviewDecision,statusCheckRollup,reviewRequests,reviews
```

- **Failing:** own open PRs with check state `FAILURE` or `ERROR`, conflicts, or `REVIEW_REQUIRED`. Split out Dependabot PRs (author login contains `dependabot`) for `failing_dependabot`; list every failing PR with repo, number, short label and URL.
- **External:** every open PR in a repo outside `Petri-Hub`; put it in `oss.external` with the state/check/review pills.
- **Green Dependabot:** Dependabot PRs whose checks are green and mergeable; count them and list numbers in `green_dependabot.detail`.
- **Stats:** `open_total = green_own_other + green_dependabot + failing_dependabot + external_review`. `green_own_other` is every other open own PR.
- **Suggested action:** when failing PRs exist, make a `t3code://new?pr=<owner%2Frepo%2Fnumber>&prompt=...` link that asks to inspect what broke and the smallest fix; say nothing is merged automatically. Write `quiet` as one short line such as "No review requests, no merge conflicts".

## Job-search pulse

Read only these files in the private atlas workspace (`~/Desktop/Personal/Projects/atlas`):

- `planning/PLANO.md`: open processes, job-search triggers and deadlines. Never copy financial numbers, personal details or anything marked confidential.
- `jobs/data/applications.md`: the funnel tracker (`4` rows recently).
- `jobs/data/active-interviews.md`: interview rows and dates.
- `jobs/data/pipeline.md`: pending roles; `grep -c '^- \[ \]' jobs/data/pipeline.md`.

If Gmail has newer job feedback than the tracker, show the email's real state in the brief and note the tracker still says the old status. Do not edit atlas. The suggested action can point at a T3 draft for atlas (`t3code://new?prompt=...&repo=<owner>%2Fatlas`) that updates the tracker only after Petri sends it. Keep these rules in every draft: no public post about looking for a job, no LinkedIn automation, no confidential or financial details, nothing sent or applied by the routine.

## Calendar and Gmail

```sh
mcpproxy call tool-read -t google-calendar:list_events -j '{"startTime":"<YYYY-MM-DDT00:00:00>","endTime":"<day after tomorrow T00:00:00>","pageSize":25}' -o json 2>/dev/null | jq -r '.content[].text' | jq .
mcpproxy call tool-read -t gmail:search_threads -j '{"query":"in:inbox newer_than:5d -category:promotions -category:social -category:updates","pageSize":20,"view":"THREAD_VIEW_SUMMARY"}' -o json 2>/dev/null | jq -r '.content[].text' | jq .
```

Use the local time without offset, as the calendar tool expects. Map each event to `summary`, `start`, `end` (and optional `start_h` / `end_h`); if tomorrow repeats today's blocks write `Same routine blocks`, otherwise list tomorrow's summaries. For Gmail, read the matching thread with `gmail:get_thread` when the snippet is unclear. Only personal threads that need a reply go in `needs_attention` (up to 3), with a Gmail URL. Automated security notices are ignored; job feedback belongs in `job.email`, not in `needs_attention`. If nothing is waiting, set `needs_attention` to `[]` and note the job email pointer in `needs_attention_note`.

## What others are doing

Use the web search tool for 2 or 3 recent AI engineering signals from Karpathy, Matt Pocock, Lauren Tan and similar voices. Prefer the last 30 days. Each entry needs a real person, title, source, date, URL, one-line `why`, one small `try_this` and a short `post_angle`. Post titles and links exactly as found; if a search fails, omit that item and keep at least two from other searches.

## Prompt links

Action buttons use T3 prompt links. Build them with Python's `urllib.parse.quote(prompt, safe='')` and keep each URL under 8000 characters:

```text
t3code://new?prompt=<percent-encoded prompt>&repo=Owner%2Frepo
t3code://new?prompt=<percent-encoded prompt>&pr=Owner%2Frepo%2FN
```

They open a T3 draft and never send. Angle prompts should open a discussion ("Let's talk through a post angle from my morning brief. No ghostwriting, I want my own take. Hook: ... Angle: ... Suggested channel: ... Why now: ..."). Job and OSS prompts must say they are drafts and nothing is sent, applied or merged without Petri.
