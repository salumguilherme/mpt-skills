---
name: atdd
description: Acceptance-test-driven development. Use when the user wants the acceptance criteria of a spec or ticket turned into acceptance tests before any code is written, mentions "ATDD" or "acceptance tests", or the project's agent instructions (CLAUDE.md, AGENTS.md) ask for ATDD. It runs tld or tdd as its inner loop, so use it instead of either whenever acceptance criteria drive the build, and use tld or tdd on their own when there are none.
---

# Acceptance-Test-Driven Development

ATDD is an outer loop around an **inner skill**, `tld` or `tdd`. The **test author** turns each acceptance criterion into a test, and those tests are committed and seen failing before any code exists. Then the **builder**, always a different agent, writes the code that makes them pass. The inner skill still says what a good test is. This skill says which tests exist, who writes them and when.

## Before you start

- **Acceptance criteria**, each one concrete example with literal expected results: `AC1 (story 3): Given <inputs or starting state>, when <action>, then <expected result>.` If there are none, or one has no expected result, do not invent it: ask the user. A subagent with no user stops and reports it as an open question. A requirement that no criterion covers gets the same treatment: name it and ask, do not build it unasked.
- **Confirmed seams.** If the caller says the seams are confirmed, use them. If not, settle them with the user before any test is written, the way the inner skill's seams section describes.
- **The inner skill.** `tld` by default, `tdd` only when the user names it. The caller names it.

## The loop

1. Call the Skill tool with the inner skill. Tell it the seams are confirmed and which they are, and that this skill's rules on slices and seams replace its own, so it neither asks about seams again nor picks its own. Its rules on good tests, mocking and anti-patterns govern the acceptance tests too.
2. The test author writes one acceptance test for each criterion.
3. Run them. Each must fail for the right reason.
4. Commit the acceptance tests on their own, before any code.
5. The builder builds one criterion at a time, under the slice override below.
6. Done when every acceptance test passes and `git diff <that commit> -- <the test files>` prints nothing.

## Failing for the right reason

- **Right**: the failure arises where the test meets the missing behaviour at the confirmed seam. The seam's command, function or route does not exist yet, or returns the wrong result.
- **Wrong**: the harness is broken. A syntax error in the test, the test runner or a fixture failing, a path or import the test itself got wrong, a time-out in setup. Fix the test and run again.
- A test that passes before any code exists is also wrong, unless the behaviour already exists. Then say so, break that behaviour, see the test fail, and restore it.

## Rules for acceptance tests

- **One test for each criterion**, with only the assertions that criterion needs. Its name cites the criterion id (`AC1`), or a comment on the line above does, where the framework has no free-text names. Never write a second test for a behaviour an acceptance test already proves.
- **Only through confirmed seams**, at the highest one that can observe the criterion.
- **Expected values come only from the criteria**, worked examples or known-good literals in the spec. Copying the code's current output is the tautological anti-pattern. A golden file or snapshot is allowed only if written by hand from the spec before the code exists, or during a refactor of tests that already pass.
- **Markdown wording is not tested**, unless an acceptance criterion quotes that wording. Spec text that happens to appear in a file is not a requirement.

## Two agents

The test author and the builder are different agents. The test author starts with a fresh context window. The builder never changes, deletes, skips or weakens an acceptance test. If it thinks one is wrong, it stops and reports that as an open question.

- **One session.** The session that talks to the user settles the criteria and the seams. It starts a subagent with a fresh context window as the test author, giving it the criteria, the confirmed seams and the inner skill's name, and telling it to write no production code. The session builds only after that subagent's tests are committed and seen failing.
- **An orchestrator.** It starts a test author, then a builder, each with a fresh context window, and tells each which role it has. A reader told it is the test author does steps 1 to 4 and stops. A reader told it is the builder starts from the committed tests, at step 5.

## The slice override

This section wins over the inner skill wherever the two disagree.

- A slice is one acceptance criterion. It is done when that criterion's acceptance test passes, and that test is the slice's test.
- This replaces `tld`'s "Code, then its test, in the same slice" and `tdd`'s "Red before green" and "One seam, one test, one minimal implementation per cycle". No slice gets a new test of its own.
- An **inner test** is any other test written during the build. Write one only for behaviour the acceptance test can't reach cheaply: edge cases, combinations, error paths that are slow to set up from the top seam. Its name, or a comment on the line above, says the behaviour it covers and why the acceptance test can't reach it.
- Still applying to every test that is written: expected values decided before running, seen to fail once, no tests against internals.

For a worked example, see [acceptance.md](acceptance.md).
