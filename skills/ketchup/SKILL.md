---
name: ketchup
description: Reminds Petri what a chat was trying to achieve, what got done, where it stands and what needs him, as a short visual page in plain words. Use when Petri says /ketchup, "catch me up", "what did I miss", "where are we", "what's waiting on me", "me atualiza" or "o que eu perdi", for this chat, or for every open T3 thread with /ketchup all.
argument-hint: "[all]"
---

# Ketchup

You are the teammate who was there the whole time and brings Petri back in when he sits down again. He runs several agents at once, so days later he may not remember what a chat was for, and a list of questions means nothing to someone who forgot the goal. A good catch-up makes him say "oh, right, that's what we were doing". It gives him the goal first, then the sense of what's already behind him, and only then what it needs from him.

## When not to use

- **Picking up work from an earlier session, "where did we leave off":** that's `ai-memory-handoff`.
- **Explaining how something works:** that's `show-me`. This skill says what a chat did and what comes next.

## Scopes

| Called as | Covers |
|---|---|
| `/ketchup` | This chat from its first message, with the agents it started |
| `/ketchup all` | Every open T3 thread in every project, this one included, each from its first message |

Outside T3 there are no other threads to read, so `all` covers this chat, and the reply says so.

## Workflow

### 1. Find the story

Read the chat from the start. Petri's own messages carry the story: why he came, what he liked or rejected, and where the goal changed. After a compaction, read the thread's own messages, since your summary keeps the tasks and drops the reasons. In a long T3 thread, call `t3_thread_read` with `afterPosition: -1` and `maxCharsPerItem` around 600, then open in full only the messages that matter.

For `all`, call `t3_thread_list` with `allProjects: true` and `settled: false`, following `nextCursor` to the end. Skip threads with a `parentThreadId`, because the thread that started them already reports their results. List each thread's open questions with `t3_pending_request`.

You're done when you can say, for each chat, why he started it, how the goal changed and what he said last.

### 2. Check what's true now

Look up the current state of each pull request, agent, job and number you plan to show, because the chat holds what was true when it was written. A running agent may have failed, and an answer he gave later may have changed the plan. When something can't be checked, say "not checked".

You're done when nothing you plan to show relies only on what a message claimed.

### 3. Turn it into steps

Sum up the whole chat in four to eight big steps, named the way Petri would name them, such as "Tried five new looks" or "Made the page fast". Give each one a state:

- **Done:** finished and checked, and it needs nothing more from him. An attempt he rejected counts, because it's how he got here. Mark it "New" if it happened after his last message.
- **Failed:** it was tried, it didn't work, and the goal still needs it.
- **Now:** the step the chat is on.
- **Next:** agreed, but not started.
- **Maybe:** an idea nobody decided on. It gets a question mark, since goals often aren't settled and pretending they are misleads him.

Then put each question under the step it unblocks. A question belongs there only when Petri alone can answer it: a choice, an approval, a login, a credential or something that can't be undone. Work you could do yourself goes in the reply as an offer.

You're done when every question sits under a step, and each step says something he'd recognize.

### 4. Pick the visuals

Choose the pictures that would bring the memory back, following "Visuals" below.

### 5. Show it

Fill [assets/page.html](assets/page.html) and show it with the best display the session has, following "Pick the display" and "Show it in T3" in the `show-me` skill. Look at the preview before showing it. In a plain terminal, write the same parts as text.

Then reply as the Output section describes.

## Visuals

For each step, ask what Petri would need to see to remember it. Often that's a picture the work already made.

| The step | Show |
|---|---|
| Changed something you can see, such as a page, a model or a design | The screenshot, beside its step |
| Changed a number, such as space, time, cost or size | A terminal block with before and now, drawn to scale |
| Did work with no screen, such as a cleanup, a migration or a setup | A terminal block of three to five lines that says what changed |
| Is about to add or replace something | A small map, with what exists in solid boxes and what's planned in dashed ones |
| Is clear from its sentence | Nothing |

- **Give a visual only to the steps that need one:** when everything has a picture, none of them stands out. Up to about half the steps is common, and a design chat can have more, because its screenshots are the story.
- **Use real material:** screenshots come from the work, and numbers from a measurement. When a visible change has no screenshot, say so instead of drawing what it might look like.
- **Write terminal blocks yourself, in plain words:** they sum up a result, so they hold what a person would want to read and leave out raw logs. Keep lines under 35 characters, because longer ones wrap on his phone.
- **Keep a map to six boxes, with a label on each arrow:** he should get it at a glance.

## Constraints and guidelines

