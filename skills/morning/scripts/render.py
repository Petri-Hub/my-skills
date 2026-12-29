#!/usr/bin/env python3
"""Render a morning brief JSON snapshot into the self-contained bento HTML page.

Usage: python3 render.py <brief-data.json> <output.html>
"""

from __future__ import annotations

import json
import math
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "assets" / "icons"
CSS_PATH = ROOT / "assets" / "bento.css"


def esc(value) -> str:
    return escape(str(value), quote=True)


def txt(value) -> str:
    # Middle dots read as stray word tokens in T3's innerText word count; commas do not.
    shown = str(value).replace(" · ", ", ").replace("·", ",")
    return escape(shown, quote=False)


def icon(name: str, cls: str = "ico") -> str:
    path = ICONS / f"{name}.svg"
    if not path.is_file():
        path = ICONS / "spark.svg"
    svg = path.read_text(encoding="utf-8").strip()
    svg = re.sub(r"<title>.*?</title>", "", svg, flags=re.S)
    svg = re.sub(r"\srole=\"img\"", "", svg, count=1)
    svg = re.sub(r"<svg\b", f'<svg class="{cls}" aria-hidden="true" focusable="false"', svg, count=1)
    return svg


def number(value) -> str:
    return str(value)


def signed_pct(current, previous) -> str:
    try:
        cur, prev = float(current), float(previous)
    except (TypeError, ValueError):
        return "0%"
    if prev == 0:
        return "+new" if cur > 0 else "0%"
    pct = (cur - prev) / prev * 100
    n = int(pct + 0.5) if pct >= 0 else int(pct - 0.5)
    return f"+{n}%" if n >= 0 else f"−{abs(n)}%"


def bar_widths(current, previous) -> tuple[str, str]:
    try:
        cur, prev = float(current), float(previous)
    except (TypeError, ValueError):
        return "0%", "0%"
    top = max(cur, prev, 0.0001)
    conv = lambda value: f"{max(0, int(value / top * 100 + 0.5))}%"
    return conv(cur), conv(prev)


def as_list(value) -> list:
    return value if isinstance(value, list) else []


def parse_hour(label: str) -> float:
    try:
        h, m = label.strip().split(":")
        return int(h) + int(m) / 60
    except (ValueError, AttributeError):
        return 0.0


def event_hours(event: dict) -> tuple[float, float]:
    start = event.get("start_h")
    end = event.get("end_h")
    if start is None:
        start = parse_hour(event.get("start", "00:00"))
    if end is None:
        end = parse_hour(event.get("end", "00:00"))
        if str(event.get("end", "")).strip() == "00:00":
            end = 24.0
    start, end = float(start), float(end)
    if end <= start:
        end = min(24.0, start + 0.5)
    return max(0.0, min(24.0, start)), max(0.0, min(24.0, end))


def split_note(note: str) -> str:
    note = str(note or "").strip()
    if "·" in note:
        left, right = note.split("·", 1)
        return f"{txt(left.strip())}<br>{txt(right.strip())}"
    return txt(note)


def pill_class(status: str) -> str:
    low = str(status).lower()
    if any(word in low for word in ("risk", "fail", "error", "over")):
        return "pill-risk"
    if any(word in low for word in ("track", "ok", "good", "on")):
        return "pill-lime"
    return "pill-outline"


def action_parts(text: str) -> str:
    parts = [part.strip() for part in re.split(r"→|->", str(text), maxsplit=1)]
    if len(parts) == 2 and parts[1]:
        return (
            f"<span>{txt(parts[0])}</span>"
            f'<span class="step2"><span class="ar" aria-hidden="true">→</span>{txt(parts[1])}</span>'
        )
    return f"<span>{txt(text)}</span>"


