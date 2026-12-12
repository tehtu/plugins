"""Structured JSON and Markdown matrix report generation for multi-harness eval runs."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .models import EvalResult, EvalSpec


def build_json_report(
    specs: list[EvalSpec],
    hosts: list[str],
    results: list[EvalResult],
    mode: str,
    grader_mode: str,
) -> dict[str, Any]:
    """Build a structured JSON-serializable report dictionary."""
    by_host: dict[str, dict[str, int]] = {}
    for host in hosts:
        host_results = [r for r in results if r.host_id == host]
        by_host[host] = {
            "total": len(host_results),
            "passed": sum(1 for r in host_results if r.status == "passed"),
            "failed": sum(1 for r in host_results if r.status == "failed"),
            "skipped": sum(1 for r in host_results if r.status == "skipped"),
            "dry_run": sum(1 for r in host_results if r.status == "dry_run"),
            "error": sum(1 for r in host_results if r.status == "error"),
        }

    covered_skills = sorted({s for spec in specs for s in spec.skills})

    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": mode,
        "grader_mode": grader_mode,
        "hosts": hosts,
        "eval_count": len(specs),
        "covered_skills": covered_skills,
        "summary_by_host": by_host,
        "results": [
            {
                "eval_id": r.eval_id,
                "skill": r.skill,
                "category": r.category,
                "host_id": r.host_id,
                "status": r.status,
                "duration_seconds": round(r.duration_seconds, 3),
                "allowed_tools": list(r.transcript.allowed_tools),
                "skip_reason": r.transcript.skip_reason,
                "error": r.transcript.error,
                "deterministic": {
                    "passed": r.deterministic.passed,
                    "violations": [
                        {
                            "check_type": v.check_type,
                            "message": v.message,
                            "turn_index": v.turn_index,
                            "tool_name": v.tool_name,
                        }
                        for v in r.deterministic.violations
                    ],
                },
                "llm": {
                    "status": r.llm.status,
                    "rationale": r.llm.rationale,
                    "judge_backend": r.llm.judge_backend,
                },
                "turns": [
                    {
                        "turn_index": t.turn_index,
                        "user_prompt": t.user_prompt,
                        "command": list(t.command),
                        "tool_calls": [
                            {
                                "name": c.name,
                                "raw_name": c.raw_name,
                                "arguments": c.arguments,
                                "turn_index": c.turn_index,
                            }
                            for c in t.tool_calls
                        ],
                        "exit_code": t.exit_code,
                    }
                    for t in r.transcript.turns
                ],
            }
            for r in results
        ],
    }


def _status_badge(status: str) -> str:
    return {
        "passed": "PASS",
        "failed": "FAIL",
        "skipped": "SKIP",
        "dry_run": "DRY-RUN",
        "error": "ERROR",
    }.get(status, status.upper())


def build_markdown_report(
    specs: list[EvalSpec],
    hosts: list[str],
    results: list[EvalResult],
    mode: str,
    grader_mode: str,
) -> str:
    """Build a human-readable Markdown pass/fail matrix report."""
    lookup: dict[tuple[str, str], EvalResult] = {
        (r.eval_id, r.host_id): r for r in results
    }

    lines: list[str] = [
        "# Tehtu Accounts Cross-Harness Evaluation Report",
        "",
        f"- **Mode:** `{mode}`",
        f"- **Grader:** `{grader_mode}`",
        f"- **Hosts:** {', '.join(f'`{h}`' for h in hosts)}",
        f"- **Evals:** {len(specs)}",
        "",
        "## Per-Host Pass/Fail Matrix",
        "",
    ]

    header = "| Eval ID | Skill | Category | " + " | ".join(hosts) + " |"
    sep = "| --- | --- | --- | " + " | ".join("---" for _ in hosts) + " |"
    lines.extend([header, sep])

    for spec in specs:
        row_cells = [f"`{spec.id}`", f"`{spec.skill}`", spec.category]
        for host in hosts:
            res = lookup.get((spec.id, host))
            row_cells.append(_status_badge(res.status) if res else "-")
        lines.append("| " + " | ".join(row_cells) + " |")

    lines.extend(["", "## Summary by Host", ""])
    lines.append("| Host | Passed | Failed | Skipped | Dry-Run | Error | Total |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for host in hosts:
        hres = [r for r in results if r.host_id == host]
        passed = sum(1 for r in hres if r.status == "passed")
        failed = sum(1 for r in hres if r.status == "failed")
        skipped = sum(1 for r in hres if r.status == "skipped")
        dry_run = sum(1 for r in hres if r.status == "dry_run")
        error = sum(1 for r in hres if r.status == "error")
        lines.append(
            f"| `{host}` | {passed} | {failed} | {skipped} | {dry_run} | {error} | {len(hres)} |"
        )

    failures = [r for r in results if r.status in ("failed", "error")]
    if failures:
        lines.extend(["", "## Failures and Errors", ""])
        for res in failures:
            lines.append(f"### `{res.eval_id}` on `{res.host_id}` ({_status_badge(res.status)})")
            if res.transcript.error:
                lines.append(f"- **Execution error:** {res.transcript.error}")
            for v in res.deterministic.violations:
                lines.append(f"- **Deterministic violation (`{v.check_type}`):** {v.message}")
            if res.llm.status in ("failed", "error"):
                lines.append(f"- **LLM rubric ({res.llm.status}):** {res.llm.rationale}")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_reports(
    output_dir: Path,
    specs: list[EvalSpec],
    hosts: list[str],
    results: list[EvalResult],
    mode: str,
    grader_mode: str,
) -> tuple[Path, Path]:
    """Write report.json and report.md into output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "report.json"
    md_path = output_dir / "report.md"

    json_payload = build_json_report(specs, hosts, results, mode, grader_mode)
    md_content = build_markdown_report(specs, hosts, results, mode, grader_mode)

    json_path.write_text(json.dumps(json_payload, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(md_content, encoding="utf-8")
    return json_path, md_path
