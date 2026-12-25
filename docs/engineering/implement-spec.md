## What it does

`implement-spec` takes a spec and its tickets and lands the whole thing in one run. The orchestrating agent hands each ticket to an implementer subagent working in its own git worktree, merges each finished branch into a single **integration branch**, runs [code-review](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/code-review.md) over the result, and resolves the tickets.

It reads the tickets as a **task graph**, not a list. Blocking edges decide what can start, so at any moment there is a **frontier** of tickets whose blockers have all landed, and every ticket on the frontier runs at once. That is the difference from working the tickets one by one. The graph's shape sets the pace, not the tickets' order on the tracker.

## When to reach for it

You invoke this by typing `/implement-spec`, and the agent won't reach for it on its own.

| Your situation | Reach for |
| --- | --- |
| A spec, split into tickets with blocking edges, that you want landed in one run | `/implement-spec` |
| One ticket at a time, in your own context window, clearing between tickets | [implement](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement.md) |
| A spec that isn't split into tickets yet | [to-tickets](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/to-tickets.md) first |
| A small piece of work with no real graph to it | [implement](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement.md) directly |

## Prerequisites

- **An issue tracker.** The skill reads the tickets from, and resolves them on, the tracker [setup-matt-pocock-skills](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/setup-matt-pocock-skills.md) configured. If none has been configured, it stops and tells you to run that first rather than guessing.
- **Tickets with blocking edges**, as [to-tickets](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/to-tickets.md) writes them. Without edges the graph is flat and every ticket starts at once.
- **A harness that runs subagents in the background and gives each one a git worktree.** The skill exists to run tickets at the same time, so on a harness that runs subagents one at a time, it is only a slower `implement`.
- **git 2.38 or later**, for `atdd` runs only. The check that nobody changed an acceptance test uses `git merge-tree --write-tree`.

## The integration branch

Everything lands on one branch. Each implementer:

1. confirms its worktree is based on the integration branch before it starts,
2. builds its ticket with [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md), red-green one slice at a time (or with [tld](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tld.md), code then test, when you or the spec ask for test-last, or with [atdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/atdd.md) when you, the spec or your `CLAUDE.md` or `AGENTS.md` ask for acceptance tests first). Under `atdd`, a fresh subagent writes and commits each ticket's failing acceptance tests before that ticket's implementer starts. The implementer may not change them, and the merge is held if it did. A ticket that makes no spec criterion pass and says so (a prefactor, a step of a wide refactor) gets no acceptance-test subagent and is built with `tdd` alone,
3. merges the integration branch tip into its own branch before reporting done, so landing it is a fast-forward.

The orchestrator owns [tdd-test-reviewer](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd-test-reviewer.md) for every ticket and fix. The orchestrator starts a fresh named reviewer when available or a fresh independent subagent using the skill otherwise. A fresh reviewer checks committed acceptance reds before the builder starts. The author handles any corrections. Before merging, the reviewer checks new or changed TDD tests, including inner and regression tests. The implementer handles those corrections. Unchanged tests keep their approval. Acceptance tests must still match the author's latest approved commit, leaving out what other tickets added.

Only `APPROVE` clears the review. After three non-approvals on a branch, or if independent review is unavailable, you decide. Test-last runs skip this review.

Once every ticket has landed, a subagent runs the full test suite and the typecheck on the integration branch, then `code-review` runs once. If the review leads to a fix, the full run happens again.

The tracker decides whether a pull request exists at all. If your tracker closes work through PRs, or you ask for one, the skill opens a draft PR after the first merge. It pushes after every merge. At the end it rewrites the PR body, comments the code review's reports on the PR, confirms the PR holds everything on the integration branch and marks it ready. Tickets the PR can't close, such as local markdown files, are resolved directly. With no PR, the run stops on the integration branch with every ticket resolved the way your tracker closes work, which works fully offline against a local markdown tracker.

Implementers talk to the orchestrator through context pointers (the spec, the ticket, shared exploration notes, earlier commits) rather than pasted summaries. This keeps each subagent's prompt small and leaves room in the orchestrator's window for the graph.

## Common questions

**How is this different from running `/implement` on each ticket myself?**

This is the question the skill exists to answer. Before it shipped, people kept building their own versions, and one user described the need: they wanted "subagents implement the tickets" instead of having "to individually create new session and tell them to implement a ticket one by one, when a spec may contain over 5 tickets." With `implement` you are the dispatcher: one session per ticket, clearing in between, and keeping track yourself of which tickets are unblocked. `implement-spec` hands that job to one orchestrating session. The price is that you no longer read each ticket's work as it lands; you review the integration branch at the end. To start a run, clear the context and type `/implement-spec` with a pointer to the spec (an issue number or a file path). For a small change with no real graph, skip it and use `implement` directly.

**Does it need GitHub? I want it to stop at the branch.**

No, not any more. One user who liked the in-progress version had exactly this complaint: "it creates a PR at the end, which requires an online repository like GitHub. I wish it could do the same work offline and stop at the branch where all the work is merged." The run now ends on the integration branch. A PR opens only when the configured tracker closes work through PRs or you ask for one, so on a local markdown tracker the run ends with every ticket resolved and the work merged on the branch.

