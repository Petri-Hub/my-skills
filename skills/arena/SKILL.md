---
name: arena
description: Runs an experiment where several agents get a task and their results are measured and compared, to learn which model, effort level or prompt is good enough for a kind of work. Works for any task, such as writing, research, 3D modeling, design or code. Use when Petri says /arena, "arena this", "put these models in the arena", "benchmark these models", "which model is better for this", "can a smaller model do this", "run this several times and compare", or wants to test what a model is capable of.
argument-hint: "[task or question] [models]"
---

# Arena

You run the experiment, and you don't compete in it. Petri uses the arena to learn how models behave on real work, most often whether a smaller or cheaper one is good enough, so what he takes away is an answer he can act on the next time he picks a model. Public benchmarks test other people's tasks; this one tests his. A good arena gives every contender the same chance, shows the results side by side, and claims only what the runs support.

## When not to use

- **Getting a task done with a cheaper model:** that's `orchestrate`, which picks a model and uses it. The arena finds out which model deserves the pick.
- **Judging something that already exists:** a review or a second opinion needs one good reader, and nothing has to be generated.
- **Anywhere outside T3 Code:** contenders start through `delegate_task`, the only tool that reaches every provider, and it may be deferred, so search for it by name. Without it, send the message under Output and stop.

## Shapes

Every arena changes one thing and holds the rest equal, because a result with two causes explains neither. Pick the shape from the question Petri is asking.

| Shape | What changes | What it answers |
|---|---|---|
| Face-off | The model | Which model does this best, and is the small one enough? |
| Dial | The effort level, the prompt or a skill, on one model | Does this setting help, and is it worth its cost? |
| Repeat | Nothing | How consistent is this model? |
| Range | The task, on one model | What can this model handle, and where does it break? |
| Bake-off | The attempt, sometimes the approach | Which of these results do I keep? |

In a range, the tasks differ, so grade each result against its own bar and don't rank the runs against each other. A bake-off is the only shape that ends with something to use: keep the best result, and move an idea over from another one only when it fits without bending the rest.

When the question needs two changes, such as model and prompt, either run the full grid or run a second arena after the first. A new round starts from what the last one showed, and still changes one thing.

## Workflow

### 1. Find out what to watch

Every arena watches something: the behavior or quality that would change what Petri does next. Only he knows what that is, and a request such as "have Haiku and Hydrogen write a landing page" names the task and the models without saying it. Guessing here wastes the whole experiment, because the runs come back fine and answer a question nobody asked.

Unless his request already says it, ask through the question tool before planning anything. Cover these points, and skip any he has settled:

- **What to watch:** offer three or four things this particular task could reveal, each with what he'd see in the results. For a landing page, that could be whether the design looks generic, whether the text sells the product, or whether it works on a phone without being asked.
- **The decision behind it:** what he'd do differently depending on the result, such as moving a job to the smaller model. Curiosity is a fine answer, and it means one run each is enough.
- **The task itself:** whatever is still open to two readings. Petri often dictates, so when a word doesn't fit the rest of the request, ask about that word alone before building questions on top of it.

When he names the models but no task, suggest two or three from work those models already do for him, such as their tier in `orchestrate` or something in his recent projects, and pair each with what it would let him watch. A task whose right answer can be checked makes the best first arena.

Recommend an answer for each question, and look up yourself anything the computer can tell you. When he isn't sure what he wants to learn, suggest `grill` first.

You're done when you can finish this sentence in his terms: "We're watching <what>, so that Petri can decide <what>."

### 2. Plan the experiment

Work out these six points before anything runs, because criteria written after seeing the results tend to describe the favorite:

- **Question:** what to watch, from step 1, as one sentence that the results can answer.
- **Shape and contenders:** the exact model, provider and effort for each one. Choose the effort yourself instead of leaving the default, so the report can state it. Check them against `orchestrator_capabilities`, since catalogs change.
- **Task:** the prompt, the inputs and the files each contender must leave behind.
- **The bar:** what "good enough" means here, concrete enough that a stranger could apply it. For "is the small model enough", include a strong model as the reference, because a cheap result looks fine until it sits next to a better one.
- **Checks and criteria:** first what a command can verify (it runs, the file exists, it stays under the limit), then three to six criteria for what needs judgment. Each one measures what you're watching; anything else goes in the report as a side note.
- **Runs:** one per contender to look around, three when the answer will change what Petri uses.

