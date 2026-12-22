## What it does

`tld` builds a feature or fixes a bug code-first: implement one slice, then cover it with a test straight after, before the next slice starts. It carries the standards that make that loop produce tests worth keeping: what a good test is, where tests go, what mocks are for, and the anti-patterns that make a suite worthless.

Test-last tends to produce tests that only mirror the code, and two rules stop that. The seams are agreed before any code for the slice is written, so the code has a boundary to be tested at. And every test must be seen to fail once: you break the behaviour it covers, watch it go red, then restore the code. `tld` is also a **reference**, not a driver. It holds the rules of the loop, and something else (you, or [implement](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement.md)) runs the session that applies them.

## When to reach for it

Type `/tld`, or the agent reaches for it automatically when a task fits: you want to build or fix something code-first, you say "test-last", "TLD" or "tests after", you want tests for code that was just written, or your project's `CLAUDE.md` or `AGENTS.md` says to avoid `tdd`.

| Your situation | Where to go |
| --- | --- |
| You want the code written first, with each slice tested straight after | `tld` |
| You want the failing test written first | [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md) |
| You have a spec or tickets and want the whole build run for you | [implement](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement.md) or [implement-spec](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement-spec.md), which call `tld` instead of `tdd` when you or the spec ask for test-last |
| You have acceptance criteria and want acceptance tests written and failing before any code | [atdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/atdd.md), which runs [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md) as its inner loop |
| The question is really the shape of the interface, not the tests | [codebase-design](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/codebase-design.md) |

## Prerequisites

[codebase-design](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/codebase-design.md) needs to be installed. `tld` calls it when the shape of an interface or the placement of a seam is itself in question. Nothing else; the skill is stateless and writes no files of its own.

## The loop, and the seam it runs at

**Implement, then test.** Build one slice, then write its test before the next slice starts. A slice is not done until its test exists and passes. The loop is vertical: one seam, one minimal implementation, one test per cycle, each slice a **tracer bullet** that responds to what the last one taught you. The opposite is horizontal slicing, all the code first and all the tests at the end. By then the tests describe the code that exists, untested paths are forgotten, and a seam that turns out untestable is found too late to move cheaply.

**Pre-agreed seam.** A seam is the public boundary you observe behaviour at without reaching inside. Before any code for the slice exists, `tld` names the seams it intends to test at and waits for your confirmation. Code written with no seam in mind tends to come out with no boundary to test at, and the test then reaches inside.

**Expected values before running.** The assertion comes from the spec, a worked example or a known-good literal, decided before the code runs. Pasting in what the code currently returns records its behaviour instead of checking it.

**See it fail once.** A test that has never failed proves nothing. After it passes, break the behaviour it covers, watch the test go red, then restore the code. If it stays green, the test is not testing that behaviour, so the test gets fixed.

## Common questions

**When should I pick `tld` over `tdd`?**

Pick `tld` when you would rather write the code first: the shape of the solution is clearer to you as code than as a test, or you are covering code that already exists. Pick [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md) when you want the failing test to drive the design. `tdd` is the default in [implement](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement.md) and [implement-spec](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement-spec.md); they switch to `tld` only when you or the spec say test-last, or your `CLAUDE.md` or `AGENTS.md` says to avoid `tdd`.

**Why does it make me break the code on purpose?**

Because test-last gives weaker protection against tests that mirror the code than test-first does. A test written after the code can pass by construction, and nothing has ever shown it can disagree with the code. The two extra rules exist to close that gap: expected values come from outside the code, and one deliberate break proves the test can go red.

## It's working if

- It stops and names the seams it intends to test at, and waits, before any code for the slice is written.
- Each slice's test arrives straight after its code and before the next slice begins, not a batch of tests at the end.
- You can see a visible red run after the behaviour is deliberately broken, then green again once it is restored.
- Expected values in assertions are literals you can trace to the spec or a worked example, not whatever the code happened to return.

## Where it fits

`tld` runs inside the build step of the main chain, as the test-last alternative to `tdd`; it is not a step of its own:

```txt
grill-with-docs → to-spec → to-tickets → implement → code-review → retro
```

[implement](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement.md) and [implement-spec](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement-spec.md) drive it per ticket when you or the spec ask for test-last, and [code-review](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/code-review.md) checks afterwards, and owns the refactoring `tld` leaves out. Its siblings are [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md), for test-first, and [codebase-design](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/codebase-design.md), the shared source of the seam vocabulary. You can also reach for it on its own, whenever there is a concrete behaviour to build code-first and no full spec in play. When you are unsure which skill fits, [ask-matt](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/ask-matt.md) routes you.
