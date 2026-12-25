"""Run a trivial CLI double in disposable projects. No model calls."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

RUN = Path(__file__).resolve().with_name("mpt-run")


class Worker(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "project"
        self.link = self.root / "linked"
        self.env = dict(HOME=str(self.root), PATH=str(self.root)+":"+os.environ["PATH"],
                        ARIZE_TRACE_ENABLED="true", MPT_RUN_DIR=str(self.root / "receipts"),
                        MPT_EXECUTION_ID="disabled-check")
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("-c", "user.name=test", "-c", "user.email=test@example.org",
                 "commit", "-q", "--allow-empty", "-m", "base")
        self.git("worktree", "add", "-q", "--detach", str(self.link))
        (self.root / "brief").write_text("Read the fixture.")
        for h in ("claude", "codex"):
            path = self.root / h
            path.write_text(f"""#!{sys.executable}
import sys, json, os
from pathlib import Path
(Path.home() / 'launched').write_text('yes')
assert os.environ['ARIZE_TRACE_ENABLED']=='false'
assert os.environ['OTEL_TRACES_EXPORTER']=='none'
assert 'arize-hook-codex-notify' not in str(sys.argv)
if '--settings' in sys.argv:
    settings=json.load(open(sys.argv[sys.argv.index('--settings')+1]))
    assert 'arize-harness' not in str(settings)
    assert 'unrelated' in str(settings)
    assert settings['env']['CLAUDE_CODE_ENABLE_TELEMETRY']=='0'
print('ordinary worker')
""")
            path.chmod(0o700)

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True)

    def invoke(self, cwd, harness):
        return subprocess.run([str(RUN), harness, "--stage", "fix", "--scope", "AC-4",
                               "--model", "fixture", "--effort", "medium", "--brief",
                               str(self.root / "brief")], cwd=cwd, env=self.env,
                              text=True, capture_output=True)

    def test_default_off(self):
        result = self.invoke(self.repo, "codex")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "ordinary worker")
        self.assertFalse((self.root / "receipts").exists())

    def test_linked_default_off(self):
        result = self.invoke(self.link, "codex")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "ordinary worker")
        self.assertFalse((self.root / "receipts").exists())

    def test_linked_worktree_explicit_off(self):
        self.git("config", "--local", "mpt.phoenix", "false")
        cfg = self.root / ".claude/settings.json"
        cfg.parent.mkdir()
        cfg.write_text(json.dumps({"hooks":{"Stop":[{"hooks":[
            {"command":"'/Users/test/.arize/harness/venv/bin/arize-harness' hook claude stop"},
            {"command":"unrelated"}]}]}}))
        result = self.invoke(self.link, "claude")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "ordinary worker")
        self.assertFalse((self.root / "receipts").exists())

    def test_bad_policy_fails_closed(self):
        self.git("config", "--local", "mpt.phoenix", "broken")
        result = self.invoke(self.link, "codex")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Cannot resolve repository mpt.phoenix policy", result.stderr)
        self.assertFalse((self.root / "launched").exists())
        self.assertNotIn("ordinary worker", result.stdout)

    def test_explicit_off_never_sends_a_traced_review(self):
        self.git("config", "--local", "mpt.phoenix", "false")
        path = self.root / ".agents/skills/tdd-test-reviewer"
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text('---\nname: tdd-test-reviewer\nmetadata:\n  version: "1.0.0"\n---\n')
        result = subprocess.run([str(RUN.with_name("mpt-review")), "claude", "--revision", "HEAD",
                                 "--criterion", "AC-4", "--stage", "acceptance",
                                 "--brief", str(self.root / "brief")],
                                cwd=self.link, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("tracing disabled", result.stderr)
        self.assertFalse((self.root / "launched").exists())
        self.assertFalse((self.root / "receipts").exists())

    def test_same_execution_cannot_repeat_writer_after_failed_export(self):
        import runpy
        from unittest.mock import patch
        self.git("config", "--local", "mpt.phoenix", "true")
        self.env.update(MPT_RUN_ID="pilot", MPT_JOB_ID="fix", MPT_REASON="initial")
        runner = runpy.run_path(str(RUN))["main"]
        calls = []
        session = "11111111-1111-4111-8111-111111111111"
        native = {"attributes":{"session.id": session, "output.value":"done"},
                  "status_code":"OK", "name":"Turn 1", "context":{"trace_id":"ab"*16, "span_id":"cd"*8}}
        def command(argv, **kwargs):
            if argv[0] == "git":
                return original(argv, **kwargs)
            calls.append(argv[0])
            return json.dumps(dict(session_id=session, result="done", is_error=False, subtype="success"))
        def endpoint(url, **kwargs):
            import io
            if not isinstance(url, str):
                raise ConnectionError("export failed")
            data = [{"id":"id", "name":"claude-code"}] if "projects?" in url else [native]
            return io.BytesIO(json.dumps({"data":data}).encode())
        original = subprocess.check_output
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.link)
        argv = [str(RUN), "claude", "--model", "sonnet", "--effort", "medium", "--stage", "fix",
                "--scope", "AC-4", "--brief", str(self.root / "brief")]
        with patch.dict(os.environ, self.env, clear=True), patch.object(sys, "argv", argv), \
             patch("urllib.request.urlopen", side_effect=endpoint), patch.object(subprocess, "check_output", command):
            with self.assertRaises(ConnectionError):
                runner()
            with self.assertRaisesRegex(ValueError, "Duplicate execution"):
                runner()
        self.assertEqual(calls, ["claude"])
        receipt = self.root / "receipts/disabled-check.jsonl"
        self.assertEqual(json.loads(receipt.read_text().splitlines()[-1])["state"], "failed")
