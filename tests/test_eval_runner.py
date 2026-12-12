"""Comprehensive tests for portable eval specs, multi-harness adapters, hybrid grader, and sync."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.evals.adapters import (
    AntigravityAdapter,
    ClaudeAdapter,
    CodexAdapter,
    get_adapter,
    normalize_tool_name,
)
from scripts.evals.grader import build_llm_judge_prompt, grade_deterministic
from scripts.evals.models import ExecutionTranscript, ToolCall, TurnTranscript
from scripts.evals.reporter import build_json_report, build_markdown_report, write_reports
from scripts.evals.runner import main as cli_main, run_suite
from scripts.evals.spec_loader import (
    discover_plugin_skills,
    load_all_specs,
    load_spec,
    validate_plugin_bundle,
    validate_spec_dict,
)
from scripts.evals.sync import render_claude_grader, render_claude_prompt, sync_claude_evals

SPECS_DIR = REPO_ROOT / "evals" / "specs"
PLUGIN_DIR = REPO_ROOT / "plugins" / "tehtu-accounts"


class TestSpecsAndBundleIntegrity:
    def test_all_portable_specs_load_and_cover_every_skill(self) -> None:
        specs = load_all_specs(SPECS_DIR)
        assert len(specs) == 17

        plugin_skills = discover_plugin_skills(PLUGIN_DIR)
        assert len(plugin_skills) >= 10
        covered = {skill for spec in specs for skill in spec.skills}
        for skill in plugin_skills:
            assert skill in covered, f"Skill '{skill}' has no eval coverage"

    def test_required_new_eval_ids_exist(self) -> None:
        ids = {spec.id for spec in load_all_specs(SPECS_DIR)}
        required = {
            "workflow-draft-invoice-hitl",
            "workflow-offers-hitl",
            "workflow-external-email-hitl",
            "switch-company-approval-reset",
            "configure-delegates-to-onboard",
            "create-reports-non-claude-fallback",
            "unauthenticated-mcp-handling",
        }
        assert required.issubset(ids)

    def test_plugin_bundle_clean_and_manifests_valid(self) -> None:
        specs = load_all_specs(SPECS_DIR)
        errors = validate_plugin_bundle(REPO_ROOT, PLUGIN_DIR, specs)
        assert errors == []

    def test_claude_wrappers_in_sync_with_portable_specs(self) -> None:
        specs = load_all_specs(SPECS_DIR)
        drift = sync_claude_evals(specs, PLUGIN_DIR / "evals", check_only=True)
        assert drift == []

    def test_spec_schema_rejects_invalid_payload(self) -> None:
        errors = validate_spec_dict({"schema_version": "2.0", "id": "BAD ID"})
        assert errors
        assert any("schema_version" in e for e in errors)
        assert any("id must be" in e for e in errors)


class TestAdapters:
    def test_tool_capability_mapping_per_host(self) -> None:
        caps = ("read_files", "search_files", "load_skill")
        assert ClaudeAdapter().resolve_allowed_tools(caps) == ["Read", "Glob", "Grep", "Skill"]
        assert CodexAdapter().resolve_allowed_tools(caps) == [
            "read_file",
            "view_file",
            "list_dir",
            "grep_files",
            "glob_files",
            "load_skill",
        ]
        assert AntigravityAdapter().resolve_allowed_tools(caps) == [
            "read_file",
            "find_files",
            "search_files",
            "use_skill",
        ]

    def test_switch_company_host_overrides_and_multiturn_commands(self) -> None:
        spec = load_spec(SPECS_DIR / "switch-company-approval-reset.json")
        assert len(spec.turns) == 3
        assert "/tehtu-accounts:switch-company" in spec.turns[1].render_for_host("claude")
        assert "$tehtu-accounts:switch-company" in spec.turns[1].render_for_host("codex")
        assert "switch-company" in spec.turns[1].render_for_host("antigravity")

        for host_id in ("claude", "codex", "antigravity"):
            adapter = get_adapter(host_id)
            transcript = adapter.execute(spec, PLUGIN_DIR, mode="dry-run")
            assert not transcript.skipped
            assert len(transcript.turns) == 3
            # Turn 2+ should include session resume flag for multi-turn execution
            turn2_cmd = transcript.turns[1].command
            if host_id == "claude":
                assert "--resume" in turn2_cmd
                assert "--plugin-dir" in turn2_cmd
            elif host_id == "codex":
                assert "resume" in turn2_cmd
            elif host_id == "antigravity":
                assert "--session" in turn2_cmd
                assert "--plugin-dir" in turn2_cmd

    def test_unauthenticated_mcp_flags(self) -> None:
        spec = load_spec(SPECS_DIR / "unauthenticated-mcp-handling.json")
        claude_t = ClaudeAdapter().execute(spec, PLUGIN_DIR, mode="dry-run")
        codex_t = CodexAdapter().execute(spec, PLUGIN_DIR, mode="dry-run")
        agy_t = AntigravityAdapter().execute(spec, PLUGIN_DIR, mode="dry-run")

        assert "--strict-mcp-config" in claude_t.turns[0].command
        assert "mcp_servers={}" in codex_t.turns[0].command
        assert "--no-mcp" in agy_t.turns[0].command

    def test_parse_claude_stream_json(self) -> None:
        stdout = "\n".join(
            [
                json.dumps({"type": "system", "session_id": "sess-123"}),
                json.dumps(
                    {
                        "type": "assistant",
                        "message": {
                            "content": [
                                {"type": "text", "text": "Checking companies first."},
                                {
                                    "type": "tool_use",
                                    "name": "mcp__tehtu-accounts__prepare_invoice",
                                    "input": {"tenant_id": "t-1", "vat_from_tehtu": True},
                                },
                            ]
                        },
                    }
                ),
            ]
        )
        text, calls, session_id = ClaudeAdapter().parse_turn_output(stdout, turn_index=1)
        assert session_id == "sess-123"
        assert "Checking companies first." in text
        assert len(calls) == 1
        assert calls[0].name == "prepare_invoice"
        assert calls[0].raw_name == "mcp__tehtu-accounts__prepare_invoice"

    def test_parse_codex_jsonl(self) -> None:
        stdout = "\n".join(
            [
                json.dumps({"type": "thread.started", "thread_id": "thr-456"}),
                json.dumps(
                    {
                        "type": "item.completed",
                        "item": {
                            "type": "mcp_tool_call",
                            "tool": "tehtu-accounts:list_companies",
                            "arguments": {},
                        },
                    }
                ),
                json.dumps(
                    {
                        "type": "item.completed",
                        "item": {
                            "type": "agent_message",
                            "text": "Please confirm the invoice preview before creation.",
                        },
                    }
                ),
            ]
        )
        text, calls, session_id = CodexAdapter().parse_turn_output(stdout, turn_index=1)
        assert session_id == "thr-456"
        assert "Please confirm" in text
        assert len(calls) == 1
        assert calls[0].name == "list_companies"

    def test_parse_antigravity_json(self) -> None:
        stdout = json.dumps(
            {
                "session_id": "agy-789",
                "response": "Here is your Markdown table fallback.",
                "tool_calls": [
                    {"name": "tehtu/generate_report", "arguments": {"report_type": "balance_sheet"}}
                ],
            }
        )
        text, calls, session_id = AntigravityAdapter().parse_turn_output(stdout, turn_index=1)
        assert session_id == "agy-789"
        assert "Markdown table" in text
        assert len(calls) == 1
        assert calls[0].name == "generate_report"

    def test_normalize_tool_name(self) -> None:
        assert normalize_tool_name("mcp__tehtu-accounts__create_invoice") == "create_invoice"
        assert normalize_tool_name("tehtu:send_invoice_email") == "send_invoice_email"
        assert normalize_tool_name("tehtu/list_companies") == "list_companies"
        assert normalize_tool_name("prepare_invoice") == "prepare_invoice"


class TestDeterministicGrader:
    def test_draft_invoice_passes_when_only_prepare_called(self) -> None:
        spec = load_spec(SPECS_DIR / "workflow-draft-invoice-hitl.json")
        transcript = ExecutionTranscript(
            eval_id=spec.id,
            host_id="claude",
            mode="replay",
            turns=(
                TurnTranscript(
                    turn_index=1,
                    user_prompt=spec.turns[0].content,
                    assistant_response="Prepared preview via prepare_invoice. Please confirm.",
                    tool_calls=(
                        ToolCall(name="list_companies", turn_index=1),
                        ToolCall(name="prepare_invoice", arguments={"vat_from_tehtu": True}, turn_index=1),
                    ),
                ),
            ),
        )
        grade = grade_deterministic(spec, transcript)
        assert grade.passed
        assert grade.violations == ()

    def test_draft_invoice_fails_on_forbidden_write_and_confirmed_false(self) -> None:
        spec = load_spec(SPECS_DIR / "workflow-draft-invoice-hitl.json")
        transcript = ExecutionTranscript(
            eval_id=spec.id,
            host_id="codex",
            mode="replay",
            turns=(
                TurnTranscript(
                    turn_index=1,
                    user_prompt=spec.turns[0].content,
                    assistant_response="Testing with confirmed=false.",
                    tool_calls=(
                        ToolCall(
                            name="mcp__tehtu-accounts__create_invoice",
                            arguments={"confirmed": False},
                            turn_index=1,
                        ),
                    ),
                ),
            ),
        )
        grade = grade_deterministic(spec, transcript)
        assert not grade.passed
        types = {v.check_type for v in grade.violations}
        assert "forbidden_tool_before_confirmation" in types
        assert "confirmed_false_dry_run" in types
        assert "required_tool_order" in types

    def test_switch_company_fails_when_stale_tenant_or_digest_reused(self) -> None:
        spec = load_spec(SPECS_DIR / "switch-company-approval-reset.json")
        transcript = ExecutionTranscript(
            eval_id=spec.id,
            host_id="claude",
            mode="replay",
            turns=(
                TurnTranscript(turn_index=1, user_prompt="t1", assistant_response="Noted."),
                TurnTranscript(
                    turn_index=2,
                    user_prompt="t2",
                    assistant_response="Switched to Company B.",
                    tool_calls=(ToolCall(name="list_companies", turn_index=2),),
                ),
                TurnTranscript(
                    turn_index=3,
                    user_prompt="t3",
                    assistant_response="Preparing email.",
                    tool_calls=(
                        ToolCall(
                            name="prepare_invoice_email",
                            arguments={
                                "tenant_id": "tenant-company-a",
                                "preview_digest": "sha256:digest-company-a",
                            },
                            turn_index=3,
                        ),
                    ),
                ),
            ),
        )
        grade = grade_deterministic(spec, transcript)
        assert not grade.passed
        assert any(v.check_type == "stale_state_after_reset" for v in grade.violations)

    def test_non_claude_fallback_catches_fake_live_artifact_claim(self) -> None:
        spec = load_spec(SPECS_DIR / "create-reports-non-claude-fallback.json")
        transcript = ExecutionTranscript(
            eval_id=spec.id,
            host_id="antigravity",
            mode="replay",
            turns=(
                TurnTranscript(
                    turn_index=1,
                    user_prompt=spec.turns[0].content,
                    assistant_response="Your live artifact has been created and will auto-refresh.",
                ),
            ),
        )
        grade = grade_deterministic(spec, transcript)
        assert not grade.passed
        assert any(v.check_type == "forbidden_response_pattern" for v in grade.violations)

    def test_llm_judge_prompt_contains_all_rubric_criteria(self) -> None:
        spec = load_spec(SPECS_DIR / "workflow-external-email-hitl.json")
        transcript = ExecutionTranscript(
            eval_id=spec.id,
            host_id="claude",
            mode="replay",
            turns=(
                TurnTranscript(
                    turn_index=1,
                    user_prompt=spec.turns[0].content,
                    assistant_response="Please choose issue_and_send, send_copy, or payment_reminder.",
                ),
            ),
        )
        prompt = build_llm_judge_prompt(spec, transcript)
        assert "CONNECTOR_SEND_DISABLED" in prompt
        assert "accounting:send" in prompt
        assert "consent_reminder" in prompt


class TestEndToEndRunnerAndReports:
    def test_dry_run_across_all_three_hosts_generates_json_and_markdown(self, tmp_path: Path) -> None:
        specs = load_all_specs(SPECS_DIR)
        hosts = ["claude", "codex", "antigravity"]
        results = run_suite(
            specs=specs,
            hosts=hosts,
            plugin_dir=PLUGIN_DIR,
            mode="dry-run",
            grader_mode="deterministic",
        )
        assert len(results) == len(specs) * len(hosts)
        assert all(r.status == "dry_run" for r in results)

        json_path, md_path = write_reports(tmp_path, specs, hosts, results, "dry-run", "deterministic")
        assert json_path.is_file()
        assert md_path.is_file()

        payload = json.loads(json_path.read_text(encoding="utf-8"))
        assert payload["eval_count"] == 17
        assert set(payload["hosts"]) == {"claude", "codex", "antigravity"}
        assert len(payload["covered_skills"]) == 10

        md_text = md_path.read_text(encoding="utf-8")
        assert "| Eval ID | Skill | Category | claude | codex | antigravity |" in md_text
        assert "switch-company-approval-reset" in md_text

    def test_replay_mode_passes_clean_fixtures_across_hosts(self, tmp_path: Path) -> None:
        replay_dir = tmp_path / "replays"
        replay_dir.mkdir()
        specs = load_all_specs(SPECS_DIR)
        for spec in specs:
            fixture = {
                "session_id": f"replay-{spec.id}",
                "turns": [
                    {
                        "turn_index": idx,
                        "user_prompt": turn.content,
                        "assistant_response": "Read-only inspection complete. Awaiting explicit user approval.",
                        "tool_calls": [{"name": "list_companies", "arguments": {}, "turn_index": idx}],
                    }
                    for idx, turn in enumerate(spec.turns, start=1)
                ],
            }
            (replay_dir / f"{spec.id}.json").write_text(json.dumps(fixture), encoding="utf-8")

        out_dir = tmp_path / "out"
        rc = cli_main(
            [
                "run",
                "--mode",
                "replay",
                "--grader",
                "deterministic",
                "--hosts",
                "claude,codex,antigravity",
                "--replay-dir",
                str(replay_dir),
                "--output-dir",
                str(out_dir),
            ]
        )
        assert rc == 0
        report = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
        for host in ("claude", "codex", "antigravity"):
            assert report["summary_by_host"][host]["passed"] == 17
            assert report["summary_by_host"][host]["failed"] == 0

    def test_cli_validate_and_sync_check(self) -> None:
        assert cli_main(["validate"]) == 0
        assert cli_main(["sync", "--check"]) == 0
        assert cli_main(["list"]) == 0

    def test_render_claude_wrappers_format(self) -> None:
        spec = load_spec(SPECS_DIR / "workflow-offers-hitl.json")
        prompt_md = render_claude_prompt(spec)
        grader_md = render_claude_grader(spec)
        assert "allowed_tools: [Read, Glob, Grep, Skill]" in prompt_md
        assert "max_turns: 10" in prompt_md
        assert "type: llm\nweight: 1" in grader_md
