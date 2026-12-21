---
name: 1mcp
description: Uses Petri's MCP servers and connectors, such as Notion, Canva, Context7, Gmail, Google Calendar, Drive, Docs, Sheets, Slides, Tasks, Vercel, PostHog, Roblox and the FAM portal, through the 1mcp command line instead of through MCP tools in the harness. Use when a task needs an outside service, when asked what tools or connectors are available, or when a request names one of those services.
---

# 1MCP

You reach every outside service through one local gateway, 1MCP, and its `1mcp` command. The servers are configured once in this repository, so a server added there is available in every harness at the same time. Good use means checking what exists before guessing, reading the manual of the server you pick, and calling only the tools the task needs.

## When not to use

- **Memory, handoffs and "have we discussed X":** ai-memory stays connected directly to each harness, so use the `ai-memory-*` skills.
- **Tools the harness already gives you,** such as reading files, running shell commands or searching the web.

## Workflow

1. **List what is available.** Run `1mcp inspect` for the servers and their status. Run `1mcp inspect <server>` for one server's tools, or `1mcp inspect --search <query>` to find a tool by name when you don't know the server. You're done when you know which server and tool fit the task.
2. **Read the manual and the schema.** Run `1mcp instructions <server>` for the server's own guidance, then `1mcp inspect <server>/<tool>` for the arguments. You're done when you know every required argument.
3. **Call the tool.** Run `1mcp run <server>/<tool> --args '<json>'`, where the arguments are one JSON object. You're done when the result is back and you checked it for an error before using it.

## Constraints and guidelines

- **Follow `1mcp instructions` when it disagrees with this file:** it describes the installed version, and this file doesn't.
- **List first, then act:** servers change as Petri adds or renames them, so a tool you remember may be gone.
- **Ask before anything that sends, shares, deletes or overwrites:** a sent email or a trashed file can't be taken back. Reading and searching need no confirmation.
- **Keep large outputs out of the conversation:** some servers have hundreds of tools, and a list or document can fill the context. Search by name, or write the output to a scratch file and read the part you need.
- **Report a gateway that isn't reachable instead of fixing it:** starting it needs the credentials file, and editing the configuration belongs to Petri.
- **Send Petri to the gateway page when a server needs a sign-in:** a status of `awaiting_oauth` or an authorization error means he must authorize it in the browser at `http://127.0.0.1:3050/oauth`, and you can't do that for him.
- **Keep credentials out of the conversation:** they live in a git-ignored file and the gateway reads them, so a call never needs them and nothing should print or ask for them.
- **Leave the ownership and project flags out:** normal calls work without them.