def render_social(social: dict) -> str:
    channels = as_list(social.get("channels"))
    x = next((c for c in channels if str(c.get("service", "")).lower() in ("x", "twitter")), {})
    li = next((c for c in channels if str(c.get("service", "")).lower() == "linkedin"), {})

    def channel_segments(sent, goal) -> str:
        try:
            g, s = max(1, int(goal)), max(0, int(sent))
        except (TypeError, ValueError):
            g, s = 3, 0
        return "".join(f'<i class="{"on" if i < s else ""}"></i>' for i in range(g))

    out = []

    # X risk tile
    if x:
        slots = []
        for slot in as_list(x.get("slots")):
            label = str(slot)
            cls = "slot passed" if "pass" in label.lower() else "slot"
            slots.append(f'<span class="{cls}">{icon("clock")} {txt(label)}</span>')
        status = x.get("status", "")
        out.append(f'''  <section class="tile c4 t-coral xrisk" aria-labelledby="x-heading">
    <div class="x-watermark" aria-hidden="true">{icon("x")}</div>
    <div class="row row-wrap">
      <span class="kicker">{icon("buffer")} Social queue</span>
      <span class="pill {pill_class(status)}">{icon("alert")} {txt(status)}</span>
    </div>
    <div class="x-main">
      <div class="x-num big" id="x-heading">{txt(x.get("sent", 0))}<span>/{txt(x.get("goal", 3))}</span></div>
      <div class="x-info">
        <div class="x-handle"><span class="badge badge-ink">{icon("x")}</span> X <span class="x-at">{txt(x.get("handle", ""))}</span></div>
        <div class="x-sched"><span class="big">{txt(x.get("scheduled", 0))}</span> scheduled</div>
        <div class="seg3" aria-hidden="true">{channel_segments(x.get("sent", 0), x.get("goal", 3))}</div>
      </div>
    </div>
    <div class="slots">
      {''.join(slots)}
      <span class="qnote">{txt(x.get("note", ""))}</span>
    </div>
  </section>''')

    # Next action tile
    action = (social.get("action") or {}) if isinstance(social.get("action"), dict) else {}
    action_text = action.get("text") or (x.get("next_action") if isinstance(x.get("next_action"), str) else "")
    action_url = action.get("action_url")
    if not action_url:
        # The job search action doubles as the page's single next action.
        pass
    out.append('  <!-- Five-second strip -->')

    # LinkedIn tile
    if li:
        status = li.get("status", "")
        out.append(f'''  <section class="tile c2 t-li linkedin" aria-labelledby="li-heading">
    <div class="row">
      <span class="kicker" aria-hidden="true">{icon("linkedin")}</span>
      <span class="pill {pill_class(status)}">{icon("check")} {txt(status)}</span>
    </div>
    <div class="li-main">
      <div class="li-num big" id="li-heading">{txt(li.get("sent", 0))}<span>/{txt(li.get("goal", 3))}</span></div>
      <div class="li-id">
        <div class="li-name">{icon("linkedin")} LinkedIn</div>
        <div class="li-person">{txt(li.get("name", ""))}</div>
        <div class="li-sched"><b>{txt(li.get("scheduled", 0))}</b> scheduled</div>
      </div>
    </div>
    <div class="seg3 seg-li" aria-hidden="true">{channel_segments(li.get("sent", 0), li.get("goal", 3))}</div>
    <div class="li-slots">
      {''.join(f'<span class="li-slot">{icon("clock")} {txt(slot)}</span>' for slot in as_list(li.get("slots")))}
    </div>
    <div class="li-foot qnote qnote-light">{txt(li.get("note", ""))}</div>
  </section>''')

    # Plan tile
    goal_text = str(social.get("goal", "3 posts/week per channel")).strip()
    match = re.match(r"^(\d+)\s+(.*)$", goal_text)
    goal_num, goal_cap = (match.group(1), match.group(2)) if match else ("", goal_text)
    cap_html = txt(goal_cap).replace(" ", "<br>", 1) if match and " " in goal_cap else txt(goal_cap)
    out.append(f'''  <section class="tile c2 t-butter plan" aria-labelledby="plan-heading">
    <div class="row row-wrap">
      <span class="kicker" id="plan-heading" aria-label="Buffer method"><span aria-hidden="true">{icon("buffer")}</span></span>
      <span class="pill pill-ink">{txt(social.get("period", ""))}</span>
    </div>
    <div class="plan-main">
      <span class="pill pill-ink" style="align-self:flex-start">Goal</span>
      <div class="plan-line"><span class="big plan-num">{txt(goal_num)}</span><span class="plan-cap">{cap_html}</span></div>
    </div>
    <div class="plan-line plan-zero"><span class="big">{txt(social.get("scheduled_total", 0))}</span><span class="plan-cap">scheduled<br>total</span></div>
  </section>''')

    # Last post tile
    last = social.get("last_post")
    if isinstance(last, dict) and last:
        out.append(f'''  <section class="tile c2 t-paper last" aria-labelledby="last-heading">
    <div class="row row-wrap">
      <span class="kicker" id="last-heading">{icon("linkedin")} Last post</span>
      <span class="pill pill-outline">{txt(last.get("date", ""))}, {txt(last.get("channel", ""))}</span>
    </div>
    <div class="last-title">{txt(last.get("summary", ""))}</div>
    <div class="last-reach">
      <span class="big">{txt(last.get("reach", ""))}</span>
      <span class="last-reach-cap">reach</span>
      <span class="last-mark" aria-hidden="true">{icon("linkedin")}</span>
    </div>
  </section>''')

    # Angles
    for index, angle in enumerate(as_list(social.get("angles"))[:3], start=1):
        aid = angle.get("id", f"angle-{index}")
        out.append(f'''  <article class="tile c2 angle a{index}" aria-label="Post angle: {esc(aid)}">
    <div class="row">
      <span class="kicker" id="ang{index}-heading">{icon("target")} {txt(aid)}</span>
    </div>
    <blockquote class="hook">“{txt(angle.get("hook", ""))}”</blockquote>
    <p class="a-desc">{txt(angle.get("angle", ""))}</p>
    <div class="a-meta">
      <span title="Channel"><span aria-hidden="true">{icon("linkedin")}</span> {txt(angle.get("channel", ""))}</span>
      <span title="Why now"><span aria-hidden="true">{icon("spark")}</span> {txt(angle.get("why", ""))}</span>
    </div>
    <div class="a-foot">
      <a class="draft" href="{esc(angle.get("action_url", "#"))}" aria-label="Open a T3 discussion draft for {esc(aid)}">Draft {icon("arrow-up-right")}</a>
    </div>
  </article>''')

    # Blog seed
    seed = social.get("blog_seed")
    if isinstance(seed, dict) and seed:
        out.append(f'''  <article class="tile c3 t-ink seed" aria-labelledby="seed-heading">
    <div class="row">
      <span class="kicker" id="seed-heading">{icon("rss")} Blog seed</span>
      <span class="pill pill-coral" style="background:var(--coral);color:var(--ink)">{icon("rss")} plog</span>
    </div>
    <div class="seed-title">{txt(seed.get("title", ""))}</div>
    <div class="seed-desc">{txt(seed.get("angle", ""))}</div>
    <a class="btn btn-seed" href="{esc(seed.get("action_url", "#"))}">Draft {icon("arrow-up-right")}</a>
  </article>''')

    # Engagement ring
    engagement = social.get("engagement_7d")
    if isinstance(engagement, dict) and engagement:
        raw_pct = str(engagement.get("engagement", "0%"))
        try:
            pct = float(re.sub(r"[^0-9.]+", "", raw_pct) or 0)
        except ValueError:
            pct = 0.0
        circumference = 2 * math.pi * 42
        dash = circumference * max(0.0, min(100.0, pct)) / 100
        gap = circumference - dash
        stats = [
            ("posts", "post" if int(engagement.get("posts", 0) or 0) == 1 else "posts"),
            ("reactions", "reactions"),
            ("comments", "comments"),
            ("impressions", "impressions"),
        ]
        stat_html = "".join(
            f'<div class="eng-stat"><b>{txt(engagement.get(key, 0))}</b><span>{label}</span></div>'
            for key, label in stats
        )
        out.append(f'''  <section class="tile c3 t-paper engage" aria-labelledby="eng-heading">
    <div class="row row-wrap">
      <span class="kicker" id="eng-heading">{icon("buffer")} Buffer engagement 7d</span>
    </div>
    <div class="engage-main">
      <div class="ring" aria-hidden="true">
        <svg viewBox="0 0 120 120" role="presentation">
          <circle class="ring-track" cx="60" cy="60" r="42"></circle>
          <circle class="ring-val" cx="60" cy="60" r="42" style="stroke-dasharray: {dash:.2f} {gap:.2f}"></circle>
        </svg>
        <div class="ring-label">{txt(raw_pct)}</div>
      </div>
      <div class="eng-stats">{stat_html}</div>
    </div>
  </section>''')

    return "\n".join(out)


