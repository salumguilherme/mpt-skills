---
name: to-spec
description: "Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis. Use when the user asks for a spec of what was discussed, or another skill's step names it."
---

This skill takes the current conversation context and codebase understanding and produces a spec. Do NOT interview the user; just synthesize what you already know.

The issue tracker and triage label vocabulary should have been provided to you. If not, tell the user to run `/setup-matt-pocock-skills`.

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one. Then list the acceptance criteria you will write, and mark each one whose expected result the conversation did not settle.

Ask the user whether these seams match their expectations and, in the same message, for each marked value you may not choose yourself (the Acceptance Criteria rule says which). End your turn. This is the one turn in which you ask. Write nothing until they answer.

When "auto-grill" called this skill, the seams in its decision record are confirmed: state them and go on. A decision the record does not hold stops you before publishing: hand it back.

3. Write the spec using the template below, then publish it to the project issue tracker. Apply the `ready-for-agent` triage label - no need for additional triage.

<spec-template>

## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A LONG, numbered list of user stories. Each user story should be in the format of:

1. As an <actor>, I want a <feature>, so that <benefit>

<user-story-example>
1. As a mobile bank customer, I want to see balance on my accounts, so that I can make better informed decisions about my spending
</user-story-example>

This list of user stories should be extremely extensive and cover all aspects of the feature.

## Acceptance Criteria

A plain bulleted list, one criterion for each id `AC1`, `AC2`, and so on, so a criterion has one number: its id. Each names the user story it proves by number and is one concrete example: the inputs or starting state, the action, and the expected result.

- Expected results are literal values (the exact output, status, amount or text): tests take their expected values from the spec (these criteria, and any worked example or literal the spec gives), never from the code's output.
- An edge case that belongs to a criterion and needs no example of its own is listed under that criterion with its expected result, so a test for it has a value to take.
- Each criterion can be observed at the seams agreed in step 2.
- Every criterion carries a literal expected result before you publish. Where the conversation settled none:
  - A wording or other literal that only its test reads (undoing it is one string and its test): choose it, and list it under Further Notes as "chosen here" so the user can change it.
  - Anything else (the name of a route, field, column or event, an amount, who may do what): step 2 asked the user for it, so use their answer. When "auto-grill" called this skill, hand it back as a decision the record does not hold.

<acceptance-criteria-example>
AC1 (story 1): Given a customer whose "Everyday" account holds $120.50, when they open the accounts screen, then it lists "Everyday $120.50".
</acceptance-criteria-example>

## Implementation Decisions

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Testing Decisions

A list of testing decisions that were made. Include:

- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this spec.

## Further Notes

Any further notes about the feature.

</spec-template>
