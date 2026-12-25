# Project-scoped Phoenix reporting

Use `mpt-run` for one-turn workers and `mpt-review` for verified test review. Run these scripts from the checkout by absolute path. See the [setup instructions](../../README.md#phoenix-reporting-for-build-agents) for dependencies.

## Project policy

The caller chooses the workflow. Git local config is shared by linked worktrees. Run the launcher from the target project so it resolves the correct policy for that invocation. Keep the policy stable throughout the build. No global Git or shell setting enables this feature.

| Local `mpt.phoenix` | `mpt-run` | `mpt-review` |
|---|---|---|
| Unset | Ordinary worker, tracing suppressed | Existing explicit reviewer-only opt-in, eight reviewer fields |
| `true` | Shared result and receipt | Reviewer fields plus shared fields and receipt |
| `false` | Ordinary worker, tracing suppressed | Stops before dispatch because a traced approval is impossible |
| Invalid | Stops before dispatch | Stops before dispatch |

Only projects that already require traced reviews should call `mpt-review` when the setting is absent. For ordinary projects use `mpt-run`. A reviewer-only requirement cannot be satisfied by an ordinary worker. Preserve pre-existing project rules.

Check the prior value using `git config --local --get mpt.phoenix`. In the target repository, enable with `git config --local mpt.phoenix true`. Restore the prior value after the run, or use `git config --local --unset mpt.phoenix` if it was absent.

Tracing uses the installed Arize adapter, local Phoenix at `127.0.0.1:6006`, and Python 3 with `opentelemetry.proto` available in isolated mode. Claude uses its existing hooks. Codex enables the notify exporter only on the traced CLI invocation. Raw native trace content follows the harness configuration. Only use sanitised briefs for trials.

For an ordinary untraced worker this setup disables OTEL and Arize in the child environment. Claude's installed Arize settings can override environment flags. The launcher filters the known Arize user hook out of the invocation, passing the remaining settings through a private unlinked descriptor. It leaves the original file unchanged. Recheck any additional project, managed or plugin exporters before use on another installation. The switch covers these launchers only. It cannot silence arbitrary independently launched apps.

## Launch contract

From a fixture checkout, set `MPT` to this checkout's absolute path and `brief` to an external brief file. A fresh worker receives just the brief. The caller remains responsible for the role contract, permissions, test gates, hand-back checks and issue state.

```sh
export MPT_RUN_DIR="$HOME/.local/state/mpt/runs"
export MPT_RUN_ID=demo-001 MPT_TICKET=DEMO-4 MPT_SCOPE_ID=AC-4
export MPT_JOB_ID=demo-001-inspect MPT_ATTEMPT=1 MPT_REASON=initial
MPT_EXECUTION_ID=demo-001-inspect-1 "$MPT/scripts/mpt-review/mpt-run" codex \
  --stage investigation --scope AC-4 --model gpt-6.2-sol --effort medium \
  --sandbox read-only --brief "$brief"
MPT_EXECUTION_ID=demo-001-inspect-2 "$MPT/scripts/mpt-review/mpt-run" claude \
  --stage investigation --scope AC-4 --model sonnet --effort medium \
  --permission-mode dontAsk --brief "$brief"
```

Use CLI model names available on the machine. For a Claude user role supply `--agent chunk-builder` before the brief. Keep the role separate from the stage, for example `--stage fix`. Generic Codex exec workers use `default`. For the named reviewer, invoke the dedicated command once from the worktree at the exact reviewed revision.

```sh
MPT_JOB_ID=demo-001-red MPT_EXECUTION_ID=demo-001-red-1 \
  "$MPT/scripts/mpt-review/mpt-review" codex --stage acceptance \
  --criterion AC-4 --revision HEAD --brief "$brief"
```

Use `claude` instead of `codex` to exercise the Claude reviewer. Only a verified APPROVE with exit 0 for the intended revision and scope clears the review. REQUEST_CHANGES returns 2 and BLOCK returns 3. A parse error can also return 2. Require the verified report. Never substitute the generic worker.

For Herdr, pass the identifiers explicitly across the process boundary. From the project worktree, choose a fresh terminal name and set `space` and `mode` to the caller's actual Herdr space and supported Claude permission mode. Keep the brief last. This example shows the launch shape only.

```sh
hc run --bg --name demo-inspect-3 --cwd "$PWD" --outlive-parent \
  --label "herdr.space=$space" -- env MPT_RUN_ID=demo-001 MPT_TICKET=DEMO-4 \
  MPT_SCOPE_ID=AC-4 MPT_JOB_ID=demo-001-inspect MPT_EXECUTION_ID=demo-001-inspect-3 \
  MPT_ATTEMPT=1 MPT_REASON=initial MPT_RUN_DIR="$MPT_RUN_DIR" \
  "$MPT/scripts/mpt-review/mpt-run" claude --stage investigation --scope AC-4 \
  --model sonnet --effort medium --permission-mode "$mode" --brief "$brief"
```

## Correlation and recovery

Keep the same run ID across the build and the same job ID across corrections. Assign a unique execution ID per launch. Use `MPT_PARENT_EXECUTION_ID` and `MPT_FINDING_ID` for optional links. For a requested correction set `MPT_ATTEMPT=2` and `MPT_REASON=correction`. Other reasons are initial, integration, retry and resume. A resumed process retains its attempt. Single calls can omit the IDs and use generated defaults, but multi-process builds must supply them for correlation. Use opaque identifiers of up to 128 letters, digits, periods, colons, hyphens or underscores starting with a letter or digit.

Each opted-in execution reserves a private JSONL file outside the repository before launch. Reuse of its ID in the same receipt directory fails before execution. Do not change directories to bypass replay protection. If a worker ran and export failed, inspect the receipt, worktree and native session before deciding how to recover. Never rerun a writer automatically. A receipt without a final verified event is not evidence of success. Treat missing native results, ambiguous identity, exporter failure and readback mismatch as failures.

The result span shares the native trace and records its parent. A worker outcome of RETURNED means the CLI returned a response, not that the change is correct. Confirm work using the independent review and test gates. Compare requested model and effort with observed values only where the harness supplies them. For local role files the version is a content fingerprint. Generic workers are unversioned. Use native spans for time, tokens and cost. The result span measures publication.

Run the local suite from this folder with `python3 -B -m unittest test_review test_phase1 test_worker`. It needs no model calls.
