import io
import json
import sys
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch, MagicMock

review = runpy.run_path(str(Path(__file__).with_name("mpt-review")))
revision = "c96e0df92ae4d62f5e3b7542eba83cf36b4f1339"
version = "1.0.0"
report = f"""- **Verdict**: APPROVE
- **Reviewer**: tdd-test-reviewer v{version}; revision {revision}.
- **Blocking findings**: none
- **Missing test cases**: none
- **Refactor-phase notes**: none"""


class Review(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(review["verdict"](report, version, revision), "APPROVE")
        block = report.replace("- **", "**").replace("APPROVE", "`BLOCK`")
        block = block.replace("findings**: none", "findings**\n- missing evidence")
        block = block.replace("cases**: none", "cases** (both tests)\n- missing case")
        self.assertEqual(review["verdict"](block, version, revision), "BLOCK")
        actual = f"""**Verdict**: `REQUEST_CHANGES`
**Reviewer**: tdd-test-reviewer v{version}, revision `{revision}`
**Blocking findings** (1)
- The test never calls the public seam.
**Missing test cases**: none
**Refactor-phase notes**: none"""
        self.assertEqual(review["verdict"](actual, version, revision), "REQUEST_CHANGES")

    def test_invalid(self):
        for text in (report.replace("APPROVE", "UNKNOWN"), report.replace("APPROVE", "APPROVE or BLOCK"),
                     report.replace("v1.0.0", ""), report.replace(revision, "0"*40),
                     report.replace("tdd-test-reviewer", "other"), report + "\n**Verdict**: BLOCK",
                     report.replace("Blocking findings**: none", "Blocking findings**: bug"),
                     report.split("Missing test cases")[0]):
            self.assertEqual(review["verdict"](text, version, revision), "INCOMPLETE")

    def test_fields(self):
        fields = review["fields"]("codex", version, "inner", "AC-4", revision, "INCOMPLETE")
        self.assertEqual(fields, {"reviewer.name": "tdd-test-reviewer", "reviewer.version": version,
                                  "reviewer.stage": "inner", "reviewer.criterion": "AC-4",
                                  "reviewer.revision": revision, "reviewer.verdict": "INCOMPLETE",
                                  "reviewer.completed": False, "reviewer.harness": "codex"})
        self.assertIs(fields["reviewer.completed"], False)

    def test_native(self):
        meta = {"type": "session_meta", "payload": {
            "id": "22222222-2222-4222-8222-222222222222",
            "parent_thread_id": "11111111-1111-4111-8111-111111111111",
            "agent_role": "tdd-test-reviewer"}}
        events = "\n".join(map(json.dumps, [
            {"type": "thread.started", "thread_id": meta["payload"]["parent_thread_id"]},
            {"type": "item.completed", "item": {
                "tool": "spawn_agent", "status": "completed",
                "sender_thread_id": meta["payload"]["parent_thread_id"],
                "receiver_thread_ids": [meta["payload"]["id"]]}},
            {"type": "turn.completed"},
        ]))
        with patch.object(Path, "glob", return_value=[Path("child.jsonl")]), patch.object(Path, "open") as source:
            source.return_value.__enter__.return_value.readline.return_value = json.dumps(meta)
            session = review["session"]("codex", events)
            meta["payload"]["agent_role"] = "generic"
            source.return_value.__enter__.return_value.readline.return_value = json.dumps(meta)
            with self.assertRaises(ValueError):
                review["session"]("codex", events)
        self.assertEqual(session, "22222222-2222-4222-8222-222222222222")
        self.assertIsNone(review["native"]([], "codex", session))
        parent = {"name": "Turn 1", "attributes": {"session.id": "parent", "output.value": report}}
        self.assertIsNone(review["native"]([parent], "codex", session))
        parent["attributes"]["session.id"] = session
        self.assertEqual(review["native"]([parent], "codex", session), parent)
        self.assertIsNone(review["native"]([parent], "claude", session))
        parent["name"] = "Subagent: tdd-test-reviewer"
        parent["attributes"]["subagent.type"] = "tdd-test-reviewer"
        self.assertEqual(review["native"]([parent], "claude", session), parent)


    def test_error_span(self):
        parent = {"context": {"trace_id": "ab"*16, "span_id": "cd"*8}}
        attrs = review["fields"]("claude", version, "fix", "AC-4", revision, "INCOMPLETE")
        with patch.dict(review["publish"].__globals__) as env:
            endpoint = env["urlopen"] = MagicMock()
            endpoint.return_value.__enter__.return_value.read.return_value = b""
            span_id = review["publish"]("claude-code", parent, attrs)
            post = endpoint.call_args.args[0]
        request = review["ExportTraceServiceRequest"].FromString(post.data)
        resource = request.resource_spans[0]
        self.assertEqual(resource.resource.attributes[0].value.string_value, "claude-code")
        span = resource.scope_spans[0].spans[0]
        self.assertEqual(span.status.code, 2)
        self.assertEqual(span.parent_span_id.hex(), parent["context"]["span_id"])
        self.assertEqual(span.trace_id.hex(), parent["context"]["trace_id"])
        self.assertEqual(span.span_id.hex(), span_id)
        values = {a.key: getattr(a.value, a.value.WhichOneof("value")) for a in span.attributes}
        values.pop("openinference.span.kind")
        row = {"span_kind": "AGENT", "context": {"trace_id": span.trace_id.hex(), "span_id": span_id},
               "parent_id": span.parent_span_id.hex(), "name": span.name,
               "status_code": "ERROR", "attributes": values}
        review["verify"](row, parent, attrs, span_id)
        values["reviewer.completed"] = 0
        with self.assertRaises(ValueError):
            review["verify"](row, parent, attrs, span_id)


    def test_cli(self):
        identity = "22222222-2222-4222-8222-222222222222"
        argv = ["mpt-review", "claude", "--stage", "acceptance", "--criterion", "AC-4",
                "--revision", "HEAD", "--brief", "brief"]
        parent = {"name": "Subagent: tdd-test-reviewer", "status_code": "OK",
                  "context": {"trace_id": "ab"*16, "span_id": "cd"*8},
                  "attributes": {"session.id": identity, "subagent.type": "tdd-test-reviewer",
                                 "output.value": report}}
        child = {"name": "tdd-test-reviewer.result", "span_kind": "AGENT",
                 "context": {"trace_id": "ab"*16, "span_id": "ef"*8}, "parent_id": "cd"*8,
                 "attributes": {"reviewer.name": "tdd-test-reviewer", "reviewer.version": version,
                                "reviewer.verdict": "APPROVE", "reviewer.stage": "acceptance",
                                "reviewer.criterion": "AC-4", "reviewer.revision": revision,
                                "reviewer.completed": True, "reviewer.harness": "claude"},
                 "status_code": "OK"}
        for status, corrupt, switch, expected in [
            ("OK", False, False, 0), (None, False, False, 1), ("UNSET", False, False, 1),
            ("OK", True, False, 1), ("OK", False, True, 1),
        ]:
            with self.subTest(status=status, corrupt=corrupt, switch=switch):
                parent["status_code"] = status
                child["attributes"]["reviewer.criterion"] = "AC-5" if corrupt else "AC-4"
                if status != "OK":
                    child["status_code"] = "ERROR"
                    child["attributes"].update({"reviewer.completed": False, "reviewer.verdict": "INCOMPLETE"})
                else:
                    child["status_code"] = "OK"
                    child["attributes"].update({"reviewer.completed": True, "reviewer.verdict": "APPROVE"})
                with patch.object(Path, "read_text", return_value="Review AC-4"), \
                        patch.object(sys, "argv", argv), patch.object(sys, "stdout", io.StringIO()), \
                        patch.object(sys, "stderr", io.StringIO()), patch.dict(review["main"].__globals__) as env:
                    env["run"] = MagicMock(return_value=identity)
                    env["skill_version"] = MagicMock(return_value=version)
                    env["clean_revision"] = MagicMock(side_effect=[revision, revision, "0"*40 if switch else revision])
                    env["publish"] = MagicMock(return_value="ef"*8)
                    env["get"] = MagicMock(side_effect=[[{"name": "claude-code", "id": "id"}], [parent], [child]])
                    code = review["main"]()
                    self.assertEqual(code, expected)
                    self.assertEqual(env["publish"].call_args.args[2], child["attributes"] if not corrupt else {
                        **child["attributes"], "reviewer.criterion": "AC-4"})