**Its review and fix loop ran for hours, or kept "fixing" tickets that hadn't been built yet.**

Both happen when `code-review` runs anywhere other than the one point the skill gives it. It compares the code against the whole spec, so it only makes sense once every ticket has landed. If it runs mid-run, every unbuilt ticket reads as a failure. The agent then builds that ticket, and that triggers another review. At the end, the skill runs `code-review` once and sends every finding to one fix subagent, which always uses the run's build skill (`tdd`, `tld` or `atdd`), but it doesn't yet say when to stop after that fix. One user reported a five-ticket feature where "the review and fix loop took roughly four hours". If you see a second broad review start, tell it to run focused checks for the fixed findings and stop. Expect that first review to find real problems. The run's output is a draft that the review completes, not something to ship on its own.

**Does it drive tdd like implement does?**

It does now, though it didn't at first. Users running the in-progress version noticed that "the implementer subagents don't inherit the /tdd directive", so red-green stopped as soon as they scaled up from one ticket to a whole spec. Each implementer now builds its ticket with `tdd`. A `tdd` run doesn't ask you about seams, as an `implement` session does. Where the spec and tickets name none, the implementer picks them and the test reviewer checks them before the ticket lands, so name them in the spec or the tickets if you want them pinned. A test-last or acceptance-test run agrees missing seams with you at the start. The orchestrator settles the build skill once, at the start, and names it in every implementer's prompt, because a fresh subagent can't see what you asked for:

| Build skill | Picked when |
| --- | --- |
| `atdd`, with `tdd` inside it | You, the spec or your `CLAUDE.md` or `AGENTS.md` ask for it |
| `tld` | You or the spec ask for test-last, or your `CLAUDE.md` or `AGENTS.md` says to avoid `tdd` |
| `tdd` | Neither |

If the run is `tld` or `atdd` and neither the spec nor the tickets name the seams, it agrees them with you before any subagent starts, and each takes those as its confirmed seams. Under `atdd` it also checks that every ticket that should carry acceptance criteria does, with literal expected results, and settles any that don't with you first. A ticket that makes no spec criterion pass and says so needs none.

**Two implementers running in parallel collided on the same file, or picked different names for the same thing.**

Worktrees don't remove collisions; they postpone them to merge time. A blocking edge written from ticket text is a guess about which files each ticket will touch, and two tickets on "different parts of the codebase" still share a message catalogue, a config registry, or a type. Each implementer sees only its own ticket and the shared notes, never the other's work in progress, so one user's web and mobile tickets added the same string as `blockedSince` and `blockedOn`. When two frontier tickets touch one shared file, either add a blocking edge between them so they run one after the other, or have the exploration notes fix the exact names each ticket adds.

**Blocked tickets never start, even after their blocker has merged.**

This was a known problem on GitHub, fixed in 1.6.4. The tracker's blocked-by count only drops when a blocker *closes*, and tickets typically close when the PR merges, which is the end of the run. The orchestrator now takes only the starting graph from the tracker. During the run, a blocker is done once its ticket is merged into the integration branch. If you still see it, update the plugin.

**Does this replace Sandcastle or an AFK script?**

No. People ask because the skills now reach into implementation: "is Sandcastle still relevant? Your skills now seem to be able to handle implementation as well." `implement-spec` puts an agent in charge of orchestration inside one harness session, which needs no infrastructure and lets you watch and steer. For work that is truly AFK, a deterministic loop (Sandcastle, a shell script, a CI job) is faster, cheaper, and more reliable, because no agent makes the orchestration decisions.

**A ticket's key test was skipped inside its worktree, and it reported green.**

A worktree holds only what git tracks. Tests that read gitignored fixtures, local databases, or credentials can silently skip there. For a ticket whose verification depends on untracked material, tell the orchestrator to run it in the main checkout instead.

## It's working if

- Several implementers are running at once whenever the graph allows, not one after another.
- A ticket starts as soon as its last blocker lands on the integration branch, not when the whole run ends.
- Every ticket's trace shows `tdd` running, with a failing test before the code (or `tld`, with each slice's test straight after its code, when test-last was asked for, or `atdd`, with a ticket's failing acceptance tests committed before its implementer starts, when acceptance tests first were asked for).
- Each new or changed TDD test has an `APPROVE` or your explicit decision before it lands.
- The full test suite and the typecheck pass on the integration branch before the run ends.
- Merges into the integration branch are fast-forwards, not conflict resolutions.
- The run ends on one branch with every ticket resolved, and a PR only if your tracker wanted one.

## Where it fits

`implement-spec` is the build step of the main chain, as the parallel alternative to running [implement](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement.md) once per ticket:

```txt
grill-with-docs → to-spec → to-tickets → implement-spec → retro
```

Its neighbours are [to-tickets](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/to-tickets.md), which declares the blocking edges it reads as a task graph, and [code-review](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/code-review.md), which it runs over the integration branch before closing out. [ask-matt](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/ask-matt.md) is the router over the whole set when you are not sure which flow you are in.
