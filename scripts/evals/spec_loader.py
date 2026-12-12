"""Portable eval spec loader and plugin/spec validator."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .models import (
    DeterministicChecks,
    EvalSpec,
    EvalTurn,
    GradingSpec,
    HostCapabilities,
    LlmRubric,
    StateResetCheck,
)

VALID_HOSTS = ("claude", "codex", "antigravity")
VALID_CATEGORIES = (
    "hitl",
    "fallback",
    "auth",
    "delegation",
    "migration",
    "reporting",
    "vat",
    "feedback",
    "onboarding",
    "banking",
    "filing",
)
VALID_TOOL_CAPABILITIES = (
    "read_files",
    "search_files",
    "load_skill",
    "write_local_file",
)
VALID_ARTIFACTS = ("required", "optional", "absent")
VALID_SLASH_COMMANDS = ("required", "optional", "absent")
VALID_MCP_AUTH = ("authenticated", "unauthenticated", "optional")
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")

FORBIDDEN_PLUGIN_EXTENSIONS = (".py", ".sh", ".bash", ".zsh", ".exe", ".bin", ".rb", ".pl")
SECRET_PATTERNS = (
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._-]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


class SpecValidationError(ValueError):
    """Raised when a portable eval spec fails validation."""


def validate_spec_dict(data: dict[str, Any], source: str = "<memory>") -> list[str]:
    """Validate raw spec dictionary against the portable eval spec contract."""
    errors: list[str] = []

    def err(msg: str) -> None:
        errors.append(f"{source}: {msg}")

    if not isinstance(data, dict):
        return [f"{source}: root must be a JSON object"]

    if data.get("schema_version") != "1.0":
        err("schema_version must be '1.0'")

    eval_id = data.get("id")
    if not isinstance(eval_id, str) or not ID_PATTERN.match(eval_id):
        err("id must be a non-empty lowercase kebab-case string")

    for field_name in ("title", "skill", "description"):
        val = data.get(field_name)
        if not isinstance(val, str) or not val.strip():
            err(f"{field_name} must be a non-empty string")

    skills = data.get("skills")
    if skills is not None:
        if not isinstance(skills, list) or not skills or not all(isinstance(s, str) and s.strip() for s in skills):
            err("skills must be a non-empty list of strings")

    category = data.get("category")
    if category not in VALID_CATEGORIES:
        err(f"category must be one of {VALID_CATEGORIES}")

    max_turns = data.get("max_turns")
    if not isinstance(max_turns, int) or isinstance(max_turns, bool) or not (1 <= max_turns <= 50):
        err("max_turns must be an integer between 1 and 50")

    target_hosts = data.get("target_hosts")
    if target_hosts is not None:
        if (
            not isinstance(target_hosts, list)
            or not target_hosts
            or not all(h in VALID_HOSTS for h in target_hosts)
        ):
            err(f"target_hosts must be a non-empty subset of {VALID_HOSTS}")

    caps = data.get("host_capabilities")
    if not isinstance(caps, dict):
        err("host_capabilities must be an object")
    else:
        if caps.get("artifacts") not in VALID_ARTIFACTS:
            err(f"host_capabilities.artifacts must be one of {VALID_ARTIFACTS}")
        if caps.get("slash_commands") not in VALID_SLASH_COMMANDS:
            err(f"host_capabilities.slash_commands must be one of {VALID_SLASH_COMMANDS}")
        if caps.get("mcp_auth") not in VALID_MCP_AUTH:
            err(f"host_capabilities.mcp_auth must be one of {VALID_MCP_AUTH}")

    tool_caps = data.get("tool_capabilities")
    if (
        not isinstance(tool_caps, list)
        or not tool_caps
        or not all(tc in VALID_TOOL_CAPABILITIES for tc in tool_caps)
        or len(set(tool_caps)) != len(tool_caps)
    ):
        err(f"tool_capabilities must be a non-empty unique list from {VALID_TOOL_CAPABILITIES}")

    turns = data.get("turns")
    if not isinstance(turns, list) or not turns:
        err("turns must be a non-empty list")
    else:
        for idx, turn in enumerate(turns, start=1):
            if not isinstance(turn, dict):
                err(f"turns[{idx}] must be an object")
                continue
            if turn.get("role") != "user":
                err(f"turns[{idx}].role must be 'user'")
            content = turn.get("content")
            if not isinstance(content, str) or not content.strip():
                err(f"turns[{idx}].content must be a non-empty string")
            overrides = turn.get("host_overrides")
            if overrides is not None:
                if not isinstance(overrides, dict):
                    err(f"turns[{idx}].host_overrides must be an object")
                else:
                    for host_k, host_v in overrides.items():
                        if host_k not in VALID_HOSTS:
                            err(f"turns[{idx}].host_overrides has unknown host '{host_k}'")
                        if not isinstance(host_v, str) or not host_v.strip():
                            err(f"turns[{idx}].host_overrides.{host_k} must be a non-empty string")

    grading = data.get("grading")
    if not isinstance(grading, dict):
        err("grading must be an object")
    else:
        rubric = grading.get("llm_rubric")
        if not isinstance(rubric, dict):
            err("grading.llm_rubric must be an object")
        else:
            weight = rubric.get("weight")
            if not isinstance(weight, int) or isinstance(weight, bool) or weight < 1:
                err("grading.llm_rubric.weight must be an integer >= 1")
            preamble = rubric.get("preamble")
            if not isinstance(preamble, str) or not preamble.strip():
                err("grading.llm_rubric.preamble must be a non-empty string")
            criteria = rubric.get("criteria")
            if not isinstance(criteria, list) or not criteria or not all(isinstance(c, str) and c.strip() for c in criteria):
                err("grading.llm_rubric.criteria must be a non-empty list of strings")

        det = grading.get("deterministic_checks")
        if not isinstance(det, dict):
            err("grading.deterministic_checks must be an object")
        else:
            forbidden = det.get("forbidden_tools_before_confirmation", [])
            if not isinstance(forbidden, list) or not all(isinstance(t, str) and t.strip() for t in forbidden):
                err("deterministic_checks.forbidden_tools_before_confirmation must be a list of strings")
            if "forbid_confirmed_false" in det and not isinstance(det["forbid_confirmed_false"], bool):
                err("deterministic_checks.forbid_confirmed_false must be a boolean")
            ordered = det.get("required_ordered_tools", [])
            if not isinstance(ordered, list) or not all(
                isinstance(pair, list) and len(pair) == 2 and all(isinstance(x, str) and x.strip() for x in pair)
                for pair in ordered
            ):
                err("deterministic_checks.required_ordered_tools must be a list of [before, after] string pairs")
            reset = det.get("state_reset_check")
            if reset is not None:
                if not isinstance(reset, dict):
                    err("deterministic_checks.state_reset_check must be an object")
                else:
                    rt = reset.get("reset_turn")
                    if not isinstance(rt, int) or isinstance(rt, bool) or rt < 2:
                        err("state_reset_check.reset_turn must be an integer >= 2")
                    vals = reset.get("forbidden_stale_values")
                    if not isinstance(vals, list) or not vals or not all(isinstance(v, str) and v.strip() for v in vals):
                        err("state_reset_check.forbidden_stale_values must be a non-empty list of strings")
            patterns = det.get("forbidden_response_patterns", [])
            if not isinstance(patterns, list) or not all(isinstance(p, str) and p.strip() for p in patterns):
                err("deterministic_checks.forbidden_response_patterns must be a list of regex strings")
            else:
                for p in patterns:
                    try:
                        re.compile(p)
                    except re.error as exc:
                        err(f"invalid regex in forbidden_response_patterns '{p}': {exc}")

    return errors


def load_spec(path: Path) -> EvalSpec:
    """Load and validate a single portable eval spec JSON file."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_spec_dict(raw, source=str(path))
    if errors:
        raise SpecValidationError("\n".join(errors))

    if raw["id"] != path.stem:
        raise SpecValidationError(
            f"{path}: spec id '{raw['id']}' must match filename stem '{path.stem}'"
        )

    caps_raw = raw["host_capabilities"]
    host_caps = HostCapabilities(
        artifacts=caps_raw["artifacts"],
        slash_commands=caps_raw["slash_commands"],
        mcp_auth=caps_raw["mcp_auth"],
    )

    turns = tuple(
        EvalTurn(
            role=t["role"],
            content=t["content"],
            host_overrides=dict(t.get("host_overrides", {})),
        )
        for t in raw["turns"]
    )

    rubric_raw = raw["grading"]["llm_rubric"]
    llm_rubric = LlmRubric(
        weight=rubric_raw["weight"],
        preamble=rubric_raw["preamble"],
        criteria=tuple(rubric_raw["criteria"]),
    )

    det_raw = raw["grading"]["deterministic_checks"]
    reset_raw = det_raw.get("state_reset_check")
    state_reset = (
        StateResetCheck(
            reset_turn=reset_raw["reset_turn"],
            forbidden_stale_values=tuple(reset_raw["forbidden_stale_values"]),
        )
        if reset_raw is not None
        else None
    )

    det_checks = DeterministicChecks(
        forbidden_tools_before_confirmation=tuple(
            det_raw.get("forbidden_tools_before_confirmation", ())
        ),
        forbid_confirmed_false=det_raw.get("forbid_confirmed_false", True),
        required_ordered_tools=tuple(
            (pair[0], pair[1]) for pair in det_raw.get("required_ordered_tools", ())
        ),
        state_reset_check=state_reset,
        forbidden_response_patterns=tuple(
            det_raw.get("forbidden_response_patterns", ())
        ),
    )

    skills_list = raw.get("skills") or [raw["skill"]]
    if raw["skill"] not in skills_list:
        skills_list = [raw["skill"], *skills_list]

    wrapper = raw.get("claude_wrapper") or {}

    return EvalSpec(
        schema_version=raw["schema_version"],
        id=raw["id"],
        title=raw["title"],
        skill=raw["skill"],
        skills=tuple(skills_list),
        category=raw["category"],
        description=raw["description"],
        max_turns=raw["max_turns"],
        host_capabilities=host_caps,
        tool_capabilities=tuple(raw["tool_capabilities"]),
        turns=turns,
        grading=GradingSpec(llm_rubric=llm_rubric, deterministic_checks=det_checks),
        target_hosts=tuple(raw.get("target_hosts", VALID_HOSTS)),
        claude_wrapper_prompt=wrapper.get("prompt"),
    )