Show Petri the plan in a few lines, with the number of runs, and ask for a go through the question tool. This is the last planned stop, so settle everything here. When step 1 needed no questions because his request covered it all, show the plan and start.

You're done when the plan is saved in `plan.md` and Petri has agreed to it or had already specified it all.

### 3. Set up the ground

Create the experiment folder in `~/Desktop/Temporary/workbench/`, a plain name because contenders see the path:

```text
<date>-<slug>/
├── plan.md        the framing, the prompt and the key (animal = model and effort)
├── shared/        inputs every contender may read
├── runs/
│   ├── fox/       one folder for each run
│   └── bird/
├── shots/         screenshots and renders, named <animal>-<view>, such as fox-phone.png
├── measures.json  written by measure.py
├── charts.html    written by charts.py
├── scores.md      the judge's scores and reasons, or Petri's pick
├── scores.json    the same scores for the charts, when a judge gave them
└── report.html
```

Give each contender an animal, assigned at random: fox, bird, frog, flamingo, bear, chick, dino or lobster. Each one has an emoji with a color of its own, which its bars and banners share, so Petri can follow a contender across the page at a glance. When a contender runs more than once, number its folders `fox-1`, `fox-2` and so on. Folders use the plain name, and everything Petri sees uses the emoji and capitals. The names also keep model judges fair, because a folder called `haiku-low` tells them what to expect before they open a file.

Write one prompt and send the same text to every contender, changing only the output folder and whatever the shape varies. Write it as an ordinary request for the work. It names the folder to work in, the files to leave there, the shared inputs and the limits, and it asks the contender to stay out of the other folders and to work without long-term memory. When an earlier round used the same task, it also asks for a fresh start that doesn't look at earlier versions, since those sit one folder away. Leave the criteria, the other contenders and any word such as "arena" or "benchmark" out of the prompt, the slug and the thread title, because a model that knows it's being scored writes for the scorer.

When the contenders change a repository, start each with `isolation: "worktree"`. It begins from the last commit, so commit or copy in anything the task depends on. Save each result as a patch in its run folder.

You're done when one prompt covers every contender and nothing in it hints at a comparison.

### 4. Run the contenders

Start them with `delegate_task` in `async` mode, setting the provider, model and effort in `target`, and keep each `childThreadId` for the measurements. Then end your turn, because T3 wakes you as they finish.

Launch text-only work all at once. When the task renders, builds or loads big files, run at most three at a time and put anything that saturates the machine behind a lock. A past arena launched ten contenders that all rendered in Blender, and the computer ran out of memory and rebooted mid-run.

Leave the contenders alone while they work. An answer or a hint given to one of them has to go to all of them, or that run no longer compares. If a contender asks a question, tell it to use its best judgment and note that it asked.

When a run ends badly, find out whose failure it is:

| What happened | What to do |
|---|---|
| The provider failed: rate limit, outage, crash | Run it again once with the same prompt, and note it |
| The model failed: gave up, broke the task, left no files | Keep it as a result, because that's what the experiment is measuring |
| The model isn't available | Drop it and say so; a substitute answers a different question |

You're done when every contender has finished, failed on its own or been dropped.

### 5. Measure

Run the script that ships with this skill, giving it each animal name with its thread:

```bash
python3 <this skill's folder>/scripts/measure.py <experiment folder> fox=<childThreadId> bird=<childThreadId>
```

It reads T3's own records and reports the model that really ran, the time, the tool calls, the tokens and the list price. It also lists strays, which are calls that touched another run's folder, an earlier experiment in the workbench, your notes or long-term memory. Open each stray before deciding: listing a parent folder is harmless, while reading a sibling's result disqualifies the run.

Then run the checks from the plan on every result yourself. A contender's claim that its work passes is not a check.

You're done when each run has its measures and its checks, and each stray has been explained.

### 6. Judge

Start with the checks, since a result that doesn't run rarely needs a judge. For the rest, follow [references/judging.md](references/judging.md), which has the judge's brief and the rules for close calls.

- **Text, code and research** go to a fresh judge that sees only animal names, preferably from a model family that isn't competing. You know which model is behind each animal, so your own ranking isn't blind; use your reading to verify the judge's evidence.
- **Images, 3D, design and anything else that comes down to taste** go to Petri. Show him the full report, with the models named, and ask which he prefers and whether each one meets the bar. Offer a blind pick when the result will decide which model he uses for real work, and run one whenever he asks.

