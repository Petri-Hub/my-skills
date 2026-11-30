# Example descriptions

Three complete descriptions of different sizes. The projects, names and numbers are made up and incidental: copy the shape and the habits, such as bold conclusions, conditions for each section and an alert that says why, rather than the wording or the length.

## Tiny: a dependency bump

```markdown
## 🧭 Summary

> **Bumps `astro` from 5.2.1 to 5.2.3,** a patch release that fixes the dev server's hot reload on Linux.

<br>

## ↩️ Reversibility

> [!TIP]
> **Safe to revert.** Only the lockfile and `package.json` change.

<br>

## ✅ Checks

- [x] **The site still builds:** `npm run build` passes with no new warnings.
- [ ] **Hot reload not tried:** the fix is upstream's, and I didn't run the dev server.
```

Summary, Reversibility and Checks only: the reason for a patch bump is in its first sentence, so Why would repeat it.

## Feature: reading time on blog posts

This one touches the UI and the post layout, so it gets Changes and Screenshots. Nothing new talks to anything else, so there is no Diagram.

````markdown
## 🧭 Summary

> **Each blog post now shows how long it takes to read.** The estimate sits under the title, next to the date, and is computed when the site builds, so pages load no slower.

<br>

## ↩️ Reversibility

> [!TIP]
> **Safe to revert.** The estimate is computed at build time and stored nowhere, so a revert removes it on the next deploy.

<br>

## 🎯 Why

- **Pain:** long posts gave no hint of their length, and readers left the deep dives halfway through.
- **Decision:** count words at build time instead of in the browser, because the content only changes on deploy.
- **Result:** a "6 min read" label on every post, from a 200-words-per-minute estimate.

<br>

## 🧩 Changes

The post layout gains one step before rendering the header:

```diff
 render(post)
   header = title + date
+  minutes = ceil(words(post.body) / 200)
+  header += minutes + " min read"
   render header and body
```

<br>

## 🖼️ Screenshots

The label under the title, on a long post:

| Before | After |
|---|---|
| ![Post header before](./shots/header-before.png) | ![Post header after, with 6 min read](./shots/header-after.png) |
| Title and date only | "6 min read" next to the date |

<br>

## ✅ Checks

- [x] **Estimates look right on real posts:** checked three posts against a manual word count, all within one minute.
- [x] **The build still passes:** `npm run build` finishes with no new warnings.
- [ ] **Mobile layout not checked:** I had no mobile viewport available, so the label's wrapping on small screens is unverified.
````

## Data migration: money stored in cents

A one-way door with a manual step, so it gets CAUTION and an IMPORTANT at the end. Trade-offs earns its place because an alternative was weighed.

````markdown
## 🧭 Summary

> **Invoice amounts are now stored as whole cents instead of decimals.** Every existing invoice is converted in place by a migration, and the API returns amounts in cents with a currency code.

<br>

## ↩️ Reversibility

> [!CAUTION]
> **The migration can't be undone by a revert.** It rewrites `amount` into `amount_cents` and drops the old column. Recovery means restoring the nightly backup taken before the deploy.

<br>

## 🎯 Why

- **Pain:** decimal amounts rounded differently in the API and in reports, and two monthly totals were off by a cent.
- **Decision:** store integer cents with a currency, since integer arithmetic can't round.
- **Result:** one `amount_cents` column and a `currency` column, with every invoice converted.

<br>

## 🧩 Changes

The invoice table loses the decimal column and gains two exact ones:

```diff
 CREATE TABLE invoices (
   id           uuid PRIMARY KEY,
-  amount       numeric,
+  amount_cents bigint NOT NULL,
+  currency     char(3) NOT NULL DEFAULT 'BRL',
   created_at   timestamptz NOT NULL
 );
```

<br>

## ✅ Checks

- [x] **Every invoice converts exactly:** ran the migration on a copy of production; the sum of all amounts matched to the cent.
- [x] **The API returns cents:** contract tests updated and passing.
- [ ] **Report exports not checked:** the CSV export reads the old column and was not run against the copy.

<br>

## ⚖️ Trade-offs

- **Chose a migration that rewrites in place over a dual-write period:** the table is small and only one service writes to it, so a short maintenance window is simpler than keeping two columns in sync.

<br>

> [!IMPORTANT]
> Take a manual backup right before merging; the nightly one may be up to a day old.
````