def render_reach(reach: dict) -> str:
    window = str(reach.get("window", ""))
    parts = [part.strip() for part in window.split("·", 1)]
    while len(parts) < 2:
        parts.append("")
    out = [f'''  <!-- 02 Reach -->
  <section class="tile c6 t-ink ticker" aria-label="Reach and analytics sources">
    <span class="kicker">{icon("chart-bar")} Reach &amp; analytics</span>
    <span class="tick-src">
      <span class="item"><span class="ph">{icon("posthog")}</span> PostHog primary</span>
      <span class="item"><span class="vc">{icon("vercel")}</span> Vercel cross-check</span>
    </span>
    <span class="tick-window"><span>{txt(parts[0])}</span><span>{txt(parts[1])}</span></span>
  </section>''']

    def tile(key: str) -> str:
        site = reach.get(key) or {}
        if not isinstance(site, dict) or not site:
            return ""
        is_portfolio = key == "portfolio"
        cls = "tile c3 t-orange reach" if is_portfolio else "tile c3 t-teal reach reach-teal"
        title = "Portfolio" if is_portfolio else f"Blog, {site.get('name', 'blog')}"
        visitors = as_list(site.get("visitors", [0, 0])) + [0, 0]
        views = as_list(site.get("views", [0, 0])) + [0, 0]
        sessions = as_list(site.get("sessions", [0, 0])) + [0, 0]
        bounce = as_list(site.get("bounce", [0, 0])) + [0, 0]
        if is_portfolio:
            hero_pct = signed_pct(visitors[0], visitors[1])
        else:
            hero_pct = signed_pct(views[0], views[1])
        if is_portfolio:
            side = f'<span class="reach-cap">Traffic</span><span class="pill pill-ink">{icon("target")} {txt(bounce[0])}% bounce</span>'
        else:
            pill = str(site.get("takeaway", "Views")).split("·", 1)[0].strip() or "Views"
            side = f'<span class="pill pill-cream">{txt(pill)}</span><span class="reach-cap">views</span>'

        rows = []
        for label, pair, fmt in (
            ("Visitors", visitors, lambda v: number(v)),
            ("Views", views, lambda v: number(v)),
            ("Sessions", sessions, lambda v: number(v)),
            ("Bounce", bounce, lambda v: f"{v}%"),
        ):
            cur, prev = pair[0], pair[1]
            w_cur, w_prev = bar_widths(cur, prev)
            rows.append(
                f'      <div class="cmp-row"><span class="cmp-label">{label}</span>'
                f'<span class="cmp-bars"><i class="now" style="width:{w_cur}"></i><i class="prior" style="width:{w_prev}"></i></span>'
                f'<span class="cmp-val nowv">{txt(fmt(cur))}</span><span class="cmp-val">{txt(fmt(prev))}</span></div>'
            )

        vercel = site.get("vercel")
        if isinstance(vercel, dict):
            v_vis = as_list(vercel.get("visitors", [0, 0])) + [0, 0]
            v_views = as_list(vercel.get("views", [0, 0])) + [0, 0]
            rows.append(
                f'      <div class="cmp-row vrow"><span class="vlabel"><span class="vname">{icon("vercel")} Vercel</span><em>visitors / views</em></span>'
                f'<span class="cmp-val nowv">{txt(v_vis[0])}/{txt(v_views[0])}</span><span class="cmp-val">{txt(v_vis[1])}/{txt(v_views[1])}</span></div>'
            )

        top_pages = as_list(site.get("top_pages"))
        top_html = ""
        if top_pages:
            top_rows = "".join(
                f'<div class="tp-row"><span class="tp-name">{txt(page.get("label", page.get("path", "")))}</span>'
                f'<span class="tp-num">{txt(page.get("visitors", 0))}/{txt(page.get("views", 0))}</span></div>'
                for page in top_pages[:3]
            )
            top_html = f'''    <div class="top">
      <div class="top-head"><span class="th" aria-hidden="true">{icon("chart-bar")}</span><span>visitors / views</span></div>
      {top_rows}
    </div>'''

        return f'''  <section class="{cls}" aria-labelledby="{key}-heading">
    <div class="reach-head">
      <h2 class="reach-title" id="{key}-heading">{txt(title)}</h2>
      <span class="kicker" aria-hidden="true">{icon("posthog")}</span>
    </div>
    <div class="reach-hero">
      <span class="big reach-big">{txt(hero_pct)}</span>
      <div class="reach-side">{side}</div>
    </div>
    <div class="cmp" role="group" aria-label="{esc(title)}, 7 days versus prior 7 days">
      <div class="cmp-row cmp-head"><span class="lbl"></span><span></span><span>7d</span><span>prior 7d</span></div>
{chr(10).join(rows)}
    </div>
{top_html}
  </section>'''

    out.append(tile("portfolio"))
    out.append(tile("blog"))
    return "\n".join(part for part in out if part)


