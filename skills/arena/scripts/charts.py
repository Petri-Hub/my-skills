#!/usr/bin/env python3
"""Draw the charts of an arena's report, leaving out the ones that would say nothing.

Usage:
    python3 charts.py <experiment folder> <animal>="<model name>" ... [--without timeline,scatter]

Reads <experiment folder>/measures.json, plus scores.json when a judge scored the results:
    {"scale": 5, "criteria": ["Clarity", "Craft"], "scores": {"fox": [4, 5], "bird": [3, 4]}}
Writes <experiment folder>/charts.html, a fragment with its own styles to paste into
report.html, and prints which charts it drew and why it left the others out. Rows follow
the order given.
Give the model name alone: the effort comes from measures.json and is always shown.
Repeated runs of one contender are fox-1, fox-2 and so on. They become one row, where
the bar is the median and each dot is a run.
It shows the model names, so in a blind pick, hold it until Petri has chosen.
"""

import json
import math
import sys
from html import escape
from pathlib import Path
from statistics import median

sys.dont_write_bytecode = True  # keep a __pycache__ folder out of the skill
from contenders import display, read_contenders  # noqa: E402

def duration(seconds):
    return f"{seconds:.0f} s" if seconds < 60 else f"{seconds / 60:.1f} min"


def price(dollars):
    return f"${dollars:.2f}" if dollars >= 0.01 else f"${dollars:.4f}"


# A run needs this many steps before its timeline shows a way of working.
STEPS_WORTH_DRAWING = 5
# Past this many marks across a full row, they shrink so they don't cover each other.
CROWDED = 60
KINDS = [("write", "writes a file"), ("command", "runs a command"), ("read", "reads or searches"), ("other", "other tool")]

# Title, how to read the value from a run, how to print it, and whether partial usage makes it a floor.
PANELS = [
    ("Time", lambda run: run["seconds"], duration, False),
    ("Tool calls", lambda run: run["tool_calls"], lambda count: f"{count:,.1f}".removesuffix(".0"), False),
    ("Output tokens", lambda run: run["tokens"] and run["tokens"]["outputTokens"], lambda count: f"{count:,.0f}", True),
    ("List price", lambda run: run["list_price_usd"], price, True),
]

