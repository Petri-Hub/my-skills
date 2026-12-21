#!/usr/bin/env python3
"""Lists the version of every MCP server in mcps/mcp.json and of the MCPProxy gateway, next to the
newest release that is at least a week old. It reads registries and runs nothing it downloads.

Usage: versions.py [--json]
"""
import json
import re
import shutil
import subprocess
import sys
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

WAIT_DAYS = 7
REPO = Path(__file__).resolve().parents[3]
EXACT_VERSION = re.compile(r"^\d+\.\d+(\.\d+)?([.+-][\w.]+)?$")
STABLE_VERSION = {"npm": re.compile(r"^\d+\.\d+\.\d+$"), "pypi": re.compile(r"^\d+(\.\d+)+$")}
RUNNERS = {"npx": "npm", "uvx": "pypi"}
GATEWAY_RELEASES = "https://api.github.com/repos/smart-mcp-proxy/mcpproxy-go/releases"


@dataclass
class Component:
    name: str
    ecosystem: str
    package: str = ""
    spec: str = ""
    kind: str = ""
    installed: str = ""
    newest: str = ""
    target: str = ""
    age_days: int | None = None
    provenance: str = ""
    status: str = ""


def main() -> None:
    components = [gateway_component(), *server_components()]
    for component in components:
        describe(component)

    if "--json" in sys.argv:
        print(json.dumps([asdict(c) for c in components], indent=2))
    else:
        print_report(components)


def server_components() -> list[Component]:
    servers = json.loads((REPO / "mcps" / "mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    return [component_for(server["name"], server) for server in servers]


def component_for(name: str, server: dict) -> Component:
    if "url" in server:
        return Component(name, "remote", kind="remote", status="🌐 run by the vendor")

    runner = next((arg for arg in [server["command"], *server.get("args", [])] if arg in RUNNERS), None)
    if runner is None:
        return Component(name, "local", kind="program", status="🧩 a local program with no package version")

    ecosystem = RUNNERS[runner]
    package, spec = split_spec(package_argument(server, runner), ecosystem)
    kind = kind_of(spec)
    return Component(name, ecosystem, package=package, spec=spec, kind=kind,
                     installed=spec.removeprefix("==") if kind == "pinned" else "")


def package_argument(server: dict, runner: str) -> str:
    arguments = server.get("args", []) if server["command"] == "sandbox" else [server["command"], *server.get("args", [])]
    after_runner = arguments[arguments.index(runner) + 1:]
    if "--from" in after_runner:
        return after_runner[after_runner.index("--from") + 1]
    return next(arg for arg in after_runner if not arg.startswith("-"))


def split_spec(argument: str, ecosystem: str) -> tuple[str, str]:
    if ecosystem == "pypi":
        match = re.match(r"^([A-Za-z0-9_.-]+)(?:@|(?=[=<>~!]))(.*)$", argument)
        return (match.group(1), match.group(2)) if match else (argument, "")

    name, separator, spec = argument.rpartition("@")
    if not separator or not name:
        return argument, ""
    return name, spec


def kind_of(spec: str) -> str:
    spec = spec.removeprefix("==")
    if spec in ("", "latest"):
        return "floating"
    return "pinned" if EXACT_VERSION.match(spec) else "range"


def gateway_component() -> Component:
    component = Component("MCPProxy gateway", "github", package="mcpproxy-go", kind="pinned")
    if not shutil.which("mcpproxy"):
        component.status = "❌ not installed"
        return component

    version = re.search(r"v(\d+\.\d+\.\d+)", run(["mcpproxy", "version"]))
    if version:
        component.installed = version.group(1)
    else:
        component.status = "❌ could not read its version"
    return component


def describe(component: Component) -> None:
    if not component.package or component.status:
        return

    try:
        releases = releases_of(component)
        component.newest = newest_version(releases)
        component.target = target_version(component, releases)
        component.age_days = releases.get(component.target)
        component.provenance = provenance(component.ecosystem, component.package, component.target)
    except Exception as error:
        component.status = f"❌ lookup failed: {error}"
        return

    component.status = status_of(component)


def target_version(component: Component, releases: dict[str, int]) -> str:
    if component.kind == "floating":
        return newest_version(releases)

    settled = newest_version({v: age for v, age in releases.items() if age >= WAIT_DAYS})
    if component.installed and version_key(component.installed) >= version_key(settled):
        return component.installed
    return settled


def status_of(component: Component) -> str:
    if component.kind == "floating":
        return "🔁 updates on its own"
    if component.kind == "range":
        return "📌 a version range, pin it exactly"
    if version_key(component.target) > version_key(component.installed):
        return "⬆️ update available"
    return "✅ up to date"


def newest_version(releases: dict[str, int]) -> str:
    return max(releases, key=version_key, default="")


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version))


