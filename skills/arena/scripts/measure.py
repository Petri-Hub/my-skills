#!/usr/bin/env python3
"""Measure arena runs from T3 Code's own records, without changing them.

Usage:
    python3 measure.py <experiment folder> <codename>=<childThreadId> ...

Prints one table row per run and writes <experiment folder>/measures.json.
T3's database is internal to T3, so an update can move it or rename a field.
The script then stops with an error or prints "n/a" instead of guessing.
A ">=" marks partial usage, where T3 missed some tokens and the real number is higher.
"""

import json
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

T3 = Path.home() / ".t3" / "userdata"
DATABASE = T3 / "statev2.sqlite"
RATES = T3 / "usage-model-rates.json"

TOOL_TYPES = {"command_execution", "dynamic_tool", "file_change", "file_search", "web_search", "subagent"}
EFFORT_SUFFIX = re.compile(r"-(minimal|low|medium|high|xhigh|max)$")
EFFORT_OPTIONS = ("effort", "thought_level", "reasoningEffort", "variant")
TOKEN_FIELDS = ("inputTokens", "cachedInputTokens", "cacheCreationTokens", "outputTokens", "reasoningTokens")
# Files the conductor keeps in the experiment folder that a contender has no reason to open.
CONDUCTOR_FILES = ("plan.md", "scores.md", "measures.json", "report.html", "report.md")


def seconds_between(start, end):
    if not start or not end:
        return None
    parse = lambda text: datetime.fromisoformat(text.replace("Z", "+00:00"))
    return round((parse(end) - parse(start)).total_seconds(), 1)


def rate_for(model, rates):
    """Find the list price for a model name as T3 reports it. None when it isn't listed."""
    names = [model, EFFORT_SUFFIX.sub("", model)]
    for name in names:
        candidates = [name, f"gemini/{name}"]
        if "/" in name:
            provider, bare = name.split("/", 1)
            candidates = [f"{provider.replace('-', '_')}/{bare}", name]
        for key in candidates:
            if "input_cost_per_token" in rates.get(key, {}):
                return rates[key]
    return None


def list_price(tokens, rate):
    """Price the tokens at base list rates. Input includes cached tokens, and output includes reasoning."""
    base = rate["input_cost_per_token"]
    cached, written = tokens["cachedInputTokens"], tokens["cacheCreationTokens"]
    fresh = max(tokens["inputTokens"] - cached - written, 0)
    return (
        fresh * base
        + cached * rate.get("cache_read_input_token_cost", base)
        + written * rate.get("cache_creation_input_token_cost", base)
        + tokens["outputTokens"] * rate.get("output_cost_per_token", 0)
    )


def effort_of(database, thread):
    """Read the effort the run was started with. None when it was left at the provider's default."""
    row = database.execute(
        "select payload_json from orchestration_v2_projection_runs where thread_id = ? order by ordinal limit 1", (thread,)
    ).fetchone()
    options = (json.loads(row[0]).get("modelSelection") or {}).get("options") if row else None
    chosen = {option["id"]: option["value"] for option in options or []}
    effort = next((chosen[name] for name in EFFORT_OPTIONS if name in chosen), None)
    return None if effort == "t3:default" else effort


def kind_of(item):
    """Say what a tool call did, in the three groups the timeline draws, or "other"."""
    if item["type"] == "file_change":
        return "write"
    if item["type"] == "command_execution":
        return "command"
    if item["type"] in ("file_search", "web_search") or str(item.get("toolName")).lower() in ("read", "grep", "glob"):
        return "read"
    return "other"


def describe(item):
    detail = item.get("title") or item.get("toolName") or item["type"]
    if item["type"] in ("command_execution", "file_change"):
        detail = item.get("input") or item.get("fileName") or detail
    return " ".join(str(detail).split())[:90]


def find_strays(items, folder, codename, siblings):
    """List tool calls that touched another run, an earlier experiment beside this one, the conductor's files or long-term memory."""
    workbench = folder.parent
    spellings = [str(workbench)]
    if workbench.is_relative_to(Path.home()):
        spellings += [f"{home}/{workbench.relative_to(Path.home())}" for home in ("~", "$HOME", "${HOME}")]
    root = "|".join(map(re.escape, spellings))
    others = "|".join(re.escape(name) for name in siblings if name != codename)
    outside = re.compile(rf"(?<![\w.])(?:{root})(?![\w-])(?!/{re.escape(folder.name)}/(?:shared|runs/{re.escape(codename)})(?![\w-]))[^\s\"'\\]*")
    relative = re.compile(rf"\.\./(?:\.\./)*(?:runs/)?(?:{others or '(?!)'}|{'|'.join(map(re.escape, CONDUCTOR_FILES))})(?![\w-])")
    memory = re.compile(r"\bmemory_(?:query|recent|read_page|explore|briefing)\b")
    strays = []
    for item in items:
        call = json.dumps({key: item.get(key) for key in ("toolName", "title", "input", "fileName", "pattern")})
        for pattern in (outside, relative, memory):
            match = pattern.search(call)
            if match:
                strays.append(match.group(0))
    return sorted(set(strays))


