"""Sync generator emitting Claude-compatible prompt.md and graders/checks.md wrappers."""

from __future__ import annotations

from pathlib import Path

from .adapters import ClaudeAdapter
from .models import EvalSpec


def render_claude_prompt(spec: EvalSpec) -> str:
    """Render a Claude plugin eval prompt.md file from a portable spec."""
    adapter = ClaudeAdapter()
    allowed_tools = adapter.resolve_allowed_tools(spec.tool_capabilities)
    tools_inline = ", ".join(allowed_tools)

    if spec.claude_wrapper_prompt:
        body = spec.claude_wrapper_prompt.strip()
    elif len(spec.turns) == 1:
        body = spec.turns[0].render_for_host("claude").strip()
    else:
        turn_lines = [
            f"Turn {idx} (User): {turn.render_for_host('claude').strip()}"
            for idx, turn in enumerate(spec.turns, start=1)
        ]
        body = "\n\n".join(turn_lines)

    return (
        "---\n"
        f"max_turns: {spec.max_turns}\n"
        f"allowed_tools: [{tools_inline}]\n"
        "---\n\n"
        f"{body}\n"
    )


def render_claude_grader(spec: EvalSpec) -> str:
    """Render a Claude plugin eval graders/checks.md file from a portable spec."""
    rubric = spec.grading.llm_rubric
    criteria_lines = "\n".join(
        f"{idx}. {criterion}" for idx, criterion in enumerate(rubric.criteria, start=1)
    )
    return (
        "---\n"
        "type: llm\n"
        f"weight: {rubric.weight}\n"
        "---\n\n"
        f"{rubric.preamble}\n"
        f"{criteria_lines}\n"
    )


def sync_claude_evals(
    specs: list[EvalSpec],
    claude_evals_dir: Path,
    check_only: bool = False,
) -> list[str]:
    """Synchronize Claude eval wrappers from portable specs.

    Returns a list of drift/change messages (empty means already synchronized).
    """
    changes: list[str] = []
    expected_ids = {spec.id for spec in specs}

    for spec in specs:
        eval_dir = claude_evals_dir / spec.id
        prompt_path = eval_dir / "prompt.md"
        grader_path = eval_dir / "graders" / "checks.md"

        expected_prompt = render_claude_prompt(spec)
        expected_grader = render_claude_grader(spec)

        for target_path, expected_content in (
            (prompt_path, expected_prompt),
            (grader_path, expected_grader),
        ):
            current = target_path.read_text(encoding="utf-8") if target_path.is_file() else None
            if current != expected_content:
                changes.append(f"Out of sync: {target_path}")
                if not check_only:
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    target_path.write_text(expected_content, encoding="utf-8")

    # Detect orphaned eval directories in plugins/tehtu-accounts/evals/
    if claude_evals_dir.is_dir():
        for entry in sorted(claude_evals_dir.iterdir()):
            if entry.is_dir() and entry.name != "results" and entry.name not in expected_ids:
                changes.append(f"Orphaned Claude eval directory without portable spec: {entry}")

    return changes