def render_building(building: dict) -> str:
    items = as_list(building.get("items"))
    if not items:
        return ""
    lead = items[0]
    rest = items[1:]
    window = building.get("window", "Last 7 days")
    highlight = lead.get("highlight") if isinstance(lead.get("highlight"), dict) else None
    parts = []
    if highlight and (highlight.get("stat") or highlight.get("chips")):
        stat_html = ""
        if highlight.get("stat") is not None:
            stat_html = f'<div class="server"><span class="big">{txt(highlight.get("stat"))}</span><span class="server-cap">{txt(highlight.get("label", ""))}</span></div>'
        chips = as_list(highlight.get("chips"))
        chips_html = f'<div class="nodes">{"".join(f"<span>{txt(chip)}</span>" for chip in chips)}</div>' if chips else ""
        parts.append(f'''  <!-- 03 Building -->
  <section class="tile c2 t-butter build-lead" aria-labelledby="build-heading">
    <span class="kicker" id="build-heading">{icon("github")} Building &amp; content seeds</span>
    <div class="bl-title">{txt(lead.get("title", ""))}</div>
    <div class="bl-pills">
      <span class="pill pill-ink">{icon("github")} {txt(lead.get("source", ""))}</span>
      <span class="pill pill-outline" style="border-color:rgba(24,21,17,.4)">{icon("clock")} {txt(lead.get("date", ""))}</span>
      <span class="pill" style="background:rgba(24,21,17,.1)">{txt(window)}</span>
    </div>
    {stat_html}
    {chips_html}
    {f'<div class="lead-detail">{txt(lead.get("detail", ""))}</div>' if lead.get("detail") and not chips else ''}
  </section>''')
    else:
        parts.append(f'''  <!-- 03 Building -->
  <section class="tile c2 t-butter build-lead" aria-labelledby="build-heading">
    <span class="kicker" id="build-heading">{icon("github")} Building &amp; content seeds</span>
    <div class="bl-title">{txt(lead.get("title", ""))}</div>
    <div class="bl-pills">
      <span class="pill pill-ink">{icon("github")} {txt(lead.get("source", ""))}</span>
      <span class="pill pill-outline" style="border-color:rgba(24,21,17,.4)">{icon("clock")} {txt(lead.get("date", ""))}</span>
      <span class="pill" style="background:rgba(24,21,17,.1)">{txt(window)}</span>
    </div>
    <div class="lead-detail">{txt(lead.get("detail", ""))}</div>
  </section>''')

    if rest:
        groups: list[tuple[str, list[dict]]] = []
        for item in rest:
            date = str(item.get("date", ""))
            if groups and groups[-1][0] == date:
                groups[-1][1].append(item)
            else:
                groups.append((date, [item]))
        group_html = []
        for date, group in groups:
            entries = "".join(
                f'<div class="bitem"><div class="btitle">{txt(item.get("title", ""))} <span class="bsrc">{txt(item.get("source", ""))}</span></div>'
                f'<div class="bdetail">{txt(item.get("detail", ""))}</div></div>'
                for item in group
            )
            group_html.append(f'''    <div class="bgroup">
      <span class="bdate">{icon("clock")} {txt(date)}</span>
      <div class="bstack">{entries}</div>
    </div>''')
        parts.append(f'''  <section class="tile c4 t-paper build-list" aria-label="More ships from the last 7 days">
{chr(10).join(group_html)}
  </section>''')
    return "\n".join(parts)