def measure(database, rates, folder, codename, thread, siblings):
    turns = [
        json.loads(row[0])
        for row in database.execute(
            "select payload_json from orchestration_v2_projection_provider_turns where thread_id = ? order by ordinal",
            (thread,),
        )
    ]
    if not turns:
        raise SystemExit(f"{codename}: T3 has no turns for {thread}. Check the childThreadId.")

    items = [
        json.loads(row[0])
        for row in database.execute(
            "select payload_json from orchestration_v2_projection_turn_items where thread_id = ? order by ordinal",
            (thread,),
        )
    ]
    tools = [item for item in items if item.get("type") in TOOL_TYPES]
    usages = [turn.get("turnTokenUsage") or {} for turn in turns]
    states = {usage.get("usageStatus", "unavailable") for usage in usages}
    usage_state = states.pop() if len(states) == 1 else "partial"
    models = sorted({model for usage in usages for model in usage.get("models", [])})
    if not models:
        models = sorted({turn["model"] for turn in turns if turn.get("model")})

    tokens = None
    if usage_state != "unavailable":
        tokens = {field: sum(usage.get(field) or 0 for usage in usages) for field in TOKEN_FIELDS}
    rate = rate_for(models[0], rates) if len(models) == 1 else None

    durations = [seconds_between(turn.get("startedAt"), turn.get("completedAt")) for turn in turns]
    return {
        "codename": codename,
        "thread": thread,
        "models": models,
        "effort": effort_of(database, thread),
        "status": turns[-1].get("status"),
        "seconds": None if None in durations else round(sum(durations), 1),
        "turns": len(turns),
        "tool_calls": len(tools),
        "calls": [
            {"at": seconds_between(turns[0].get("startedAt"), item["startedAt"]), "kind": kind_of(item), "what": describe(item)}
            for item in tools
            if item.get("startedAt") and turns[0].get("startedAt")
        ],
        "usage": usage_state,
        "used_subagents": any(usage.get("hasSubagents") for usage in usages),
        "tokens": tokens,
        "list_price_usd": round(list_price(tokens, rate), 4) if tokens and rate else None,
        "strays": find_strays(tools, folder, codename, siblings),
    }


def show(value, template="{}"):
    return "n/a" if value is None else template.format(value)


def main(arguments):
    if len(arguments) < 2 or any("=" not in pair for pair in arguments[1:]):
        raise SystemExit(__doc__)
    folder = Path(arguments[0]).expanduser().resolve()
    runs = dict(pair.split("=", 1) for pair in arguments[1:])
    if not folder.is_dir():
        raise SystemExit(f"No such experiment folder: {folder}")
    if not DATABASE.exists():
        raise SystemExit(f"T3's database is not at {DATABASE}. T3 may have moved it; report time from t3_thread_read.")

    rates = json.loads(RATES.read_text())["document"] if RATES.exists() else {}
    database = sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True)
    try:
        results = [measure(database, rates, folder, name, thread, runs) for name, thread in runs.items()]
    except sqlite3.OperationalError as error:
        raise SystemExit(f"T3's database changed shape ({error}). Report time from t3_thread_read and usage as n/a.")
    finally:
        database.close()

    print("| Run | Model that ran | Effort | Status | Time | Tool calls | Output tokens | List price | Usage | Strays |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for result in results:
        floor = ">=" if result["usage"] == "partial" else ""
        usage = result["usage"] + (", subagents not counted" if result["used_subagents"] else "")
        cells = (
            result["codename"],
            ", ".join(result["models"]) or "n/a",
            result["effort"] or "default",
            result["status"],
            show(result["seconds"] and result["seconds"] / 60, "{:.1f} min"),
            result["tool_calls"],
            show(result["tokens"] and result["tokens"]["outputTokens"], floor + "{:,}"),
            show(result["list_price_usd"], floor + "${:.2f}"),
            usage,
            len(result["strays"]),
        )
        print("| " + " | ".join(str(cell) for cell in cells) + " |")
    for result in results:
        for stray in result["strays"]:
            print(f"stray: {result['codename']} -> {stray}")

    target = folder / "measures.json"
    target.write_text(json.dumps(results, indent=2) + "\n")
    print(f"wrote {target}")


if __name__ == "__main__":
    main(sys.argv[1:])
