# atdd is an outer loop around tld and tdd

`atdd` builds from acceptance criteria: the tests are written first by one agent, and a different agent writes the code. `tld` and `tdd` already say what a good test is and how a build loop runs. These are the choices that keep the three skills from contradicting each other.

- **An outer loop, called through the Skill tool.** `atdd` calls `tld` or `tdd` and holds no copy of their rules on good tests, mocking or anti-patterns, and no copy of `tests.md` or `mocking.md`. Those have one home, so they cannot drift.
- **Rules in `SKILL.md`, one example in `acceptance.md`.** The rules apply on every run, so they live in `SKILL.md`. `acceptance.md` holds only a worked example, the same split `tld` makes with `tests.md`.
- **The inner skill defaults to `tld`.** `implement` defaults to `tdd` when atdd is not running. Under atdd the acceptance tests are already written first and seen failing, so the build is test-first at the outer level. The few inner tests cover code that already exists, which is `tld`'s case.
- **The slice override is stated in `atdd`, and repeated in short in the `implement-spec` implementer prompt.** A builder reads `tld` beside `atdd`, and `tld` says the opposite: every slice gets its own test. `tld` and `tdd` each carry one line that yields to `atdd`.
- **The two-agent rule is split.** `atdd` owns the rule: two roles, the builder never edits an acceptance test, a disputed test is an open question. `implement-spec` owns the orchestration: a test author subagent for each ticket before its implementer, and a check that the test files are unchanged before the merge.
- **Acceptance tests' names begin with their criterion id and inner tests state their reason.** `code-review` can then tell the two kinds apart and check that each criterion has one test.
