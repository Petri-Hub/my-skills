---
name: mcpproxy
description: Uses Petri's MCP servers and connectors, such as Notion, Canva, Context7, Gmail, Google Calendar, Drive, Docs, Sheets, Slides, Tasks, Vercel, PostHog, Roblox and the FAM portal, through the mcpproxy command line instead of through MCP tools in the harness. Use when a task needs an outside service, when asked what tools or connectors are available, or when a request names one of those services.
---

# MCPProxy

You reach every outside service through one local gateway, MCPProxy, and its `mcpproxy` command. The servers are configured once in this repository, so a server added there is available in every harness at the same time. Good use means checking what exists before guessing, reading the manual of the server you pick, and calling only the tools the task needs.

## When not to use

- **Memory, handoffs and "have we discussed X":** ai-memory stays connected directly to each harness, so use the `ai-memory-*` skills.
- **Tools the harness already gives you,** such as reading files, running shell commands or searching the web.

## Workflow

1. **List what is available.** Run `mcpproxy upstream list` for the servers and their status. Run `mcpproxy tools list --server=<server>` for one server's tools, or `mcpproxy tools list | grep -i <word>` to find a tool when you don't know the server. You're done when you know which server and tool fit the task.
2. **Read the manual and the arguments.** Run `mcpproxy upstream instructions <server>` for the server's own guidance, then read the tool's full description and schema:

   ```sh
   mcpproxy tools list --server=<server> -o json 2>/dev/null | jq '.[] | select(.name == "<tool>") | {description, annotations, schema}'
   ```

   You're done when you know every required argument and whether the tool reads, writes or destroys.
3. **Call the tool.** Pick the command that says what the call does, and pass the arguments as one JSON object:

   ```sh
   mcpproxy call tool-read -t <server>:<tool> -j '<json>' -o json 2>/dev/null | jq -r '.content[].text'
   ```

   Use `tool-read` for reading, `tool-write` for creating or changing, and `tool-destructive` for deleting, for anything that can't be undone, and for every tool whose `annotations` say `destructiveHint: true`. You're done when the result is back and you checked it for an error before using it.

## Constraints and guidelines

- **List first, then act:** servers change as Petri adds or renames them, so a tool you remember may be gone.
- **Declare what the call really does:** the gateway refuses a read or write call to a tool marked as destructive, but many servers don't mark their tools, so for those the command you pick is the only record of the risk.
- **Judge the action, not the label:** a server marks a whole tool, so computer-use-linux marks every click and key press as destructive, even a harmless one. When the action is part of what Petri asked for, call it with `tool-destructive` and carry on. Stop and ask when it would delete, overwrite or send something he didn't ask for.
- **Ask before anything that sends, shares, deletes or overwrites, unless he asked for exactly that:** a sent email or a trashed file can't be taken back, but a request such as "send hi to this friend" is already his go. Reading and searching need no confirmation.
- **Keep large outputs out of the conversation:** answers arrive whole, and a list or document can fill the context. Write the output to a scratch file and read the part you need.
- **Report a gateway that isn't reachable instead of fixing it:** starting it needs the credentials file, and editing the configuration belongs to Petri.
- **Send Petri to the browser when a server needs a sign-in:** when the status says `Sign-in required`, ask him to run `mcpproxy auth login --server=<server>`, since only he can approve it.
- **Leave approvals to Petri:** a server or tool marked `Needs review` was held because its definition is new or changed in a way the scan doesn't trust. Tell him to run `mcpproxy review show <server>`, and never approve it yourself.
- **Keep credentials out of the conversation:** they live in a file outside the repository and the gateway reads them, so a call never needs them and nothing should print or ask for them.

## Gotchas

- **`roblox-studio` shows `Error` while Studio is closed:** that's its normal state, not a broken server. Ask Petri to open Studio, then run `mcpproxy upstream restart roblox-studio` to connect right away instead of waiting for the next automatic retry.
- **Studio reads only the folders Vinegar may open:** a place file in `/tmp` or in a project without access fails with "The file failed to open". Check the list with `flatpak info --show-permissions org.vinegarhq.Vinegar`.
- **`tldraw` edits only a board that is open in Petri's browser:** find it with `search_boards` or make one with `create_board`, give him the link and ask him to open it, then draw with `apply_ops`. Send a whole diagram in one call instead of one shape at a time.
- **tldraw boards live on tldraw.com:** a private project stays off them unless he asked for it there. The `excalidraw` canvas stays on this computer.
- **Images come back as base64:** printing a screenshot fills the context. Save it with `jq -r '.content[] | select(.type == "image").data' | base64 -d > shot.jpg` and open the file.
- **Errors come back as a normal answer:** a failed call exits with code 1, and the reason is in `.content[].text`, so don't discard the output when a call fails.
- **Logs go to stderr:** without `2>/dev/null`, the lines about the daemon mix with the JSON and break `jq`.
- **The text is often JSON inside JSON:** pipe it through `jq` a second time to reach the fields.
