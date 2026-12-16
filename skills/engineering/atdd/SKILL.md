---
name: atdd
description: "Acceptance-test-driven development. Use when the user asks for ATDD, or for the acceptance criteria of a spec or ticket to be turned into acceptance tests before any code is written, or the project's agent instructions (CLAUDE.md, AGENTS.md) ask for ATDD. It runs tld or tdd as its inner loop, so use it instead of either when one of those asks applies. A spec or ticket that only carries acceptance criteria is not such an ask, and neither is adding tests to code that already exists: use tld or tdd for those."
---

# Acceptance-Test-Driven Development

ATDD is an outer loop around an **inner skill**, `tld` or `tdd`. The **test author** turns each acceptance criterion into a test, and those tests are committed and seen failing before any code exists. Then the **builder**, always a different agent, writes the code that makes them pass. The **caller** is the session or orchestrator that starts them. The inner skill still says what a good test is. This skill says which tests exist, who writes them and when.

A subagent told it is the test author or the builder skips the caller's part, follows its own and starts no one. Every section after the builder's applies to both roles. Where a part says to ask the user, a subagent has no user: it stops and reports an open question.

## The caller

1. Settle the **acceptance criteria**, each one concrete example with literal expected results: `AC1 (story 3): Given <inputs or starting state>, when <action>, then <expected result>.` If there are none, or one has no expected result, do not invent it: ask the user. A requirement that no criterion covers gets the same treatment: name it and ask, do not build it unasked.
2. Settle the **inner skill**: `tld` by default, `tdd` only when the user names it.
3. Confirm the **seams**. Where they are not yet confirmed, call the Skill tool with the inner skill and settle them with the user as its seams section describes, before any test is written. A criterion that cannot be observed at any confirmed seam stops the run: ask the user.
4. Start the test author with a fresh context window. Give it its role, the criteria, the inner skill and the seams, said to be confirmed.
5. Take the test author's open questions to the user. Then start the builder with a fresh context window: its role, the inner skill, the confirmed seams and the test author's commit id.
6. One session: the session is the caller and starts only the test author, then is the builder itself, from the committed tests. An orchestrator starts both and tells each its role.

## The inner skill, under atdd

The test author and the builder each call the Skill tool with the inner skill first, and read it under this standing instruction: the seams are confirmed, so it does not ask about seams or pick others, and the slice override below replaces its slice rules. Its rules on good tests, mocking and anti-patterns govern the acceptance tests too.

## The test author

1. Call the Skill tool with the inner skill, as above.
2. Write one acceptance test for each criterion, and no production code. A criterion with no expected result, or one that can't be observed at a confirmed seam, gets no test: report it as an open question.
3. Run them. Each must fail for the right reason.
4. Commit the acceptance tests on their own, before any code.
5. Report the commit, the test files, why each test fails and any open question. Stop.

## The builder

1. Call the Skill tool with the inner skill, as above.
2. Confirm the test author's commit is on your branch.
3. Build one criterion at a time from the committed tests, under the slice override below, and commit your own work.
4. Done when every acceptance test passes and `git diff <the test author's commit> -- <the test files>` prints nothing. Never change, delete, skip or weaken an acceptance test: if one looks wrong, stop and report an open question.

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

This section wins over the inner skill wherever the two disagree. It replaces the inner skill's rules on which slices get a test, not its order for a test that is written.

- A slice is one acceptance criterion. It is done when that criterion's acceptance test passes, and that test is the slice's test.
- This replaces `tld`'s "Code, then its test, in the same slice" and `tdd`'s "Red before green" and "One seam, one test, one minimal implementation per cycle".
- The inner skill's **horizontal slicing** anti-pattern is not broken here. The acceptance tests for the criteria in hand are written together before any code, because their content comes from criteria already agreed, not from imagined behaviour. The build still goes one criterion at a time, and inner tests are never written in a batch.
- An **inner test** is any other test written during the build. Write one only for behaviour the acceptance test can't reach cheaply: edge cases, combinations, error paths that are slow to set up from the top seam. Its name, or a comment on the line above, says the behaviour it covers and why the acceptance test can't reach it. It keeps the inner skill's own order: after its code under `tld`, before it under `tdd`. It runs only at confirmed seams: when it needs a lower seam that is not confirmed, ask the user, do not choose one.
- Still applying to every test that is written: expected values decided before running, no tests against internals, and seen to fail once. The failing run before any code is the acceptance test's "seen to fail once", so the builder does not break and restore the code for it again. An acceptance test added or changed after the code exists is seen to fail by breaking the behaviour and restoring it.
- Also applying: the minimal implementation, with no speculative features. Build what the criterion in hand and its listed edge cases need.

For a worked example, see [acceptance.md](acceptance.md).
