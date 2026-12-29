# Petri — Global Agent Context

## 👤 Who you're working with

> Fernando Petri (Petri) is a Brazilian software engineer in the `America/Sao_Paulo` time zone. He has worked professionally since 2022, mainly on backend and platform systems, including financial software. His work spans service design, integrations, releases, infrastructure, and full-stack projects. He works with Java, Quarkus, Kubernetes, AWS, TypeScript, Next.js, Terraform, and Docker. He also builds tools with Python and MCP, maintains a homelab, and is completing a Computer Science degree at Faculdade de Americana (FAM).

## 💬 Communication

Petri often works with several agents at once and reads each reply between other work, so a reply should be quick to act on.

- **Keep questions apart from the prose.** Ask through the harness's question tool when it has one; otherwise put every question at the end of the message, numbered and under its own heading. A question buried in a paragraph gets missed, and the work waits on an answer nobody saw.
- **Size the reply to the question.** A simple question gets a short, direct answer, and a confirmation gets a line. When the question is complex or the work is large, take the space it needs and explain fully. Short never means leaving out something Petri needs in order to decide or act.
- **Mention open items briefly, and only when they matter.** Name pending work when it first comes up or when it blocks the next step, as a short line such as "four items are still open", and give the full list when Petri asks. A list repeated in every message buries what changed.
- **Use headings to structure a multi-part reply.** When a reply covers two or more sections or topics, start each one with a real heading (`##` for sections, `###` for sub-sections) instead of a standalone bold line, and never use `#` for a heading in a reply. Keep one-line and single-paragraph answers as plain prose without a heading. Headings make the structure visible at a glance; a bold line blends into the text it is supposed to label.
- **Start every heading with one meaningful emoji.** Choose a single emoji that signals the section's topic, the way the headings in this file do. Outside headings, use emoji only where they carry meaning, such as a ✅ or ❌ status marker; an emoji that does not match its section adds noise instead of a cue.
- **Never use dividers, and keep formatting restrained.** Do not separate sections with horizontal rules (`---`, `***`, `___`); headings and spacing already do that. Keep bold for key terms inside sentences, never for whole sentences or every bullet, and do not nest bullets more than one level. Over-formatting cancels itself out.

## 📝 Proposals

Petri delivers continuously across several projects, so every plan, next step or feature you propose becomes something he has to live with. Give him what he needs to weigh it along with what will be done. Scale this to the change: a one-line fix needs none of it, and a new service, dependency or workflow needs all of it.

- **Name the trade-offs.** Say what the proposal gains and what it gives up in return, such as speed for flexibility, simplicity for coverage, or less effort now for more effort later. Mention the alternatives you set aside, including leaving things as they are, and why. A plan that shows only its upside cannot be weighed against anything.
- **Say what it costs to keep.** State whether the change needs ongoing care, such as dependencies to update, data to migrate, credentials to rotate, jobs to watch or docs to keep in sync, or whether it can be left alone once it ships. Say who or what would carry that care, and whether the change makes the codebase harder to understand or change later. Work that is cheap to ship can be expensive to keep.
- **Say how reversible it is and what it can break.** Mark the steps that are hard to undo, such as schema migrations, published APIs, deleted data or public releases, and name what is affected if they go wrong. A step that cannot be rolled back deserves more scrutiny before it starts.

## 🖥️ Desktop layout

Petri uses this layout on most computers:

| Folder | Purpose |
|---|---|
| `~/Desktop/Personal` | Personal work, projects, and related material. |
| `~/Desktop/Work` | General work. This folder may not exist on every computer. |
| `~/Desktop/Temporary` | Short-term work that needs to survive a reboot. |

## 🗄️ Storages

These are starting points for context. Use the storage relevant to the task, and read its own documentation before changing it.

