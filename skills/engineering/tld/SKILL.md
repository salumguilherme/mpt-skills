---
name: tld
description: Test-last development. Use when the user wants to build features or fix bugs code-first and cover each slice with a test straight after, mentions "test-last", "TLD" or "tests after", wants tests for code that was just written, or the project's agent instructions (CLAUDE.md, AGENTS.md) say to avoid TDD.
---

# Test-Last Development

TLD is the implement → test loop: build one slice, then prove it with a test at an agreed seam before the next slice starts. This skill is the reference that makes that loop produce tests worth keeping: what a good test is, where tests go, the anti-patterns, and the rules of the loop. Every section applies on every cycle: consult them before and during the loop, not after. When the user wants the failing test written first, call the Skill tool with "tdd" instead. When "atdd" called this skill, atdd's slice rules replace the ones here, and where atdd says the seams are confirmed, do not ask about seams again or pick others; when the user wants acceptance tests written from acceptance criteria before any code and atdd is not already running, call the Skill tool with "atdd" instead.

When exploring the codebase, read `GLOSSARY.md` (if it exists) so test names and interface vocabulary match the project's domain language, and respect ADRs in the area you're touching.

## What a good test is

Tests verify behavior through public interfaces, not implementation details. Code can change entirely; tests shouldn't. A good test reads like a specification: "user can checkout with valid cart" tells you exactly what capability exists, and it survives refactors because it doesn't care about internal structure.

See [tests.md](tests.md) for examples and [mocking.md](mocking.md) for mocking guidelines.

## Seams: where tests go

A **seam** is the public boundary you test at: the interface where you observe behavior without reaching inside. Tests live at seams, never against internals.

**Test only at pre-agreed seams.** Before any code for the slice is written, write down the seams under test and confirm them with the user. No test is written at an unconfirmed seam. Code written without a seam in mind tends to come out with no boundary to test at, and the test then reaches inside. You can't test everything, so agreeing the seams up front is how testing effort lands on the critical paths and complex logic instead of every edge case.

Ask: "What's the public interface, and which seams should we test?" Give each proposed seam a one-line note on what it catches and what it misses.

When the shape of that interface is itself in question (how deep the module is, where the seam belongs, what the interface should expose), call the Skill tool with "codebase-design" for the vocabulary. It is the shared source of the module, interface, depth, seam, adapter, leverage and locality terms, and it is a reference to consult, not a session to run.

## Anti-patterns

- **Implementation-coupled**: mocks internal collaborators, tests private methods, or verifies through a side channel (querying the database instead of using the interface). The tell: the test breaks when you refactor but behavior hasn't changed.
- **Tautological**: the assertion recomputes the expected value the way the code does (`expect(add(a, b)).toBe(a + b)`, a snapshot derived by hand the same way, a constant asserted equal to itself), so it passes by construction and can never disagree with the code. The test-last form of it is pasting what the code currently returns as the expected value, which records the code's behaviour instead of checking it. Expected values must come from an independent source of truth: a known-good literal, a worked example, the spec.
- **Mock drift**: a boundary mock returns, raises or writes something the real dependency never would, so the test passes against behaviour that doesn't exist. Take the mock's behaviour from an independent source of truth too: a recorded response, the dependency's docs or types, a contract test.
- **Horizontal slicing**: writing all the implementation first, then all the tests at the end. By then the tests describe the code that exists, untested paths are forgotten, and a seam that turns out untestable is found too late to move cheaply. Work in **vertical slices** instead: one implementation → its test → repeat, each slice a **tracer bullet** that responds to what the last cycle taught you.

## Rules of the loop

- **Code, then its test, in the same slice.** A slice is not done until its test exists and passes. Don't start the next slice with the last one untested.
- **One slice at a time.** One seam, one minimal implementation, one test per cycle. No speculative features.
- **Expected values before running.** Decide what the test should assert from the spec, a worked example or a known-good literal before you run the code, never from the code's own output.
- **See it fail once.** A test that has never failed proves nothing. After it passes, break the behavior it covers (change or remove the line), watch the test go red, then restore the code. If it stays green, the test is not testing that behavior: fix the test.
- **Refactoring is not part of the loop.** It belongs to the review stage (see the `code-review` skill), not the implement → test cycle.