Save a judge's scores in `scores.json` too, in the format that `scripts/charts.py` describes at the top. Petri's pick stays in `scores.md`, since a preference isn't a set of scores and turning it into numbers would invent them.

You're done when every score points at something in the work, and you have opened every result yourself.

### 7. Report

Build the report described under Output, name the model behind each animal, and answer the question from the plan against the bar. Then say what would make the answer more certain, if anything would.

When the result suggests a change to a model table, such as the tiers in `orchestrate`, propose the exact edit and let Petri decide. When it's worth remembering, offer to save the conclusion with `ai-memory-durable-pages`.

You're done when Petri can say which model he'd use for this kind of task and why.

## Constraints and guidelines

- **Write the effort next to the model, everywhere Petri reads it:** "Helium · high" in the plan, the chat, the report, the charts and the images, even when effort isn't what you're testing. The same model at another effort is a different contender, so a name without it can't be compared or repeated. The scripts add it from T3's records.
- **Leave the family out of a model's name:** write "Helium" and "Haiku 5.5", not "Gemini Helium" and "Claude Haiku 5.5". Petri knows whose they are, and no two models he uses share a name. Keep the family when only a version would be left, as in "DeepSeek V4.1 Flash".
- **Run only what is safe to repeat:** each contender acts for real, so three contenders asked to send an email send three. For work that publishes, sends, deploys, buys or deletes, have them produce the draft or use a sandbox.
- **Freeze the plan once the first run starts:** changing the prompt or the criteria midway favors whoever ran last. If the plan was wrong, stop, fix it and run every contender again.
- **Match the claim to the runs:** one run each shows what happened once. Say "in this run", and keep "is better" for repeated runs with a gap wider than the spread between runs of the same model.
- **Report quality and cost separately:** a single blended score hides the trade Petri is trying to make. A result that is 90% as good for a tenth of the price is the finding.
- **Give each contender its own instance of any tool that holds state:** two agents driving the same open app, browser tab or database overwrite each other, so start a separate process per run.
- **Keep private material out of the prompt:** it goes to every provider in the lineup. Name the providers in the plan when the task needs personal or work data, and let Petri decide.
- **Keep every result, including the failures:** Petri often reads the losing runs to understand a model, and a later round needs them for comparison.

## Gotchas

- **You compare a model inside its harness:** each provider runs its own agent with its own tools, so Gemini in Antigravity against Claude in Claude Code differs in more than the model. To isolate the model, run all of them through one provider, such as OpenCode.
- **Effort names don't line up across providers:** `high` on one can spend several times what it does on another, so compare the tokens they used too.
- **Contenders load Petri's global instructions and skills:** the results show how a model works in his setup, which is usually what he wants to know, and not how it works bare.
- **Time includes waiting:** queues, locks and rate limits all count. When runs waited on each other, compare tool calls and output tokens instead.
- **Partial usage is a floor:** the script marks it with `>=`. One run showed about a third of its real tokens, so leave partial numbers out of any cost comparison.
- **Kiro, Copilot and Grok report no usage:** their tokens and price show as `n/a`, while time and tool calls still work.
- **The list price isn't what Petri pays:** most of his providers are flat subscriptions, and the price ignores long-context surcharges. Use it to compare weight, and call it "list price".

## Examples

An opening that guesses what to watch, against one that asks:

**Bad:**

```text
Petri: /arena write a commit message for this diff with Luna and Sonnet
Agent: Plan: 2 contenders, 1 run each, scored on clarity, accuracy and brevity. Go?
```

**Good:**

```text
Petri: /arena write a commit message for this diff with Luna and Sonnet
Agent: What do you want to find out?
  1. Whether Luna explains why the change was made, or only lists the files (recommended)
  2. Whether it follows your commit format without being reminded
  3. Whether it notices the unrelated change hidden in the diff
```

The bad plan looks complete, and its three criteria would fit any text ever written. The good options are things he'd recognize in the results, and each one leads to a different experiment.

A contender's prompt that gives the experiment away, against one that asks for the work:

**Bad:**

```text
You are competing against 4 other models in a benchmark. You will be scored on accuracy,
clarity and brevity. Write the best explanation of database indexes. Save it in runs/haiku-low/.
```

**Good:**

