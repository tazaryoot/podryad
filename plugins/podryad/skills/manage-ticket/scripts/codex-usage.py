#!/usr/bin/env python3
import argparse
import json
import os
import re
import stat
import tempfile
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import quote
from uuid import UUID


FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens")
ZERO = (0, 0, 0)
PHASES = {"acceptance": "through acceptance", "closure": "after acceptance", "full": "for the full run"}
SOURCE = "Codex local session logs"


def thread_id(value):
    try:
        return str(UUID(value))
    except ValueError as error:
        raise argparse.ArgumentTypeError("expected a Codex UUID") from error


def turn_ref(value):
    parts = value.split(":")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("expected THREAD_ID:TURN_ID")
    return tuple(thread_id(part) for part in parts)


def usage_counts(usage):
    if isinstance(usage, dict):
        counts = tuple(usage.get(key) for key in FIELDS)
        if all(type(count) is int and count >= 0 for count in counts) and counts[1] <= counts[0]:
            return counts
    return None


@dataclass
class Turn:
    id: str
    root: str
    model: Optional[str] = None
    effort: Optional[str] = None
    active: bool = True
    usage: tuple = ZERO
    samples: int = 0
    gaps: bool = False
    recorded_usage: tuple = ZERO
    responses: set = field(default_factory=set)
    record_gaps: bool = False
    agents: dict = field(default_factory=dict)


def open_rollout(home, thread):
    pattern = f"rollout-*-{thread}.jsonl"
    matches = sorted((home / "sessions").glob(f"*/*/*/{pattern}"))
    if not matches:
        matches = sorted((home / "archived_sessions").glob(pattern))
    if len(matches) != 1:
        raise ValueError("no readable local Codex rollout found" if not matches else "multiple Codex rollouts found")
    return matches[0].open("rb")


def read_turns(home, thread):
    turns = {}
    current = None
    previous = ZERO
    verified = False
    with open_rollout(home, thread) as rollout:
        for line in rollout:
            if not line.endswith(b"\n"):
                break  # A live writer can leave the final event incomplete.
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("unrecognized Codex rollout format")
            kind = row.get("type")
            payload = row.get("payload", {})
            if not isinstance(payload, dict):
                continue
            if kind == "session_meta":
                verified = verified or payload.get("id") == thread
            elif kind == "turn_context" and (turn := turns.get(payload.get("turn_id"))):
                turn.model = payload.get("model")
                turn.effort = payload.get("effort") or payload.get("reasoning_effort")
            elif kind == "token_usage_record" and payload.get("thread_id") == thread:
                turn = turns.get(payload.get("turn_id"))
                if turn:
                    response = payload.get("response_id")
                    usage = usage_counts(payload.get("usage"))
                    if not isinstance(response, str) or not response or usage is None:
                        turn.record_gaps = True
                    elif response not in turn.responses:
                        turn.responses.add(response)
                        turn.recorded_usage = tuple(a + b for a, b in zip(turn.recorded_usage, usage))
            elif kind == "event_msg":
                event = payload.get("type")
                if event == "task_started":
                    turn_id = payload["turn_id"]
                    current = turns.setdefault(turn_id, Turn(turn_id, payload.get("root_turn_id") or turn_id))
                    current.active = True
                elif event in ("task_complete", "turn_aborted") and (turn := turns.get(payload.get("turn_id"))):
                    turn.active = False
                    if turn is current:
                        current = None
                elif event == "item_completed" and (turn := turns.get(payload.get("turn_id"))):
                    item = payload.get("item")
                    if isinstance(item, dict) and item.get("type") == "SubAgentActivity":
                        name, agent_thread = item.get("agent_path"), item.get("agent_thread_id")
                        if isinstance(name, str) and isinstance(agent_thread, str):
                            try:
                                turn.agents.setdefault(name, set()).add(str(UUID(agent_thread)))
                            except ValueError:
                                continue
                elif event == "token_count" and isinstance(info := payload.get("info"), dict):
                    total = usage_counts(info.get("total_token_usage"))
                    last = usage_counts(info.get("last_token_usage"))
                    if total is not None and total == previous:
                        continue  # Codex repeats a cumulative snapshot in some events.
                    delta = None
                    if total is not None and previous is not None:
                        delta = tuple(a - b for a, b in zip(total, previous))
                    if current:
                        if last is not None and last in (delta, total):
                            current.usage = tuple(a + b for a, b in zip(current.usage, last))
                            current.samples += 1
                        else:
                            current.gaps = True
                    previous = total
    if not verified:
        raise ValueError("rollout metadata does not match the requested thread")
    for turn in turns.values():
        if turn.responses:
            turn.usage = turn.recorded_usage
            turn.samples = len(turn.responses)
            turn.gaps = turn.record_gaps
    return turns


def settings_for(turns):
    settings = sorted({(turn.model or "unknown", turn.effort or "unknown") for turn in turns if turn.model or turn.effort})
    return [{"model": model, "effort": effort} for model, effort in settings]


