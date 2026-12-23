import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "wait_turn.py"
SESSION_ID = "d2f8b0d1-a59f-4f1f-94bd-21dbd5f66e07"


class WaitTurnTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.sessions = self.root / "sessions"
        self.sessions.mkdir()
        self.order = self.root / "orders" / "request.md"
        self.order.parent.mkdir()
        self.order.write_text("request", encoding="utf-8")
        self.since = int(time.time())

    def tearDown(self):
        self.temporary_directory.cleanup()

    def write_rollout(self, messages, *, session_id=SESSION_ID, modified_at=None):
        rollout = self.sessions / "2026" / "12" / "21" / f"rollout-2026-12-21T00-00-00-000Z-{session_id}.jsonl"
        rollout.parent.mkdir(parents=True, exist_ok=True)
        with rollout.open("w", encoding="utf-8") as stream:
            for message in messages:
                stream.write(json.dumps(message) + "\n")
        if modified_at is not None:
            os.utime(rollout, (modified_at, modified_at))
        return rollout

    def user_message(self, text):
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "type": "response_item",
            "payload": {
                "role": "user",
                "content": [{"type": "input_text", "text": text}],
            },
        }

    def event_message(self, event_type, **payload):
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "type": "event_msg",
            "payload": {"type": event_type, **payload},
        }

    def run_wait_turn(self, *, stall=1, timeout=5, interval=0.01, since=None):
        process = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--order", str(self.order.resolve()),
                "--since", str(self.since if since is None else since),
                "--sessions-dir", str(self.sessions),
                "--stall", str(stall),
                "--timeout", str(timeout),
                "--interval", str(interval),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(len(process.stdout.splitlines()), 1)
        return json.loads(process.stdout)

    def matching_user_message(self):
        return self.user_message(f"{self.order.resolve()} を読み、その指示に従って作業してください。")

    def test_done_returns_session_id_rollout_and_last_agent_message(self):
        rollout = self.write_rollout([
            self.matching_user_message(),
            self.event_message("task_complete", last_agent_message="Finished the requested work."),
        ])

        result = self.run_wait_turn()

        self.assertEqual(result, {
            "result": "done",
            "session_id": SESSION_ID,
            "rollout": str(rollout.resolve()),
            "last_agent_message": "Finished the requested work.",
        })

    def at_offset(self, message, seconds):
        message["timestamp"] = datetime.fromtimestamp(self.since + seconds, timezone.utc).isoformat()
        return message

    def test_previous_completion_in_submission_second_does_not_finish_order(self):
        messages = [
            self.at_offset(self.user_message("Previous request"), -1),
            self.at_offset(self.event_message("task_complete", last_agent_message="OLD REPORT"), 0.2),
            self.at_offset(self.matching_user_message(), 0.55),
        ]
        self.write_rollout(messages)

        result = self.run_wait_turn(timeout=0)
        self.assertEqual(result["result"], "timeout")
        self.assertEqual(result["session_id"], SESSION_ID)
        self.assertIsNone(result["last_agent_message"])

        self.write_rollout(messages + [
            self.at_offset(self.event_message("task_complete", last_agent_message="NEW REPORT"), 0.8),
        ])
        result = self.run_wait_turn(timeout=0)
        self.assertEqual(result["result"], "done")
        self.assertEqual(result["last_agent_message"], "NEW REPORT")

    def test_order_before_since_does_not_match_later_turn(self):
        self.write_rollout([
            self.at_offset(self.matching_user_message(), -2),
            self.at_offset(self.event_message("task_complete"), -1),
            self.user_message("Another request"),
            self.event_message("task_complete", last_agent_message="UNRELATED REPORT"),
        ])

        result = self.run_wait_turn(stall=0)
        self.assertEqual(result["result"], "nolog")
        self.assertIsNone(result["session_id"])

    def test_later_completion_does_not_replace_abort(self):
        self.write_rollout([
            self.matching_user_message(),
            self.event_message("turn_aborted"),
            self.user_message("Another request"),
            self.event_message("task_complete", last_agent_message="UNRELATED REPORT"),
        ])

        result = self.run_wait_turn(timeout=0)
        self.assertEqual(result["result"], "aborted")
        self.assertIsNone(result["last_agent_message"])

    def test_unfinished_order_does_not_inherit_next_turn_result(self):
        for boundary in (self.user_message("Another request"), self.event_message("task_started")):
            with self.subTest(boundary=boundary):
                self.write_rollout([
                    self.matching_user_message(),
                    boundary,
                    self.event_message("task_complete"),
                ])
                self.assertEqual(self.run_wait_turn(timeout=0)["result"], "timeout")

    def test_terminal_event_with_different_turn_id_is_ignored(self):
        self.write_rollout([
            self.event_message("task_started", turn_id="target"),
            self.matching_user_message(),
            self.event_message("turn_aborted", turn_id="other"),
        ])

        self.assertEqual(self.run_wait_turn(timeout=0)["result"], "timeout")

    def test_matching_completion_survives_later_abort(self):
        self.write_rollout([
            self.event_message("task_started", turn_id="target"),
            self.matching_user_message(),
            self.event_message("task_complete", turn_id="target", last_agent_message="NEW REPORT"),
            self.event_message("task_started", turn_id="other"),
            self.user_message("Another request"),
            self.event_message("turn_aborted", turn_id="other"),
        ])

        result = self.run_wait_turn(timeout=0)
        self.assertEqual(result["result"], "done")
        self.assertEqual(result["last_agent_message"], "NEW REPORT")

    def test_aborted_returns_aborted_result(self):
        self.write_rollout([
            self.matching_user_message(),
            self.event_message("turn_aborted"),
        ])

        result = self.run_wait_turn()

        self.assertEqual(result["result"], "aborted")
        self.assertEqual(result["session_id"], SESSION_ID)
        self.assertIsNone(result["last_agent_message"])

    def test_stalled_returns_matching_rollout(self):
        since = int(time.time()) - 10
        rollout = self.write_rollout(
            [self.matching_user_message()],
            modified_at=time.time() - 5,
        )

        result = self.run_wait_turn(stall=1, timeout=60, since=since)

        self.assertEqual(result["result"], "stalled")
        self.assertEqual(result["session_id"], SESSION_ID)
        self.assertEqual(result["rollout"], str(rollout.resolve()))

    def test_nolog_returns_when_no_matching_rollout_appears(self):
        result = self.run_wait_turn(stall=0.02, timeout=5)

        self.assertEqual(result, {
            "result": "nolog",
            "session_id": None,
            "rollout": None,
            "last_agent_message": None,
        })

    def test_timeout_returns_when_matching_rollout_is_still_active(self):
        rollout = self.write_rollout([self.matching_user_message()])

        result = self.run_wait_turn(stall=60, timeout=0)

        self.assertEqual(result["result"], "timeout")
        self.assertEqual(result["session_id"], SESSION_ID)
        self.assertEqual(result["rollout"], str(rollout.resolve()))

    def test_rollout_without_order_path_is_ignored(self):
        self.write_rollout([
            self.user_message("Do unrelated work."),
            self.event_message("task_complete", last_agent_message="Unrelated completion."),
        ])

        result = self.run_wait_turn(stall=0.02, timeout=5)

        self.assertEqual(result["result"], "nolog")
        self.assertIsNone(result["session_id"])
        self.assertIsNone(result["rollout"])


if __name__ == "__main__":
    unittest.main()
