# Brief data schema

`scripts/render.py` reads one JSON object in this shape and writes the bento page. Use `/morning` dates and keep the actual snapshot values in every field. Optional fields can be omitted; an empty optional list removes its tile.

## Shape

```json
{
  "meta": {
    "title": "Tuesday, December 29, 2026",
    "short_date": "Tuesday, Dec 29",
    "timezone": "America/Sao_Paulo",
    "language": "English",
    "snapshot_note": "Live snapshot · afternoon of Dec 29, 2026"
  },
  "social": {
    "goal": "3 posts/week per channel",
    "period": "Dec 27 → Jan 3",
    "scheduled_total": 0,
    "channels": [
      {
        "service": "X",
        "handle": "@yourhandle",
        "sent": 0,
        "goal": 3,
        "scheduled": 0,
        "status": "At Risk",
        "slots": ["Tue 09:59 · passed", "Wed 09:37", "Thu 09:31"],
        "note": "Queue not paused"
      },
      {
        "service": "LinkedIn",
        "name": "Your Name",
        "sent": 1,
        "goal": 3,
        "scheduled": 0,
        "status": "On Track",
        "slots": ["Wed 14:25", "Thu 16:10", "Fri 14:36"],
        "note": "Queue not paused"
      }
    ],
    "last_post": {
      "channel": "LinkedIn",
      "date": "Dec 28",
      "summary": "Short one-line description of the last post",
      "reach": 62
    },
    "engagement_7d": {
      "posts": 1,
      "reactions": 5,
      "comments": 0,
      "impressions": 105,
      "engagement": "4.76%"
    },
    "angles": [
      {
        "id": "short-id",
        "hook": "One sentence hook in the user's own voice.",
        "angle": "One caption line for the idea.",
        "channel": "LinkedIn / X",
        "why": "Why this is timely.",
        "action_url": "t3code://new?prompt=...&repo=Owner%2Frepo"
      }
    ],
    "blog_seed": {
      "title": "Optional longer blog topic",
      "angle": "One caption line.",
      "action_url": "t3code://new?prompt=...&repo=Owner%2Frepo"
    }
  },
  "reach": {
    "window": "7 days vs prior 7 · Dec 22–28 vs Dec 15–21",
    "blog": {
      "name": "plog",
      "visitors": [4, 5],
      "views": [4, 41],
      "sessions": [4, 12],
      "bounce": [75, 16.7],
      "vercel": {"visitors": [1, 11], "views": [1, 54]},
      "top_pages": [{"label": "Top post label", "visitors": 2, "views": 2}],
      "takeaway": "Quiet week · views −90%"
    },
    "portfolio": {
      "name": "portfolio",
      "visitors": [42, 13],
      "views": [219, 41],
      "sessions": [42, 14],
      "bounce": [97.6, 78.6],
      "vercel": {"visitors": [24, 20], "views": [254, 243]},
      "top_pages": [{"label": "Top page label", "visitors": 6, "views": 23}],
      "takeaway": "Traffic +223% · 97.6% bounce"
    }
  },
  "building_seeds": {
    "window": "Last 7 days",
    "items": [
      {
        "source": "my-skills",
        "date": "Dec 29",
        "title": "Short headline",
        "detail": "One short line of what shipped.",
        "highlight": {"stat": "22", "label": "servers", "chips": ["Sentry #42", "Buffer #41"]}
      }
    ]
  },
  "oss": {
    "stats": {
      "open_total": 83,
      "green_own_other": 72,
      "green_dependabot": 6,
      "failing_dependabot": 3,
      "external_review": 2
    },
    "external": [
      {
        "repo": "Owner/repo",
        "number": 299,
        "label": "Short PR title",
        "state": "Open",
        "checks": "11 green",
        "reviews": "none yet",
        "url": "https://github.com/Owner/repo/pull/299"
      }
    ],
    "failing": [
      {
        "repo": "YourName/repo",
        "number": 27,
        "label": "What is failing",
        "url": "https://github.com/YourName/repo/pull/27"
      }
    ],
    "green_dependabot": {"count": 6, "detail": "repo #33 #32 #31 #30 #26"},
    "quiet": "No review requests, no merge conflicts",
    "suggested_action": {"text": "Short button label", "action_url": "t3code://new?..."}
  },
  "job": {
    "source": "atlas/jobs · career-ops",
    "funnel": {"tracked": 4, "pending": 219, "evaluated": 2, "interview": 1, "rejected": 1},
    "applications": [
      {"company": "Company A", "status": "Interview", "detail": "Next step short line"},
      {"company": "Company B", "status": "Rejected today", "detail": "Tracker status short line"}
    ],
    "email": {
      "subject": "Unread job email subject",
      "from": "Recruiter <recruiter@example.com>",
      "received": "Unread, 09:58 today",
      "summary": "One line what it says.",
      "url": "https://mail.google.com/..."
    },
    "suggested_action": {
      "text": "First move → second move",
      "action_url": "t3code://new?prompt=...&repo=Owner%2Fatlas"
    }
  },
  "calendar": {
    "calendar_name": "Rotina",
    "timezone": "America/Sao_Paulo",
    "today_events": [
      {"summary": "Acordar", "start": "08:00", "end": "09:00", "start_h": 8, "end_h": 9},
      {"summary": "Estudo", "start": "09:00", "end": "12:00", "start_h": 9, "end_h": 12}
    ],
    "tomorrow": "Same routine blocks",
    "needs_attention": [{"title": "Thread title", "detail": "One line", "url": "https://mail.google.com/..."}],
    "needs_attention_note": "No Gmail threads waiting · unread job email is under Job-search pulse"
  },
  "signals": [
    {
      "person": "Person Name",
      "title": "Talk or post title",
      "source": "Podcast · podcast",
      "date": "Dec 25",
      "url": "https://example.com/item",
      "why": "One short line.",
      "try_this": "One short action.",
      "post_angle": "One short post angle."
    }
  ]
}
```

## Rules for the data

- **Arrays of two numbers are `[current 7 days, prior 7 days]`:** visitors, views, sessions and bounce all follow that order. The hero percentage is computed from portfolio visitors and blog views.
- **Keep exactly two channels in `social.channels`:** one X channel with `handle`, one LinkedIn channel with `name`.
- **Give 2 or 3 `social.angles`:** each one gets a hook, short angle, channel, why and a `t3code://` discussion link. No full drafts.
- **Give 2 or 3 `signals`:** each needs a real URL, date, why, a small `try_this` and a short `post_angle`. If a source is missing, omit that signal and keep at least two.
- **The first `building_seeds.items` entry becomes the big lead tile:** optional `highlight` lifts a number and up to three chips out of its detail. Remaining items are grouped by `date`; keep their dates together.
- **`oss.stats` should add up:** `green_own_other + green_dependabot + failing_dependabot + external_review = open_total`. Omit `failing` or `external` when they are empty; the tiles disappear.
- **`job.suggested_action` drives the lime Next action tile:** split its text with `→` into the two moves; use a `t3code://new?prompt=...&repo=Owner%2Fatlas` link that only opens a draft.
- **`needs_attention` is optional:** include up to three Gmail threads that are actually waiting on a reply; leave it empty and write `needs_attention_note` when there are none.
- **Prompt links stay short:** percent-encode the prompt, keep the URL under 8000 characters, and use `repo=Owner%2Frepo` (or `pr=Owner%2Frepo%2FN` for a PR action). Angles ask to discuss the idea, not to ghostwrite the post.
- **Keep `snapshot_note` short:** the masthead splits it at the first `·` into two lines.
