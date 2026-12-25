# <img src="./.claude-plugin/icon.png" width="48" height="48" alt=""> MPT Skills

A collection of 31 skills for coding agents, forked from Matt Pocock’s skills. Use them to turn a rough idea into a spec, split it into tickets, build and review the change, or pick up a single task like diagnosing an intermittent bug.

[Install](#install) · [Try a feature](#try-a-feature) · [User-invoked skills](#user-invoked) · [Model-invoked skills](#model-invoked)

## Install

Pick one install method. Installing both the managed plugin and editable copies gives you duplicate skills.

> [!IMPORTANT]
> The Claude Code command installs the official release. The Codex and Copilot CLI commands below refer to `mattpocock-skills@mattpocock`, which differs from this fork’s [marketplace entry](./.claude-plugin/marketplace.json). Those two commands may fail to find the plugin.

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin install mattpocock-skills@claude-plugins-official
```

Updates itself by default.

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add salumguilherme/mpt-skills
codex plugin add mattpocock-skills@mattpocock
```

Updates itself at startup.

</details>

<details>
<summary><strong>GitHub Copilot CLI and VS Code</strong></summary>

```bash
copilot plugin marketplace add salumguilherme/mpt-skills
copilot plugin install mattpocock-skills@mattpocock
```

Then, once, add to `~/.copilot/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "mattpocock": { "source": { "source": "github", "repo": "salumguilherme/mpt-skills" }, "autoUpdate": true }
  }
}
```

In VS Code, run **Chat: Install Plugin From Source** and enter `https://github.com/salumguilherme/mpt-skills`. It updates daily.

</details>

<details>
<summary><strong>Gemini CLI (manual updates)</strong></summary>

```bash
gemini skills install https://github.com/salumguilherme/mpt-skills.git --path skills/engineering
gemini skills install https://github.com/salumguilherme/mpt-skills.git --path skills/productivity
```

Re-run both commands to update.

</details>

<details>
<summary><strong>Other agents or editable files (manual updates)</strong></summary>

```bash
npx skills@latest add salumguilherme/mpt-skills -a <agent>  # cursor, opencode, devin, windsurf, amp, pi; omit -a to choose
```

When the installer asks which skills to take, include `setup-matt-pocock-skills`. To update, run `npx skills@latest update`, and re-run `add` to pick up new skills.

</details>

## Try a feature

Run `/setup-matt-pocock-skills` once in your project. It checks where you keep issues, triage labels, the glossary and architecture decisions. You can use GitHub issues or local Markdown files.

Suppose your team wants to let customers download their order history. Start a planning session with a concrete request.

```text
/auto-grill Let customers export their order history as a CSV for a date range.
```

The agent checks the code and project docs, then asks you to settle decisions that would be expensive to reverse. For example, which fields can the export include? After approval, it publishes the spec and tickets and stops.

**Open a new session in the same repo.** Paste the `/implement-spec` command from the report. The build uses the published spec and ticket dependencies, so it can start without the interview transcript.

> [!TIP]
> Prefer to work through each question yourself? Start with `/grill-with-docs`. If you’re unsure where to begin, describe your situation to `/ask-matt`.

## User-invoked

You start these skills explicitly. Select a skill name to read its instructions.

### Engineering

| Skill | When to use it |
| --- | --- |
| [setup-matt-pocock-skills](./skills/engineering/setup-matt-pocock-skills/SKILL.md) | Configure the tracker, triage labels and domain docs once per repo. |
| [ask-matt](./skills/engineering/ask-matt/SKILL.md) | Choose a skill or sequence of skills for the task at hand. |
| [grill-with-docs](./skills/engineering/grill-with-docs/SKILL.md) | Work through a plan together and record terms and architecture decisions as you go. |
| [auto-grill](./skills/engineering/auto-grill/SKILL.md) | Review hard-to-reverse decisions, then get a spec and tickets for a separate build session. |
| [wayfinder](./skills/engineering/wayfinder/SKILL.md) | Map the open decisions in a large project and resolve them across sessions. |
| [triage](./skills/engineering/triage/SKILL.md) | Sort incoming issues and identify which ones are ready to build. |
| [improve-codebase-architecture](./skills/engineering/improve-codebase-architecture/SKILL.md) | Inspect an HTML report of ways to simplify modules and explore one candidate. |
| [implement](./skills/engineering/implement/SKILL.md) | Build a scoped change or ticket and review the diff before committing. |
| [implement-spec](./skills/engineering/implement-spec/SKILL.md) | Build a whole spec on one branch, working independent tickets in parallel. |
| [retro](./skills/engineering/retro/SKILL.md) | Identify changes to tooling or instructions that could prevent repeat mistakes. |

### Productivity

| Skill | When to use it |
| --- | --- |
| [grill-me](./skills/productivity/grill-me/SKILL.md) | Think through a plan in an interview without writing project docs. |
| [to-questionnaire](./skills/productivity/to-questionnaire/SKILL.md) | Collect unresolved questions for someone with the answers. |
| [handoff](./skills/productivity/handoff/SKILL.md) | Write a brief another agent can use to continue the work. |
| [wait-what](./skills/productivity/wait-what/SKILL.md) | Ask for a clearer explanation using familiar project terms. |
| [teach](./skills/productivity/teach/SKILL.md) | Learn a concept across sessions with progress saved in the workspace. |

## Model-invoked

Your agent can choose these skills when they fit the task. You can also invoke them directly.

### Engineering

| Skill | When to use it |
| --- | --- |
| [prototype](./skills/engineering/prototype/SKILL.md) | Try a design or behaviour in a throwaway prototype. |
| [research](./skills/engineering/research/SKILL.md) | Investigate a question using primary sources and save a cited report. |
| [domain-modeling](./skills/engineering/domain-modeling/SKILL.md) | Test project terminology against real scenarios and record decisions. |
| [codebase-design](./skills/engineering/codebase-design/SKILL.md) | Design modules with small interfaces that hide complex behaviour. |
| [to-spec](./skills/engineering/to-spec/SKILL.md) | Turn the conversation into a spec and publish it to the tracker. |
| [to-tickets](./skills/engineering/to-tickets/SKILL.md) | Split a plan into end-to-end tickets and identify what blocks each one. |
| [diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md) | Reproduce a failure, isolate the cause and add a regression test. |
| [atdd](./skills/engineering/atdd/SKILL.md) | Have one agent write failing acceptance tests and another make them pass. |
| [tdd](./skills/engineering/tdd/SKILL.md) | Write a failing test and make it pass one behaviour at a time. |
| [tdd-test-reviewer](./skills/engineering/tdd-test-reviewer/SKILL.md) | Audit test seams, red failures and coverage independently. |
| [tld](./skills/engineering/tld/SKILL.md) | Implement each behaviour and test it before moving to the next. |
| [code-review](./skills/engineering/code-review/SKILL.md) | Check a diff against both the spec and the repo’s coding standards. |
| [pr](./skills/engineering/pr/SKILL.md) | Draft a pull request with before-and-after evidence and a risk assessment. |
| [wizard](./skills/engineering/wizard/SKILL.md) | Generate an interactive script for setup steps that need a person. |

### Productivity

| Skill | When to use it |
| --- | --- |
| [grilling](./skills/productivity/grilling/SKILL.md) | Explore a plan through successive rounds of questions. |
| [writing-for-agents](./skills/productivity/writing-for-agents/SKILL.md) | Write clear instructions that agents can find and follow. |