STYLE = """<style>
.arena-charts{font-family:var(--font-sans,system-ui,sans-serif);color:var(--foreground,#191919);display:grid;grid-template-columns:minmax(0,1fr);gap:30px}
.arena-charts h3{font-size:14px;margin:0 0 10px}
.arena-charts .row{margin:0 0 10px}
.arena-charts .who{font-size:13px;margin-bottom:4px}
.arena-charts .who span{color:var(--muted-foreground,#666)}
.arena-charts .bars{display:grid;grid-template-columns:max-content minmax(0,1fr) max-content;gap:10px 12px;align-items:center}
.arena-charts .bars .who{margin:0}
@media (max-width:560px){.arena-charts .bars .who span{display:block;font-size:12px}}
.arena-charts .track{position:relative;height:18px;border-left:1px solid var(--muted-foreground,#666)}
.arena-charts .bar{height:18px;min-width:2px;border-radius:0 4px 4px 0;background:var(--c)}
.arena-charts .floor{opacity:.45}
.arena-charts .dot{position:absolute;top:5px;width:8px;height:8px;margin-left:-4px;border-radius:50%;background:var(--foreground,#191919);box-shadow:0 0 0 2px var(--background,#fff)}
.arena-charts .value{font-size:13px;font-variant-numeric:tabular-nums;min-width:56px;text-align:right}
.arena-charts .none{color:var(--muted-foreground,#666)}
.arena-charts p{font-size:13px;color:var(--muted-foreground,#666);margin:-4px 0 12px}
.arena-charts .key{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:13px;margin:0 0 12px}
.arena-charts .key span{display:flex;align-items:center;gap:6px}
.arena-charts .mark{display:inline-block;width:11px;height:11px;background:var(--c,var(--muted-foreground,#666))}
.arena-charts .write,.arena-charts .read{box-shadow:0 0 0 1px var(--background,#fff)}
.arena-charts .write{border-radius:2px}
.arena-charts .command{clip-path:polygon(50% 0,100% 100%,0 100%)}
.arena-charts .read{border-radius:50%}
.arena-charts .other{clip-path:polygon(50% 0,100% 50%,50% 100%,0 50%)}
.arena-charts .steps{position:relative;height:18px;margin-right:12px}
.arena-charts .steps::before{content:"";position:absolute;left:0;top:8px;height:2px;width:var(--w);background:var(--c);opacity:.45}
.arena-charts .steps .mark{position:absolute;top:3px;margin-left:-5px}
.arena-charts .crowded .mark{width:6px;height:6px;top:6px;margin-left:-3px;opacity:.7}
.arena-charts .axis{position:relative;height:18px;font-size:12px;color:var(--muted-foreground,#666);margin-right:12px}
.arena-charts .axis span{position:absolute;transform:translateX(-50%);white-space:nowrap}
.arena-charts .axis span:first-child{transform:none}
.arena-charts .plot{position:relative;height:220px;margin:0 12px 4px 30px;border-left:1px solid var(--muted-foreground,#666);border-bottom:1px solid var(--muted-foreground,#666)}
.arena-charts .plot .grid{position:absolute;left:0;right:0;border-top:1px solid var(--border,#ddd)}
.arena-charts .plot .grid span{position:absolute;right:100%;margin-right:8px;top:-9px;font-size:12px;color:var(--muted-foreground,#666)}
.arena-charts .plot .point{position:absolute;width:12px;height:12px;margin:-6px;border-radius:50%;background:var(--c)}
.arena-charts .plot .name{position:absolute;font-size:13px;white-space:nowrap;margin-top:-10px}
.arena-charts .heat{table-layout:fixed;border-collapse:separate;border-spacing:2px}
.arena-charts .heat th{font-weight:400;color:var(--muted-foreground,#666);white-space:normal;border:0;padding:4px;text-align:center}
.arena-charts .heat td{text-align:center;border:0;border-radius:4px;padding:9px 4px}
.arena-charts .heat td:first-child{text-align:left}
.arena-charts .heat td span{display:block;font-size:12px;color:var(--muted-foreground,#666)}
.arena-charts .heat th:first-child{width:28%}
.arena-charts details{font-size:13px}
.arena-charts summary{cursor:pointer;color:var(--muted-foreground,#666)}
.arena-charts .scroll{overflow-x:auto}
.arena-charts table{border-collapse:collapse;width:100%;margin-top:8px}
.arena-charts th,.arena-charts td{text-align:left;padding:6px 12px 6px 0;border-bottom:1px solid var(--border,#ddd);white-space:nowrap}
</style>"""


def read_cell(runs, read, show, floors):
    """Return the median, its label, whether it is only a floor, and the value of each run."""
    values = [read(run) for run in runs]
    if not values or None in values:
        return None, "not reported", False, []
    partial = floors and any(run["usage"] == "partial" for run in runs)
    middle = median(values)
    return middle, ("≥ " if partial else "") + show(middle), partial, values


def who(row):
    runs = row["runs"]
    name = display(runs[0]["codename"] if len(runs) == 1 else row["animal"])
    return f"<b>{name}</b> <span>{escape(row['label'])}</span>"


def draw_panel(rows, panel):
    title, read, show, floors = panel
    cells = [read_cell(row["runs"], read, show, floors) for row in rows]
    longest = max((max(values) for *_, values in cells if values), default=0) or 1
    note = " (median, one dot per run)" if any(len(row["runs"]) > 1 for row in rows) else ""
    parts = [f'<section><h3>{title}{note}</h3><div class="bars">']
    for row, (value, label, partial, values) in zip(rows, cells):
        parts.append(f'<div class="who">{who(row)}</div>')
        if value is None:
            parts.append(f'<span class="value none">{label}</span><span></span>')
            continue
        hint = escape(f"{row['label']}: {', '.join(show(each) for each in values)}")
        dots = "".join(f'<i class="dot" style="left:{each / longest:.1%}"></i>' for each in values) if len(values) > 1 else ""
        parts.append(
            f'<div class="track" title="{hint}">'
            f'<div class="bar{" floor" if partial else ""}" style="{paint(row)};width:{value / longest:.1%}"></div>{dots}'
            f'</div><span class="value">{label}</span>'
        )
    return "".join(parts) + "</div></section>"