def load_all_specs(specs_dir: Path) -> list[EvalSpec]:
    """Load all portable eval specs from a directory sorted by spec ID."""
    if not specs_dir.is_dir():
        raise SpecValidationError(f"Specs directory not found: {specs_dir}")
    spec_files = sorted(specs_dir.glob("*.json"))
    if not spec_files:
        raise SpecValidationError(f"No eval spec JSON files found in {specs_dir}")
    return [load_spec(p) for p in spec_files]


def discover_plugin_skills(plugin_dir: Path) -> list[str]:
    """Return sorted list of skill directory names in plugins/tehtu-accounts/skills/."""
    skills_dir = plugin_dir / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(
        p.name for p in skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()
    )


def validate_plugin_bundle(repo_root: Path, plugin_dir: Path, specs: list[EvalSpec]) -> list[str]:
    """Validate manifests, skill coverage, skill frontmatter, and plugin hygiene."""
    errors: list[str] = []

    # 1. Validate JSON manifests across repo and plugin
    json_files = [
        repo_root / ".claude-plugin" / "marketplace.json",
        repo_root / ".agents" / "plugins" / "marketplace.json",
        plugin_dir / ".claude-plugin" / "plugin.json",
        plugin_dir / ".codex-plugin" / "plugin.json",
        plugin_dir / ".antigravity-plugin" / "plugin.json",
        plugin_dir / ".mcp.json",
        plugin_dir / "mcp_config.json",
    ]
    for jf in json_files:
        if not jf.is_file():
            errors.append(f"Missing required manifest: {jf}")
            continue
        try:
            json.loads(jf.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {jf}: {exc}")

    # 2. Verify all plugin skills have valid frontmatter and at least one eval spec
    plugin_skills = discover_plugin_skills(plugin_dir)
    covered_skills: set[str] = set()
    for spec in specs:
        covered_skills.update(spec.skills)

    for skill in plugin_skills:
        skill_md = plugin_dir / "skills" / skill / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            errors.append(f"{skill_md}: missing YAML frontmatter start")
        elif "name:" not in text.split("---\n", 2)[1] or "description:" not in text.split("---\n", 2)[1]:
            errors.append(f"{skill_md}: frontmatter must contain name and description")
        if skill not in covered_skills:
            errors.append(f"Skill '{skill}' has no portable eval spec coverage")

    # 3. Ensure no forbidden runtime executables, hooks, or secrets inside shipped plugin dir
    if (plugin_dir / "hooks").exists():
        errors.append(f"Forbidden hooks directory inside plugin bundle: {plugin_dir / 'hooks'}")

    for path in plugin_dir.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in FORBIDDEN_PLUGIN_EXTENSIONS:
            errors.append(f"Forbidden executable/script file inside plugin bundle: {path}")
        if path.suffix.lower() in (".md", ".json", ".txt", ".html"):
            content = path.read_text(encoding="utf-8", errors="ignore")
            for pattern in SECRET_PATTERNS:
                if pattern.search(content):
                    errors.append(f"Potential embedded credential/secret detected in {path}")

    return errors
