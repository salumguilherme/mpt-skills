## What it does

`auto-grill` takes a plan and runs the whole [grill-with-docs](https://aihero.dev/skills-grill-with-docs) interview on it, answering each question itself from your code, glossary, ADRs and history. Then it shows you the decisions that need a person and, once you have ruled on them, publishes a [spec](https://www.aihero.dev/ai-coding-dictionary/spec) and its [tickets](https://www.aihero.dev/ai-coding-dictionary/ticket).

It settles only what is cheap to undo. Everything else waits for you, however long that takes, and until you answer it changes nothing outside `.scratch/`.

## When to reach for it

You invoke this by typing `/auto-grill <plan>`, and the [agent](https://www.aihero.dev/ai-coding-dictionary/agent) won't reach for it on its own. The person who typed it is the person who approves.

| What you want | Reach for |
| --- | --- |
| To answer one packet of decisions instead of every round | `auto-grill` |
| To think the plan through yourself, question by question | [grill-with-docs](https://aihero.dev/skills-grill-with-docs) |
| To plan an effort too big for one [session](https://www.aihero.dev/ai-coding-dictionary/session) | [wayfinder](https://aihero.dev/skills-wayfinder) |

## Prerequisites

It publishes to your issue tracker, so run [setup-matt-pocock-skills](https://aihero.dev/skills-setup-matt-pocock-skills) first. It also calls [grilling](https://aihero.dev/skills-grilling), [domain-modeling](https://aihero.dev/skills-domain-modeling), [codebase-design](https://aihero.dev/skills-codebase-design), [writing-for-agents](https://aihero.dev/skills-writing-for-agents), [to-spec](https://aihero.dev/skills-to-spec) and [to-tickets](https://aihero.dev/skills-to-tickets), so install the whole set.

## One-way and two-way doors

Every decision is a **door**. You can walk back through a two-way door cheaply, so the agent settles it. You can't through a **one-way door**: stored data, anything read outside the repo, a vendor, access or money, a promise already made, or an undo bigger than one ticket. For those the agent makes a working assumption, carries on, and brings it to you. When it is unsure, it treats the door as one-way. A [sub-agent](https://www.aihero.dev/ai-coding-dictionary/subagent) that hasn't seen its calls reads the rest a second time.

## The gate

The session always stops at one packet, even when nothing in it is one-way. Reply by number:

| Reply | What happens |
| --- | --- |
| `approve D2`, or `approve all` | The assumption stands |
| `change D7: <your answer>` | Your answer replaces it, and whatever rested on it is checked again |
| `reject D7: <why>` | The question is grilled again with your reason, and comes back to you |
| Nothing | It keeps waiting |

The packet also lists what was decided without you, and you can take any of it over.

## The decision record

Everything lives in `.scratch/<feature>/decision-record.md`: each question, answer, its evidence, what it rests on and your verdict. Glossary terms and ADRs are drafted there and reach the repo only after you approve. If a session stops midway, run `/auto-grill` again on the same plan to resume it.

After the gate it suggests improvements to how it calls doors. Those you accept go to `docs/agents/one-way-doors.md` in your repo, and later sessions follow them.

## Common questions

**Isn't an agent answering its own grilling exactly what `grilling` forbids?**
Yes, everywhere else. What comes out of the rounds is the agent's opinion, which is why the decisions that are expensive to reverse wait for yours. If the questions themselves are what you need, use [grill-with-docs](https://aihero.dev/skills-grill-with-docs).

**Can I approve everything up front?**
No. An approval counts only for a decision you have been shown.

**Can the gate be bypassed?**
It is an instruction, not a lock, so check the packet and the published spec as you would any agent's work.

## It's working if

- Before you reply, `git status` shows changes only under `.scratch/`.
- The packet gives evidence for each assumption and says what is redone if you say no.
- It doesn't ask you about names, file layout or anything the code already answers.
- The spec holds every decision in the record, with the same values.

## Where it fits

`auto-grill` is a hands-off **chain step** that stands in for the first three of the main flow:

```txt
auto-grill (grill, spec, tickets) → implement → code-review → retro
```

Its closest neighbour is [grill-with-docs](https://aihero.dev/skills-grill-with-docs), the same interview with you in it. When you're unsure which fits, [ask-matt](https://aihero.dev/skills-ask-matt) routes you.
