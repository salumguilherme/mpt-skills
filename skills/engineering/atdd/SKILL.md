---
name: atdd
description: "Acceptance-test-driven development. Use when the user asks for ATDD, or for the acceptance criteria of a spec or ticket to be turned into acceptance tests before any code is written, or the project's agent instructions (CLAUDE.md, AGENTS.md) ask for ATDD. It always runs tdd as its inner loop. Acceptance criteria alone do not trigger ATDD. For tests covering existing code, use tld."
---

# Acceptance-Test-Driven Development

ATDD is an outer loop around `tdd`. The **test author** turns each acceptance criterion into a test, and those tests are committed and seen failing before any code exists. Then the **builder**, always a different agent, writes the code that makes them pass. The **caller** is the session or orchestrator that starts them. `tdd` says what a good test is. This skill says which tests exist, who writes them and when.

A subagent told it is the test author or the builder skips the caller's part, follows its own and starts no one. Every section after the builder's applies to both roles. Where a part says to ask the user, a subagent has no user: it stops and reports an open question.

## The caller

1. Settle the **acceptance criteria**, each one concrete example with literal expected results: `AC1 (story 3): Given <inputs or starting state>, when <action>, then <expected result>.` If there are none, or one has no expected result, do not invent it: ask the user. A requirement that no criterion covers gets the same treatment: name it and ask, do not build it unasked.
2. Confirm the **seams**. Where they are not yet confirmed, call the Skill tool with "tdd" and settle them with the user as its seams section describes, before any test is written. A criterion that cannot be observed at any confirmed seam stops the run: ask the user.
3. Start the test author with a fresh context window. Give it its role, the criteria and the confirmed seams.
4. Take the test author's open questions to the user. If you have not loaded `tdd` yet, call the Skill tool with "tdd" for its independent review rules. Follow them here. For the committed reds, spawn the named `tdd-test-reviewer` agent in a fresh independent context when available. Only if the named agent is unavailable, start a fresh independent subagent and tell it to call the Skill tool with "tdd-test-reviewer". Require a read-only report from either route. Never switch routes after a verdict or execution failure. Return changes to the author. Only after clearance start the builder with a fresh context window, its role, confirmed seams and the approved commit id.
5. In one session the caller can build from the reviewed tests itself. An orchestrator starts both roles and tells each its role.
6. Before completion, use the same independent review for any inner or fix tests. The caller owns both reviews and follows `tdd` for retries, escalation and reuse. Under `implement-spec` the orchestrator owns them.

## Running tdd under atdd

The test author and the builder each call the Skill tool with "tdd" first, and read it under this standing instruction: the seams are confirmed, so it does not ask about seams or pick others, and the slice override below replaces its slice rules. Its rules on good tests, mocking and anti-patterns govern the acceptance tests too.

## The test author

1. Call the Skill tool with "tdd", as above.
2. Write one acceptance test for each criterion, and no production code. A criterion with no expected result, or one that can't be observed at a confirmed seam, gets no test: report it as an open question.
3. Run them. Each must fail for the right reason.
4. Commit the acceptance tests on their own, before any new implementation work.
5. Report the commit, the test files, why each test fails and any open question. Stop. If the caller returns findings, correct only the requested tests, repeat the red checks and commit the revision for review.

For a late addition or correction, limit step 2 to the requested tests. For step 3 apply the slice override’s red rule to each new or changed test. Run it against the intact implementation first. If it passes, break the relevant behaviour temporarily in a disposable isolated copy of the exact revision including the test edits. Capture the failure at the seam, restore the implementation and verify the test passes again. Keep the working branch untouched by the experiment. If isolation is unavailable, stop and report the missing evidence. Commit only the test revision and report the red evidence. Carry forward evidence and approval for unchanged tests.

## The builder

1. Call the Skill tool with "tdd", as above.
2. Confirm the test author's commit is on your branch.
3. Keep inner tests in separate files outside all protected acceptance test files. Build one criterion at a time from the committed tests, under the slice override below, and commit your own work.
4. Report inner test files, red evidence and the implementation diff to the caller. Your build is ready for review when every acceptance test passes and `git diff <the test author's commit> -- <the test files>` prints nothing. Never change, delete, skip or weaken an acceptance test: if one looks wrong, stop and report an open question.

## Failing for the right reason

- **Right**: the failure arises where the test meets the missing behaviour at the confirmed seam. The seam's command, function or route does not exist yet, or returns the wrong result.
- **Wrong**: the harness is broken. A syntax error in the test, the test runner or a fixture failing, a path or import the test itself got wrong, a time-out in setup. Fix the test and run again.
- A test that passes before any code exists is also wrong, unless the behaviour already exists. Then say so, break that behaviour, see the test fail, and restore it.

## Rules for acceptance tests

- **One test for each criterion**, with only the assertions that criterion needs. Its name begins with the criterion id (`AC1: ...`), or a comment on the line above begins with it where the framework has no free-text names. An inner test never begins with a criterion id, though its reason may mention one. Never write a second test for a behaviour an acceptance test already proves.
- **Only through confirmed seams**, at the highest one that can observe the criterion.
- **Expected values come only from the criteria**, worked examples or known-good literals in the spec. Copying the code's current output is the tautological anti-pattern. A golden file or snapshot is allowed only if written by hand from the spec before the code exists, or during a refactor of tests that already pass.
- **Markdown wording is not tested**, unless an acceptance criterion quotes that wording. Spec text that happens to appear in a file is not a requirement.

## The slice override

Keep `tdd`'s red-before-green rule. Only the acceptance tests are written in advance as a group.

- A slice is one acceptance criterion. It is done when that criterion's acceptance test passes, and that test is the slice's test.
- The test author's failing run supplies the red step for each criterion. The builder makes one criterion pass at a time.
- An **inner test** is any other test written during the build. Write one only for behaviour the acceptance test can't reach cheaply: edge cases, combinations, error paths that are slow to set up from the top seam. Its name, or a comment on the line above, says the behaviour it covers and why the acceptance test can't reach it. Write one inner test, see it fail for the missing behaviour, then write only enough code to pass it. It runs only at confirmed seams: when it needs a lower seam that is not confirmed, ask the user, do not choose one.
- Still applying to every test that is written: expected values decided before running, no tests against internals, and seen to fail once. An acceptance test added or changed after the code exists is seen to fail by breaking the behaviour and restoring it.
- Also applying: the minimal implementation, with no speculative features. Build what the criterion in hand and its listed edge cases need.

For a worked example, see [acceptance.md](acceptance.md).
