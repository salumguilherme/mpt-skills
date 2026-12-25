## What it does

`atdd` builds a feature from its acceptance criteria: each criterion of the spec or ticket becomes one acceptance test, those tests are committed and seen failing for the right reason, and only then does anyone write code. It always runs [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md) as its **inner loop**. `tdd` says what a good test is. `atdd` says which tests exist, who writes them and when.

The acceptance tests come from the criteria and are seen failing before any code exists, and the agent that writes them is never the agent that makes them pass. A test author writes and commits the tests, then a separate builder, in a fresh context window, builds until they go green. The builder cannot change, delete, skip or weaken an acceptance test: if it thinks one is wrong, it stops and reports it as an open question.

## When to reach for it

Type `/atdd`, or the agent reaches for it automatically when you ask for ATDD, or for the acceptance criteria of a spec or ticket to be turned into acceptance tests before any code, or when your project's `CLAUDE.md` or `AGENTS.md` asks for ATDD. A spec or ticket that merely carries acceptance criteria is not such an ask, and neither is adding tests to code that already exists: use [tld](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tld.md) or [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md) for those.

| Your situation | Where to go |
| --- | --- |
| The spec or ticket has acceptance criteria and you want each one proved by a test written first, by a different agent | `atdd` |
| No acceptance criteria, and you want the code written first with each slice tested after | [tld](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tld.md) |
| No acceptance criteria, and you want the failing test to drive the design | [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md) |
| You want one ticket built end to end in this session | [implement](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement.md), which drives `atdd` when you, the spec or your project's agent instructions ask for it |
| You want the whole spec built across its tickets in one run | [implement-spec](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement-spec.md), which starts an acceptance-test subagent for each ticket before its implementer |

## Prerequisites

Acceptance criteria written as concrete examples with ids, in the form `AC1 (story 3): Given <inputs>, when <action>, then <expected result>.` [to-spec](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/to-spec.md) writes them, and [to-tickets](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/to-tickets.md) copies each one into exactly one ticket. If there are none, or a criterion has no literal expected result, `atdd` asks you rather than inventing one.

## The loop: test author, then builder

Each **acceptance criterion** becomes one acceptance test at the highest confirmed seam that can observe it, with the criterion id at the start of the test's name (`AC1: ...`). The **test author** runs the tests and checks each fails for the right reason: the behaviour is missing at the seam, not a broken harness, a wrong import or a setup time-out. A test that passes before any code exists is also wrong, unless the behaviour already exists. The failing tests are committed on their own.

Before the builder starts, the caller uses [tdd-test-reviewer](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd-test-reviewer.md) to check the committed reds independently. The caller starts a fresh named reviewer when available or a fresh independent subagent using the skill otherwise. The author corrects any problems and a fresh reviewer checks the revision.

Then the **builder** takes one criterion at a time. Under `atdd` a slice is one criterion, and its acceptance test is the slice's test. The expected values in those tests come from the criteria, never from what the code returns.

## Inner tests are the exception

An **inner test** is any test written during the build beyond the acceptance tests. The builder writes one only for behaviour the acceptance test can't reach cheaply: an edge case, a combination, an error path that is slow to set up from the top seam. The builder watches each inner test fail before writing the code to pass it. Each says what it covers and why the acceptance test can't reach it. Before completion, the caller has new or changed inner tests reviewed independently. A suite built this way is mostly acceptance tests, with a few inner tests where the top seam is too far away.

## Common questions

**When should I pick `atdd` over `tld` or `tdd`?**

Pick `atdd` when the spec or ticket has acceptance criteria and you ask for them to be proved by tests written first, independently of whoever writes the code. Pick [tld](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tld.md) or [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md) on their own when there are no criteria, or you have not asked for acceptance tests first, such as a small fix or a concrete behaviour you are building without a spec. `atdd` follows `tdd`’s rules on good tests, mocking and anti-patterns.

**Why can't the builder change an acceptance test?**

Because the tests are the agreed meaning of the criteria. A builder free to edit them can make a failing test pass by loosening it, and then nothing shows the criterion is met. If a test looks wrong, the builder stops and raises it, and a person or the test author decides.

**Why does it write so few other tests?**

Each criterion already has a test at the top seam, so a second test for the same behaviour only adds weight to the suite. Inner tests are kept for what the acceptance tests can't reach cheaply, and each one says why.

## It's working if

- A commit holds only the failing acceptance tests, and it comes before any production code.
- Each acceptance test's name begins with its criterion id, such as `AC1`, and there is one test per criterion.
- Each test failed for a reason you can read in its output: the missing behaviour, not a syntax error or a missing import.
- The test files are identical after the build to the approved acceptance baseline.
- There are few inner tests, and each says what it covers and why an acceptance test can't reach it.

## Where it fits

`atdd` is a wrapper around the build step of the main chain, not a step of its own:

```txt
grill-with-docs → to-spec → to-tickets → implement → code-review
```

It sits between the tickets and the review. [to-spec](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/to-spec.md) and [to-tickets](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/to-tickets.md) supply the criteria it needs, [implement](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement.md) and [implement-spec](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/implement-spec.md) drive it when you, the spec or your project's agent instructions ask for it, and [code-review](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/code-review.md) checks the tests against the criteria afterwards. When you are unsure which skill fits, [ask-matt](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/ask-matt.md) routes you.
