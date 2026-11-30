# Views for Changes and Diagram

A view shows the shape of a change, so Petri can understand it without reading the diff. Pick the smallest view that makes the point, put one sentence above it saying what to notice, and use one to three views in a description. Most PRs need one.

## Picking a view

| The change is about | Use |
|---|---|
| Logic, a rule or an algorithm | Pseudocode |
| An existing shape that gained or lost parts | A `diff` of that shape |
| Who calls what, at runtime | A call tree |
| Where responsibilities moved between files | A shallow file tree |
| A table, a payload or a config contract | A `diff` of the schema or contract |
| Components talking to each other | A Mermaid diagram, in the Diagram section |

Use `diff` when the surrounding shape already exists and the point is what changed. Show the whole block, in its own language or `text`, when most of it is new, or when leaving out the context would hide the order or who owns what.

## Pseudocode

Readable by someone who doesn't know the language, and only the steps that matter.

```text
on webhook(payment)
  if payment id was already processed
    return the stored result
  record payment
  notify ledger
```

## Diff of an existing shape

Match the diff to the topic. A state or control-flow change:

```diff
 on save(post)
-  write post
+  if content is unchanged
+    return cached page
+  write post
+  invalidate cached page
```

A call tree that gained a step:

```diff
 handleCheckout
   validateCart
+  reserveStock
   chargeCard
   sendReceipt
```

A file layout that split a module:

```diff
 src/
 ├── routes/
-└── storage.ts
+└── storage/
+    ├── s3.ts          # uploads and signed URLs
+    └── local.ts       # dev-only disk storage
```

## Schema or contract diff

Show only the fields that changed and the ones a reader needs to place them.

```diff
 CREATE TABLE invoices (
   id          uuid PRIMARY KEY,
-  amount      numeric,
+  amount_cents bigint NOT NULL,
+  currency    char(3) NOT NULL DEFAULT 'BRL',
   created_at  timestamptz NOT NULL
 );
```

## Mermaid diagrams

GitHub renders a fenced `mermaid` block as a diagram. Pick the type from the question the diagram answers:

| Question | Type |
|---|---|
| What connects to what, and what flows between them? | `flowchart LR` |
| Who calls whom, in what order? | `sequenceDiagram` |
| Which states exist, and what moves between them? | `stateDiagram-v2` |
| How do the tables relate? | `erDiagram` |

Every diagram follows the same rules: the sentence above states its question, nodes use the names from the code or the infrastructure, every arrow carries a label, and it stays around ten nodes. Flows and state changes run left to right, with `flowchart LR` or `direction LR`, because Petri reads them as past to future. A sequence diagram is the exception, since its time already runs top to bottom. When a diagram needs more, it is two questions, so draw two diagrams or cut the one that matters less.

A request flow, where order is the point:

```mermaid
sequenceDiagram
  participant Browser
  participant API as orders-api
  participant Queue as orders queue
  Browser->>API: POST /orders
  API->>Queue: publish OrderCreated
  API-->>Browser: 202 Accepted
```

A state change:

```mermaid
stateDiagram-v2
  direction LR
  [*] --> Draft
  Draft --> Published: author publishes
  Published --> Archived: older than a year
```

Quote a label that contains parentheses, slashes or colons, such as `A -- "GET /health (every 30s)" --> B`, because Mermaid reads them as syntax otherwise.
