# Record and packet formats

## Decision record

Saved at `.scratch/<feature-slug>/decision-record.md` after every round and state change.

`r` is the revision. It rises whenever the answer, or anything it rests on, changes. A verdict counts only for the revision it names, so an approval never carries over to a decision that has moved. Two-way doors carry the same fields without `Verdict`. In a harness without subagents, mark `"one reader"` in the record and packet.

```md
# Decision record: <plan title>
State: grilling | awaiting approval | approved | publishing | closed
Started: <dd/mm/yyyy> at commit <sha>
Plan: <the user's words>
Published: <spec link>, <ticket links, added as each is created>

## D7 r1: <question>
Door: one-way (Outside: the warehouse partner reads this event)
Readings: first two-way, second one-way          (only when they differ)
Answer: <the answer or working assumption>
Evidence: <paths, ADRs, links>. Rule: L1
Undo: <what reversing it a month after shipping would take>
Only you know: <gap, if any>
Rests on: D2 r1, D4 r2
Verdict: waiting | approved r1 | changed | rejected, <dd/mm/yyyy>, "<the human's words>"

## Drafts
- add, GLOSSARY.md, **Line cancellation**: <definition> (from D7)
- add, ADR "<title>": <text> (from D7)
- delete, docs/adr/0003-<slug>.md (from D7). Before: <its text>
```

## Approval packet

Shown in plain chat text (never a native question widget). Doors that most others rest on come first, and each question is worded so "yes" accepts the assumption. Mark any decision a rule made two-way (for example, `(two-way by L3)`).

```text
2 decisions need you. 12 were made without you (listed below).

❓ **D7** - **Should a part-cancelled order send the existing `OrderCancelled` event?**
   One-way because: the warehouse partner reads it (Outside)
   I assumed: yes, with a new `lines` field. Evidence: src/events/order.ts
   The two readings differed: one saw an added field, the other an outside reader
   Other option: a new event. Cost: the partner must subscribe to it
   Only you know: what the partner does with the event today
   If you say no: D9 and the glossary term "Cancellation" are redone
➡️ Yes, reuse the event.

❓ **D2** ...

Made without you: D1 reuse RefundCalculator (undo: one file); D5 ... (two-way by L3); ...
Planned test seam: the existing order HTTP interface.

Reply by number: "approve D2", "change D7: use a new event", "reject D7: <why>".
Name any decision I made to take it over. "Approve all" covers the decisions above.
Once all are approved I publish the spec and tickets to <tracker>.
```

| Reply | Meaning | What happens |
| --- | --- | --- |
| Approve | The assumption stands | Verdict saved for that revision |
| Change | The human supplies the answer | Saved as approved in their words; dependents re-checked |
| Reject | Wrong, no replacement given | Question reopens with the reason as evidence; the new assumption needs its own approval |
| Take over a decision made alone | It was a one-way door, or they want another answer | Treated as a change, and examined in the look back |
| Nothing about it | No verdict | It keeps waiting. The others are saved. |

## One-way door rule

Saved in `docs/agents/one-way-doors.md` in the user's repo only when accepted by the human.

```md
## L1: Reusing something outsiders read
Sign: the decision reuses an event, file format or interface that something outside this repo reads.
Do: call it one-way (Outside). Assume a new one, not a changed meaning. Put "what each reader does with the old one today" under Only you know.
Why: readers act on the old meaning and can't be edited from here.
Leave alone: events and formats with no reader outside this repo.
From: D7, partial cancellation, 14/01/2027
```

A rule may always send a decision up to one-way. It may bring one down to two-way only by stating the undo fact it relies on, which is re-checked each time. A rule never approves a decision.