def render_oss(oss: dict) -> str:
    out = []
    stats = oss.get("stats") if isinstance(oss.get("stats"), dict) else {}
    if stats:
        total = int(stats.get("open_total", 0) or 0)
        green_own = int(stats.get("green_own_other", 0) or 0)
        green_dep = int(stats.get("green_dependabot", 0) or 0)
        fail_dep = int(stats.get("failing_dependabot", 0) or 0)
        ext_count = int(stats.get("external_review", len(as_list(oss.get("external")))) or 0)
        segments = [
            ("st1", green_own, "var(--green)", "green own"),
            ("st2", green_dep, "var(--lime)", "green Dependabot"),
            ("st3", fail_dep, "var(--coral)", "failing Dependabot"),
            ("st4", ext_count, "var(--sky)", "external awaiting review"),
        ]
        visible = [(cls, count, color, label) for cls, count, color, label in segments if count > 0]
        if not visible:
            visible = [("st1", 1, "var(--green)", "open")]
        stack = "".join(f'<i class="{cls}" style="flex:{count} 1 0"></i>' for cls, count, _, _ in visible)
        legend = "".join(
            f'<div class="leg"><i style="background:{color}"></i><span><b>{count}</b> {label}</span></div>'
            for _, count, color, label in visible
        )
        green = oss.get("green_dependabot") if isinstance(oss.get("green_dependabot"), dict) else {}
        green_html = ""
        if green:
            green_html = f'''    <div class="gd">
      <div class="gd-head"><span>Green Dependabot waiting</span><b>{txt(green.get("count", 0))}</b></div>
      <div class="gd-detail">{txt(green.get("detail", ""))}</div>
    </div>'''
        quiet = oss.get("quiet", "")
        quiet_html = f'<div class="quiet">{icon("check")}<span>{txt(quiet)}</span></div>' if quiet else ""
        out.append(f'''  <!-- 04 OSS -->
  <section class="tile c2 t-ink oss-stats" aria-labelledby="oss-heading">
    <span class="kicker" id="oss-heading">{icon("github")} OSS &amp; GitHub pulse</span>
    <div class="oss-top"><span class="big">{total}</span><span class="oss-cap">open PRs</span></div>
    <div class="stack" aria-hidden="true">{stack}</div>
    <div class="legend">{legend}</div>
{green_html}
    {quiet_html}
  </section>''')

    external = as_list(oss.get("external"))
    if external:
        repos = []
        for pr in external:
            repo = str(pr.get("repo", ""))
            if repo and repo not in repos:
                repos.append(repo)
        heading = f"External: {repos[0]}" if len(repos) == 1 else "External OSS"
        first = external[0]
        links = "".join(
            f'<a class="pr" href="{esc(pr.get("url", "#"))}" target="_blank" rel="noopener noreferrer"><span class="num">#{txt(pr.get("number", ""))}</span><span>{txt(pr.get("label", ""))}</span>{icon("arrow-up-right")}</a>'
            for pr in external
        )
        pills = f'<span class="pill pill-ink">{txt(first.get("state", "Open"))}</span>'
        if first.get("checks"):
            pills += f' <span class="pill pill-green">{txt(first.get("checks"))}</span>'
        if first.get("reviews"):
            pills += f' <span class="pill pill-outline">{txt(first.get("reviews"))}</span>'
        out.append(f'''  <section class="tile c2 t-sky external" aria-labelledby="ext-heading">
    <span class="kicker" id="ext-heading">{icon("github")} {txt(heading)}</span>
    <div class="ext-status">{pills}</div>
    {links}
    <div class="ext-art" aria-hidden="true">{icon("github")}</div>
  </section>''')

    failing = as_list(oss.get("failing"))
    if failing:
        repos = []
        for pr in failing:
            repo = str(pr.get("repo", ""))
            if repo and repo not in repos:
                repos.append(repo)
        heading = f"CI failing: {repos[0]}" if len(repos) == 1 else "CI failing"
        links = "".join(
            f'<a class="fail" href="{esc(pr.get("url", "#"))}" target="_blank" rel="noopener noreferrer"><span class="num">#{txt(pr.get("number", ""))}</span><span>{txt(pr.get("label", ""))}</span>{icon("arrow-up-right")}</a>'
            for pr in failing
        )
        action = oss.get("suggested_action") if isinstance(oss.get("suggested_action"), dict) else {}
        btn = ""
        if action and action.get("action_url"):
            btn = f'<a class="btn btn-cream" href="{esc(action.get("action_url"))}">{txt(action.get("text", "Review failing PRs"))} {icon("arrow-up-right")}</a>'
        out.append(f'''  <section class="tile c2 t-red failing" aria-labelledby="fail-heading">
    <span class="kicker" id="fail-heading">{icon("alert")} {txt(heading)}</span>
    <div class="fail-list">{links}</div>
    {btn}
  </section>''')
    return "\n".join(out)


