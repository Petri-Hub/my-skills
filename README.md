<h1 align="center">🧩 my-skills</h1>

<br>

<h3 align="center">The context and skills I carry between coding agents.<br>Who I am, where the work lives, and how I want it done</h3>

<p align="center">
  <a href="https://github.com/Petri-Hub/my-skills/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/Petri-Hub/my-skills" /></a>
  <a href="https://github.com/Petri-Hub/my-skills/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/Petri-Hub/my-skills" /></a>
  <a href="https://github.com/Petri-Hub/my-skills/commits/main"><img alt="Commits" src="https://img.shields.io/github/commit-activity/t/Petri-Hub/my-skills" /></a>
</p>

<br>

## About

> **TL;DR:** Models, subscriptions and coding agents change. This repository keeps the context and skills I carry between them: who I am, how I work and the workflows I use day to day. Symlinks let different agents share the same files.

<img width="1500" height="505" alt="The my-skills repository shares AGENTS.md and skills with Claude Code, Codex, OpenCode and other AI agents through symlinks." src="https://github.com/user-attachments/assets/30fca26a-0498-44a8-ab67-0aedab6a5ae4" />

## Setup

Run `make sync` once per machine, and again after adding a skill or setting up a new agent. It links this repository's files into each agent's own directories:

| Agent | Instructions | Skills |
|---|---|---|
| Antigravity CLI | `~/.gemini/config/AGENTS.md` | `~/.gemini/config/skills/` |
| Claude Code | `~/.claude/CLAUDE.md` | `~/.claude/skills/` |
| Codex | `~/.codex/AGENTS.md` | `~/.codex/skills/` |
| GitHub Copilot CLI | `AGENTS.md` in the working repository | `$COPILOT_HOME/skills/` (default `~/.copilot/skills/`) |
| OpenCode | `~/.config/opencode/AGENTS.md` | `~/.config/opencode/skills/` |

## MCP servers

`mcps/mcp.json` defines every MCP server once, for the 1MCP gateway. Agents call it through the `1mcp` command, guided by the `1mcp` skill and the instructions. `make sync` links the file to `~/.config/1mcp/mcp.json`, and links `scripts/sandbox.sh` onto the PATH as `sandbox` so local servers can run isolated through it. It also links `scripts/gateway.sh` as `1mcp-gateway` and `mcps/1mcp.service` into your user services. Credentials live in `~/.config/1mcp/env`, an owner-only file outside the repository that you copy from `.env.example`, and the gateway runs as the user service `1mcp`: `systemctl --user enable --now 1mcp` starts it and keeps it starting at boot, and `journalctl --user -u 1mcp` shows its log.

## Skills

Each directory under `skills/` has a `SKILL.md` entry point and any files that skill needs.

| Skill | What it does |
|---|---|
| [style](skills/style/SKILL.md) | Applies Kent Beck's simple design principles while writing, reviewing or refactoring code. |
| [simplify](skills/simplify/SKILL.md) | Makes working code easier to read without changing its behavior. |
| [humanizer](skills/humanizer/SKILL.md) | Revises prose that sounds generated while preserving its facts and intended voice. |
| [show-me](skills/show-me/SKILL.md) | Explains code, a planned change or a concept visually, rendered inline in T3 or drawn in text in a terminal. |
| [diagram-design](skills/diagram-design/SKILL.md) | Draws finished diagrams as self-contained HTML and SVG, with PNG and PDF export. |
| [excalidraw](skills/excalidraw/SKILL.md) | Creates and refines editable Excalidraw canvases and Obsidian drawings through the local Excalidraw MCP server. |
| [1mcp](skills/1mcp/SKILL.md) | Uses every MCP server and connector through the 1MCP gateway's command line, after listing what is available. |
| [upgrade-mcps](skills/upgrade-mcps/SKILL.md) | Checks the MCP servers and the 1MCP gateway for newer versions, audits the release you pick and upgrades it on your go. |
| [calendar](skills/calendar/SKILL.md) | Places each commitment on the right calendar and keeps the schedule free of duplicates. |
| [wave](skills/wave/SKILL.md) | Opens files, folders and websites, and manages blocks, tabs and workspaces inside Wave Terminal. |
| [langfuse](skills/langfuse/SKILL.md) | Uses Langfuse documentation and the CLI to investigate Hermes traces and other AI engineering work. |
| [forge-skill](skills/forge-skill/SKILL.md) | Creates, updates and reviews skills that agents follow and people can still read and maintain. |
| [healthcheck](skills/healthcheck/SKILL.md) | Scans the machine, the agent setup, public sites and the homelab, then reports what needs attention and what to do next. |
| [pr-summary](skills/pr-summary/SKILL.md) | Writes pull request descriptions sized to the change, with diagrams, diffs and a reversibility alert when they help. |
| [pr-babysit](skills/pr-babysit/SKILL.md) | Takes an approved pull request to merged: fixes CI, waits for review bots and answers every comment. |
| [contextualize](skills/contextualize/SKILL.md) | Reads just enough of a project's docs, history and memory before starting, scaled to the size of the task. |
| [orchestrate](skills/orchestrate/SKILL.md) | Splits a task and sends each part to the cheapest model tier that can do it, through T3 Code's delegation, then checks the results. |

