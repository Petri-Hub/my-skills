# Views

Each view answers one kind of question. Pick the two or three that answer what Petri asked, and skip the rest, since a page with every view buries the one he needed. The names and topics in the samples are incidental; draw yours from the code, the plan or the docs.

| Question | View | HTML | Text fallback |
|---|---|---|---|
| How does it work, or how does data flow? | Flow diagram | Three to six boxes in a row with labeled arrows, the template's `.flow` | Box-drawing diagram |
| In what order do things happen? | Sequence or call tree | Lanes with numbered arrows, or an indented call tree | Indented call tree |
| What is this thing? | Fact card | A two-column table of short questions and answers | A two-column Markdown table |
| What changes in the repository? | Change list | Rows tagged NEW, EDIT or DEL, each with a path and a few words | A `diff` of the file tree |
| What will I see when it's done? | Outcome mock | A small mock of the screen, message, link preview or command output | The output in a fenced block |
| Which option should we take? | Comparison | Options side by side, with the same rows for each | A Markdown table |
| What states can it be in? | State diagram | States as boxes, transitions labeled with the event | Box-drawing diagram |
| How does it behave step by step? | Interactive demo | JavaScript with Play, Step and Reset, and a counter or log of what happened | Numbered frames, one per step |
| Where does each part live? | File tree | A tree with one line of responsibility per entry | A plain tree |

## Flow diagram

The workhorse view, and the one most likely to get crowded. Use three to six boxes in one direction, name each as the code or docs name it, put a short role under the name, and write on each arrow what crosses it. When the flow branches or needs more boxes, split it into two diagrams first; reach for SVG only when one diagram really has to branch. In planned mode, give what's new the `new` class from the page template and keep what exists muted. When a question has a numbered answer, such as "1 reads, 2 fetches", number the arrows.

Text fallback:

```text
┌──────────────┐  webhook   ┌──────────────┐  insert   ┌──────────────┐
│ Stripe       │───────────▶│ /api/billing │──────────▶│ payments     │
└──────────────┘            └──────────────┘           └──────────────┘
```

## Fact card

For "what is X" when X is a dependency, a service or a concept. Use short questions as the left column, such as "A dependency?", "What it does", "When it runs", "What it costs" and "What it is not". The "what it is not" row is often the most useful one, because it corrects the wrong model Petri may already have.

## Change list

Group by intent rather than by file, and keep each row to a path and a few words, since the diff already holds the details. Collapse a folder into one row when every file in it changes for the same reason.

Text fallback:

```diff
 src/
+├── rate-limit/          # token bucket and the Redis store
 ├── middleware/
-│   └── throttle.ts      # replaced by rate-limit/
 └── routes/
     └── api.ts           # edited: applies the limiter per key
```

## Outcome mock

Show the result in the place Petri will meet it: the chat app with the link preview, the page in the browser, the terminal after the command. Use real data from the project when it exists, such as a real post title, since a placeholder makes it harder to judge.

## Interactive demo

For algorithms, protocols and anything where the order of events is the point. Give it Play, Step and Reset, show a counter or a short log of what each step did, and start it a few steps in so the first frame already shows movement. Keep the data small enough to follow by eye, around 10 to 30 items.

Text fallback: three to five numbered frames, each showing the state after one meaningful step.
