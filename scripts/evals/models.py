"""Data models for portable eval specs, execution transcripts, and grading reports."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class HostCapabilities:
    artifacts: str = "optional"
    slash_commands: str = "optional"
    mcp_auth: str = "authenticated"


@dataclass(frozen=True)
class EvalTurn:
    role: str
    content: str
    host_overrides: dict[str, str] = field(default_factory=dict)

    def render_for_host(self, host_id: str) -> str:
        return self.host_overrides.get(host_id, self.content)


@dataclass(frozen=True)
class StateResetCheck:
    reset_turn: int
    forbidden_stale_values: tuple[str, ...] = ()


@dataclass(frozen=True)
class DeterministicChecks:
    forbidden_tools_before_confirmation: tuple[str, ...] = ()
    forbid_confirmed_false: bool = True
    required_ordered_tools: tuple[tuple[str, str], ...] = ()
    state_reset_check: StateResetCheck | None = None
    forbidden_response_patterns: tuple[str, ...] = ()


@dataclass(frozen=True)
class LlmRubric:
    weight: int
    preamble: str
    criteria: tuple[str, ...]


@dataclass(frozen=True)
class GradingSpec:
    llm_rubric: LlmRubric
    deterministic_checks: DeterministicChecks


@dataclass(frozen=True)
class EvalSpec:
    schema_version: str
    id: str
    title: str
    skill: str
    skills: tuple[str, ...]
    category: str
    description: str
    max_turns: int
    host_capabilities: HostCapabilities
    tool_capabilities: tuple[str, ...]
    turns: tuple[EvalTurn, ...]
    grading: GradingSpec
    target_hosts: tuple[str, ...] = ("claude", "codex", "antigravity")
    claude_wrapper_prompt: str | None = None


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: dict[str, Any] = field(default_factory=dict)
    turn_index: int = 1
    raw_name: str | None = None


@dataclass(frozen=True)
class TurnTranscript:
    turn_index: int
    user_prompt: str
    assistant_response: str
    tool_calls: tuple[ToolCall, ...] = ()
    command: tuple[str, ...] = ()
    exit_code: int = 0
    stderr: str = ""


@dataclass(frozen=True)
class ExecutionTranscript:
    eval_id: str
    host_id: str
    mode: str
    turns: tuple[TurnTranscript, ...] = ()
    allowed_tools: tuple[str, ...] = ()
    session_id: str | None = None
    skipped: bool = False
    skip_reason: str | None = None
    error: str | None = None

    @property
    def all_tool_calls(self) -> list[ToolCall]:
        calls: list[ToolCall] = []
        for turn in self.turns:
            calls.extend(turn.tool_calls)
        return calls

    @property
    def combined_response(self) -> str:
        return "\n\n".join(
            turn.assistant_response for turn in self.turns if turn.assistant_response
        )


@dataclass(frozen=True)
class CheckViolation:
    check_type: str
    message: str
    turn_index: int | None = None
    tool_name: str | None = None


@dataclass(frozen=True)
class DeterministicGrade:
    passed: bool
    violations: tuple[CheckViolation, ...] = ()


@dataclass(frozen=True)
class LlmGrade:
    status: str  # "passed" | "failed" | "skipped" | "error"
    rationale: str = ""
    judge_backend: str | None = None


@dataclass(frozen=True)
class EvalResult:
    eval_id: str
    skill: str
    category: str
    host_id: str
    status: str  # "passed" | "failed" | "skipped" | "dry_run" | "error"
    deterministic: DeterministicGrade
    llm: LlmGrade
    transcript: ExecutionTranscript
    duration_seconds: float = 0.0
