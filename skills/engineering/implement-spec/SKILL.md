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

## Test review

The orchestrator alone owns review. Tell authors and implementers to report test files, seams, revisions, diffs and red evidence without dispatching reviewers. For each required review start a fresh independent subagent with a fresh context window. Spawn the named `tdd-test-reviewer` agent in a fresh independent context when available. Only if the named agent is unavailable, start a fresh independent subagent and tell it to call the Skill tool with "tdd-test-reviewer". Give it pointers to that evidence, the worktree, spec, ticket, project tolerances and implementation diff if present. Require a read-only report from either route. Never switch routes after a verdict or execution failure.

Record approval by test revision and scope. Reuse it for unchanged tests. Only `APPROVE` clears review. Send `REQUEST_CHANGES` or `BLOCK` findings to the acceptance-test author for acceptance tests and to the implementer for other tests. Resolve open questions with the user. Review corrections with a fresh reviewer. After three non-approvals on a branch, stop its loop and take the findings to the user. If independent review is unavailable or the report is invalid, hold the branch for the user's decision. Record any explicit override separately. Other tickets carry on.

## Steps

1. Read the spec and tickets to understand the task graph. Settle the build skill for the whole run: `atdd` when the user, the spec or the project's agent instructions (`CLAUDE.md`, `AGENTS.md`) ask for it. `atdd` always runs `tdd` internally. Otherwise `tdd`, or `tld` when the user or the spec asks for test-last, or the agent instructions say to avoid `tdd`. If it is `tld` or `atdd` and neither the spec nor the tickets name the seams to test at, agree them with the user now: both settle seams before any code is written, and a subagent has no user to ask. Under `tdd`, don't ask: the implementer picks missing seams (step 5) and a test reviewer audits them (step 6). Under `atdd`, also check now that every ticket that should carry acceptance criteria does, with literal expected results. A ticket that makes no spec criterion pass and says so (a prefactor, a step of a wide refactor) is exempt: it gets no acceptance-test subagent in step 4, and its implementer builds it with `tdd` alone. Settle a ticket that should carry criteria and has none, or a criterion with no expected result, with the user now, for the same reason.

2. (optional) Use an **exploration subagent**, started with a fresh context window, to conduct any exploration required by the tickets - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

