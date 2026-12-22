# Record, packet and rule formats

## Decision record

`.scratch/<feature-slug>/decision-record.md`, the same directory a local tracker uses for the feature's spec.

```md
# Decision record: <plan title>
State: grilling | awaiting approval | approved | publishing | closed
Started: <dd/mm/yyyy> at commit <sha>
Plan: <the user's words>
Published: <spec link>, <ticket links, added as each is created>

## D<n> r<revision>: <question>
Door: one-way (<test line>: <why>)
Readings: first <call>, second <call>          (only when they differ)
Answer: <the answer or working assumption>
Evidence: <paths, ADRs, links>. Rule: <id, when one shaped it>
Undo: <what reversing it a month after shipping would take>
Only you know: <gap, if any>
Rests on: <D<n> r<revision>, ...>
Verdict: waiting | approved r<revision> | changed r<revision> | rejected r<revision>, <dd/mm/yyyy>, "<the human's words>"

## Drafts
- add, GLOSSARY.md, **<Term>**: <definition> (from D<n>)
- add, ADR "<title>": <text> (from D<n>)
- delete, <ADR path> (from D<n>). Before: <its text>

## Packet
<the packet last shown, word for word>

## After the gate
- Drafts: <files written, or "none">
- Look back: <improvements proposed, or "none">
- Seams: <the seam confirmed, and the testing docs read>
- Spec: <decisions checked against it, as "D1 to D<n>">
- Tickets: <count>
- Report: <done>
```

- Every one-way door carries a `Verdict` line from the start, at `waiting`. A two-way door has the same fields without it.
- `After the gate` is added when the gate opens. Each line stays empty until its step is done.
- The revision goes up when the answer, or anything it rests on, changes. A verdict counts only for the revision it names.

## Packet

Plain chat text. Put first the doors that most others rest on, and word each question so "yes" accepts your assumption.

```
<n> decisions need you. <m> were made without you (listed below).

❓ **D<n>** - **<question>**
   One-way because: <why> (<test line>)
   I assumed: <answer>. Evidence: <paths, links>
   The two readings differed: <what each saw>
   Other option: <option>. Cost: <cost>
   Only you know: <gap>
   If you say no: <decisions and drafts redone>
➡️ Yes, <the assumption>.

❓ **D<n>** ...

Made without you: D<n> <answer> (undo: <size>); D<n> ... (two-way by <rule id>); ...
Planned test seam: <seam>.

Reply by number: "approve D<n>", "change D<n>: <your answer>", "reject D<n>: <why>".
Name any decision I made to take it over. "Approve all" covers the decisions above.
Once all are approved I publish the spec and tickets to <tracker>.
```

- Leave out a line that has nothing to say.
- Mark every decision a rule made two-way.
- Add "one reader" to the first line when one reader did both readings.

## Replies

| Reply | Meaning | What happens |
| --- | --- | --- |
| Approve | The assumption stands | Save the verdict for that revision |
| Change | The human supplies the answer | Save it as approved in their words. Anything you add beyond their words is a new decision |
| Reject | Wrong, no replacement given | Reopen the question with the reason as evidence. The new assumption needs its own approval |
| Take over a decision made alone | It was a one-way door, or they want another answer | Treat it as a change, and examine it in the look back |
| Nothing about it | No verdict | It keeps waiting. Save the others |

## Rule

One entry in `docs/agents/one-way-doors.md`, numbered `L1`, `L2` and so on.

```md
## L<n>: <short title>
Sign: <what you can recognise in a decision>
Do: <the door call, the assumption to make, what to put under Only you know>
Why: <reason>
Leave alone: <the case it does not cover>
From: D<n>, <feature>, <dd/mm/yyyy>
```