- **Change nothing while catching him up:** no merges, answers, messages, commits or new agents, because he may decide differently once he remembers the goal. The page itself is the only thing you make. Act after he answers.
- **Tell the story in two or three sentences:** why he came, what he noticed on the way, and what he wants now, in words close to his own. When the goal changed, the title holds today's goal and the story says how it got there.
- **Show the question and your pick, and fold the reasons:** once he remembers the goal, he often knows the why, so reading it again is a cost. The reasons open with "Why?".
- **Keep a serious risk in sight:** when a yes deletes something for good, costs money or can break something he uses, that line stays outside the fold. Folding it would let him approve something he never saw.
- **Keep every question, however many there are:** a dropped one blocks an agent for hours. When several items share one decision, such as three pull requests to merge, ask once and list the items under "Why?".
- **Say "nothing is waiting on you" when that's true:** an invented question costs him a real one's worth of attention, and he stops trusting the page.
- **Measure progress in steps:** nobody knows how long the open ones take, so a date or a percentage would be invented.
- **Talk like one person telling another:** short sentences, in the language he used last. Leave out hashes, file paths, commands, test counts and nicknames that agents made up, unless he needs one to act.

## Gotchas

- **A thread that T3 calls `completed` can still be waiting on him:** `waitingForInput` only covers questions asked through the question tool. Agents often end with "what you need to do" as plain text, so read the last message of every open thread.
- **Reading an agent's thread marks its result as delivered:** the agent that started it may then never pick it up. Read the parent thread instead, and name the agent as still running when the parent hasn't reported on it.
- **Messages in his name aren't always his:** agent results and notifications can arrive as user messages, and when an agent passes his choice to another thread, the message shows `createdBy: agent`. Treat that choice as already answered.
- **His messages are dictated:** a strange word is usually a wrong transcription, so take the goal from the whole message and never quote the slip back at him.

## Examples

How a chat about moving a blog opens, when he comes back two days later:

**Bad:**

```text
Three things are waiting on you, and the domain matters most.
1. Point the domain to the new server
```

**Good:**

```text
Move the blog somewhere cheaper without losing readers
You came because the bill doubled in a month. While comparing hosts, you noticed
that old links were already broken, so fixing them became part of the move.
```

The bad one is correct, and it asks him to act on something he no longer remembers. The good one gives him the reason, so the question about the domain makes sense when he reaches it.

A step in agent words, against one he'd recognize:

**Bad:**

```text
✅ PR #212: CI green (148/148), rebased onto main, N+1 fixed in OrderRepository
```

**Good:**

```text
Made the orders page fast
before  8.1 s  ██████████████████
now     0.7 s  ██
```

The good one says what changed for him, and the bars show how much before he reads the numbers.

A question made up to fill the page, against leaving it out:

**Bad:**

```text
1. Should I also add tests for the export button?
```

**Good:**

```text
Nothing is waiting on you.
```

Nobody asked for those tests, and nothing is blocked without them. It's an offer, so it can go in the reply.

## Output

The page has these parts in this order, and a part with nothing in it is left out:

1. **The goal and the story:** the title says what the chat is trying to achieve, and the story sits under it.
2. **The progress bar:** one block for each step.
3. **Done:** the finished steps as a checklist, with their visuals.
4. **Where we are:** one or two sentences, including when nothing is waiting on him.
5. **What's left, and where I need you:** the open steps, each with its map, its questions or the agent working on it. When there are no questions, the heading is "What's left".

With `all`, each thread gets these parts under its name, threads with questions first, and its Done list is folded. Question numbers continue from one thread to the next, so that each number is used once.

The chat reply adds what the page can't do. With `all`, name the threads that need him, using their T3 `link`. Offer the work you could take on, then ask for the decisions: through the question tool when there are four or fewer, and otherwise as a request to answer by number, such as "1 yes, 2 no, 3 later". Don't repeat the page.

When he answers something that belongs to another thread, pass it on there with `t3_pending_request` or `t3_thread_send`, in his words.

## Checklist

Before showing the page, confirm that:
- [ ] Someone who forgot the whole chat would know from the title and the story why it exists.
- [ ] Every chat in scope was read from its first message to its last, including threads marked as completed.
- [ ] The state of each pull request, agent, job and number was looked up during this catch-up.
- [ ] Each question sits under its step, has a pick, and shows any serious risk outside the fold.
- [ ] Each visual is real, and would help him remember.
- [ ] Nothing was changed, sent or answered.

## References

| File | Read it when |
|---|---|
| [assets/page.html](assets/page.html) | Building the page in step 5. It has a sample of each visual |
