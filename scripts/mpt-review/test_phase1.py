import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


directory = Path(os.environ.get("MPT_REVIEW_DIR", Path(__file__).parent))
name = "tdd-test-reviewer"
session = "22222222-2222-4222-8222-222222222222"


class ReviewExecution(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        repo = root / "repo"
        repo.mkdir()
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(repo)
        environment = {
            "HOME": str(root), "PATH": os.environ["PATH"],
            "MPT_RUN_ID": "MPT1", "MPT_JOB_ID": "J1", "MPT_TICKET": "P1-05",
            "MPT_SCOPE_ID": "scope5", "MPT_EXECUTION_ID": "exec-A",
            "MPT_ATTEMPT": "2", "MPT_REASON": "correction",
            "MPT_PARENT_EXECUTION_ID": "parent1", "MPT_RUN_DIR": str(root / "run"),
        }
        self.enterContext(patch.dict(os.environ, environment, clear=True))
        (root / "run").mkdir()
        skill = root / ".agents" / "skills" / name / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text(f'---\nname: {name}\nmetadata:\n  version: "1.0.0"\n---\n')
        Path("brief").write_text("Review AC-4")
        subprocess.run(["git", "init", "-q"], check=True)
        subprocess.run(["git", "config", "--local", "mpt.phoenix", "true"], check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                        "commit", "-q", "--allow-empty", "-m", "fixture"], check=True)
        self.revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        report = f"""**Verdict**: APPROVE
**Reviewer**: {name} v1.0.0, revision {self.revision}
**Blocking findings**: none
**Missing test cases**: none
**Refactor-phase notes**: none"""
        self.parent = {
            "name": "Subagent: " + name, "status_code": "OK",
            "context": {"trace_id": "ab" * 16, "span_id": "cd" * 8},
            "attributes": {"session.id": session, "subagent.type": name, "output.value": report},
        }
        self.rows = [self.parent]
        self.exports = []
        self.readbacks = []
        self.launches = []
        self.available = True
        self.git = subprocess.check_output
        self.enterContext(patch.object(subprocess, "check_output", side_effect=self.command))

    def command(self, args, **kwargs):
        if args[0] == "git":
            return self.git(args, **kwargs)
        self.assertEqual(args[0], "claude")
        self.launches.append(args)
        return json.dumps({"session_id": session, "is_error": False, "subtype": "success"})

    def phoenix(self, request, **kwargs):
        if isinstance(request, str):
            if "/v1/projects?" in request:
                if not self.available:
                    raise ConnectionError("Collector unavailable")
                data = [{"id": "id", "name": "claude-code"}]
            elif "span_id=" in request:
                data = [row for row in self.exports if row["context"]["span_id"] in request]
                self.readbacks.extend(data)
            else:
                data = self.rows + self.exports
            return io.BytesIO(json.dumps({"data": data}).encode())

        export = self.decode(request.data)
        for resource in export.resource_spans:
            for scope in resource.scope_spans:
                for span in scope.spans:
                    attributes = {
                        item.key: getattr(item.value, item.value.WhichOneof("value"))
                        for item in span.attributes
                    }
                    self.exports.append({
                        "name": span.name, "span_kind": attributes.pop("openinference.span.kind"),
                        "context": {"trace_id": span.trace_id.hex(), "span_id": span.span_id.hex()},
                        "parent_id": span.parent_span_id.hex(),
                        "status_code": {1: "OK", 2: "ERROR"}[span.status.code],
                        "attributes": attributes,
                    })
        return io.BytesIO()

    def invoke(self, revision="HEAD"):
        review = runpy.run_path(str(directory / "mpt-review"))
        self.decode = review["ExportTraceServiceRequest"].FromString
        review["main"].__globals__["urlopen"] = self.phoenix
        argv = ["mpt-review", "claude", "--stage", "acceptance", "--criterion", "AC-4",
                "--revision", revision, "--brief", "brief"]
        with patch.object(sys, "argv", argv), patch.object(sys, "stdout", io.StringIO()):
            return review["main"]()

    def test_AC1_verified_approval_publishes_one_extended_result(self):
        self.assertEqual(self.invoke(), 0)
        self.assertEqual(len(self.exports), 1)
        self.assertEqual(self.readbacks, self.exports)
        expected = {
            "reviewer.name": name, "reviewer.version": "1.0.0", "reviewer.stage": "acceptance",
            "reviewer.criterion": "AC-4", "reviewer.revision": self.revision,
            "reviewer.verdict": "APPROVE", "reviewer.completed": True, "reviewer.harness": "claude",
            "build.run_id": "MPT1", "build.job_id": "J1", "build.ticket": "P1-05",
            "build.scope_id": "scope5", "agent.execution_id": "exec-A", "build.attempt": 2,
            "build.reason": "correction", "agent.parent_execution_id": "parent1",
            "agent.name": name, "agent.version": "1.0.0", "agent.harness": "claude",
            "build.stage": "acceptance", "build.revision": self.revision, "session.id": session,
            "agent.completed": True, "agent.outcome": "APPROVE",
        }
        actual = self.exports[0]["attributes"]
        self.assertEqual({key: actual.get(key) for key in expected}, expected)
        self.assertIs(type(actual["build.attempt"]), int)

    def test_AC2_replay_rejects_without_launch_or_publish(self):
        self.assertEqual(self.invoke(), 0)
        self.assertEqual((self.invoke(), len(self.launches), len(self.exports)), (1, 1, 1))

    def test_AC3_duplicate_native_rows_reject_without_publish(self):
        self.rows.append(self.parent)
        self.assertEqual(self.invoke(), 1)
        self.assertEqual(self.exports, [])

    def test_AC4_unavailable_project_lookup_rejects_without_publish(self):
        self.available = False
        self.assertEqual(self.invoke(), 1)
        self.assertEqual(self.exports, [])

    def test_AC5_malformed_report_publishes_verified_incomplete_result(self):
        self.parent["attributes"]["output.value"] = "APPROVE"
        self.assertEqual(self.invoke(), 1)
        self.assertEqual(len(self.exports), 1)
        self.assertEqual(self.readbacks, self.exports)
        attributes = self.exports[0]["attributes"]
        self.assertIs(attributes.get("agent.completed"), False)
        self.assertEqual(attributes.get("agent.outcome"), "INCOMPLETE")

    def test_AC6_invalid_revision_rejects_before_launch(self):
        self.assertEqual(self.invoke("0" * 40), 1)
        self.assertEqual(self.launches, [])