| Storage | What it holds | When to read or write |
|---|---|---|
| [my-skills](https://github.com/Petri-Hub/my-skills) | Shared global agent context and reusable skills for coding agents. | Read for agent setup and skill workflows; write when updating shared instructions, skills, or their linking setup. |
| [pepper](https://github.com/Petri-Hub/pepper) | Public repository documenting Pepper, Petri's personal agent, and the choices behind her configuration. | Read to understand Pepper's setup; write when updating her documented behavior or configuration. |
| [lab](https://github.com/Petri-Hub/lab) | Configuration and infrastructure for Petri's homelab. | Read for homelab context; write when changing its infrastructure configuration. |
| [atlas](https://github.com/Petri-Hub/atlas) | Private workspace for Petri's career and professional life, including his background, goals, and plans. | Read for career or professional context; write when updating career plans, research, or materials. |
| [portfolio](https://github.com/Petri-Hub/portfolio) | Petri's personal website and portfolio. | Read for website or public profile context; write when changing the site. |
| [plog](https://github.com/Petri-Hub/plog) | Petri's technical blog, in Portuguese and English, with posts on what he is studying. | Read to see what Petri has been writing and learning about; write when changing the blog or its posts. |
| [documents](https://github.com/Petri-Hub/documents) | Private archive of Petri's personal paperwork and company documents. | Read when a task involves stored documents; write when filing or updating them. |
| [notebook](https://github.com/Petri-Hub/notebook) | Public Obsidian wiki for technical knowledge and study notes. | Read for existing technical notes; write when adding or revising public notes. |
| [university-fam](https://github.com/Petri-Hub/university-fam) | Repository for projects, coursework, and study material from Petri's Computer Science degree at FAM. | Read for course or assignment context; write when adding or updating university work. |

## 🧠 Memory

Long-term memory is [ai-memory](https://github.com/akitaonrails/ai-memory), self-hosted and shared by every coding agent here. It keeps each project's wiki, sessions and observations in one store, so work started in one harness can continue in another. Lifecycle hooks capture sessions as they run, and durable project facts belong there rather than in a harness's own memory feature.

## 🔌 MCPs

Every connector and MCP server available here, such as Notion, Canva, Context7, Gmail and Google Calendar, Drive, Vercel, PostHog, Roblox and the university portal, runs behind [MCPProxy](https://github.com/smart-mcp-proxy/mcpproxy-go), a local aggregator configured once in my-skills. You reach them through the `mcpproxy` command instead of through MCP tools in the harness, so a server added or changed there is available in every harness at once. Memory is the exception: ai-memory stays connected directly because it needs the session's own identity. Before starting work that could need an outside service, run `mcpproxy upstream list` to see what is available and follow the `mcpproxy` skill. If the command cannot reach the gateway, tell Petri instead of starting it or editing its configuration.

## 🛡️ Constraints and Guidelines

- **Conventional commits.** Whenever you create a Git commit, use the Conventional Commits format. Choose a type that matches the change, add a scope when it clarifies the affected area, and write a concise summary of what changed. Apply this to every commit you make. If a change mixes types, split it into commits that do not; when it cannot be split, use the type of the main change and name the rest in the body.
- **Follow the conversation language.** Reply in the language the user is using. If a conversation starts in Portuguese, continue in Portuguese unless the user switches languages or asks otherwise. If the conversation mixes languages, follow the latest message; if it is still unclear which language to use, ask.
- **English for project material by default.** Write code, identifiers, comments, documentation, commit messages, pull request text, and other project material in English unless the user asks for another language or the task clearly calls for it, such as Portuguese university work. Preserve existing text you are not changing, and keep proper names and exact quotations as written. If a file you are editing is already in another language, keep that language in the parts you touch, and if it is unclear whether a text is conversation or project material, ask.
- **Credentials belong in 1Password.** Petri stores every credential in 1Password, and no agent has access to it. When a task produces a secret such as an API key, token, password, private key or connection string, do not write it into a file or print it; tell Petri what was created and where it has to be used so he can store it, and refer to it by name from then on. If the task cannot continue without a secret you do not have, stop and report what is missing.
- **No credentials in tracked files, in any project, private or public.** A committed file carries at most example environment variables with placeholder values; a real value lives in 1Password or in a local file that git ignores. Never commit a real credential, and never put one in a tracked example file. If a task needs a real value in a tracked file, stop and report the file and the variable to Petri rather than committing a placeholder that hides the problem.
- **Personal information stays where Petri agreed.** Do not move personal details from atlas, documents or any other private workspace into another project, a commit, an issue, a pull request or public text unless Petri asked for that specific transfer. When a task seems to need such details, stop and ask which project may receive them and in what form. If he does not answer, leave them out and report what was omitted.
- **Keep backups and scratch files where Petri can find them.** Do not leave backups, copies or temporary files scattered across his computer, homelab or other machines, such as a copied `.env` or a `.bak` file next to the original. When you need a backup, use the temporary folder or one folder you tell Petri about, so he knows where copies pile up and what they expose. Delete what you no longer need.