def each_run(rows):
    return [(run, row) for row in rows for run in row["runs"]]


def paint(row):
    return f"--c:{row['light']};--c:light-dark({row['light']},{row['dark']})"


def round_step(top, steps=4):
    """Pick a round distance between axis labels, so that about `steps` of them reach the top."""
    raw = top / steps
    size = 10 ** math.floor(math.log10(raw))
    return next(size * factor for factor in (1, 2, 5, 10) if size * factor >= raw)


def draw_timeline(rows):
    runs = each_run(rows)
    if any("calls" not in run or not run["seconds"] for run, _ in runs):
        return None, "measures.json has no list of calls or no time for some run"
    if max(len(run["calls"]) for run, _ in runs) < STEPS_WORTH_DRAWING:
        return None, f"no run made {STEPS_WORTH_DRAWING} calls, so there are no steps to compare"
    end = max(max([run["seconds"]] + [call["at"] for call in run["calls"]]) for run, _ in runs)
    unit, name = (60, "min") if end >= 120 else (1, "s")
    step = round_step(end / unit)
    if unit == 60:
        step = max(step, 1)
    used = {call["kind"] for run, _ in runs for call in run["calls"]}
    key = "".join(f'<span><i class="mark {kind}"></i>{text}</span>' for kind, text in KINDS if kind in used)
    parts = [
        '<section><h3>How each one worked, from start to finish</h3>'
        "<p>Each mark is one action. The line between marks is the model thinking or writing.</p>"
        f'<div class="key">{key}</div>'
    ]
    for run, row in runs:
        marks = "".join(
            f'<i class="mark {call["kind"]}" style="left:{call["at"] / end:.2%}" title="{escape(duration(call["at"]))}: {escape(call["what"])}"></i>'
            for call in run["calls"]
        )
        crowded = " crowded" if len(run["calls"]) / (run["seconds"] / end) > CROWDED else ""
        parts.append(
            f'<div class="row"><div class="who">{who({**row, "runs": [run]})}</div>'
            f'<div class="steps{crowded}" style="{paint(row)};--w:{run["seconds"] / end:.2%}">{marks}</div></div>'
        )
    ticks = [index * step for index in range(int(end / unit / step + 1e-9) + 1)]
    labels = "".join(f'<span style="left:{tick * unit / end:.2%}">{tick:g} {name}</span>' for tick in ticks)
    return "".join(parts) + f'<div class="axis">{labels}</div></section>', None


def draw_heatmap(rows, scores):
    if not scores:
        return None, "there is no scores.json"
    if len(scores["criteria"]) < 2:
        return None, "one criterion is a ranking, and the answer already says it"
    head = "".join(f"<th>{escape(name)}</th>" for name in scores["criteria"])
    body = ""
    for run, row in each_run(rows):
        cells = "".join(
            f'<td style="background:color-mix(in oklab,var(--foreground,#191919) {score / scores["scale"] * 32:.0f}%,transparent)">{score:g}</td>'
            for score in scores["scores"][run["codename"]]
        )
        body += f"<tr><td>{who({**row, 'runs': [run]})}</td>{cells}</tr>"
    return (
        '<section><h3>Where each one is strong or weak</h3>'
        f"<p>Scores from 1 to {scores['scale']}. A stronger shade is a better score.</p>"
        f'<div class="scroll"><table class="heat"><tr><th></th>{head}</tr>{body}</table></div></section>'
    ), None


