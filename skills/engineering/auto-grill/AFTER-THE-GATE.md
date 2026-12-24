# After the gate

A record that was at `State: publishing`, or holds anything under `Published`, starts at [Resuming a stopped publish](#resuming-a-stopped-publish). Otherwise set `State: approved`, add the `After the gate` list to the record ([RECORD-FORMAT.md](RECORD-FORMAT.md)) and work through these in order. Fill in each line of the list as its step finishes. A step whose line is empty has not happened, and the next one waits for it.

## 1. Write the drafts

Write each entry in `Drafts` to `GLOSSARY.md` and `docs/adr/`, or to the context's own copies where the repo has several. Then open each file to confirm it.

## 2. Look back

Call the Skill tool with "writing-for-agents". Then set what you decided beside what the human did:

- **Changed or rejected**: which rung held the evidence you missed? If none did, what sign would tell you next time that only a person knows?
- **Taken over from the decisions you made alone**: which line of the door test should have caught it?
- **Approved as it was**: would they rather not have been asked? What cheaper check would have shown it was two-way?
- **The two readings differed**: which was right?
- **Each rule you cited**: did following it match the human's verdict, go against it, or change nothing?

Turn each lesson into one improvement: a new rule, a rewrite of a rule, or the retirement of a rule. A rule has a **Sign** you can recognise, what to **Do**, **Why**, a case to **Leave alone**, and the decision it came **From** ([template](RECORD-FORMAT.md#rule)). A preference about this one feature is not a rule. A lesson you can't trace to a decision in this record is not an improvement. "None" is a good result.

For the rules already in the file:

- A cited rule you followed and the human agreed with stays. One they overruled: propose a rewrite or its retirement, citing the decision. One that matched but changed nothing: propose retiring it as a no-op.
- A rule whose evidence path no longer exists: propose retiring it.
- A lesson that overlaps a rule rewrites that rule.

Say plainly when an improvement means asking less: "I would stop asking you about X." Present them numbered, or say "none", then carry on with the next step in the same turn. Write to `docs/agents/one-way-doors.md` only what the human accepts, retirements included, in the wording they accept. The file is theirs to edit, and this skill reads it itself, so `AGENTS.md` needs no pointer to it.

## 3. Review the seams

Call the Skill tool with "codebase-design", and read whatever the repo says about testing (its docs, agent instructions and test configuration). Prefer an existing seam, take the highest, use as few as possible, and check that every acceptance criterion can be observed there. Record the result in the seam decision. A seam that is a one-way door is [a new door](#a-new-door-or-decision).

## 4. Publish the spec

The look back and seams lines are filled in before this step starts. Set `State: publishing`. Call the Skill tool with "to-spec". Then go through the record one decision at a time and find each in the spec, with every path, name, format and number unchanged. Correct any difference, and add the spec link to `Published`.

## 5. Publish the tickets

Call the Skill tool with "to-tickets". As well as its own questions, each ticket in the breakdown must answer "what can I demo when this ticket is done?", and every acceptance criterion must sit in exactly one ticket. Add each ticket link to `Published` as you create it.

## 6. Report

Report the links, the decisions made alone and any improvement still unanswered. Where the session showed a wider problem with the environment than door reasoning, suggest `/retro`. Set `State: closed`. End the report with the following line, substituting the published spec’s actual path or link. Then stop without running the command.

> In a new session, run `/implement-spec <spec path or link>`.

## A new door or decision

A decision the record does not hold, including one that `to-spec` or `to-tickets` hands back, gets its own entry, an answer and a door call. A two-way door gets a second reading, then carry on.

A one-way door, new or newly recognised, stops the run before the next publish and returns to [the gate](SKILL.md#the-gate). After the verdict, correct the files already written from `Drafts`. Restore a `Before` text only where the file still matches what you wrote; otherwise show the human the conflict. Then carry on from the step you stopped at.

## Resuming a stopped publish

Before creating anything, compare the tracker with `Published`. Reuse exact matches and ask the human about anything ambiguous, so that nothing is created twice. Then carry on from the first step still unfinished.