def render_job(job: dict) -> str:
    out = []
    funnel = job.get("funnel") if isinstance(job.get("funnel"), dict) else {}
    if funnel:
        source = str(job.get("source", "atlas/jobs · career-ops")).strip()
        stages = [
            ("tracked", funnel.get("tracked", 0), "tracked"),
            ("evaluated", funnel.get("evaluated", 0), "Evaluated"),
            ("interview", funnel.get("interview", 0), "Interview"),
            ("rejected", funnel.get("rejected", 0), "Rejected"),
        ]
        stage_html = "".join(f'<div class="fstage"><b>{txt(value)}</b><span>{label}</span></div>' for _, value, label in stages)
        out.append(f'''  <!-- 05 Jobs -->
  <section class="tile c2 t-cobalt funnel" aria-labelledby="job-heading">
    <span class="kicker" id="job-heading">{icon("briefcase")} Job-search pulse</span>
    <div class="fun-sub">Funnel, {txt(source)}, read-only</div>
    <div class="fun-top"><span class="big">{txt(funnel.get("pending", 0))}</span><span class="fun-cap">pending pipeline</span></div>
    <div class="fun-track" aria-hidden="true"><i></i></div>
    <div class="fun-stages">{stage_html}</div>
  </section>''')

    email = job.get("email")
    if isinstance(email, dict) and email:
        out.append(f'''  <section class="tile c4 t-mail mail" aria-labelledby="mail-heading">
    <div class="row row-wrap">
      <span class="kicker" id="mail-heading" aria-label="Gmail"><span aria-hidden="true">{icon("gmail")}</span></span>
      <span class="pill pill-red">{txt(email.get("received", ""))}</span>
    </div>
    <div class="mail-subject">{txt(email.get("subject", ""))}</div>
    <div class="mail-from">{txt(email.get("from", ""))}</div>
    <div class="mail-sum">{txt(email.get("summary", ""))}</div>
    <a class="btn btn-mail" href="{esc(email.get("url", "#"))}" target="_blank" rel="noopener noreferrer">Open email {icon("arrow-up-right")}</a>
    <div class="mail-art" aria-hidden="true">{icon("gmail")}</div>
  </section>''')
    return "\n".join(out)