def measure(role, turns, reasons):
    reasons = list(reasons)
    sampled = [turn for turn in turns if turn.samples]
    if any(turn.gaps for turn in turns):
        reasons.append("some token events could not be attributed safely")
    if any(not turn.samples and turn.model for turn in turns):
        reasons.append("some selected turns have no recorded token samples")
    if not sampled and not reasons:
        reasons.append("no recorded token samples in selected turns")
    counts = tuple(sum(turn.usage[index] for turn in sampled) for index in range(len(FIELDS)))
    return {
        "role": role,
        "status": "partial" if sampled and reasons else "available" if sampled else "unavailable",
        "settings": settings_for(turns),
        "usage": dict(zip(FIELDS, counts)) if sampled else None,
        "reasons": reasons,
        "active": any(turn.active for turn in turns),
    }


def read_selected(home, refs):
    selections = defaultdict(set)
    for thread, turn in refs:
        selections[thread].add(turn)
    selected = []
    reasons = []
    for thread, ids in selections.items():
        try:
            turns = read_turns(home, thread)
        except (OSError, ValueError, KeyError) as error:
            reasons.append(log_error(error))
            continue
        selected.extend(turns[turn] for turn in sorted(ids & turns.keys()))
        if ids - turns.keys():
            reasons.append("some requested turns were absent from the rollout")
    return selected, sorted(set(reasons))


def log_error(error):
    if isinstance(error, OSError):
        return f"unable to read Codex rollout ({error.strerror or type(error).__name__})"
    if isinstance(error, (json.JSONDecodeError, UnicodeError, KeyError)):
        return "unrecognized Codex rollout format"
    return str(error)


def collect(args):
    shared_refs = set(args.shared_pm_turn)
    pm_turns, pm_errors = read_selected(args.home, (ref for ref in args.pm_turn if ref not in shared_refs))
    shared_turns, shared_errors = read_selected(args.home, args.shared_pm_turn)
    pm_threads = {thread for thread, _ in [*args.pm_turn, *args.shared_pm_turn]}
    pm_references = {turn.id for turn in pm_turns + shared_turns}
    roots = pm_references | {turn.root for turn in pm_turns + shared_turns}
    pm = measure("PM", pm_turns, pm_errors)
    if shared_refs:
        if not pm_turns and not pm_errors:
            pm["status"] = "shared"
            pm["reasons"] = []
            pm["settings"] = settings_for(shared_turns)
        pm["reasons"].append("shared PM turns are counted in the run record")
    reports = [pm]

    resolved = {
        name: sorted({agent for turn in pm_turns + shared_turns for agent in turn.agents.get(name, ())})
        for name in args.worker_agent
    }
    explicit = defaultdict(list)
    for worker, turn in args.worker_turn:
        explicit[worker].append((worker, turn))
    workers = list(dict.fromkeys([*args.worker, *explicit, *(agent for ids in resolved.values() for agent in ids)]))
    unresolved = sum(not ids for ids in resolved.values())
    if not workers and not unresolved:
        reports.append(measure("Implementer", [], ["no implementer Codex thread ID was supplied"]))
    for index, worker in enumerate(workers, start=1):
        role = "Implementer" if len(workers) + unresolved == 1 else f"Implementer {index}"
        if worker in pm_threads:
            selected, reasons = [], ["implementer and PM refer to the same Codex thread"]
        elif worker in explicit:
            selected, reasons = read_selected(args.home, explicit[worker])
        else:
            try:
                turns = read_turns(args.home, worker)
                selected = [turn for turn in turns.values() if turn.root in roots and turn.id not in pm_references]
                reasons = [] if selected else ["no implementer turns linked to the recorded PM turns"]
            except (OSError, ValueError, KeyError) as error:
                selected, reasons = [], [log_error(error)]
        reports.append(measure(role, selected, reasons + shared_errors if worker not in explicit else reasons))
    for index in range(len(workers) + 1, len(workers) + unresolved + 1):
        role = "Implementer" if len(workers) + unresolved == 1 else f"Implementer {index}"
        reports.append(measure(role, [], ["the implementer task was not found in the recorded PM turns"]))
    return {"source": SOURCE, "phase": args.phase, "roles": reports, "resolved_workers": resolved}


def collect_shared(args):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", args.run):
        raise ValueError("run ID must use letters, numbers, hyphens, or underscores")
    tickets = list(dict.fromkeys(args.ticket))
    if len(tickets) < 2:
        raise ValueError("a shared run needs at least two distinct ticket IDs")
    if any(not re.fullmatch(r"#?[a-zA-Z0-9][a-zA-Z0-9_.:/#-]*", ticket) for ticket in tickets):
        raise ValueError("expected ticket IDs such as #274 or PROJECT-274")
    turns, reasons = read_selected(args.home, args.shared_pm_turn)
    return {"source": SOURCE, "phase": "shared", "run": args.run, "tickets": tickets,
            "roles": [measure("PM", turns, reasons)]}


