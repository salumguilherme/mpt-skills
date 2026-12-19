---
name: implement-spec
description: "Implement the result of /to-spec and /to-tickets in code."
disable-model-invocation: true
---

You have been provided a spec. This spec should have tickets associated with it, describing how to implement the spec.

The issue tracker should have been provided to you. If not, tell the user to run `/setup-matt-pocock-skills`.

The goal is the entire spec implemented on a single **integration branch**, with every ticket resolved the way the issue tracker closes work.

The tickets are not a list of steps. They are a **task graph** with blocking relationships between them. This means there is always a **frontier** of tickets which are ready to be grabbed.

Delegate all hands-on work, including debugging, to subagents, each started with a fresh context window.

Communication to and from subagents should be sparse. Communicate primarily through **context pointers**: to the spec, tickets, research notes, and previous commits. Don't duplicate information already available via pointers.

**Implementer subagents** should be run in the background where possible for maximum concurrency.

## Steps

1. Read the spec and tickets to understand the task graph. Settle the build skill for the whole run: `atdd` when the user, the spec or the project's agent instructions (`CLAUDE.md`, `AGENTS.md`) ask for it. `atdd` always runs `tdd` internally. Otherwise `tdd`, or `tld` when the user or the spec asks for test-last, or the agent instructions say to avoid `tdd`. If it is `tld` or `atdd` and neither the spec nor the tickets name the seams to test at, agree them with the user now: both settle seams before any code is written, and a subagent has no user to ask. Under `atdd`, also check now that every ticket that should carry acceptance criteria does, with literal expected results. A ticket that makes no spec criterion pass and says so (a prefactor, a step of a wide refactor) is exempt: it gets no acceptance-test subagent in step 4, and its implementer builds it with `tdd` alone. Settle a ticket that should carry criteria and has none, or a criterion with no expected result, with the user now, for the same reason.

2. (optional) Use an **exploration subagent** to conduct any exploration required by the tickets - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

3. Create the integration branch. If the issue tracker closes work through PRs, or the user asks for one, open a draft PR after the first merge in step 6 (a branch with no commits ahead of main can't open one), marked as closing the spec and tickets.

4. Only when the build skill is `atdd`, and only for a ticket that carries criteria: before its implementer starts, a fresh **acceptance-test subagent** (the test author), started with a fresh context window, works in that ticket's worktree on its branch. It confirms the worktree is based on the integration branch first, and resets onto it if not. Its prompt names its role (test author), the build skill `atdd` and its inner skill `tdd`, says the seams agreed in the spec, the tickets or step 1 are its confirmed seams, and points to the ticket for the criteria. It calls the Skill tool with "atdd", writes one acceptance test for each of the ticket's criteria and no production code, runs them, sees each fail for the right reason (the behaviour is missing, not the harness broken), commits them on the ticket's branch, and reports the commit, the test files, why each test fails and any open questions. The orchestrator takes those questions to the user, and the ticket's implementer starts only after that, in the same worktree and branch. Acceptance-test subagents for several frontier tickets may run in the background side by side.

5. Use a fresh **implementer subagent** for each ticket, each in its own worktree on its own branch. Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting, and resets onto it if not. Under `atdd`, a ticket with a test author already has that done: its implementer confirms the test author's commit is on its branch and never resets;
   - calls the Skill tool with the build skill from step 1 (`tdd`, `tld` or `atdd`) to build the ticket. Name the skill in its prompt, since it can't see what the user asked for. For `tld`, also tell it that the seams agreed in the spec, the tickets or step 1 are its confirmed seams. For `atdd`, a ticket with no test author is built with `tdd` alone at the confirmed seams. Otherwise its prompt also:
     - makes it the builder, names `tdd` as the inner skill and says the seams are confirmed;
     - points to the acceptance tests' commit from step 4;
     - repeats the `atdd` slice override. Build one criterion at a time using its committed failing acceptance test. Write an inner test only for behaviour the acceptance test can't reach cheaply. Name the behaviour and explain why it needs a separate test. See that test fail before implementing the behaviour.
     - says it may not change the acceptance tests: if it thinks one is wrong, it stops and reports that as an open question;
   - merges the integration branch tip into its own branch before reporting done

6. Once an **implementer subagent** completes, merge its work to the integration branch with a **merger subagent**. Under `atdd`, check first that the acceptance test files are unchanged since the test author's commit (`git diff <that commit> <ticket branch> -- <test files>` prints nothing). A branch that changed them goes back, not into the merge. An implementer's open question about a test goes to the user, and any change to an acceptance test is made by a fresh acceptance-test subagent, never by an implementer.

7. If this changes the **frontier** of available tickets, kick off more **implementer subagents** to work on the new tickets. This allows for maximum concurrency.

8. Once all tickets are complete, call the Skill tool with `code-review` on the integration branch. Fix all issues raised by the code review in a single fresh **implementer subagent**, which always calls the Skill tool with the build skill from step 1. Name the skill in its prompt, as in step 5. Under `atdd` it is pointed at the acceptance tests and works under the same builder rules. An acceptance test that must be added or changed goes first to a fresh acceptance-test subagent, started with a fresh context window, on the same branch the fix will use. The unchanged-tests check of step 6 runs again on the fix before it is accepted, against the latest acceptance-test subagent's commit, which the fixing implementer is given as the test author's commit.

9. If a draft PR exists, rewrite its body (keeping the closing references), comment the code review's reports on it and mark it ready for review. Otherwise, resolve each ticket the way the issue tracker closes work, and report the integration branch.

10. Clean up all **implementer subagent** worktrees.