def render_calendar(calendar: dict, waiting: list[dict]) -> str:
    out = []
    events = as_list(calendar.get("today_events"))
    if events:
        colors = ["#e2a400", "var(--cobalt)", "var(--coral)", "var(--cobalt)", "#e54a2d", "var(--ink)", "var(--teal)", "var(--violet)"]
        bars, cards, labels = [], [], []
        for i, event in enumerate(events):
            start, end = event_hours(event)
            left = start / 24 * 100
            width = max(0.4, (end - start) / 24 * 100)
            color = colors[i % len(colors)]
            bars.append(f'<span class="ev" style="left:{left:.3f}%;width:{width:.3f}%;background:{color}"></span>')
            cards.append(
                f'<div class="event" style="--dot:{color}"><b>{txt(event.get("summary", ""))}</b>'
                f'<span>{txt(event.get("start", ""))}–{txt(event.get("end", ""))}</span></div>'
            )
            labels.append(f'{event.get("summary", "")} {event.get("start", "")}–{event.get("end", "")}')
        tomorrow = calendar.get("tomorrow")
        foot = f'<div class="cal-foot"><span class="pill pill-ink">{icon("clock")} Tomorrow: {txt(tomorrow)}</span></div>' if tomorrow else ""
        out.append(f'''  <!-- 06 Calendar -->
  <section class="tile c4 t-lilac cal" aria-labelledby="cal-heading">
    <span class="kicker" id="cal-heading">{icon("googlecalendar")} Calendar</span>
    <div class="cal-head">
      <div class="cal-title">{txt(calendar.get("calendar_name", "Calendar"))}</div>
      <div class="cal-sub">{txt(calendar.get("timezone", "America/Sao_Paulo"))}</div>
    </div>
    <div class="daybar" role="img" aria-label="Today's routine: {esc(", ".join(labels))}">
      {''.join(bars)}
    </div>
    <div class="events">
      {''.join(cards)}
    </div>
    {foot}
  </section>''')

    if waiting:
        items = "".join(
            f'<li><b>{txt(item.get("title", ""))}</b>{txt(item.get("detail", ""))}'
            + (f' <a href="{esc(item.get("url"))}" target="_blank" rel="noopener noreferrer">Open</a>' if item.get("url") else "")
            + "</li>"
            for item in waiting[:3]
        )
        body = f'''    <div class="needs-main"><span class="big">{len(waiting[:3])}</span><div><div class="needs-copy">Waiting on you</div><div class="needs-note">Handled in the list below</div></div></div>
    <ul class="needs-list">{items}</ul>'''
    else:
        note = str(calendar.get("needs_attention_note", "")).strip()
        if note.lower().startswith("no gmail threads waiting"):
            note = note.split("·", 1)[1].strip() if "·" in note else ""
        body = f'''    <div class="needs-main">
      <span class="big">0</span>
      <div>
        <div class="needs-copy">No Gmail threads waiting</div>
        {f'<div class="needs-note">{txt(note)}</div>' if note else ''}
      </div>
    </div>
    <div class="needs-flow" aria-hidden="true">
      <span class="flow-badge flow-gmail">{icon("gmail")}</span>
      <span class="needs-arrow">→</span>
      <span class="flow-badge flow-job">{icon("briefcase")}</span>
    </div>'''
    out.append(f'''  <section class="tile c2 t-mint needs" aria-labelledby="needs-heading">
    <span class="kicker" id="needs-heading">{icon("check")} Needs attention</span>
{body}
  </section>''')
    return "\n".join(out)


def render_signals(signals: list[dict]) -> str:
    out = ["  <!-- 07 Signals -->"]
    for i, sig in enumerate(signals[:3], start=1):
        source = str(sig.get("source", ""))
        icon_name = sig.get("icon")
        if not icon_name:
            low = source.lower()
            if "podcast" in low:
                icon_name = "applepodcasts"
            elif "youtube" in low or "talk" in low or "video" in low:
                icon_name = "youtube"
            else:
                icon_name = "rss"
        source_display = source.replace("·", ",")
        if i == 1:
            kicker = f'<div class="sig-kicker kicker" id="s1-heading">{icon("spark")} What others are doing</div>'
        else:
            kicker = f'<div class="sig-kicker kicker" aria-hidden="true"><span class="sig-idx idx{i}"></span></div>'
        out.append(f'''  <article class="tile c2 sig s{i}" aria-labelledby="s{i}-heading">
    {kicker}
    <div class="sig-top">
      <span class="brand-ico">{icon(icon_name)}</span>
      <div class="sig-who"><span class="sig-person">{txt(sig.get("person", ""))}</span><span class="sig-date">{txt(sig.get("date", ""))}</span></div>
    </div>
    <a class="sig-title" href="{esc(sig.get("url", "#"))}" target="_blank" rel="noopener noreferrer">{txt(sig.get("title", ""))} {icon("arrow-up-right")}</a>
    <div class="sig-source">{txt(source_display)}</div>
    <div class="sig-row"><b title="Why" aria-label="Why">{icon("target")}</b><span>{txt(sig.get("why", ""))}</span></div>
    <div class="sig-row"><b title="Try" aria-label="Try">{icon("spark")}</b><span>{txt(sig.get("try_this", ""))}</span></div>
    <div class="sig-angle" aria-label="Post angle: {esc(sig.get("post_angle", ""))}">“{txt(sig.get("post_angle", ""))}”</div>
  </article>''')
    return "\n".join(out)


