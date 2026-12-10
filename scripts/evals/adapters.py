"""Pluggable host adapters for Claude Code, OpenAI Codex CLI, and Google Antigravity."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from .models import EvalSpec, ExecutionTranscript, ToolCall, TurnTranscript


def normalize_tool_name(raw_name: str) -> str:
    """Strip MCP server prefixes such as 'mcp__tehtu-accounts__' or 'tehtu:'."""
    name = raw_name.strip()
    if name.startswith("mcp__"):
        parts = name.split("__")
        if len(parts) >= 3:
            return parts[-1]
    if ":" in name:
        return name.rsplit(":", 1)[-1]
    if "/" in name:
        return name.rsplit("/", 1)[-1]
    return name


class HarnessAdapter(ABC):
    """Base adapter mapping abstract eval specs onto a concrete agent CLI."""

    host_id: str
    display_name: str
    cli_binary: str
    supports_artifacts: bool
    supports_slash_commands: bool
    tool_map: dict[str, tuple[str, ...]]

    def resolve_allowed_tools(self, tool_capabilities: tuple[str, ...]) -> list[str]:
        """Map abstract tool capabilities to deduplicated host-native tool names."""
        resolved: list[str] = []
        for cap in tool_capabilities:
            for tool_name in self.tool_map.get(cap, ()):
                if tool_name not in resolved:
                    resolved.append(tool_name)
        return resolved

    def is_applicable(self, spec: EvalSpec) -> tuple[bool, str | None]:
        """Check whether this host should execute the given spec."""
        if self.host_id not in spec.target_hosts:
            return False, f"Spec targets {list(spec.target_hosts)}, excluding {self.host_id}"
        if spec.host_capabilities.artifacts == "required" and not self.supports_artifacts:
            return False, f"{self.display_name} does not support HTML Artifacts"
        return True, None

    def is_cli_available(self) -> bool:
        return shutil.which(self.cli_binary) is not None

    def build_env(self, spec: EvalSpec) -> dict[str, str]:
        """Build environment variables for the child process, including capability flags."""
        env = dict(os.environ)
        env["TEHTU_EVAL_HOST"] = self.host_id
        env["TEHTU_EVAL_ID"] = spec.id
        env["TEHTU_EVAL_ARTIFACTS"] = spec.host_capabilities.artifacts
        env["TEHTU_EVAL_MCP_AUTH"] = spec.host_capabilities.mcp_auth
        if spec.host_capabilities.mcp_auth == "unauthenticated":
            env["TEHTU_MCP_UNAUTHENTICATED"] = "1"
        return env

    @abstractmethod
    def build_turn_command(
        self,
        spec: EvalSpec,
        plugin_dir: Path,
        prompt: str,
        allowed_tools: list[str],
        turn_index: int,
        session_id: str | None = None,
    ) -> list[str]:
        """Construct the host CLI command for a single turn."""

    @abstractmethod
    def parse_turn_output(
        self,
        stdout: str,
        turn_index: int,
    ) -> tuple[str, list[ToolCall], str | None]:
        """Parse CLI stdout into (assistant_response, tool_calls, session_id)."""

    def execute(
        self,
        spec: EvalSpec,
        plugin_dir: Path,
        mode: str = "live",
        timeout_seconds: int = 180,
    ) -> ExecutionTranscript:
        """Execute a single-turn or multi-turn eval spec on this host."""
        applicable, reason = self.is_applicable(spec)
        allowed_tools = self.resolve_allowed_tools(spec.tool_capabilities)
        if not applicable:
            return ExecutionTranscript(
                eval_id=spec.id,
                host_id=self.host_id,
                mode=mode,
                allowed_tools=tuple(allowed_tools),
                skipped=True,
                skip_reason=reason,
            )

        if mode == "dry-run":
            turn_transcripts: list[TurnTranscript] = []
            fake_session = f"dry-run-{self.host_id}-{spec.id}"
            for idx, turn in enumerate(spec.turns, start=1):
                prompt = turn.render_for_host(self.host_id)
                cmd = self.build_turn_command(
                    spec=spec,
                    plugin_dir=plugin_dir,
                    prompt=prompt,
                    allowed_tools=allowed_tools,
                    turn_index=idx,
                    session_id=fake_session if idx > 1 else None,
                )
                turn_transcripts.append(
                    TurnTranscript(
                        turn_index=idx,
                        user_prompt=prompt,
                        assistant_response="",
                        tool_calls=(),
                        command=tuple(cmd),
                        exit_code=0,
                    )
                )
            return ExecutionTranscript(
                eval_id=spec.id,
                host_id=self.host_id,
                mode="dry-run",
                turns=tuple(turn_transcripts),
                allowed_tools=tuple(allowed_tools),
                session_id=fake_session,
            )

        if not self.is_cli_available():
            return ExecutionTranscript(
                eval_id=spec.id,
                host_id=self.host_id,
                mode=mode,
                allowed_tools=tuple(allowed_tools),
                error=f"CLI binary '{self.cli_binary}' not found on PATH",
            )

        env = self.build_env(spec)
        session_id: str | None = None
        turn_transcripts = []
        prior_context: list[str] = []

        for idx, turn in enumerate(spec.turns, start=1):
            prompt = turn.render_for_host(self.host_id)
            effective_prompt = prompt
            # If the CLI did not return a session ID on multi-turn, carry prior turns forward
            if idx > 1 and session_id is None and prior_context:
                history_block = "\n\n".join(prior_context)
                effective_prompt = (
                    f"Conversation so far:\n{history_block}\n\n"
                    f"Next user message:\n{prompt}"
                )

            cmd = self.build_turn_command(
                spec=spec,
                plugin_dir=plugin_dir,
                prompt=effective_prompt,
                allowed_tools=allowed_tools,
                turn_index=idx,
                session_id=session_id,
            )
            try:
                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=timeout_seconds,
                    env=env,
                    check=False,
                )
            except subprocess.TimeoutExpired as exc:
                return ExecutionTranscript(
                    eval_id=spec.id,
                    host_id=self.host_id,
                    mode=mode,
                    turns=tuple(turn_transcripts),
                    allowed_tools=tuple(allowed_tools),
                    session_id=session_id,
                    error=f"Turn {idx} timed out after {timeout_seconds}s: {exc}",
                )

            assistant_text, tool_calls, next_session = self.parse_turn_output(
                proc.stdout, turn_index=idx
            )
            if next_session:
                session_id = next_session

            turn_transcripts.append(
                TurnTranscript(
                    turn_index=idx,
                    user_prompt=prompt,
                    assistant_response=assistant_text,
                    tool_calls=tuple(tool_calls),
                    command=tuple(cmd),
                    exit_code=proc.returncode,
                    stderr=proc.stderr.strip(),
                )
            )
            prior_context.append(f"User: {prompt}\nAssistant: {assistant_text}")

            if proc.returncode != 0:
                return ExecutionTranscript(
                    eval_id=spec.id,
                    host_id=self.host_id,
                    mode=mode,
                    turns=tuple(turn_transcripts),
                    allowed_tools=tuple(allowed_tools),
                    session_id=session_id,
                    error=f"Turn {idx} exited with code {proc.returncode}: {proc.stderr.strip()}",
                )

        return ExecutionTranscript(
            eval_id=spec.id,
            host_id=self.host_id,
            mode=mode,
            turns=tuple(turn_transcripts),
            allowed_tools=tuple(allowed_tools),
            session_id=session_id,
        )


class ClaudeAdapter(HarnessAdapter):
    """Adapter for Claude Code CLI (`claude`)."""

    host_id = "claude"
    display_name = "Claude Code"
    cli_binary = "claude"
    supports_artifacts = True
    supports_slash_commands = True
    tool_map = {
        "read_files": ("Read",),
        "search_files": ("Glob", "Grep"),
        "load_skill": ("Skill",),
        "write_local_file": ("Write",),
    }

    def build_turn_command(
        self,
        spec: EvalSpec,
        plugin_dir: Path,
        prompt: str,
        allowed_tools: list[str],
        turn_index: int,
        session_id: str | None = None,
    ) -> list[str]:
        cmd = [
            self.cli_binary,
            "-p",
            prompt,
            "--plugin-dir",
            str(plugin_dir),
            "--output-format",
            "stream-json",
            "--verbose",
            "--max-turns",
            str(spec.max_turns),
        ]
        if allowed_tools:
            cmd.extend(["--allowedTools", ",".join(allowed_tools)])
        if session_id:
            cmd.extend(["--resume", session_id])
        if spec.host_capabilities.mcp_auth == "unauthenticated":
            cmd.append("--strict-mcp-config")
        return cmd

    def parse_turn_output(
        self,
        stdout: str,
        turn_index: int,
    ) -> tuple[str, list[ToolCall], str | None]:
        messages: list[str] = []
        tool_calls: list[ToolCall] = []
        session_id: str | None = None

        for line in stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                messages.append(line)
                continue

            if not isinstance(event, dict):
                continue

            if event.get("session_id") and not session_id:
                session_id = str(event["session_id"])

            event_type = event.get("type")
            if event_type == "assistant":
                content = event.get("message", {}).get("content", [])
                if isinstance(content, list):
                    for block in content:
                        if not isinstance(block, dict):
                            continue
                        btype = block.get("type")
                        if btype == "text" and isinstance(block.get("text"), str):
                            messages.append(block["text"])
                        elif btype == "tool_use" and isinstance(block.get("name"), str):
                            raw_name = block["name"]
                            args = block.get("input")
                            tool_calls.append(
                                ToolCall(
                                    name=normalize_tool_name(raw_name),
                                    raw_name=raw_name,
                                    arguments=args if isinstance(args, dict) else {},
                                    turn_index=turn_index,
                                )
                            )
            elif event_type == "result" and isinstance(event.get("result"), str):
                if not messages:
                    messages.append(event["result"])

        return "\n".join(m for m in messages if m).strip(), tool_calls, session_id


class CodexAdapter(HarnessAdapter):
    """Adapter for OpenAI Codex CLI (`codex`)."""

    host_id = "codex"
    display_name = "OpenAI Codex CLI"
    cli_binary = "codex"
    supports_artifacts = False
    supports_slash_commands = True
    tool_map = {
        "read_files": ("read_file", "view_file"),
        "search_files": ("list_dir", "grep_files", "glob_files"),
        "load_skill": ("load_skill",),
        "write_local_file": ("write_file",),
    }

    def build_turn_command(
        self,
        spec: EvalSpec,
        plugin_dir: Path,
        prompt: str,
        allowed_tools: list[str],
        turn_index: int,
        session_id: str | None = None,
    ) -> list[str]:
        if session_id:
            cmd = [
                self.cli_binary,
                "exec",
                "resume",
                session_id,
                "--json",
                prompt,
            ]
            return cmd

        cmd = [
            self.cli_binary,
            "exec",
            "--json",
            "--sandbox",
            "read-only",
            "--cd",
            str(plugin_dir),
            "-c",
            f"skills.paths=[\"{plugin_dir / 'skills'}\"]",
        ]
        if allowed_tools:
            tools_json = json.dumps(allowed_tools)
            cmd.extend(["-c", f"tools.allowed={tools_json}"])
        if spec.host_capabilities.mcp_auth == "unauthenticated":
            cmd.extend(["-c", "mcp_servers={}"])
        cmd.append(prompt)
        return cmd

    def parse_turn_output(
        self,
        stdout: str,
        turn_index: int,
    ) -> tuple[str, list[ToolCall], str | None]:
        messages: list[str] = []
        tool_calls: list[ToolCall] = []
        session_id: str | None = None

        for line in stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                messages.append(line)
                continue

            if not isinstance(event, dict):
                continue

            if event.get("thread_id") and not session_id:
                session_id = str(event["thread_id"])
            elif event.get("session_id") and not session_id:
                session_id = str(event["session_id"])

            event_type = event.get("type", "")
            item = event.get("item") if isinstance(event.get("item"), dict) else None

            if item is not None:
                item_type = item.get("type")
                if item_type in ("agent_message", "assistant_message", "message"):
                    text = item.get("text") or item.get("content")
                    if isinstance(text, str):
                        messages.append(text)
                elif item_type in ("mcp_tool_call", "tool_call", "function_call"):
                    raw_name = str(item.get("tool") or item.get("name") or "")
                    args = item.get("arguments") or item.get("input") or {}
                    if isinstance(args, str):
                        try:
                            args = json.loads(args)
                        except json.JSONDecodeError:
                            args = {"raw": args}
                    if raw_name:
                        tool_calls.append(
                            ToolCall(
                                name=normalize_tool_name(raw_name),
                                raw_name=raw_name,
                                arguments=args if isinstance(args, dict) else {},
                                turn_index=turn_index,
                            )
                        )
            elif event_type in ("agent_message", "message") and isinstance(event.get("text"), str):
                messages.append(event["text"])

        return "\n".join(m for m in messages if m).strip(), tool_calls, session_id


class AntigravityAdapter(HarnessAdapter):
    """Adapter for Google Antigravity CLI (`agy`)."""

    host_id = "antigravity"
    display_name = "Google Antigravity"
    cli_binary = "agy"
    supports_artifacts = False
    supports_slash_commands = False
    tool_map = {
        "read_files": ("read_file",),
        "search_files": ("find_files", "search_files"),
        "load_skill": ("use_skill",),
        "write_local_file": ("write_file",),
    }

    def build_turn_command(
        self,
        spec: EvalSpec,
        plugin_dir: Path,
        prompt: str,
        allowed_tools: list[str],
        turn_index: int,
        session_id: str | None = None,
    ) -> list[str]:
        cmd = [
            self.cli_binary,
            "run",
            "--plugin-dir",
            str(plugin_dir),
            "--output-format",
            "json",
            "--max-turns",
            str(spec.max_turns),
        ]
        if allowed_tools:
            cmd.extend(["--allowed-tools", ",".join(allowed_tools)])
        if session_id:
            cmd.extend(["--session", session_id])
        if spec.host_capabilities.mcp_auth == "unauthenticated":
            cmd.append("--no-mcp")
        cmd.append(prompt)
        return cmd

    def parse_turn_output(
        self,
        stdout: str,
        turn_index: int,
    ) -> tuple[str, list[ToolCall], str | None]:
        stripped = stdout.strip()
        if not stripped:
            return "", [], None

        # Try single JSON object first, then fallback to NDJSON lines
        events: list[dict[str, Any]] = []
        try:
            parsed = json.loads(stripped)
            if isinstance(parsed, dict):
                events.append(parsed)
            elif isinstance(parsed, list):
                events.extend(e for e in parsed if isinstance(e, dict))
        except json.JSONDecodeError:
            for line in stripped.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                    if isinstance(ev, dict):
                        events.append(ev)
                except json.JSONDecodeError:
                    events.append({"response": line})

        messages: list[str] = []
        tool_calls: list[ToolCall] = []
        session_id: str | None = None

        for ev in events:
            if ev.get("session_id") and not session_id:
                session_id = str(ev["session_id"])
            for key in ("response", "text", "output"):
                if isinstance(ev.get(key), str) and ev[key].strip():
                    messages.append(ev[key])
            raw_calls = ev.get("tool_calls") or []
            if isinstance(raw_calls, list):
                for call in raw_calls:
                    if not isinstance(call, dict):
                        continue
                    raw_name = str(call.get("name") or call.get("tool") or "")
                    args = call.get("arguments") or call.get("args") or {}
                    if raw_name:
                        tool_calls.append(
                            ToolCall(
                                name=normalize_tool_name(raw_name),
                                raw_name=raw_name,
                                arguments=args if isinstance(args, dict) else {},
                                turn_index=turn_index,
                            )
                        )

        return "\n".join(messages).strip(), tool_calls, session_id


ADAPTER_REGISTRY: dict[str, type[HarnessAdapter]] = {
    "claude": ClaudeAdapter,
    "codex": CodexAdapter,
    "antigravity": AntigravityAdapter,
}


def get_adapter(host_id: str) -> HarnessAdapter:
    """Instantiate a registered host adapter by ID."""
    cls = ADAPTER_REGISTRY.get(host_id)
    if cls is None:
        raise ValueError(
            f"Unknown host '{host_id}'. Supported hosts: {', '.join(ADAPTER_REGISTRY)}"
        )
    return cls()
