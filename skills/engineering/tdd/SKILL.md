---
name: tdd
description: Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests.
---

# Test-Driven Development

TDD is the red → green loop. This skill is the reference that makes that loop produce tests worth keeping: what a good test is, where tests go, the anti-patterns, and the rules of the loop. Every section applies on every cycle: consult them before and during the loop, not after. When "atdd" called this skill, atdd's slice rules replace the ones here, and where atdd says the seams are confirmed, do not ask about seams again or pick others; when the user wants acceptance tests written from acceptance criteria before any code and atdd is not already running, call the Skill tool with "atdd" instead.

When exploring the codebase, read `GLOSSARY.md` (if it exists) so test names and interface vocabulary match the project's domain language, and respect ADRs in the area you're touching.

## What a good test is

Tests verify behavior through public interfaces, not implementation details. Code can change entirely; tests shouldn't. A good test reads like a specification: "user can checkout with valid cart" tells you exactly what capability exists, and it survives refactors because it doesn't care about internal structure.

See [tests.md](tests.md) for examples and [mocking.md](mocking.md) for mocking guidelines.

## Seams: where tests go

A **seam** is the public boundary you test at: the interface where you observe behavior without reaching inside. Tests live at seams, never against internals.

**Test only at pre-agreed seams.** Before writing any test, write down the seams under test and confirm them with the user. No test is written at an unconfirmed seam. You can't test everything, so agreeing the seams up front is how testing effort lands on the critical paths and complex logic instead of every edge case.

Ask: "What's the public interface, and which seams should we test?" Give each proposed seam a one-line note on what it catches and what it misses.

When the shape of that interface is itself in question (how deep the module is, where the seam belongs, what the interface should expose), call the Skill tool with "codebase-design" for the vocabulary. It is the shared source of the module, interface, depth, seam, adapter, leverage and locality terms, and it is a reference to consult, not a session to run.

## Anti-patterns

- **Implementation-coupled**: mocks internal collaborators, tests private methods, or verifies through a side channel (querying the database instead of using the interface). The tell: the test breaks when you refactor but behavior hasn't changed.
- **Tautological**: the assertion recomputes the expected value the way the code does (`expect(add(a, b)).toBe(a + b)`, a snapshot derived by hand the same way, a constant asserted equal to itself), so it passes by construction and can never disagree with the code. Expected values must come from an independent source of truth: a known-good literal, a worked example, the spec.
- **Mock drift**: a boundary mock returns, raises or writes something the real dependency never would, so the test passes against behaviour that doesn't exist. Take the mock's behaviour from an independent source of truth too: a recorded response, the dependency's docs or types, a contract test.
- **Horizontal slicing**: writing all tests first, then all implementation. Bulk tests verify _imagined_ behavior: you test the _shape_ of things rather than user-facing behavior, the tests go insensitive to real changes, and you commit to test structure before understanding the implementation. Work in **vertical slices** instead: one test → one implementation → repeat, each test a **tracer bullet** that responds to what the last cycle taught you.

## Rules of the loop

- **Red before green.** Write the failing test first, then only enough code to pass it. Don't anticipate future tests or add speculative features.
- **One slice at a time.** One seam, one test, one minimal implementation per cycle.
- **Refactoring is not part of the loop.** It belongs to the review stage (see the `code-review` skill), not the red → green implementation cycle.

## Independent test review

The outermost build caller owns review. For standalone `tdd` that is the current session. Under `atdd` the caller owns both reviews. Under `implement-spec` the orchestrator owns every ticket and fix. A delegated author or builder reports evidence to its caller and starts no reviewer. A reference lookup alone starts no review.

- Review committed acceptance reds after the author reports and before the builder starts. Review any corrected acceptance tests before resuming the builder.
- Review all new or changed TDD tests, including inner and regression tests, after the build and before merging or declaring standalone work complete. Include tests from later fixes. Keep acceptance tests at their approved baseline.
- Record the reviewed test revision, scope, evidence and verdict. Reuse approval for the same tests and requirements. Review only changed or newly added tests when a revision changes. Skip empty sets and test-last work.

For each review start a fresh independent subagent with a fresh context window. Spawn the named `tdd-test-reviewer` agent in a fresh independent context when available. Only if the named agent is unavailable, start a fresh independent subagent and tell it to call the Skill tool with "tdd-test-reviewer". Give it pointers to the requirements, seams, worktree, exact test revision, files and diffs, red evidence, implementation if present and project tolerances. Require a read-only report from either route. Never switch routes after a verdict or execution failure. If independent review is unavailable or the report is invalid, hold the work and ask the user for a decision. Never count self-review as approval.

Only `APPROVE` clears the review. For `REQUEST_CHANGES` or `BLOCK`, send findings to the test author for acceptance tests and the implementer for other tests. Resolve open decisions with the user. Require fresh evidence and a fresh reviewer after corrections. After three non-approvals on the same branch or standalone build, stop and give the user the findings to decide. Record any explicit user decision separately from reviewer approval.