def render(data: dict) -> str:
    meta = data.get("meta") or {}
    social = data.get("social") or {}
    reach = data.get("reach") or {}
    building = data.get("building_seeds") or {}
    oss = data.get("oss") or {}
    job = data.get("job") or {}
    calendar = data.get("calendar") or {}
    signals = as_list(data.get("signals"))

    title = str(meta.get("title", ""))
    mast_date = str(meta.get("mast_date") or meta.get("short_date") or title)
    mast_meta = split_note(meta.get("snapshot_note", ""))
    action = job.get("suggested_action") if isinstance(job.get("suggested_action"), dict) else {}
    action_text = action.get("text", "") if action else ""
    action_url = action.get("action_url", "") if action else ""

    # Action tile needs the single next action, which is the job action.
    action_tile = f'''  <!-- Five-second strip -->
  <section class="tile c3 t-lime action" aria-labelledby="next-heading">
    <div class="row">
      <span class="kicker" id="next-heading">{icon("target")} Next action</span>
      <span class="stamp" aria-hidden="true">{icon("arrow-up-right")}</span>
    </div>
    <div class="action-copy">{action_parts(action_text)}</div>
    <a class="btn btn-action" href="{esc(action_url)}">Open draft {icon("arrow-up-right")}</a>
  </section>'''

    wait_rows = []
    for app in as_list(job.get("applications")):
        status = str(app.get("status", ""))
        detail = str(app.get("detail", ""))
        what = f"<b>{txt(status)}</b>" + (f", {txt(detail)}" if detail else "")
        wait_rows.append(f'<li><span class="who">{txt(app.get("company", ""))}</span><span class="what">{what}</span></li>')
    external_count = len(as_list(oss.get("external")))
    if external_count:
        wait_rows.append(f'<li class="wide">{external_count} external PRs awaiting review</li>')
    green = oss.get("green_dependabot") if isinstance(oss.get("green_dependabot"), dict) else {}
    if green and green.get("count"):
        wait_rows.append(f'<li class="wide">{txt(green.get("count"))} green Dependabot waiting</li>')
    wait_tile = f'''  <section class="tile c3 t-cobalt wait" aria-labelledby="wait-heading">
    <div class="row">
      <span class="kicker" id="wait-heading">{icon("clock")} Waiting on you</span>
      <span class="kicker" aria-hidden="true" style="opacity:.7">{icon("alert")}</span>
    </div>
    <ul class="wait-list">
      {''.join(wait_rows)}
    </ul>
  </section>'''

    mast = f'''  <!-- Cover -->
  <section class="tile c2 t-ink mast" aria-label="Masthead">
    <div class="mast-swatches" aria-hidden="true">
      <i style="background:var(--coral)"></i><i style="background:var(--butter)"></i><i style="background:var(--lime)"></i><i style="background:var(--cobalt)"></i>
    </div>
    <div class="mast-star" aria-hidden="true">{icon("spark")}</div>
    <div class="mast-title">Morning <em>Brief</em></div>
    <div class="mast-date">{txt(mast_date)}</div>
    <div class="mast-meta">{mast_meta}</div>
  </section>'''

    social_html = render_social(social)
    # Remove the placeholder action marker from social; action tile is placed between X and LinkedIn.
    social_parts = social_html.split("  <!-- Five-second strip -->")
    before_action = social_parts[0].rstrip()
    after_action = social_parts[1].strip() if len(social_parts) > 1 else social_html
    # Arrange: mast, X, action, wait, LinkedIn, plan, last, angles, seed, engagement.
    # social_html itself is in order X, (marker), LinkedIn, plan, last, angles, seed, engagement.
    body = "\n\n".join([
        mast,
        before_action,
        action_tile,
        wait_tile,
        after_action,
        render_reach(reach),
        render_building(building),
        render_oss(oss),
        render_job(job),
        render_calendar(calendar, as_list(calendar.get("needs_attention"))),
        render_signals(signals),
    ])

    css = CSS_PATH.read_text(encoding="utf-8")
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Morning brief · {txt(title)}</title>
<style>
{css}
</style>
</head>
<body>
<main class="board" aria-label="Morning brief · {esc(title)}">

{body}

</main>
</body>
</html>
'''


def count_words(html_text: str) -> int:
    from html.parser import HTMLParser

    class Text(HTMLParser):
        def __init__(self) -> None:
            super().__init__()
            self.skip = 0
            self.parts: list[str] = []

        def handle_starttag(self, tag, attrs):
            if tag in ("head", "style", "script", "svg"):
                self.skip += 1

        def handle_endtag(self, tag):
            if tag in ("head", "style", "script", "svg") and self.skip:
                self.skip -= 1

        def handle_data(self, data):
            if not self.skip:
                self.parts.append(data)

    parser = Text()
    parser.feed(html_text)
    return len(" ".join(parser.parts).split())


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    data_path, out_path = Path(argv[1]), Path(argv[2])
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except Exception as error:
        print(f"cannot read {data_path}: {error}", file=sys.stderr)
        return 1
    for key in ("meta", "social", "reach", "oss", "job", "calendar"):
        if key not in data:
            print(f"missing required key: {key}", file=sys.stderr)
            return 1
    if not as_list(data.get("signals")):
        print("missing required key: signals", file=sys.stderr)
        return 1
    if not (data.get("job", {}).get("suggested_action") or {}).get("action_url"):
        print("job.suggested_action.action_url is required for the Next action tile", file=sys.stderr)
        return 1
    html_text = render(data)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_text, encoding="utf-8")
    print(f"wrote {out_path} · {count_words(html_text)} words")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
