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
- Kilo Code
- Mistral Vibe
- Devin CLI

## 🔌 MCPs

MCPs are configured in this repository too, and MCPProxy serves as an aggregator for all of them. The harnesses talk to the aggregator instead of holding their own copies of each server, and the credentials live only in the environment file the gateway wrapper reads, which sits outside this repository. When managing MCPs, follow these rules:

- **Order them by how much credential handling they need**: OAuth 2.0 servers come first, since they keep no secret in this repository. Servers without credentials come next, with remote HTTP servers before the ones that run locally. Servers that read a variable from the environment file come last, so everything that needs setup sits together at the bottom.
- **Write every name in kebab case**: use only lowercase letters and hyphens, with no capitals and no underscores. A name such as Roblox_Assets becomes roblox-assets. The same name is used in the configuration, in the documentation and when talking about the server.
- **Drop "MCP" from the end of a name**: the name should say what the server is for, not what kind of software it is. So fam-mcp becomes fam and roblox-assets-mcp becomes roblox-assets.
- **Never link the gateway's configuration into this repository**: MCPProxy writes to its own configuration file, including an API key, and this repository is public. The gateway wrapper copies mcp.json to a private folder on every start, so change a server here and restart the gateway, and expect a change made in its web page to be lost.
- **Write a credential as a reference**: use the form ${env:NAME}, which the gateway fills in from the environment file, so no value ever sits in the configuration.
- **Pin the exact version of every local server that Petri doesn't maintain**: a local server runs code on this computer, so an update nobody chose can bring in a malicious release. Pin it to an exact version and raise that version on purpose, after reading what changed. The upgrade-mcps skill checks for newer versions and audits them first. Remote HTTP servers can't be pinned, since the vendor runs them, and servers Petri maintains himself, such as fam and roblox-assets, stay unpinned so they update on their own.

## 🧱 Sandbox

Local MCP servers run code on this computer with Petri's permissions, so a compromised server, or a bad update of one, could read his keys, other agents' settings and the credentials of every other server. To limit that, each one starts through the sandbox script in the scripts folder, which uses Bubblewrap, a small Linux tool that gives a program its own view of the computer. It needs no root, no background service and no container image, and the server still talks to the gateway through the same pipe. Inside, the system is read-only, the home folder is empty, the program sees only its own processes, and only the folders its runtime needs exist.

- **Run every local server through the sandbox, including the ones Petri maintains**: servers that update on their own can ship a bad release, and the sandbox limits the damage for almost no cost. The exception is a server that cannot work inside one, such as a server that has to reach an application on the desktop.
- **Pick the profile that matches the runtime**: node for npx, uv for uvx and none for anything else. A profile mounts only that runtime's folders, so a wrong choice either breaks the server or exposes more than it needs.
- **Give a server a folder of its own when it keeps state**: fam keeps its trusted-device record in its own state folder, and without it the portal asked for a new e-mailed code on every call. Open only that folder, writable, and nothing wider.
- **Keep the network only for servers that need it**: a server with network access can still send out the credentials it was given, which the sandbox cannot prevent, so cut the network for any server that works without it.
- **Never mount the home folder, agent configurations, SSH keys, the gateway's configuration, an environment file or the Docker socket**: a mounted secret is a readable secret, and the Docker socket lets a program start containers that can read the whole disk.
- **Never swap the allow-list for a command that exposes the whole system**: mounting the root folder read-only is shorter, but it leaves the Docker socket and the session sockets in reach.
- **Test what is hidden, not only that the server starts**: a server can start fine inside a sandbox that still exposes your keys, so after changing the sandbox, check that those paths do not exist inside it.

## 📚 References

- [Claude Code docs](https://code.claude.com/docs)
- [Codex docs](https://developers.openai.com/codex)
- [Antigravity docs](https://antigravity.google/docs)
- [Kiro CLI docs](https://kiro.dev/docs/cli/)
- [OpenCode docs](https://opencode.ai/docs)
- [GitHub Copilot CLI docs](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-cli)
- [Kilo Code docs](https://kilo.ai/docs)
- [Mistral Vibe repository](https://github.com/mistralai/mistral-vibe)
- [Devin CLI docs](https://docs.devin.ai/cli)
- [MCPProxy docs](https://docs.mcpproxy.app)
- [MCPProxy repository](https://github.com/smart-mcp-proxy/mcpproxy-go)
- [Bubblewrap repository](https://github.com/containers/bubblewrap)
