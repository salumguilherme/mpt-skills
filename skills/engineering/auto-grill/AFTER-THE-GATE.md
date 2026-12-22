# After the gate

Read this file only once the gate is open (`State: approved`).

If any step below uncovers a one-way door not settled in the decision record, stop before the next publish and return to the gate. Correct any repo files already written from `Drafts`, restoring a `Before` text only where the file still matches what this skill wrote; otherwise show the conflict to the human.

## 7. Write held drafts

Write the `Drafts` list from the decision record to `GLOSSARY.md` (or the per-context glossaries named in `GLOSSARY-MAP.md`) and `docs/adr/` (using sequential numbering and applying additions and deletions). Open each written or edited file to confirm the changes are on disk.

## 8. Look back

Call the Skill tool with `"writing-for-agents"`. Then set what you decided beside what the human did:

- **Changed or rejected**: which rung held the evidence you missed? If none did, what sign would tell you next time that only a person knows?
- **Taken over from the decisions you made alone**: which line of the door test should have caught it?
- **Approved as it was**: would they rather not have been asked? What cheaper check would have shown it was two-way?
- **The two readings differed**: which was right?
- **Each rule you cited**: did following it match the human's verdict, go against it, or change nothing?

Review each rule cited this session:

- Followed, and the human agreed: keep.
- Followed, and the human overruled the result: propose a rewrite or retirement, citing the decision.
- Matched, but changed nothing: propose retiring it as a no-op.
- Evidence path no longer exists: propose retirement.
- A lesson that overlaps an existing rule rewrites that rule.

Retiring a rule needs the human's yes, just as adding one does.

Turn each lesson into one improvement: a new rule, a rewrite of a rule, or the retirement of a rule. A rule has a **Sign** you can recognise, what to **Do**, **Why**, a case to **Leave alone**, and the decision it came **From**. A preference about this one feature is not a rule. A lesson you can't trace to a decision in this record is not an improvement. "None" is a good result.

Say plainly when an improvement means asking less: "I would stop asking you about X." Present them numbered, then carry on with the next step. Write to `docs/agents/one-way-doors.md` only what the human accepts, in the wording they accept. A rule sharpens how you read a door and where you look. It never approves a decision.

Wider changes to the environment stay with `/retro`; suggest it in the final report if any surfaced.

## 9. Seam review

Call the Skill tool with `"codebase-design"`. Review the planned test seams from the decision record: prefer an existing seam, pick the highest, use as few as possible (ideally one), and check that every acceptance criterion can be observed there.

Any seam choice that is a one-way door returns to the gate before publishing.

## 10. Publish the spec

Set `State: publishing` and save the decision record. Before creating anything on the tracker, compare the tracker against `Published` in the decision record; reuse exact matches and ask the human about anything ambiguous so nothing is created twice.

Call the Skill tool with `"to-spec"` under this standing instruction: `"auto-grill"` called it, and the seams in its decision record are confirmed.

Check the published spec against the decision record: every decision present, literal values unchanged. Record the spec link under `Published`.

## 11. Publish the tickets

Before creating anything, compare the tracker against `Published` in the decision record to avoid duplicates on resume.

Call the Skill tool with `"to-tickets"` under this standing instruction: `"auto-grill"` called it. Answer the three quiz questions yourself from the code and the spec, check `"what can I demo when this ticket is done?"` for every ticket, and confirm every spec acceptance criterion sits in exactly one ticket. Revise until each check passes, then publish, adding each ticket link to `Published` as it is created.

## 12. Close and report

Set `State: closed` and save the decision record. Report:

- Links to the published spec and tickets (noting that the spec carries `ready-for-agent` if polling agents watch the tracker)
- A summary of the decisions made alone
- Any unanswered look-back improvements from step 8, repeated so the human can accept or reject them for `docs/agents/one-way-doors.md`
- The decision record path (noting if the working copy is disposable)
- A suggestion to run `/retro` if wider environment improvements surfaced