def releases_of(component: Component) -> dict[str, int]:
    if component.ecosystem == "github":
        return github_releases()
    if component.ecosystem == "npm":
        return npm_releases(component.package)
    return pypi_releases(component.package)


def github_releases() -> dict[str, int]:
    return {
        release["tag_name"].removeprefix("v"): days_since(release["published_at"])
        for release in fetch_json(f"{GATEWAY_RELEASES}?per_page=50")
        if not release["prerelease"] and not release["draft"]
    }


def npm_releases(package: str) -> dict[str, int]:
    times = json.loads(run(["npm", "view", package, "--json", "time"]))
    return {v: days_since(t) for v, t in times.items() if STABLE_VERSION["npm"].match(v)}


def pypi_releases(package: str) -> dict[str, int]:
    releases = fetch_json(f"https://pypi.org/pypi/{package}/json")["releases"]
    return {
        version: days_since(files[0]["upload_time_iso_8601"])
        for version, files in releases.items()
        if files and not files[0].get("yanked") and STABLE_VERSION["pypi"].match(version)
    }


def provenance(ecosystem: str, package: str, version: str) -> str:
    if ecosystem == "github":
        assets = fetch_json(f"{GATEWAY_RELEASES}/tags/v{version}")["assets"]
        return "yes" if any(asset["name"] == "checksums.txt.cosign.bundle" for asset in assets) else "no"

    if ecosystem == "npm":
        attestation = run(["npm", "view", f"{package}@{version}", "dist.attestations.provenance.predicateType"])
        return "yes" if "slsa" in attestation else "no"

    files = fetch_json(f"https://pypi.org/simple/{package}/", accept="application/vnd.pypi.simple.v1+json")["files"]
    release_files = [f for f in files if f"-{version}" in f["filename"]]
    return "yes" if any(f.get("provenance") for f in release_files) else "no"


def fetch_json(url: str, accept: str = "application/json") -> dict:
    request = urllib.request.Request(url, headers={"Accept": accept})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def run(command: list[str]) -> str:
    return subprocess.run(command, capture_output=True, text=True, timeout=60).stdout.strip()


def days_since(timestamp: str) -> int:
    published = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    if published.tzinfo is None:
        published = published.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - published).days


def print_report(components: list[Component]) -> None:
    repository = str(REPO).replace(str(Path.home()), "~")
    print(f"📦 MCP versions in {repository}\n")

    remote = [c for c in components if c.kind == "remote"]
    shown = [c for c in components if c.kind != "remote"]

    header = ("Component", "Installed", "Target", "Age", "Provenance", "Status")
    rows = [
        (c.name, c.installed or "-", c.target or "-", f"{c.age_days}d" if c.age_days is not None else "-",
         c.provenance or "-", c.status)
        for c in shown
    ]
    widths = [max(len(row[i]) for row in [header, *rows]) for i in range(len(header))]
    for row in [header, *rows]:
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip())

    if remote:
        print(f"\n🌐 {len(remote)} remote servers run by their vendors, nothing to upgrade: {', '.join(c.name for c in remote)}")


if __name__ == "__main__":
    main()
