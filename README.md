<h1 align="center">🧩 my-skills</h1>

<br>

<h3 align="center">The context, skills and MCP servers I carry between coding agents.<br>Who I am, where the work lives, how I want it done and what the agents can reach</h3>

<p align="center">
  <a href="https://github.com/Petri-Hub/my-skills/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/Petri-Hub/my-skills" /></a>
  <a href="https://github.com/Petri-Hub/my-skills/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/Petri-Hub/my-skills" /></a>
  <a href="https://github.com/Petri-Hub/my-skills/commits/main"><img alt="Commits" src="https://img.shields.io/github/commit-activity/t/Petri-Hub/my-skills" /></a>
</p>

<br>

## About

> **TL;DR:** Models, subscriptions and coding agents change. This repository keeps what I carry between them: who I am, how I work, the workflows I use day to day and the tools my agents can reach. Everything is written once and linked into each agent's own folders.

<img width="1580" alt="my-skills is linked with make sync into six coding agents running in T3 Code: Claude Code, Codex, Antigravity, Kiro CLI, OpenCode and GitHub Copilot." src="assets/how-it-fits.png" />

## What's inside

| Path | What it holds |
|---|---|
| [`instructions/AGENTS.md`](instructions/AGENTS.md) | The global context every agent reads: who I am, how I communicate and the rules I want followed. |
| [`skills/`](skills/) | The skills I use, one folder each with a `SKILL.md` entry point. |
| [`mcps/`](mcps/) | Every MCP server, defined once in `mcp.json` for the MCPProxy gateway. |
| [`scripts/`](scripts/) | `sync.sh` links everything into place, `sandbox.sh` isolates local servers, `gateway.sh` loads the credentials and starts the gateway, and `accessibility.sh` makes Chromium and Electron apps show their controls to computer use. |
| [`AGENTS.md`](AGENTS.md) | The rules for working in this repository, such as how MCP servers are ordered, named and pinned. |
| [`.env.example`](.env.example) | The names of the credentials the gateway needs, with no values. |

## Setup

Run `make sync` once per machine, and again after adding a skill or setting up a new agent. It links this repository's files into each agent's own directories:

| Agent | Instructions | Skills |
|---|---|---|
| Antigravity CLI | `~/.gemini/config/AGENTS.md` | `~/.gemini/config/skills/` |
| Claude Code | `~/.claude/CLAUDE.md` | `~/.claude/skills/` |
| Codex | `~/.codex/AGENTS.md` | `~/.codex/skills/` |
| Devin CLI | `~/.config/devin/AGENTS.md` | `~/.config/devin/skills/` |
| GitHub Copilot CLI | `$COPILOT_HOME/copilot-instructions.md` (default `~/.copilot/`) | `$COPILOT_HOME/skills/` |
| Kilo Code | `~/.config/kilo/AGENTS.md` | `~/.kilo/skills/` |
| Kiro CLI | `~/.kiro/steering/AGENTS.md` | `~/.kiro/skills/` |
| Mistral Vibe | `$VIBE_HOME/AGENTS.md` (default `~/.vibe/`) | `$VIBE_HOME/skills/` |
| OpenCode | `~/.config/opencode/AGENTS.md` | `~/.config/opencode/skills/` |