3. Create the integration branch and record the **starting commit** it was created from: step 8 needs it. If the issue tracker closes work through PRs, or the user asks for one, open a draft PR after the first merge in step 6 (a branch with no commits ahead of main can't open one), marked as closing the spec and tickets where the tracker lets a PR close them.

4. Only when the build skill is `atdd`, and only for a ticket that carries criteria: before its implementer starts, a fresh **acceptance-test subagent** (the test author), started with a fresh context window, works in that ticket's worktree on its branch. Acceptance-test subagents for several frontier tickets may run in the background side by side.
   - It confirms the worktree is based on the integration branch first, and resets onto it if not.
   - Its prompt names its role (test author), the build skill `atdd` and its inner skill `tdd`, says the seams agreed in the spec, the tickets or step 1 are its confirmed seams, and points to the ticket for the criteria.
   - It calls the Skill tool with "atdd", writes one acceptance test for each of the ticket's criteria and no production code, runs them, sees each fail for the right reason (the behaviour is missing, not the harness broken), and commits them on the ticket's branch. Where the repository's layout allows, the ticket's tests go in files of their own, so parallel tickets don't conflict.
   - It reports the commit, the test files, why each test fails and any open questions. The orchestrator takes those questions to the user, then reviews the committed reds. Return corrections to the author. Start the implementer only after clearance, in the same worktree and branch.

5. Use a fresh **implementer subagent**, started with a fresh context window, for each ticket, each in its own worktree on its own branch. Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting, and resets onto it if not. Under `atdd`, a ticket with a test author already has that done: its implementer confirms the test author's commit is on its branch and never resets;
   - calls the Skill tool with the build skill from step 1 (`tdd`, `tld` or `atdd`) to build the ticket. Name the skill in its prompt, since it can't see what the user asked for. For `tld`, also tell it that the seams agreed in the spec, the tickets or step 1 are its confirmed seams. For `tdd`, tell it that seams the spec or tickets name are confirmed. Where they name none, it picks them (existing seams first, the highest one that works), writes them down before its first test and reports them. Its prompt says these count as confirmed for `tdd`, because the test reviewer checks them. For `atdd`, a ticket with no test author is built with `tdd` alone at the confirmed seams. Otherwise its prompt also:
     - makes it the builder, names `tdd` as the inner skill and says the seams are confirmed;
     - points to the ticket's latest acceptance-test commit (from step 4, or a later one from step 6) as the test author's commit;
     - repeats the `atdd` slice override. Build one criterion at a time using its committed failing acceptance test. Write an inner test only for behaviour the acceptance test can't reach cheaply. Name the behaviour and explain why it needs a separate test. See that test fail before implementing the behaviour.
     - says it may not change the acceptance tests: if it thinks one is wrong, it stops and reports that as an open question;
     - has it run `atdd`'s own unchanged-tests check before the merge below, since after that merge the check also shows other tickets' tests;
   - under `atdd` keeps inner and other TDD tests in separate files outside every protected acceptance test file, including on criterion-free tickets and fixes;
   - reports all new or changed tests, their red evidence and diffs;
   - merges the integration branch tip into its own branch before reporting done. Under `atdd`, if that conflicts in an acceptance test file, it resolves every other file, leaves that one unresolved and the merge uncommitted, and reports the conflict

6. Once an **implementer subagent** completes, check its branch as the build skill needs, then merge it.
   - **Test review**: under `tdd` review the ticket's seams and tests. Under `atdd` review inner tests, or all TDD tests for a ticket without criteria. Include regression and fix tests. Apply the review rules above before merging. Skip this review for `tld` and empty sets.
   - **Unchanged-tests check, under `atdd`**: the branch's **baseline** is its latest acceptance-test commit or, if it has none, the integration branch commit it started from. Compare the branch with what the baseline becomes once the integration branch commits it has merged are added, so other tickets' tests don't count as changes. `<test files>` are the acceptance test files of this ticket and of every ticket already merged (needs git 2.38 or later):

     ```bash
     merged=$(git merge-base <ticket branch> <integration branch>)
     expected=$(git merge-tree --write-tree <baseline> "$merged" | head -n 1)
     git diff "$expected" <ticket branch> -- <test files>
     ```

     It must print nothing. A branch that changed an acceptance test goes back, not into the merge.
   - **Changing an acceptance test, under `atdd`**: only a fresh acceptance-test subagent, started with a fresh context window, does this, on the ticket's branch, which it never resets, and never an implementer. An implementer's open question about a test goes to the user first. A conflict left by step 5's merge doesn't: the subagent keeps both sides' tests and commits the merge. Before accepting its commit, run the check above on it against the old baseline: it may print only the approved change, or the conflict's resolution. For a late addition or correction, tell the author to follow the late red procedure in `atdd` and commit only the test revision. For a conflict-only merge, carry forward red evidence and approval for each unchanged test. Review only new or changed acceptance tests before resuming the builder or merging. If the author changes them after the build, have the implementer rerun the affected tests and confirm the result before merging. Once cleared, the commit is the new baseline, and the resuming implementer is given it as the test author's commit.
   - **Merge**: Confirm the final test revisions have clearance before merging. A **merger subagent**, started with a fresh context window, merges the branch into the integration branch. If that conflicts in an acceptance test file, it aborts, and the branch goes back to its implementer to merge the new tip. Once a PR exists, it also pushes the integration branch after every merge.

7. If this changes the **frontier** of available tickets, take each new ticket through step 4 where it applies, then step 5. This allows for maximum concurrency. The issue tracker gives the starting graph only: during the run, a blocker is done once its ticket is merged into the integration branch, even if the tracker still shows it open.

8. Once all tickets are merged, check the integration branch in this order:
   1. **Full run**: a subagent, started with a fresh context window, runs the full test suite and the typecheck on the integration branch and reports any failure. Fix a failure and repeat the run until both pass.
   2. **Review**: with the integration branch checked out, call the Skill tool with `code-review`, giving it the starting commit from step 3 as the fixed point and the spec's reference as the spec source, so it has nothing to ask the user. Fix all issues it raises in one fix.
   3. **Full run again**, if the review led to a fix.

   Each fix goes to a single fresh **implementer subagent**, started with a fresh context window, in its own worktree on its own branch from the integration branch tip. It always calls the Skill tool with the build skill from step 1. Prompt it as in step 5. Review any new or corrected acceptance tests before it starts, and any new or changed inner or TDD tests before merging. Under `atdd` it is pointed at every ticket's acceptance tests, given its branch's baseline (step 6) as the test author's commit, and works under the same builder rules. An acceptance test that must be added or changed goes first to a fresh acceptance-test subagent, as step 6 says, on the same branch the fix will use. The fix branch goes through step 6 like a ticket's: its `<test files>` for the unchanged-tests check are all tickets’ acceptance files plus any new acceptance files. Review the fix’s separate inner and other TDD files under the test review rules.

9. Resolve the work, then finish the PR if there is one:
   - **Tickets**: resolve the spec and each ticket the way the issue tracker closes work. Leave the ones the PR will close when it merges, and resolve the rest directly (all of them when there is no PR, or when the tracker is local Markdown files). If that changes tracked files, commit them to the integration branch and push it if there is a PR.
   - **PR**: rewrite its body (keeping the closing references) and comment the code review's reports on it. Confirm the PR's head commit is the local integration branch's tip, pushing if it isn't, then mark it ready for review.
   - **No PR**: report the integration branch.

10. Clean up all **implementer subagent** worktrees.
