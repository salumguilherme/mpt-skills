"""Project policy and one local receipt per native execution. No prompts or reports."""
import json
import os
from pathlib import Path
import re
import subprocess
import uuid
import sys


def enabled(*, review=False):
    # --local reads the common repository config, including from linked worktrees.
    p = subprocess.run(["git", "config", "--local", "--type=bool", "--get", "mpt.phoenix"],
                       text=True, capture_output=True)
    if p.returncode == 1:
        return False
    if p.returncode or p.stdout.strip() not in {"true", "false"}:
        raise ValueError("Cannot resolve repository mpt.phoenix policy")
    if review and p.stdout.strip() == "false":
        raise ValueError("Project tracing disabled. A traced review cannot clear this gate.")
    return p.stdout.strip() == "true"


def label(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", value):
        raise ValueError("Expected a short, non-sensitive identifier")
    return value


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def version(path):
    import hashlib
    return "file-" + hashlib.sha256(path.read_bytes()).hexdigest()[:16]


class Execution:
    def __init__(self, harness, role, role_version, stage, revision, scope):
        env = os.environ
        execution = label(env.get("MPT_EXECUTION_ID", str(uuid.uuid4())))
        job = label(env.get("MPT_JOB_ID", execution))
        attempt = int(env.get("MPT_ATTEMPT", "1"))
        reason = env.get("MPT_REASON", "initial")
        if attempt < 1 or reason not in {"initial", "correction", "integration", "retry", "resume"}:
            raise ValueError("Invalid attempt or reason")
        self.fields = {
            "agent.name": label(role), "agent.version": label(role_version),
            "agent.harness": harness, "agent.execution_id": execution,
            "build.run_id": label(env.get("MPT_RUN_ID", execution)),
            "build.job_id": job, "build.ticket": label(env.get("MPT_TICKET", scope)),
            "build.stage": label(stage), "build.revision": revision,
            "build.scope_id": label(env.get("MPT_SCOPE_ID", scope)),
            "build.attempt": attempt, "build.reason": reason,
        }
        for key, name in [("MPT_PARENT_EXECUTION_ID", "agent.parent_execution_id"),
                          ("MPT_FINDING_ID", "build.finding_id")]:
            if key in env:
                self.fields[name] = label(env[key])
        root = Path(env.get("MPT_RUN_DIR", Path.home() / ".local/state/mpt/runs"))
        if not root.is_absolute() or root.resolve().is_relative_to(Path(git("rev-parse", "--show-toplevel")).resolve()):
            raise ValueError("Use an absolute receipt directory outside the worktree")
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = root / (execution + ".jsonl")
        try:
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            raise ValueError("Duplicate execution. Inspect the original receipt before retrying.") from None
        with os.fdopen(fd, "w") as stream:
            self._record(stream, "started")
        print("MPT receipt", self.path, file=sys.stderr)

    def _record(self, stream, status, **data):
        print(json.dumps(dict(self.fields, state=status, **data)), file=stream, flush=True)
        os.fsync(stream.fileno())

    def record(self, status, **data):
        with self.path.open("a") as stream:
            self._record(stream, status, **data)

    def result(self, parent, outcome, completed, output_revision=None):
        self.fields.update({"session.id": parent["attributes"]["session.id"],
                            "agent.completed": completed, "agent.outcome": label(outcome)})
        if output_revision:
            self.fields["build.output_revision"] = output_revision
        for key, native in [("agent.model", "llm.model_name"), ("agent.effort", "llm.reasoning_effort")]:
            if value := parent["attributes"].get(native):
                self.fields[key] = label(value)
        self.record("native", **parent["context"])
        return self.fields

    def __enter__(self):
        return self

    def __exit__(self, kind, error, tb):
        if kind:
            self.record("failed", error=kind.__name__)