The same command puts the gateway and sandbox scripts on the PATH. [MCP servers](#mcp-servers) covers starting the gateway.

## MCP servers

<img width="1580" alt="Six coding agents in T3 Code call the MCPProxy gateway through the mcpproxy command, and the gateway reaches Google Workspace, Notion, Canva, Context7, Excalidraw, Vercel, PostHog and Roblox." src="assets/mcp-gateway.png" />

Every agent used to want its own MCP format and its own credentials, so the same server was configured up to six times and the copies drifted apart. Now there is one of each:

1. **One definition.** [`mcps/mcp.json`](mcps/mcp.json) lists every server once: remote ones that their vendors host, and local ones that the gateway starts.
2. **One gateway.** [MCPProxy](https://docs.mcpproxy.app) runs on my machine as a user service that starts it with `mcpproxy-gateway`. It takes a private copy of that file, handles the sign-ins and starts the local servers, giving each one only its own credentials.
3. **One command.** Agents carry no MCP configuration. They call `mcpproxy`, guided by the [`mcpproxy`](skills/mcpproxy/SKILL.md) skill and the instructions, so a server added here is available everywhere at once. ai-memory is the exception and stays connected directly, because it needs each session's own identity.
4. **Contained.** Local servers I don't maintain are pinned to an exact version, and every local server runs in a [bubblewrap](https://github.com/containers/bubblewrap) sandbox with an empty home folder, so a bad release can't read my keys or the other servers' credentials. computer-use-linux, roblox-studio and ringdock are the exceptions, because they have to reach the desktop. The gateway also scans tool definitions and holds a new or changed one that looks unsafe until I review it.
5. **Credentials in one place.** They live in `~/.mcpproxy/env`, an owner-only file outside the repository. [`.env.example`](.env.example) lists the names.

| Family | Servers | How they sign in |
|---|---|---|
| Google Workspace | gmail, google-calendar, google-drive, google-docs, google-sheets, google-slides, google-tasks, google-people | OAuth |
| Docs and design | notion, canva, context7, excalidraw | OAuth, an API key or nothing |
| Build and ship | vercel, posthog, sentry, cloudflare, roblox-assets | OAuth or an API key |
| Desktop | computer-use-linux, to see and control my screen, roblox-studio, to edit and playtest games, and ringdock, so an agent can call me | Nothing |
| Media | pollinations, for images, text, audio and video, and memeboat, for meme templates | An API key or nothing |
| Publishing | buffer, to schedule and publish posts on LinkedIn, X and other channels | An API key |
| Personal | fam, my university portal | A login, from my own server |

To get started on a machine, put the `mcpproxy` binary from its [releases](https://github.com/smart-mcp-proxy/mcpproxy-go/releases) in `~/.local/bin`, copy `.env.example` to `~/.mcpproxy/env` and fill it in, then:

```sh
make sync                           # link everything into place
mcpproxy-gateway                    # start the gateway (run it as a user service to keep it up at boot)
mcpproxy upstream list              # list the servers, and which ones need a sign-in or a review
mcpproxy auth login --server=gmail  # sign in to a server that uses OAuth
mcpproxy review approve fam --all   # approve a server the first time it runs here
```

roblox-studio works only while Roblox Studio is open, so `mcpproxy upstream list` shows it as `Error` the rest of the time. It needs [Vinegar](https://vinegarhq.org/), and **Enable Studio as MCP server** turned on in Studio under **Assistant** > **…** > **Manage MCP Servers**.

To add or change a server, edit `mcps/mcp.json` by hand, restart the gateway and follow the MCP rules in [`AGENTS.md`](AGENTS.md). To look for newer versions of the servers and the gateway, run [`/upgrade-mcps`](skills/upgrade-mcps/SKILL.md).

## Skills

Each directory under `skills/` has a `SKILL.md` entry point and any files that skill needs.

| Skill | What it does |
|---|---|
| [grill](skills/grill/SKILL.md) | Interviews me about a plan or idea, with a recommended answer for each question, until we share the same understanding. |
| [style](skills/style/SKILL.md) | Applies Kent Beck's simple design principles while writing, reviewing or refactoring code. |
| [simplify](skills/simplify/SKILL.md) | Makes working code easier to read without changing its behavior. |
| [humanizer](skills/humanizer/SKILL.md) | Revises prose that sounds generated while preserving its facts and intended voice. |
| [show-me](skills/show-me/SKILL.md) | Explains code, a planned change or a concept visually, rendered inline in T3 or drawn in text in a terminal. |
| [diagram-design](skills/diagram-design/SKILL.md) | Draws finished diagrams as self-contained HTML and SVG, with PNG and PDF export. |
| [excalidraw](skills/excalidraw/SKILL.md) | Creates and refines editable Excalidraw canvases and Obsidian drawings through the local Excalidraw MCP server. |
| [mcpproxy](skills/mcpproxy/SKILL.md) | Uses every MCP server and connector through the MCPProxy gateway's command line, after listing what is available. |
| [computer-use-linux](skills/computer-use-linux/SKILL.md) | Sees and controls desktop apps in few steps, by shortcut or by the name of a control before guessing where to click. |
| [upgrade-mcps](skills/upgrade-mcps/SKILL.md) | Checks the MCP servers and the MCPProxy gateway for newer versions, audits the release you pick and upgrades it on your go. |
| [calendar](skills/calendar/SKILL.md) | Places each commitment on the right calendar and keeps the schedule free of duplicates. |
| [wave](skills/wave/SKILL.md) | Opens files, folders and websites, and manages blocks, tabs and workspaces inside Wave Terminal. |
| [langfuse](skills/langfuse/SKILL.md) | Uses Langfuse documentation and the CLI to investigate Hermes traces and other AI engineering work. |
| [forge-skill](skills/forge-skill/SKILL.md) | Creates, updates and reviews skills that agents follow and people can still read and maintain. |
| [healthcheck](skills/healthcheck/SKILL.md) | Scans the machine, the agent setup, public sites and the homelab, then reports what needs attention and what to do next. |
| [pr-summary](skills/pr-summary/SKILL.md) | Writes pull request descriptions sized to the change, with diagrams, diffs and a reversibility alert when they help. |
| [pr-babysit](skills/pr-babysit/SKILL.md) | Takes an approved pull request to merged: fixes CI, waits for review bots and answers every comment. |
| [contextualize](skills/contextualize/SKILL.md) | Reads just enough of a project's docs, history and memory before starting, scaled to the size of the task. |
| [orchestrate](skills/orchestrate/SKILL.md) | Splits a task and sends each part to the cheapest model tier that can do it, through T3 Code's delegation, then checks the results. |
| [arena](skills/arena/SKILL.md) | Runs the same task through several models, or one model several times, then shows the results side by side with charts of time, tokens and list price. |
| [ketchup](skills/ketchup/SKILL.md) | Reminds me what a chat was for, what got done and what still needs me, as a visual page, for one chat or for every open T3 thread. |
| [morning](skills/morning/SKILL.md) | Renders my morning brief as a visual magazine page inside T3, with the social queue, reach, recent work, OSS and GitHub, job search, calendar and AI-engineering signals. |
| [post-preview](skills/post-preview/SKILL.md) | Renders high-fidelity X, LinkedIn and fallback social feed previews inline in T3, with desktop and mobile fold points, media grids, PDF carousels and character limits. |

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

I move between Claude Code, Codex, OpenCode, Kiro CLI, GitHub Copilot and Antigravity CLI, and I expect to keep trying other tools and models. If GLM or DeepSeek becomes a better fit, I want to switch without rebuilding the instructions and workflows I rely on each day. The model, subscription and harness are choices I can change; this repository is what I take with me, including the MCP servers and credentials those tools use.

The same context reaches Pepper, my Hermes agent. When she delegates coding work to Codex, Codex uses these standards too. A project's own instructions can still add what is specific to that project.

## Philosophy

**One source, linked where I work.**  
The files live here. `make sync` creates individual symlinks for `instructions/AGENTS.md` and the skills in my local agent directories. The gateway copies the MCP server definitions when it starts, because it writes to its own configuration. Edits to an existing skill reach those agents through the links; when I add a skill or set up a new machine, I run the command again.

**Keep my own copies.**  
I keep the skills I use in this repository and bring in upstream changes when I choose to. I can review their instructions before they reach an agent, so an upstream prompt change never enters my setup automatically.

**Work with the model.**  
As models get better, I get more from pairing with an LLM: watching its work, interrupting when it goes off course and adjusting together. A large specification driven development (SDD) pipeline can help on some tasks, but I do not need one for every task.

**Trust little of what runs here.**  
MCP servers run code with my permissions. I pin the ones I don't maintain, read what changed before I upgrade one, and run them in a sandbox, so a bad release can't reach the rest of the machine.

## References

- [Agent Skills specification](https://agentskills.io/specification)
- [Fábio Akita's my-skills repository](https://github.com/akitaonrails/my-skills)
- [Kent Beck coding style skill](https://github.com/nathankim0/clean-architecture-skills/tree/main/plugins/kent-beck-style/skills/kent-beck-style)
- [Fábio Akita's code simplification skill](https://github.com/akitaonrails/my-skills/tree/master/simplify), adapted from [Addy Osmani's original](https://github.com/addyosmani/agent-skills/tree/main/skills/code-simplification)
- [Matt Pocock's `grilling` skill](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md), vendored as grill from `6634aff` with one line for the question tool
- [pstack](https://github.com/cursor/plugins/tree/main/pstack), [ce-bakeoff](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-bakeoff), [best-of-n](https://github.com/huytieu/COG-second-brain/tree/main/skills/best-of-n) and [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator), the sources of arena's blind judging and fairness rules
- [pstack's `ketchup`](https://github.com/cursor/plugins/blob/main/pstack/skills/ketchup/SKILL.md) and [`bro`](https://github.com/cursor/plugins/blob/main/pstack/skills/bro/SKILL.md), the sources of ketchup's rules on decisions and plain words
- [Humanizer writing skill](https://github.com/blader/humanizer)
- [Demiurge forge-principles](https://github.com/Petri-Hub/demiurge/blob/main/skills/forge-principles/SKILL.md) and [Ponytail](https://github.com/DietrichGebert/ponytail), the sources of forge-skill's principles and style
- [Matt Pocock's `pr` skill](https://github.com/mattpocock/skills/blob/main/skills/engineering/pr/SKILL.md), [HumanLayer's `describe-pr`](https://github.com/humanlayer/humanlayer/blob/main/apps/riptide-rpi-claude-plugin/skills/describe-pr/SKILL.md) and [`show-me`](https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md), and [Sentry's `pr-writer`](https://github.com/getsentry/skills/blob/main/skills/pr-writer/SKILL.md), the sources of pr-summary's sections and sizing
- [computer-use-linux](https://github.com/agent-sh/computer-use-linux), whose bundled skill the one here is adapted from
- [Excalidraw MCP server](https://github.com/yctimlin/mcp_excalidraw)
- [Excalidraw diagram design guidance](https://github.com/coleam00/excalidraw-diagram-skill)
- [diagram-design](https://github.com/cathrynlavery/diagram-design), vendored from `8a6398c` (2.6.192) without its issue reporting
- [MCPProxy documentation](https://docs.mcpproxy.app) and [repository](https://github.com/smart-mcp-proxy/mcpproxy-go)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [Bubblewrap](https://github.com/containers/bubblewrap), the sandbox behind `scripts/sandbox.sh`
- The diagrams use icons from [Simple Icons](https://simpleicons.org), [LobeHub Icons](https://lobehub.com/icons) and [SVGL](https://svgl.app), and the logo from the MCPProxy repository
