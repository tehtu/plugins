"""Multi-harness evaluation runner CLI."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Sequence

from .adapters import ADAPTER_REGISTRY, get_adapter
from .grader import grade_deterministic, grade_llm_rubric
from .models import EvalResult, EvalSpec, ExecutionTranscript, ToolCall, TurnTranscript
from .reporter import build_markdown_report, write_reports
from .spec_loader import (
    SpecValidationError,
    discover_plugin_skills,
    load_all_specs,
    validate_plugin_bundle,
)
from .sync import sync_claude_evals

DEFAULT_REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SPECS_DIR = DEFAULT_REPO_ROOT / "evals" / "specs"
DEFAULT_PLUGIN_DIR = DEFAULT_REPO_ROOT / "plugins" / "tehtu-accounts"
DEFAULT_OUTPUT_DIR = DEFAULT_REPO_ROOT / "evals" / "results"


def load_replay_transcript(
    replay_dir: Path,
    spec: EvalSpec,
    host_id: str,
    allowed_tools: tuple[str, ...],
) -> ExecutionTranscript:
    """Load a recorded transcript JSON file for offline replay grading.

    Looks for `<replay_dir>/<host_id>/<eval_id>.json`, then `<replay_dir>/<eval_id>.json`.
    """
    candidates = [
        replay_dir / host_id / f"{spec.id}.json",
        replay_dir / f"{spec.id}.json",
    ]
    path = next((p for p in candidates if p.is_file()), None)
    if path is None:
        return ExecutionTranscript(
            eval_id=spec.id,
            host_id=host_id,
            mode="replay",
            allowed_tools=allowed_tools,
            skipped=True,
            skip_reason=f"No replay fixture found in {replay_dir} for {host_id}/{spec.id}",
        )

    raw = json.loads(path.read_text(encoding="utf-8"))
    turns: list[TurnTranscript] = []
    for idx, t in enumerate(raw.get("turns", []), start=1):
        calls = tuple(
            ToolCall(
                name=str(c["name"]),
                raw_name=c.get("raw_name"),
                arguments=c.get("arguments") or {},
                turn_index=int(c.get("turn_index", idx)),
            )
            for c in t.get("tool_calls", [])
        )
        turns.append(
            TurnTranscript(
                turn_index=int(t.get("turn_index", idx)),
                user_prompt=str(t.get("user_prompt", "")),
                assistant_response=str(t.get("assistant_response", "")),
                tool_calls=calls,
                command=tuple(t.get("command", ())),
                exit_code=int(t.get("exit_code", 0)),
            )
        )
    return ExecutionTranscript(
        eval_id=spec.id,
        host_id=host_id,
        mode="replay",
        turns=tuple(turns),
        allowed_tools=allowed_tools,
        session_id=raw.get("session_id"),
    )


def run_suite(
    specs: list[EvalSpec],
    hosts: list[str],
    plugin_dir: Path,
    mode: str = "live",
    grader_mode: str = "hybrid",
    replay_dir: Path | None = None,
    judge_cmd: str | None = None,
    timeout_seconds: int = 180,
) -> list[EvalResult]:
    """Run all selected eval specs across the target hosts and grade transcripts."""
    results: list[EvalResult] = []

    for host_id in hosts:
        adapter = get_adapter(host_id)
        for spec in specs:
            start = time.monotonic()
            allowed_tools = tuple(adapter.resolve_allowed_tools(spec.tool_capabilities))

            if mode == "replay":
                applicable, reason = adapter.is_applicable(spec)
                if not applicable:
                    transcript = ExecutionTranscript(
                        eval_id=spec.id,
                        host_id=host_id,
                        mode="replay",
                        allowed_tools=allowed_tools,
                        skipped=True,
                        skip_reason=reason,
                    )
                elif replay_dir is None:
                    transcript = ExecutionTranscript(
                        eval_id=spec.id,
                        host_id=host_id,
                        mode="replay",
                        allowed_tools=allowed_tools,
                        error="--replay-dir is required when --mode replay is used",
                    )
                else:
                    transcript = load_replay_transcript(
                        replay_dir, spec, host_id, allowed_tools
                    )
            else:
                transcript = adapter.execute(
                    spec=spec,
                    plugin_dir=plugin_dir,
                    mode=mode,
                    timeout_seconds=timeout_seconds,
                )

            det_grade = grade_deterministic(spec, transcript)
            if transcript.skipped:
                llm_grade = grade_llm_rubric(spec, transcript, grader_mode="deterministic")
                status = "skipped"
            elif transcript.error:
                llm_grade = grade_llm_rubric(spec, transcript, grader_mode="deterministic")
                status = "error"
            elif mode == "dry-run":
                llm_grade = grade_llm_rubric(spec, transcript, grader_mode="deterministic")
                status = "dry_run"
            else:
                llm_grade = grade_llm_rubric(
                    spec, transcript, grader_mode=grader_mode, judge_cmd=judge_cmd
                )
                if not det_grade.passed:
                    status = "failed"
                elif llm_grade.status == "failed":
                    status = "failed"
                elif llm_grade.status == "error":
                    status = "error"
                else:
                    status = "passed"

            elapsed = time.monotonic() - start
            results.append(
                EvalResult(
                    eval_id=spec.id,
                    skill=spec.skill,
                    category=spec.category,
                    host_id=host_id,
                    status=status,
                    deterministic=det_grade,
                    llm=llm_grade,
                    transcript=transcript,
                    duration_seconds=elapsed,
                )
            )

    return results


def _filter_specs(
    specs: list[EvalSpec],
    eval_ids: str | None = None,
    skill: str | None = None,
    category: str | None = None,
) -> list[EvalSpec]:
    filtered = list(specs)
    if eval_ids:
        wanted = {item.strip() for item in eval_ids.split(",") if item.strip()}
        filtered = [s for s in filtered if s.id in wanted]
    if skill:
        filtered = [s for s in filtered if skill in s.skills]
    if category:
        filtered = [s for s in filtered if s.category == category]
    return filtered


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tehtu-evals",
        description="Harness-agnostic eval runner and Claude wrapper sync for Tehtu plugins.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # list
    p_list = sub.add_parser("list", help="List portable eval specs and skill coverage.")
    p_list.add_argument("--specs-dir", type=Path, default=DEFAULT_SPECS_DIR)
    p_list.add_argument("--plugin-dir", type=Path, default=DEFAULT_PLUGIN_DIR)

    # validate
    p_val = sub.add_parser(
        "validate",
        help="Validate portable specs, skill coverage, Claude wrapper sync, and plugin hygiene.",
    )
    p_val.add_argument("--specs-dir", type=Path, default=DEFAULT_SPECS_DIR)
    p_val.add_argument("--plugin-dir", type=Path, default=DEFAULT_PLUGIN_DIR)
    p_val.add_argument("--repo-root", type=Path, default=DEFAULT_REPO_ROOT)

    # sync
    p_sync = sub.add_parser(
        "sync",
        help="Regenerate Claude-compatible prompt.md and graders/checks.md from portable specs.",
    )
    p_sync.add_argument("--specs-dir", type=Path, default=DEFAULT_SPECS_DIR)
    p_sync.add_argument("--plugin-dir", type=Path, default=DEFAULT_PLUGIN_DIR)
    p_sync.add_argument(
        "--check",
        action="store_true",
        help="Fail with non-zero exit code if any Claude wrapper is out of sync.",
    )

    # run
    p_run = sub.add_parser(
        "run",
        help="Run portable eval specs across Claude, Codex, and/or Google Antigravity.",
    )
    p_run.add_argument(
        "--hosts",
        default="claude,codex,antigravity",
        help="Comma-separated target hosts (default: claude,codex,antigravity).",
    )
    p_run.add_argument("--evals", default=None, help="Comma-separated eval IDs to run.")
    p_run.add_argument("--skill", default=None, help="Filter evals by skill name.")
    p_run.add_argument("--category", default=None, help="Filter evals by category.")
    p_run.add_argument("--specs-dir", type=Path, default=DEFAULT_SPECS_DIR)
    p_run.add_argument("--plugin-dir", type=Path, default=DEFAULT_PLUGIN_DIR)
    p_run.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    p_run.add_argument(
        "--mode",
        choices=("live", "dry-run", "replay"),
        default="live",
        help="Execution mode: live CLI invocation, dry-run command preview, or offline replay.",
    )
    p_run.add_argument(
        "--grader",
        choices=("hybrid", "deterministic"),
        default="hybrid",
        help="Grading mode: hybrid (deterministic + LLM rubric) or deterministic only.",
    )
    p_run.add_argument(
        "--replay-dir",
        type=Path,
        default=None,
        help="Directory containing recorded transcript JSON fixtures for --mode replay.",
    )
    p_run.add_argument(
        "--judge-cmd",
        default=None,
        help="Optional CLI command for LLM rubric grading (e.g. 'claude -p').",
    )
    p_run.add_argument("--timeout", type=int, default=180, help="Per-turn timeout in seconds.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.command == "list":
        specs = load_all_specs(args.specs_dir)
        plugin_skills = discover_plugin_skills(args.plugin_dir)
        print(f"Portable eval specs ({len(specs)}) covering {len(plugin_skills)} plugin skills:\n")
        for spec in specs:
            turns_label = f"{len(spec.turns)} turn(s)"
            print(
                f"  - {spec.id:36s} skill={spec.skill:26s} "
                f"category={spec.category:10s} {turns_label}"
            )
        return 0

    if args.command == "validate":
        try:
            specs = load_all_specs(args.specs_dir)
        except SpecValidationError as exc:
            print(f"Spec validation failed:\n{exc}", file=sys.stderr)
            return 1

        errors = validate_plugin_bundle(args.repo_root, args.plugin_dir, specs)
        sync_drift = sync_claude_evals(specs, args.plugin_dir / "evals", check_only=True)
        errors.extend(sync_drift)

        if errors:
            print("Validation failed:", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1

        plugin_skills = discover_plugin_skills(args.plugin_dir)
        print(
            f"Validation passed: {len(specs)} portable specs, "
            f"{len(plugin_skills)}/{len(plugin_skills)} skills covered, "
            "Claude wrappers in sync, plugin bundle clean."
        )
        return 0

    if args.command == "sync":
        specs = load_all_specs(args.specs_dir)
        changes = sync_claude_evals(specs, args.plugin_dir / "evals", check_only=args.check)
        if args.check:
            if changes:
                print("Claude eval wrappers are out of sync:", file=sys.stderr)
                for msg in changes:
                    print(f"  - {msg}", file=sys.stderr)
                return 1
            print(f"All {len(specs)} Claude eval wrappers are in sync.")
            return 0
        if changes:
            for msg in changes:
                print(f"Updated: {msg}")
        print(f"Synced {len(specs)} Claude eval wrappers into {args.plugin_dir / 'evals'}.")
        return 0

    if args.command == "run":
        specs = load_all_specs(args.specs_dir)
        selected = _filter_specs(specs, args.evals, args.skill, args.category)
        if not selected:
            print("No eval specs matched the provided filters.", file=sys.stderr)
            return 1

        hosts = [h.strip() for h in args.hosts.split(",") if h.strip()]
        for h in hosts:
            if h not in ADAPTER_REGISTRY:
                print(
                    f"Unknown host '{h}'. Supported hosts: {', '.join(ADAPTER_REGISTRY)}",
                    file=sys.stderr,
                )
                return 1

        results = run_suite(
            specs=selected,
            hosts=hosts,
            plugin_dir=args.plugin_dir,
            mode=args.mode,
            grader_mode=args.grader,
            replay_dir=args.replay_dir,
            judge_cmd=args.judge_cmd,
            timeout_seconds=args.timeout,
        )

        json_path, md_path = write_reports(
            output_dir=args.output_dir,
            specs=selected,
            hosts=hosts,
            results=results,
            mode=args.mode,
            grader_mode=args.grader,
        )
        print(build_markdown_report(selected, hosts, results, args.mode, args.grader))
        print(f"Reports written to:\n  - {json_path}\n  - {md_path}")

        has_failures = any(r.status in ("failed", "error") for r in results)
        return 1 if has_failures else 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