def table_cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def render(report):
    phase = report["phase"]
    heading = "Shared Codex PM usage for " + ", ".join(report["tickets"]) if phase == "shared" else f"Codex usage {PHASES[phase]}"
    rows = [
        f"**{heading}**",
        "",
        "| Role | Model / effort | Total input | Cached input | Output | Coverage |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]
    for role in report["roles"]:
        settings = ", ".join(f"{s['model']} / {s['effort']}" for s in role["settings"]) or "Unknown"
        counts = [f"{role['usage'][name]:,}" if role["usage"] else "—" for name in FIELDS]
        coverage = role["status"].capitalize()
        if role["active"]:
            coverage += " through collection"
        if role["reasons"]:
            coverage += ". " + "; ".join(role["reasons"])
        rows.append("| " + " | ".join(map(table_cell, [role["role"], settings, *counts, coverage])) + " |")
    rows += ["", "Source: local Codex session logs. Cached input is part of total input."]
    if phase == "full":
        rows.append("Full-run totals are cumulative across acceptance and closure.")
    if (shared_record := report.get("shared_record")):
        rows.append(f"Shared PM usage: [run record]({shared_record}).")
    return "\n".join(rows)


def write_entry(path, report):
    path = path.resolve(strict=True)
    original = path.read_text(encoding="utf-8")
    key = f"shared-{report['run']}" if report["phase"] == "shared" else report["phase"]
    start = f"<!-- podryad:codex-usage:{key}:start -->"
    end = f"<!-- podryad:codex-usage:{key}:end -->"
    block = f"{start}\n{render(report)}\n{end}"
    if start in original or end in original:
        if original.count(start) != 1 or original.count(end) != 1 or original.index(start) > original.index(end):
            raise ValueError("invalid or duplicate Codex usage markers in the routing entry")
        updated = original[:original.index(start)] + block + original[original.index(end) + len(end):]
    else:
        updated = original.rstrip("\n") + "\n\n" + block + "\n"
    if updated == original:
        return
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            file.write(updated)
        temporary.chmod(stat.S_IMODE(path.stat().st_mode))
        if path.read_text(encoding="utf-8") != original:
            raise ValueError("routing entry changed during collection; retry with the current entry")
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="Read ticket-scoped usage from local Codex session logs.")
    parser.add_argument("--home", type=Path, default=Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex"))
    commands = parser.add_subparsers(dest="command", required=True)
    current = commands.add_parser("current", help="Identify the ongoing PM turn")
    current.add_argument("--thread", type=thread_id, default=os.environ.get("CODEX_THREAD_ID"))
    report = commands.add_parser("report", help="Measure usage and optionally update an existing routing entry")
    report.add_argument("--pm-turn", type=turn_ref, action="append", default=[])
    report.add_argument("--shared-pm-turn", type=turn_ref, action="append", default=[])
    report.add_argument("--worker", type=thread_id, action="append", default=[])
    report.add_argument("--worker-agent", action="append", default=[])
    report.add_argument("--worker-turn", type=turn_ref, action="append", default=[])
    report.add_argument("--phase", choices=PHASES, required=True)
    report.add_argument("--routing-log", type=Path)
    report.add_argument("--shared-record", type=Path)
    shared = commands.add_parser("shared", help="Record a group's shared PM usage once")
    shared.add_argument("--run", required=True)
    shared.add_argument("--ticket", action="append", required=True)
    shared.add_argument("--shared-pm-turn", type=turn_ref, action="append", required=True)
    shared.add_argument("--routing-log", type=Path, required=True)
    args = parser.parse_args()
    args.home = args.home.expanduser()
    try:
        if args.command == "current":
            if not args.thread:
                raise ValueError("CODEX_THREAD_ID is absent; supply the current Codex thread ID")
            turns = read_turns(args.home, args.thread)
            active = next((turn for turn in reversed(turns.values()) if turn.active), None)
            if not active:
                raise ValueError("no active turn in the requested Codex rollout")
            print(f"{args.thread}:{active.id}")
            return
        result = collect_shared(args) if args.command == "shared" else collect(args)
        result["collected_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if args.routing_log:
            if result["phase"] in ("closure", "full") and any(role["active"] for role in result["roles"][1:]):
                result["write_status"] = "pending"
                print(json.dumps(result, indent=2))
                parser.exit(75, "codex-usage: an implementer turn is still active; retry after it finishes\n")
            if args.command == "report" and args.shared_record and args.shared_pm_turn:
                relative = os.path.relpath(args.shared_record.resolve(), args.routing_log.resolve().parent)
                result["shared_record"] = quote(Path(relative).as_posix())
            try:
                write_entry(args.routing_log, result)
            except OSError as error:
                raise ValueError(f"unable to update routing entry ({error.strerror or type(error).__name__})") from error
            result["write_status"] = "saved"
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"codex-usage: {log_error(error)}\n")


if __name__ == "__main__":
    main()
