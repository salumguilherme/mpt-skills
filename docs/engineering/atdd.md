## What it does

`atdd` builds a feature from its acceptance criteria: each criterion of the spec or ticket becomes one acceptance test, those tests are committed and seen failing for the right reason, and only then does anyone write code. It is an **outer loop** around an **inner skill**, [tld](https://aihero.dev/skills-tld) by default or [tdd](https://aihero.dev/skills-tdd) when you name it. The inner skill still says what a good test is. `atdd` says which tests exist, who writes them and when.

The acceptance tests come from the criteria and are seen failing before any code exists, and the agent that writes them is never the agent that makes them pass. A test author writes and commits the tests, then a separate builder, in a fresh [context window](https://www.aihero.dev/ai-coding-dictionary/context-window), builds until they go green. The builder cannot change, delete, skip or weaken an acceptance test: if it thinks one is wrong, it stops and reports it as an open question.

## When to reach for it

Type `/atdd`, or the [agent](https://www.aihero.dev/ai-coding-dictionary/agent) reaches for it automatically when you ask for ATDD, or for the acceptance criteria of a spec or ticket to be turned into acceptance tests before any code, or when your project's `CLAUDE.md` or `AGENTS.md` asks for ATDD. A spec or ticket that merely carries acceptance criteria is not such an ask, and neither is adding tests to code that already exists: use [tld](https://aihero.dev/skills-tld) or [tdd](https://aihero.dev/skills-tdd) for those.

| Your situation | Where to go |
| --- | --- |
| The spec or ticket has acceptance criteria and you want each one proved by a test written first, by a different agent | `atdd` |
| No acceptance criteria, and you want the code written first with each slice tested after | [tld](https://aihero.dev/skills-tld) |
| No acceptance criteria, and you want the failing test to drive the design | [tdd](https://aihero.dev/skills-tdd) |
| You want one ticket built end to end in this session | [implement](https://aihero.dev/skills-implement), which drives `atdd` when you, the spec or your project's agent instructions ask for it |
| You want the whole [spec](https://www.aihero.dev/ai-coding-dictionary/spec) built across its tickets in one run | [implement-spec](https://aihero.dev/skills-implement-spec), which starts an acceptance-test [subagent](https://www.aihero.dev/ai-coding-dictionary/subagent) for each ticket before its implementer |

## Prerequisites

Acceptance criteria written as concrete examples with ids, in the form `AC1 (story 3): Given <inputs>, when <action>, then <expected result>.` [to-spec](https://aihero.dev/skills-to-spec) writes them, and [to-tickets](https://aihero.dev/skills-to-tickets) copies each one into exactly one ticket. If there are none, or a criterion has no literal expected result, `atdd` asks you rather than inventing one.

## The loop: test author, then builder

Each **acceptance criterion** becomes one acceptance test at the highest confirmed seam that can observe it, with the criterion id at the start of the test's name (`AC1: ...`). The **test author** runs the tests and checks each fails for the right reason: the behaviour is missing at the seam, not a broken harness, a wrong import or a setup time-out. A test that passes before any code exists is also wrong, unless the behaviour already exists. The failing tests are committed on their own.

Then the **builder** takes one criterion at a time. Under `atdd` a slice is one criterion, and its acceptance test is the slice's test. The expected values in those tests come from the criteria, never from what the code returns.

## Inner tests are the exception

An **inner test** is any test written during the build beyond the acceptance tests. The builder writes one only for behaviour the acceptance test can't reach cheaply: an edge case, a combination, an error path that is slow to set up from the top seam. Each says what it covers and why the acceptance test can't reach it. A suite built this way is mostly acceptance tests, with a few inner tests where the top seam is too far away.

## Common questions

**When should I pick `atdd` over `tld` or `tdd`?**

Pick `atdd` when the spec or ticket has acceptance criteria and you ask for them to be proved by tests written first, independently of whoever writes the code. Pick [tld](https://aihero.dev/skills-tld) or [tdd](https://aihero.dev/skills-tdd) on their own when there are no criteria, or you have not asked for acceptance tests first, such as a small fix or a concrete behaviour you are building without a spec. `atdd` runs one of them inside it, so you keep their rules on good tests, mocking and anti-patterns.

**Why can't the builder change an acceptance test?**

Because the tests are the agreed meaning of the criteria. A builder free to edit them can make a failing test pass by loosening it, and then nothing shows the criterion is met. If a test looks wrong, the builder stops and raises it, and a person or the test author decides.

**Why does it write so few other tests?**

Each criterion already has a test at the top seam, so a second test for the same behaviour only adds weight to the suite. Inner tests are kept for what the acceptance tests can't reach cheaply, and each one says why.

## It's working if

- A commit holds only the failing acceptance tests, and it comes before any production code.
- Each acceptance test's name begins with its criterion id, such as `AC1`, and there is one test per criterion.
- Each test failed for a reason you can read in its output: the missing behaviour, not a syntax error or a missing import.
- The test files are identical after the build to what the first commit held.
- There are few inner tests, and each says what it covers and why an acceptance test can't reach it.

## Where it fits

`atdd` is a wrapper around the build step of the main chain, not a step of its own:

```txt
grill-with-docs → to-spec → to-tickets → implement → code-review
```

It sits between the tickets and the review. [to-spec](https://aihero.dev/skills-to-spec) and [to-tickets](https://aihero.dev/skills-to-tickets) supply the criteria it needs, [implement](https://aihero.dev/skills-implement) and [implement-spec](https://aihero.dev/skills-implement-spec) drive it when you, the spec or your project's agent instructions ask for it, and [code-review](https://aihero.dev/skills-code-review) checks the tests against the criteria afterwards. Its inner skills are [tld](https://aihero.dev/skills-tld) and [tdd](https://aihero.dev/skills-tdd). When you are unsure which skill fits, [ask-matt](https://aihero.dev/skills-ask-matt) routes you.
