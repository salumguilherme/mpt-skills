## What it does

`tdd-test-reviewer` audits proposed tests against the requirements and the public seams they exercise. An independent reviewer reads the actual diff and red run evidence in a fresh context window and returns a verdict without editing files.

## When to reach for it

Type `/tdd-test-reviewer`, or the agent reaches for it automatically during a test-first build. Use it when you want to know whether a test would catch missing or broken behaviour. For the whole implementation diff use [code-review](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/code-review.md).

## Global agent setup

Install the skill separately. For a checkout at `~/dz/mpt-skills`, link the agent definitions for the harnesses you use.

```sh
mkdir -p ~/.claude/agents ~/.codex/agents
ln -s ~/dz/mpt-skills/agents/claude/tdd-test-reviewer.md ~/.claude/agents/
ln -s ~/dz/mpt-skills/agents/codex/tdd-test-reviewer.toml ~/.codex/agents/
```

These links follow the checkout. Switching branches can change the definitions or leave the links dangling.

The build caller starts a fresh named reviewer for each review. If the harness lacks that agent, the caller starts a fresh independent subagent that calls the Skill tool with "tdd-test-reviewer". A verdict or execution failure never triggers a switch. The caller holds the work for your decision if it cannot get a valid independent report.

## The red failure

A test that fails because a fixture cannot load tells you little about the behaviour. A test that fails at the agreed seam because the expected result is missing gives the reviewer evidence. The reviewer also checks whether the assertions would survive a refactor and whether the tests cover the risks the project cares about.

| Verdict | Meaning |
| --- | --- |
| `APPROVE` | The evidence supports the tests and only optional cleanup remains, if any. |
| `REQUEST_CHANGES` | The author can correct a material problem within the agreed scope. |
| `BLOCK` | Missing evidence, a conflict or an open decision prevents a reliable review. |

## Common questions

**Who fixes a failing review?**

The acceptance-test author corrects acceptance tests. The implementer corrects inner tests and regression tests. A fresh reviewer checks the corrected revision. After three non-approvals the caller brings you the findings.

**What if the harness cannot start an independent reviewer?**

The caller asks you to decide how to proceed. A self-review cannot supply approval.

## It's working if

- The report opens with a verdict and identifies the reviewer, version and test revision.
- Each blocking finding names the test and explains what could go wrong.
- The builder starts from reviewed acceptance reds. Unchanged tests keep their approval.

## Where it fits

This review runs inside [atdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/atdd.md) because the builder needs trustworthy acceptance tests before writing code. It also runs before [tdd](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/tdd.md) finishes because a green suite can still miss a regression. You can request it on its own. [ask-matt](https://github.com/salumguilherme/mpt-skills/blob/main/docs/engineering/ask-matt.md) maps the build flows.
