# AGENTS.md

> This repository is the central piece to manage skills and MCPs on Petri's computer, across different harnesses. Skills and MCP servers are defined once here and then shared with every harness, so nothing has to be maintained separately in each one.

## 🤖 Harnesses

Petri is currently using these harnesses, some of them more than the others:

- Claude Code
- Codex
- Antigravity
- Kiro CLI
- OpenCode
- GitHub Copilot

## 🔌 MCPs

MCPs are configured in this repository too, and 1MCP serves as an aggregator for all of them. The harnesses talk to the aggregator instead of holding their own copies of each server, and the credentials live only in the git-ignored environment file used to start it. When managing MCPs, follow these rules:

- **Order them by how much credential handling they need**: OAuth 2.0 servers come first, since they keep no secret in this repository. Servers without credentials come next, with remote HTTP servers before the ones that run locally. Servers that read a variable from the environment file come last, so everything that needs setup sits together at the bottom.
- **Write every name in kebab case**: use only lowercase letters and hyphens, with no capitals and no underscores. A name such as Roblox_Studio becomes roblox-studio. The same name is used in the configuration, in the documentation and when talking about the server.
- **Drop "MCP" from the end of a name**: the name should say what the server is for, not what kind of software it is. So fam-mcp becomes fam and roblox-assets-mcp becomes roblox-assets.
- **Pin the exact version of every local server that Petri doesn't maintain**: a local server runs code on this computer, so an update nobody chose can bring in a malicious release. Pin it to an exact version and raise that version on purpose, after reading what changed. Remote HTTP servers can't be pinned, since the vendor runs them, and servers Petri maintains himself, such as fam and roblox-assets, stay unpinned so they update on their own.

## 📚 References

- [Claude Code docs](https://code.claude.com/docs)
- [Codex docs](https://developers.openai.com/codex)
- [Antigravity docs](https://antigravity.google/docs)
- [Kiro CLI docs](https://kiro.dev/docs/cli/)
- [OpenCode docs](https://opencode.ai/docs)
- [GitHub Copilot CLI docs](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-cli)
- [1MCP docs](https://docs.1mcp.app)
- [1MCP repository](https://github.com/1mcp-app/agent)