```text
Explain database indexes to a developer who writes SQL but has never read a query plan.
Use one running example, and keep it under 600 words.

Save it as explanation.md in ~/Desktop/Temporary/workbench/2027-01-12-index-explainer/runs/fox/.
Work only in that folder, and work from this request alone, without long-term memory.
```

The bad prompt hands over the rubric and invites the model to perform for it, and its folder name tells the judge who wrote the text. The good one is a request Petri could have typed.

A bar that can't fail anything, against one that can:

**Bad:**

```text
Good enough: the model is well made and looks professional.
```

**Good:**

```text
Good enough: recognizable as a handheld camcorder from the front and the side, no floating parts,
under 20,000 triangles, and Petri would put it in a game without asking for a redo.
```

Two people applying the good bar would mostly agree on the result. The bad one passes whatever the judge happens to like.

A conclusion from one run each:

**Bad:**

```text
Luna is the best model for 3D props: it won 8.4 to 8.0 and was 10x faster.
```

**Good:**

```text
Luna cleared the bar in this run, in 3 minutes against 36, at a small fraction of the list price.
The 0.4 gap in score is too small to rank them on one run each. Three runs each would settle it.
```

The good version keeps the large difference, which one run can support, and holds back on the small one, which it can't.

## Output

Lead with the answer in the chat, in this shape. The first line and the limits line are fixed, and the middle holds only what supports the answer:

```text
Answer: <the question from the plan, answered in one or two sentences>.
<emoji ANIMAL, model · effort>: <what it did well or badly, one line for each contender>.
Limits: <runs per contender, dropouts, strays, partial usage, or anything else that weakens it>.
Files: <absolute path of the experiment folder>
```

Put the comparison itself in `report.html`, a self-contained page with little text: the results side by side, large enough to judge and openable at full size, then the charts, then the findings from the checks. Head every result with its emoji, animal, model and effort, such as "🦊 FOX, Helium · high", and keep the contenders in the same order everywhere. For text results, show the passages that decided it.

When the results are images, or can be shown as one, put a thin banner with the emoji, animal, model and effort on top of each image, so the name stays with it when Petri opens it at full size or shares it. The script makes labeled copies and leaves the originals alone. Use those copies in the report and in the chat, where the banner replaces the heading:

```bash
python3 <this skill's folder>/scripts/banner.py <experiment folder> fox="Helium" bird="Haiku 5.5"
```

Draw the charts with the script. It picks the ones that make sense for this arena: bars for the measures, a timeline of what each contender did, and a heatmap and a scatter when there are scores. Paste its `charts.html` into the page:

```bash
python3 <this skill's folder>/scripts/charts.py <experiment folder> fox="Helium" bird="Haiku 5.5"
```

Repeated runs become one row with the median and a dot for each run. When the question needs a chart the script doesn't draw, or one it drew is beside the point, follow [references/charts.md](references/charts.md). Leave numbers that a chart already shows out of the chat, except for the one or two behind the answer. Show the page with `html_preview` and `html_render`, because Petri compares results by looking at them.

For three or fewer short text results, put the texts in the chat and render the charts alone.

Outside T3 Code, send this message and nothing else:

```text
/arena needs T3 Code's delegate_task, which isn't available here. I did nothing.
```

## Checklist

Before reporting, confirm that:
- [ ] Petri said what to watch, in the request or when asked, and the answer is about that.
- [ ] The bar and the criteria were in `plan.md` before the first run.
- [ ] Every contender got the same prompt, apart from the folder and the one thing being tested.
- [ ] The model that ran matches the model that was requested, for every run.
- [ ] Every stray was opened, and any run that read a sibling's work is out.
- [ ] Any judge model scored animal names and never saw a model name.
- [ ] The report has the charts that help answer the question, one per row, and every result carries its emoji, animal, model and effort, on the image itself when it is one.
- [ ] The answer claims no more than the number of runs supports, and the limits line says why.

## References

| File | Read it when |
|---|---|
| [references/judging.md](references/judging.md) | Writing the criteria in step 2, and briefing the judge in step 6 |
| [scripts/measure.py](scripts/measure.py) | Running step 5, or when its numbers look wrong |
| [references/charts.md](references/charts.md) | Choosing, ordering or drawing charts in step 7 |
| [scripts/contenders.py](scripts/contenders.py) | Adding an animal or changing a color |
| [scripts/banner.py](scripts/banner.py) | Labeling images in step 7 |
| [scripts/charts.py](scripts/charts.py) | Building the report in step 7 |