def draw_scatter(rows, scores):
    if not scores:
        return None, "there is no scores.json"
    runs = each_run(rows)
    if len(runs) < 3:
        return None, "with two runs, the bars and the scores already show the trade"
    title, read, show = "list price", lambda run: run["list_price_usd"], price
    if any(read(run) is None or run["usage"] == "partial" for run, _ in runs):
        title, read, show = "time", lambda run: run["seconds"], duration
    if any(not read(run) for run, _ in runs):
        return None, "some run has neither a complete price nor a time"
    unit = 60 if title == "time" and max(read(run) for run, _ in runs) >= 120 else 1
    step = round_step(max(read(run) for run, _ in runs) / unit) * unit
    right = math.ceil(max(read(run) for run, _ in runs) / step + 0.15) * step
    height = lambda score: (score - 1) / (scores["scale"] - 1) if scores["scale"] > 1 else 0
    grid = "".join(
        f'<div class="grid" style="bottom:{height(score):.1%}"><span>{score}</span></div>' for score in range(1, scores["scale"] + 1)
    ) if scores["scale"] <= 10 else ""
    points = ""
    for run, row in runs:
        values = scores["scores"][run["codename"]]
        average = sum(values) / len(values)
        x, y = read(run) / right, 1 - height(average)
        side = f"right:{1 - x:.1%};margin-right:12px" if x > 0.6 else f"left:{x:.1%};margin-left:12px"
        points += (
            f'<i class="point" style="{paint(row)};left:{x:.1%};top:{y:.1%}" title="{escape(row["label"])}: {average:.1f}, {show(read(run))}"></i>'
            f'<span class="name" style="{side};top:{y:.1%}">{who({**row, "runs": [run]})}</span>'
        )
    ticks = "".join(
        f'<span style="left:{index * step / right:.1%}">{show(index * step) if index else "0"}</span>' for index in range(int(right / step + 1e-9) + 1)
    )
    return (
        f'<section><h3>Is the extra {"money" if title == "list price" else "time"} worth it?</h3>'
        f"<p>Average score going up, {title} going right. The best place is the top left.</p>"
        f'<div class="plot">{grid}{points}</div><div class="axis" style="margin-left:30px">{ticks}</div></section>'
    ), None


def read_scores(folder, codenames):
    path = folder / "scores.json"
    if not path.exists():
        return None
    scores = json.loads(path.read_text())
    for codename in codenames:
        if len(scores["scores"].get(codename, [])) != len(scores["criteria"]):
            raise SystemExit(f"scores.json needs one score per criterion for {codename}.")
    return scores


def draw_table(rows):
    head = "".join(f"<th>{title}</th>" for title, *_ in PANELS)
    body = "".join(
        f"<tr><td>{who({**row, 'runs': [run]})}</td>"
        + "".join(f"<td>{read_cell([run], read, show, floors)[1]}</td>" for _, read, show, floors in PANELS)
        + "</tr>"
        for row in rows
        for run in row["runs"]
    )
    return f'<details><summary>Show the numbers for each run</summary><div class="scroll"><table><tr><th>Run</th>{head}</tr>{body}</table></div></details>'


def main(arguments):
    without = set()
    if "--without" in arguments:
        index = arguments.index("--without")
        without = set("".join(arguments[index + 1 : index + 2]).split(","))
        arguments = arguments[:index] + arguments[index + 2 :]
    if unknown := without - {"timeline", "heatmap", "scatter"}:
        raise SystemExit(f"--without takes timeline, heatmap or scatter, not {', '.join(unknown)}.")
    if len(arguments) < 2 or any("=" not in pair for pair in arguments[1:]):
        raise SystemExit(__doc__)
    folder = Path(arguments[0]).expanduser()
    rows = read_contenders(folder, arguments[1:])
    scores = read_scores(folder, [run["codename"] for run, _ in each_run(rows)])
    reported = [panel for panel in PANELS if any(panel[1](run) is not None for run, _ in each_run(rows))]
    charts = [("scatter", draw_scatter(rows, scores)), ("heatmap", draw_heatmap(rows, scores)), ("timeline", draw_timeline(rows))]
    print(f"bars: {', '.join(title.lower() for title, *_ in reported)}")
    drawn = {}
    for name, (html, reason) in charts:
        if name in without:
            html, reason = None, "you asked to leave it out"
        drawn[name] = html or ""
        print(f"{name}: {'drawn' if html else 'left out, ' + reason}")
    panels = drawn["scatter"] + drawn["heatmap"] + "".join(draw_panel(rows, panel) for panel in reported) + drawn["timeline"]
    target = folder / "charts.html"
    target.write_text(f'{STYLE}\n<div class="arena-charts">{panels}{draw_table(rows)}</div>\n')
    print(f"wrote {target}")


if __name__ == "__main__":
    main(sys.argv[1:])
