# GitHub calls

The `gh` calls each step needs. Replace `OWNER`, `REPO`, `NUMBER` and the IDs with real values. Inside a repository, `gh` fills in the owner and name for its own commands, but `gh api` paths need them written out.

## Read the state

Check runs, with a `bucket` of `pass`, `fail`, `pending`, `skipping` or `cancel`:

```bash
gh pr checks NUMBER --json name,state,bucket,workflow,link
```

Reviews with their full bodies, where CodeRabbit keeps its nitpicks:

```bash
gh api repos/OWNER/REPO/pulls/NUMBER/reviews --jq '.[] | {user: .user.login, state, body}'
```

Conversation comments, where bots post summaries and Petri sometimes writes:

```bash
gh api repos/OWNER/REPO/issues/NUMBER/comments --jq '.[] | {user: .user.login, body}'
```

Review threads, with whether each is resolved. The thread `id` is what resolving needs, and the comment `databaseId` is what replying needs:

```bash
gh api graphql -F owner=OWNER -F repo=REPO -F number=NUMBER -f query='
query($owner: String!, $repo: String!, $number: Int!) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      reviewThreads(first: 100) {
        nodes {
          id
          isResolved
          comments(first: 20) {
            nodes { databaseId author { login } path line body }
          }
        }
      }
    }
  }
}'
```

## Fix CI

The log of the failed steps in a run, taking the run ID from the check's `link`:

```bash
gh run view RUN_ID --log-failed
```

Rerun only the failed jobs, for failures from outside the code:

```bash
gh run rerun RUN_ID --failed
```

## Reply and resolve

Reply on a thread, using the first comment's `databaseId`:

```bash
gh api repos/OWNER/REPO/pulls/NUMBER/comments/COMMENT_ID/replies -f body='**Claude Code (Opus 5.5) fixed it.** Fix in `a1b2c3d`: …'
```

Resolve the thread, using its `id`:

```bash
gh api graphql -f id=THREAD_ID -f query='
mutation($id: ID!) {
  resolveReviewThread(input: {threadId: $id}) { thread { isResolved } }
}'
```

A comment in the review body or the conversation has no thread. Answer those with one PR comment that quotes each point and gives its outcome:

```bash
gh pr comment NUMBER --body-file reply.md
```

## Wait

Block until every check finishes:

```bash
gh pr checks NUMBER --watch
```

Wait for the next review, or for the PR to change state. This is in preview and may not be enabled, so fall back to rereading the state every minute when it fails:

```bash
gh event listen --resource https://github.com/OWNER/REPO/pull/NUMBER \
  --event com.github.pull_request.review.submitted.v1,com.github.pull_request.state.changed.v1 \
  --timeout 15m
```

It exits with status 8 on timeout, and it misses events from before it started, so read the state again once it's running.

## Merge

See which methods the repository allows, and look at its recent history to see which one it uses:

```bash
gh repo view --json mergeCommitAllowed,squashMergeAllowed,rebaseMergeAllowed
```

Merge only the head you checked, so a push in between can't slip through:

```bash
gh pr merge NUMBER --merge --delete-branch --match-head-commit HEAD_SHA
```

Use `--squash` or `--rebase` instead of `--merge` when that's the repository's method.
