# atdd is an outer loop around tdd

`atdd` builds from acceptance criteria: the tests are written first by one agent, and a different agent writes the code. `tdd` already says what a good test is and how a build loop runs. These are the choices that keep the two skills from contradicting each other.

- **An outer loop, called through the Skill tool.** `atdd` calls `tdd` and holds no copy of its rules on good tests, mocking or anti-patterns, and no copy of `tests.md` or `mocking.md`. Those have one home, so they cannot drift.
- **Rules in `SKILL.md`, one example in `acceptance.md`.** The rules apply on every run, so they live in `SKILL.md`. `acceptance.md` holds only a worked example, the same split `tdd` makes with `tests.md`.
- **The inner skill is always `tdd`.** The failing acceptance test supplies the red step for each criterion. When an edge case needs its own test, the builder sees that test fail before implementing the edge case. Using `tld` here would reverse that order.
- **The slice override lives in `atdd`.** `implement-spec` repeats it in the builder's prompt. The test author can write the agreed acceptance tests together because the criteria already define the expected behaviour. The builder still works one criterion at a time and avoids duplicating coverage.
- **The two-agent rule is split.** `atdd` owns the rule: two roles, the builder never edits an acceptance test, a disputed test is an open question. `implement-spec` owns the orchestration: a test author subagent for each ticket before its implementer, and a check that the test files are unchanged before the merge.
- **Acceptance tests' names begin with their criterion id and inner tests state their reason.** `code-review` can then tell the two kinds apart and check that each criterion has one test.