## Memory

The memory system is [ai-memory](https://github.com/akitaonrails/ai-memory), self-hosted and shared by every agent in this setup. It keeps each project's wiki, sessions and observations in one store, so a session started in Claude Code can be continued in Codex or OpenCode. Lifecycle hooks capture the session as it runs.

| Skill | What it does |
|---|---|
| [ai-memory-overview](skills/ai-memory-overview/SKILL.md) | Explains the memory system and how a memory call picks a project. |
| [ai-memory-retrieval](skills/ai-memory-retrieval/SKILL.md) | Finds prior context, decisions, rules and recent activity. |
| [ai-memory-handoff](skills/ai-memory-handoff/SKILL.md) | Saves and resumes work between sessions and agents. |
| [ai-memory-durable-pages](skills/ai-memory-durable-pages/SKILL.md) | Writes durable or time-limited knowledge on request. |
| [ai-memory-messaging](skills/ai-memory-messaging/SKILL.md) | Sends messages between projects. |
| [ai-memory-learning-maintenance](skills/ai-memory-learning-maintenance/SKILL.md) | Consolidates, lints and prunes captured memory. |
| [ai-memory-routing-install](skills/ai-memory-routing-install/SKILL.md) | Installs or refreshes the ai-memory routing and skills. |

## Why it exists

I moved between Claude Code, Codex, OpenCode and Antigravity CLI, and I expect to keep trying other tools and models. If GLM or DeepSeek becomes a better fit, I want to switch without rebuilding the instructions and workflows I rely on each day. The model, subscription and harness are choices I can change; this repository is what I take with me.

The same context reaches Pepper, my Hermes agent. When she delegates coding work to Codex, Codex uses these standards too. A project's own instructions can still add what is specific to that project.

## Philosophy

**One source, linked where I work.**  
The files live here. `make sync` creates individual symlinks for `instructions/AGENTS.md`, the skills and the MCP server definitions in my local agent directories (Antigravity CLI, Claude Code, Codex and OpenCode). Edits to an existing skill reach those agents through the links; when I add a skill or set up a new machine, I run the command again.

**Keep my own copies.**  
I keep the skills I use in this repository and bring in upstream changes when I choose to. I can review their instructions before they reach an agent, so an upstream prompt change never enters my setup automatically.

**Work with the model.**  
As models get better, I get more from pairing with an LLM: watching its work, interrupting when it goes off course and adjusting together. A large specification driven development (SDD) pipeline can help on some tasks, but I do not need one for every task.

## References

- [Agent Skills specification](https://agentskills.io/specification)
- [Fábio Akita's my-skills repository](https://github.com/akitaonrails/my-skills)
- [Kent Beck coding style skill](https://github.com/nathankim0/clean-architecture-skills/tree/main/plugins/kent-beck-style/skills/kent-beck-style)
- [Fábio Akita's code simplification skill](https://github.com/akitaonrails/my-skills/tree/master/simplify), adapted from [Addy Osmani's original](https://github.com/addyosmani/agent-skills/tree/main/skills/code-simplification)
- [Humanizer writing skill](https://github.com/blader/humanizer)
- [Demiurge forge-principles](https://github.com/Petri-Hub/demiurge/blob/main/skills/forge-principles/SKILL.md) and [Ponytail](https://github.com/DietrichGebert/ponytail), the sources of forge-skill's principles and style
- [Matt Pocock's `pr` skill](https://github.com/mattpocock/skills/blob/main/skills/engineering/pr/SKILL.md), [HumanLayer's `describe-pr`](https://github.com/humanlayer/humanlayer/blob/main/apps/riptide-rpi-claude-plugin/skills/describe-pr/SKILL.md) and [`show-me`](https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md), and [Sentry's `pr-writer`](https://github.com/getsentry/skills/blob/main/skills/pr-writer/SKILL.md), the sources of pr-summary's sections and sizing
- [Excalidraw MCP server](https://github.com/yctimlin/mcp_excalidraw)
- [Excalidraw diagram design guidance](https://github.com/coleam00/excalidraw-diagram-skill)
- [diagram-design](https://github.com/cathrynlavery/diagram-design), vendored from `8a6398c` (2.6.192) without its issue reporting
