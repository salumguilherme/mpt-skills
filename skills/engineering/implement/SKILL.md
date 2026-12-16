---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it (and its spec, if any) from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

Choose the build skill, checking in this order, and call the Skill tool with it before writing any code or test:

- `atdd` when the user, the spec or the project's agent instructions (`CLAUDE.md`, `AGENTS.md`) ask for ATDD, or for acceptance tests written from the acceptance criteria before any code. Name its inner skill in the call: `tld` by default, `tdd` only when the user names it. Say the seams are confirmed, agreeing them with the user first if the spec and tickets don't name them.
- `tld` when the user or the spec asks for test-last, or the agent instructions say to avoid tdd: it agrees the seams first.
- Otherwise `tdd` where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, commit your work to the current branch.

Then call the Skill tool with "code-review" to review the work. Commit any fixes on top.
