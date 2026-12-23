#!/usr/bin/env python3
"""Wait for a Codex turn recorded in a rollout log."""

import argparse
import json
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


SESSION_ID_PATTERN = re.compile(
    r"-([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12})\.jsonl$"
)


@dataclass
class RolloutState:
    path: Path
    modified_at: float
    session_id: Optional[str]
    terminal_result: Optional[str]
    last_agent_message: Optional[str]


def parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--order", required=True, help="absolute path to the order file")
    parser.add_argument("--since", required=True, type=float, help="order submission time as epoch seconds")
    parser.add_argument(
        "--sessions-dir",
        default="~/.codex/sessions",
        help="Codex sessions directory",
    )
    parser.add_argument("--stall", type=float, default=120, help="idle rollout age in seconds")
    parser.add_argument("--timeout", type=float, default=1800, help="maximum wait in seconds")
    parser.add_argument("--interval", type=float, default=5, help="poll interval in seconds")
    return parser.parse_args()


def timestamp_is_since(value: Any, since: float) -> bool:
    if not isinstance(value, str):
        return False
    try:
        timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    return timestamp.timestamp() >= since


def input_contains_order(payload: Dict[str, Any], order: str) -> bool:
    content = payload.get("content")
    if not isinstance(content, list):
        return False
    return any(
        isinstance(item, dict)
        and item.get("type") == "input_text"
        and isinstance(item.get("text"), str)
        and order in item["text"]
        for item in content
    )


def inspect_rollout(path: Path, order: str, since: float) -> Optional[RolloutState]:
    try:
        modified_at = path.stat().st_mtime
        with path.open(encoding="utf-8") as stream:
            turn_id = None
            matched_order = False
            terminal_result = None
            last_agent_message = None
            for line in stream:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(event, dict):
                    continue

                payload = event.get("payload")
                if not isinstance(payload, dict):
                    continue

                if event.get("type") == "response_item" and payload.get("role") == "user":
                    # A later request must not supply a missing terminal event.
                    if matched_order:
                        break
                    matched_order = input_contains_order(payload, order) and timestamp_is_since(
                        event.get("timestamp"), since
                    )
                    continue

                if event.get("type") != "event_msg":
                    continue
                event_type = payload.get("type")
                if event_type == "task_started":
                    if matched_order:
                        break
                    turn_id = payload.get("turn_id")
                    continue
                if event_type not in {"task_complete", "turn_aborted"}:
                    continue
                if turn_id is not None and payload.get("turn_id") not in (None, turn_id):
                    continue
                turn_id = None
                if matched_order and timestamp_is_since(event.get("timestamp"), since):
                    terminal_result = "done" if event_type == "task_complete" else "aborted"
                    message = payload.get("last_agent_message")
                    last_agent_message = message if isinstance(message, str) else None
                    break
    except OSError:
        return None

    if not matched_order:
        return None

    match = SESSION_ID_PATTERN.search(path.name)
    session_id = match.group(1) if match else None
    return RolloutState(
        path=path,
        modified_at=modified_at,
        session_id=session_id,
        terminal_result=terminal_result,
        last_agent_message=last_agent_message,
    )


def find_matching_rollout(sessions_dir: Path, order: str, since: float) -> Optional[RolloutState]:
    try:
        paths = sessions_dir.rglob("rollout-*.jsonl")
        candidates = []
        for path in paths:
            try:
                if path.stat().st_mtime < since:
                    continue
            except OSError:
                continue
            state = inspect_rollout(path, order, since)
            if state is not None:
                candidates.append(state)
    except OSError:
        return None

    if not candidates:
        return None
    return max(candidates, key=lambda state: state.modified_at)


def result_payload(result, rollout=None):
    return {
        "result": result,
        "session_id": rollout.session_id if rollout else None,
        "rollout": str(rollout.path) if rollout else None,
        "last_agent_message": rollout.last_agent_message if rollout else None,
    }


def wait_for_turn(order: str, since: float, sessions_dir: Path, stall: float, timeout: float, interval: float):
    deadline = since + timeout
    while True:
        rollout = find_matching_rollout(sessions_dir, order, since)
        if rollout and rollout.terminal_result:
            return result_payload(rollout.terminal_result, rollout)

        now = time.time()
        if now >= deadline:
            return result_payload("timeout", rollout)
        if rollout and now - rollout.modified_at >= stall:
            return result_payload("stalled", rollout)
        if not rollout and now - since >= stall:
            return result_payload("nolog")

        delay = min(max(interval, 0.01), deadline - now)
        time.sleep(delay)


def main():
    arguments = parse_arguments()
    order = str(Path(arguments.order).expanduser().resolve())
    sessions_dir = Path(arguments.sessions_dir).expanduser().resolve()
    result = wait_for_turn(
        order=order,
        since=arguments.since,
        sessions_dir=sessions_dir,
        stall=arguments.stall,
        timeout=arguments.timeout,
        interval=arguments.interval,
    )
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
