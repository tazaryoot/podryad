import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from uuid import UUID


SCRIPT = Path(__file__).resolve().parents[1] / "plugins/podryad/skills/manage-ticket/scripts/codex-usage.py"
PM, WORKER, OTHER, PREVIOUS, ACCEPT, CLOSE, WORK, PUBLISH = [str(UUID(int=i)) for i in range(1, 9)]


def row(kind, **payload):
    return {"type": kind, "payload": payload}


def start(turn, root=None):
    return row("event_msg", type="task_started", turn_id=turn, root_turn_id=root or turn)


def end(turn):
    return row("event_msg", type="task_complete", turn_id=turn)


def context(turn):
    return row("turn_context", turn_id=turn, model="test-model", effort="high")


def counts(input_tokens, cached_input_tokens, output_tokens):
    return dict(input_tokens=input_tokens, cached_input_tokens=cached_input_tokens, output_tokens=output_tokens)


def sample(thread, turn, response, usage):
    return row("token_usage_record", thread_id=thread, turn_id=turn, response_id=response, usage=usage)


class CodexUsageTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)

    def rollout(self, thread, *events, archived=False, partial=False):
        directory = self.home / ("archived_sessions" if archived else "sessions/2026/12/02")
        directory.mkdir(parents=True, exist_ok=True)
        records = [row("session_meta", id=thread), *events]
        data = "".join(json.dumps(event) + "\n" for event in records)
        if partial:
            data += '{"type": '
        (directory / f"rollout-test-{thread}.jsonl").write_text(data, encoding="utf-8")

    def run_tool(self, *args, thread=None):
        env = os.environ.copy()
        if thread:
            env["CODEX_THREAD_ID"] = thread
        return subprocess.check_output([sys.executable, SCRIPT, "--home", self.home, *args], text=True, env=env)

    def report(self, *args, phase="acceptance"):
        return json.loads(self.run_tool("report", "--phase", phase, *args))["roles"]

    def test_attributes_both_roles_and_updates_one_entry_idempotently(self):
        pm_sample = sample(PM, ACCEPT, "pm-accept", counts(10, 7, 2))
        assigned = row("event_msg", type="item_completed", turn_id=ACCEPT,
                       item={"type": "SubAgentActivity", "agent_path": "/root/worker", "agent_thread_id": WORKER})
        self.rollout(PM, start(PREVIOUS), sample(PM, PREVIOUS, "unrelated", counts(1000, 900, 80)), end(PREVIOUS),
                     start(ACCEPT), context(ACCEPT), assigned, pm_sample, pm_sample, end(ACCEPT),
                     start(CLOSE), sample(PM, CLOSE, "pm-publish", counts(12, 5, 3)), end(CLOSE))
        self.rollout(WORKER, start(ACCEPT), pm_sample, end(ACCEPT),
                     start(WORK, ACCEPT), context(WORK), sample(WORKER, WORK, "work", counts(20, 13, 4)), end(WORK),
                     start(PUBLISH, CLOSE), sample(WORKER, PUBLISH, "publish", counts(15, 9, 3)), end(PUBLISH), archived=True)
        entry = self.home / "272.md"
        entry.write_text("# Ticket\n\nExisting PM notes.\n", encoding="utf-8")

        args = ["--pm-turn", f"{PM}:{ACCEPT}", "--worker-agent", "/root/worker", "--routing-log", entry]
        pm, worker = self.report(*args)
        self.assertEqual([pm["usage"], worker["usage"]], [counts(10, 7, 2), counts(20, 13, 4)])
        self.assertEqual([pm["status"], worker["status"]], ["available", "available"])
        self.assertEqual(worker["settings"], [{"model": "test-model", "effort": "high"}])
        first_entry = entry.read_bytes()
        self.report(*args)
        self.assertEqual(entry.read_bytes(), first_entry)

        pm, worker = self.report("--pm-turn", f"{PM}:{CLOSE}", "--worker", WORKER, "--routing-log", entry, phase="closure")
        self.assertEqual([pm["usage"], worker["usage"]], [counts(12, 5, 3), counts(15, 9, 3)])
        rendered = entry.read_text(encoding="utf-8")
        self.assertIn("Existing PM notes.", rendered)
        self.assertEqual(rendered.count("**Codex usage "), 2)
        self.assertNotIn(WORKER, rendered)

    def test_shared_turn_links_only_the_worker_and_preserves_missing_role_status(self):
        self.rollout(PM, start(ACCEPT), sample(PM, ACCEPT, "shared", counts(10, 7, 2)), end(ACCEPT))
        self.rollout(WORKER, start(WORK, ACCEPT), sample(WORKER, WORK, "work", counts(9, 3, 1)), end(WORK))
        pm, worker, missing = self.report("--shared-pm-turn", f"{PM}:{ACCEPT}", "--worker", WORKER, "--worker", OTHER)
        self.assertIsNone(pm["usage"])
        self.assertIn("shared PM turns", pm["reasons"][0])
        self.assertEqual(worker["usage"], counts(9, 3, 1))
        self.assertEqual(missing["status"], "unavailable")
        self.assertIn("rollout found", missing["reasons"][0])

    def test_active_and_legacy_turns_with_partial_token_events(self):
        good = counts(10, 7, 2)
        self.rollout(PM, start(ACCEPT), context(ACCEPT),
                     row("event_msg", type="token_count", info={"total_token_usage": good, "last_token_usage": good}),
                     row("event_msg", type="token_count", info={"total_token_usage": counts(12, 8, 3)}), partial=True)
        self.assertEqual(self.run_tool("current", thread=PM).strip(), f"{PM}:{ACCEPT}")
        pm, _ = self.report("--pm-turn", f"{PM}:{ACCEPT}")
        self.assertEqual(pm["status"], "partial")
        self.assertTrue(pm["active"])
        self.assertEqual(pm["usage"], good)


if __name__ == "__main__":
    unittest.main()
