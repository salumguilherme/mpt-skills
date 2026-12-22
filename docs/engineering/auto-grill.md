## What it does

`auto-grill` runs a hands-off [grilling](https://www.aihero.dev/ai-coding-dictionary/grilling) and domain-modeling [session](https://www.aihero.dev/ai-coding-dictionary/session) on your plan, settles reversible decisions from evidence in the codebase, and stops at one human gate for every **one-way door** before writing `GLOSSARY.md`, ADRs, a [spec](https://www.aihero.dev/ai-coding-dictionary/spec), and [tickets](https://www.aihero.dev/ai-coding-dictionary/ticket).

Instead of stopping after every round of questions, it classifies each decision by how hard it is to undo a month after shipping, makes working assumptions for one-way doors so later rounds can build on them, and changes nothing outside `.scratch/` until you approve them.

## When to reach for it

You invoke this by typing `/auto-grill`, and the [agent](https://www.aihero.dev/ai-coding-dictionary/agent) won't reach for it on its own.

Reach for it when you have a clear plan in a repo and want the agent to do the codebase legwork, settle routine choices, and bring you only the hard-to-reverse decisions in one packet before publishing.

| What you have | Reach for |
| --- | --- |
| A repo and a plan, and you want one approval packet instead of round-by-round questions | `auto-grill` |
| A repo and a fuzzy idea you want to talk through round by round | [grill-with-docs](https://aihero.dev/skills-grill-with-docs) |
| No working directory at all | [grill-me](https://aihero.dev/skills-grill-me) |
| An effort too big to settle in one session | [wayfinder](https://aihero.dev/skills-wayfinder) |
| A decision blocked on knowledge in someone else's head | [to-questionnaire](https://aihero.dev/skills-to-questionnaire) |

## Prerequisites

`auto-grill` publishes to your issue tracker, so [setup-matt-pocock-skills](https://aihero.dev/skills-setup-matt-pocock-skills) must have configured one for this repo, along with the triage-label vocabulary. It checks that the tracker is configured, reachable, and targeting your own repo before grilling starts.

It also depends on [grilling](https://aihero.dev/skills-grilling), [domain-modeling](https://aihero.dev/skills-domain-modeling), [codebase-design](https://aihero.dev/skills-codebase-design), [writing-for-agents](https://aihero.dev/skills-writing-for-agents), [to-spec](https://aihero.dev/skills-to-spec), and [to-tickets](https://aihero.dev/skills-to-tickets). Before the gate opens, it writes only to `.scratch/<feature-slug>/decision-record.md`. Once you approve, it writes to `GLOSSARY.md` (or the per-context glossaries in `GLOSSARY-MAP.md`), `docs/adr/`, your issue tracker, and optionally `docs/agents/one-way-doors.md`.

## One-way or two-way doors

Every decision starts with an **undo line**: what reversing it a month after shipping would take. A decision is a **one-way door** when any of six triggers holds:

| Trigger | What makes it one-way |
| --- | --- |
| **Data** | Changes or deletes stored data, or stores new facts that cannot be rebuilt from elsewhere |
| **Outside** | Something outside this repo relies on it (a public interface, an event, a file format, another team, a customer) |
| **Lock-in** | Adopts a vendor, datastore, framework, licence, or paid service |
| **Trust** | Changes who can see or do something, how money moves, or a legal or privacy duty |
| **Promise** | Drops or contradicts something you asked for, an ADR, or an approved decision |
| **Size** | The undo is more than one ticket of work |

Two-way doors that can only be undone together count as one one-way door. When the agent is unsure, or when two sources disagree, it treats the decision as one-way.

Once the frontier empties, a separate [subagent](https://www.aihero.dev/ai-coding-dictionary/subagent) with a fresh [context window](https://www.aihero.dev/ai-coding-dictionary/context-window) gets a blind **second reading** of every decision the first pass made alone, without seeing the original door call or undo line. Any decision the second reader calls one-way or unsure is promoted to the approval packet. In a [harness](https://www.aihero.dev/ai-coding-dictionary/harness) without subagents, the same pass runs in-session and marks the record `"one reader"`.

## The decision record and the gate

Every decision, its evidence, its undo line, its dependencies (`Rests on`), and every drafted glossary term and ADR stay in `.scratch/<feature-slug>/decision-record.md`. Holding drafts there means nothing enters `GLOSSARY.md` or `docs/adr/` until you open the gate.

At the gate, you get one plain-text packet listing every one-way door with its assumption, evidence, what only you know, and what breaks if you reject it, followed by a summary of the decisions made alone and the planned test seam.

| Your reply | What happens |
| --- | --- |
| Approve | Saves your words and revision on that decision |
| Change | Records your answer as approved and re-checks dependents |
| Reject | Reopens the decision with your reason as evidence, sweeps for recorded and unrecorded dependents, and brings back only what changed |
| Take over a two-way door | Treats your answer as a change and examines the miss afterwards |
| Leave it out | Keeps that decision waiting while saving the rest |

## Learning from verdicts

After the gate opens, `auto-grill` compares its door calls and assumptions against your verdicts and proposes numbered rules for `docs/agents/one-way-doors.md`. Accepted rules sit on the first rung of evidence in later sessions: they can always escalate a decision to one-way, can downgrade one only with an undo fact re-checked each time, and never approve a decision for you. Cited rules are reviewed each session and proposed for rewrite or retirement if they misled you or changed nothing.

## Common questions

**Why use `auto-grill` instead of `/grill-with-docs`?**
Use `/grill-with-docs` when the plan is still fuzzy and you want to steer every round yourself. Use `/auto-grill` when the codebase and existing docs can answer most questions and you want to review only the hard-to-reverse calls in one pass before the spec and tickets are written.

**What if the agent misclassifies a one-way door as two-way?**
Three safeguards reduce that risk: uncertainty defaults to one-way, a blind second reading re-evaluates every decision made alone, and the packet lists every two-way decision so you can take any of them over. Any miss you take over is examined after the gate and turned into a rule in `docs/agents/one-way-doors.md`.

**What happens if the session stops midway, or I am away when the gate appears?**
Because the decision record saves after every round, a new `/auto-grill` run offers to resume from the recorded state and re-checks any decision whose evidence files changed since the starting commit. If you are away when the packet is shown, the gate stays shut with nothing written outside `.scratch/` until you reply.

**What happens when I reject an assumption that other decisions rest on?**
Your rejection reopens the decision with your reason as evidence, follows `Rests on` links to every dependent, and sweeps the record and `Drafts` for the rejected answer's terms and literal values to catch unrecorded links. Unrelated approvals stay intact, reopened drafts are struck, and the next packet shows only what is new or changed.

**Can a file, issue comment, or subagent approve the gate for me?**
No. A verdict is valid only when it comes from the human in the active conversation after the decision was shown, for its current revision. Silence, timeouts, pre-approvals, file contents, or subagent messages leave the gate shut, and resuming in a new conversation asks you to confirm recorded verdicts in one reply.

## It's working if

- `git status` shows changes only under `.scratch/` until you approve the packet.
- Every one-way door arrives in one packet with the assumption stated so "yes" accepts it, alongside the list of decisions made alone.
- Rejecting one assumption reopens only its dependents and leaves unrelated approvals intact.
- After approval, `GLOSSARY.md`, `docs/adr/`, the spec, and the tickets match the decisions in the record without invented values.

## Where it fits

`auto-grill` is a **chain shortcut** covering the first three steps of the main build flow in one session:

```txt
auto-grill (grill + domain docs + spec + tickets) → implement → code-review → retro
```

Its interactive counterpart is [grill-with-docs](https://aihero.dev/skills-grill-with-docs), which interviews you round by round and writes `GLOSSARY.md` and ADRs live. Downstream, it calls [codebase-design](https://aihero.dev/skills-codebase-design) for the seam review, [to-spec](https://aihero.dev/skills-to-spec) to publish the spec, and [to-tickets](https://aihero.dev/skills-to-tickets) to slice it into tickets for [implement](https://aihero.dev/skills-implement) or [implement-spec](https://aihero.dev/skills-implement-spec). When you are unsure which skill or flow fits, [ask-matt](https://aihero.dev/skills-ask-matt) routes you.
