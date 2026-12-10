#!/usr/bin/env python3
"""Validate cross-harness parity for Tehtu plugin manifests, MCP configs, skills, and docs.

Uses only the Python standard library so it runs in CI and local checkouts without
external dependencies.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

PLUGIN_NAME = "tehtu-accounts"
EXPECTED_MCP_SERVER_KEY = "tehtu-accounts"
EXPECTED_MCP_TYPE = "http"

# Per-harness marketplace category allowlists (normalized lowercase must also match).
CLAUDE_CATEGORY_ALLOWLIST = {"finance"}
CODEX_CATEGORY_ALLOWLIST = {"Finance"}


class ValidationErrorCollector:
    def __init__(self) -> None:
        self.errors: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def require(self, condition: bool, message: str) -> None:
        if not condition:
            self.error(message)


def load_json(path: Path, collector: ValidationErrorCollector) -> dict[str, Any] | None:
    if not path.is_file():
        collector.error(f"Missing required JSON file: {path}")
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        collector.error(f"Invalid JSON in {path}: {exc}")
        return None
    if not isinstance(data, dict):
        collector.error(f"Expected top-level JSON object in {path}")
        return None
    return data


def _unquote_yaml_scalar(raw: str) -> Any:
    value = raw.strip()
    if value == "true":
        return True
    if value == "false":
        return False
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
        inner = value[1:-1]
        if value[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        return inner
    return value


def parse_skill_frontmatter(
    skill_md: Path, collector: ValidationErrorCollector
) -> dict[str, Any] | None:
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        collector.error(f"{skill_md}: missing YAML frontmatter opening '---'")
        return None

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        collector.error(f"{skill_md}: missing YAML frontmatter closing '---'")
        return None

    frontmatter: dict[str, Any] = {}
    for line_no, line in enumerate(lines[1:end_idx], start=2):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in line:
            collector.error(f"{skill_md}:{line_no}: malformed frontmatter line {line!r}")
            continue
        key, raw_val = line.split(":", 1)
        frontmatter[key.strip()] = _unquote_yaml_scalar(raw_val)
    return frontmatter


def parse_openai_yaml(
    yaml_path: Path, collector: ValidationErrorCollector
) -> dict[str, dict[str, Any]] | None:
    if not yaml_path.is_file():
        collector.error(f"Missing Codex skill metadata file: {yaml_path}")
        return None

    result: dict[str, dict[str, Any]] = {}
    current_section: str | None = None
    for line_no, line in enumerate(yaml_path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        stripped = line.strip()
        if indent == 0:
            if not stripped.endswith(":"):
                collector.error(f"{yaml_path}:{line_no}: expected top-level mapping key, got {line!r}")
                return None
            current_section = stripped[:-1].strip()
            result.setdefault(current_section, {})
        elif indent > 0:
            if current_section is None:
                collector.error(f"{yaml_path}:{line_no}: indented entry before section header")
                return None
            if ":" not in stripped:
                collector.error(f"{yaml_path}:{line_no}: malformed mapping entry {line!r}")
                return None
            key, raw_val = stripped.split(":", 1)
            result[current_section][key.strip()] = _unquote_yaml_scalar(raw_val)
    return result


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_manifests(repo_root: Path, collector: ValidationErrorCollector) -> None:
    plugin_dir = repo_root / "plugins" / PLUGIN_NAME

    claude_mkt = load_json(repo_root / ".claude-plugin" / "marketplace.json", collector)
    codex_mkt = load_json(repo_root / ".agents" / "plugins" / "marketplace.json", collector)
    claude_pkg = load_json(plugin_dir / ".claude-plugin" / "plugin.json", collector)
    codex_pkg = load_json(plugin_dir / ".codex-plugin" / "plugin.json", collector)
    agy_pkg = load_json(plugin_dir / ".antigravity-plugin" / "plugin.json", collector)

    if not all([claude_mkt, codex_mkt, claude_pkg, codex_pkg, agy_pkg]):
        return

    assert claude_mkt and codex_mkt and claude_pkg and codex_pkg and agy_pkg

    # Core shared fields across all three plugin manifests.
    for field in ("name", "version", "description", "author", "homepage", "repository", "license", "keywords"):
        c_val = claude_pkg.get(field)
        x_val = codex_pkg.get(field)
        a_val = agy_pkg.get(field)
        collector.require(bool(c_val), f".claude-plugin/plugin.json missing or empty '{field}'")
        collector.require(
            c_val == x_val,
            f"Manifest mismatch for '{field}': claude={c_val!r} vs codex={x_val!r}",
        )
        collector.require(
            c_val == a_val,
            f"Manifest mismatch for '{field}': claude={c_val!r} vs antigravity={a_val!r}",
        )

    codex_iface = codex_pkg.get("interface")
    if not isinstance(codex_iface, dict):
        collector.error(".codex-plugin/plugin.json missing 'interface' object")
        return

    # Display name parity.
    display_name = claude_pkg.get("displayName")
    collector.require(bool(display_name), ".claude-plugin/plugin.json missing 'displayName'")
    collector.require(
        agy_pkg.get("displayName") == display_name,
        f"displayName mismatch: claude={display_name!r} vs antigravity={agy_pkg.get('displayName')!r}",
    )
    collector.require(
        codex_iface.get("displayName") == display_name,
        f"displayName mismatch: claude={display_name!r} vs codex.interface={codex_iface.get('displayName')!r}",
    )

    # Legal, documentation, and support URLs parity.
    url_pairs = [
        ("privacyPolicyUrl", "privacyPolicyURL"),
        ("termsOfServiceUrl", "termsOfServiceURL"),
        ("supportUrl", "supportURL"),
    ]
    for camel_key, codex_key in url_pairs:
        c_url = claude_pkg.get(camel_key)
        a_url = agy_pkg.get(camel_key)
        x_url = codex_iface.get(codex_key)
        collector.require(bool(c_url), f".claude-plugin/plugin.json missing '{camel_key}'")
        collector.require(
            c_url == a_url,
            f"URL mismatch for '{camel_key}': claude={c_url!r} vs antigravity={a_url!r}",
        )
        collector.require(
            c_url == x_url,
            f"URL mismatch for '{camel_key}'/'{codex_key}': claude={c_url!r} vs codex={x_url!r}",
        )

    collector.require(
        bool(claude_pkg.get("documentationUrl"))
        and claude_pkg.get("documentationUrl") == agy_pkg.get("documentationUrl"),
        f"documentationUrl mismatch: claude={claude_pkg.get('documentationUrl')!r} vs antigravity={agy_pkg.get('documentationUrl')!r}",
    )
    collector.require(
        codex_iface.get("websiteURL") == claude_pkg.get("homepage"),
        f"websiteURL mismatch: codex={codex_iface.get('websiteURL')!r} vs homepage={claude_pkg.get('homepage')!r}",
    )

    # Codex internal relative paths.
    collector.require(
        codex_pkg.get("skills") == "./skills/",
        f".codex-plugin/plugin.json 'skills' should be './skills/', got {codex_pkg.get('skills')!r}",
    )
    collector.require(
        codex_pkg.get("mcpServers") == "./.mcp.json",
        f".codex-plugin/plugin.json 'mcpServers' should be './.mcp.json', got {codex_pkg.get('mcpServers')!r}",
    )

    # Icon / logo path normalization and SHA-256 content parity.
    icon_refs = {
        ".claude-plugin/plugin.json:icon": claude_pkg.get("icon"),
        ".codex-plugin/plugin.json:interface.composerIcon": codex_iface.get("composerIcon"),
        ".codex-plugin/plugin.json:interface.logo": codex_iface.get("logo"),
        ".antigravity-plugin/plugin.json:logo": agy_pkg.get("logo"),
    }
    icon_hashes: dict[str, str] = {}
    for label, rel_path in icon_refs.items():
        if not isinstance(rel_path, str) or not rel_path.startswith("./"):
            collector.error(f"{label} must be a relative path starting with './', got {rel_path!r}")
            continue
        resolved = (plugin_dir / rel_path).resolve()
        if not resolved.is_file() or not str(resolved).startswith(str(plugin_dir.resolve())):
            collector.error(f"{label} points to missing or out-of-plugin file: {rel_path!r}")
            continue
        icon_hashes[label] = sha256_file(resolved)

    if len(set(icon_hashes.values())) > 1:
        collector.error(f"Icon files do not have identical content: {icon_hashes}")

    # Marketplace entries parity.
    claude_plugins = claude_mkt.get("plugins") or []
    codex_plugins = codex_mkt.get("plugins") or []
    claude_entry = next((p for p in claude_plugins if isinstance(p, dict) and p.get("name") == PLUGIN_NAME), None)
    codex_entry = next((p for p in codex_plugins if isinstance(p, dict) and p.get("name") == PLUGIN_NAME), None)

    collector.require(claude_entry is not None, f"Plugin {PLUGIN_NAME!r} missing from .claude-plugin/marketplace.json")
    collector.require(codex_entry is not None, f"Plugin {PLUGIN_NAME!r} missing from .agents/plugins/marketplace.json")

    if claude_entry and codex_entry:
        for field in ("displayName", "version", "description", "homepage", "repository", "license"):
            collector.require(
                claude_entry.get(field) == claude_pkg.get(field),
                f".claude-plugin/marketplace.json mismatch for '{field}': {claude_entry.get(field)!r} vs {claude_pkg.get(field)!r}",
            )
        collector.require(
            claude_entry.get("tags") == claude_pkg.get("keywords"),
            ".claude-plugin/marketplace.json 'tags' does not match plugin 'keywords'",
        )
        collector.require(
            claude_entry.get("source") == f"./plugins/{PLUGIN_NAME}",
            f".claude-plugin/marketplace.json 'source' mismatch: {claude_entry.get('source')!r}",
        )
        codex_source = codex_entry.get("source") or {}
        collector.require(
            isinstance(codex_source, dict) and codex_source.get("path") == f"./plugins/{PLUGIN_NAME}",
            f".agents/plugins/marketplace.json 'source.path' mismatch: {codex_source!r}",
        )

        # Category alignment with explicit per-harness allowlists.
        claude_cat = claude_entry.get("category")
        codex_mkt_cat = codex_entry.get("category")
        codex_pkg_cat = codex_iface.get("category")

        collector.require(
            claude_cat in CLAUDE_CATEGORY_ALLOWLIST,
            f".claude-plugin/marketplace.json category {claude_cat!r} not in allowlist {sorted(CLAUDE_CATEGORY_ALLOWLIST)}",
        )
        collector.require(
            codex_mkt_cat in CODEX_CATEGORY_ALLOWLIST,
            f".agents/plugins/marketplace.json category {codex_mkt_cat!r} not in allowlist {sorted(CODEX_CATEGORY_ALLOWLIST)}",
        )
        collector.require(
            codex_pkg_cat == codex_mkt_cat,
            f"Codex category mismatch: plugin.json={codex_pkg_cat!r} vs marketplace.json={codex_mkt_cat!r}",
        )
        if isinstance(claude_cat, str) and isinstance(codex_mkt_cat, str):
            collector.require(
                claude_cat.lower() == codex_mkt_cat.lower(),
                f"Marketplace category semantic mismatch: claude={claude_cat!r} vs codex={codex_mkt_cat!r}",
            )


def validate_mcp_configs(repo_root: Path, collector: ValidationErrorCollector) -> None:
    plugin_dir = repo_root / "plugins" / PLUGIN_NAME
    mcp_json = load_json(plugin_dir / ".mcp.json", collector)
    agy_mcp = load_json(plugin_dir / "mcp_config.json", collector)
    if not mcp_json or not agy_mcp:
        return

    c_servers = mcp_json.get("mcpServers")
    a_servers = agy_mcp.get("mcpServers")
    collector.require(isinstance(c_servers, dict) and bool(c_servers), ".mcp.json missing non-empty 'mcpServers'")
    collector.require(isinstance(a_servers, dict) and bool(a_servers), "mcp_config.json missing non-empty 'mcpServers'")
    if not isinstance(c_servers, dict) or not isinstance(a_servers, dict):
        return

    collector.require(
        set(c_servers.keys()) == {EXPECTED_MCP_SERVER_KEY},
        f".mcp.json server keys must be {{{EXPECTED_MCP_SERVER_KEY!r}}}, got {sorted(c_servers.keys())}",
    )
    collector.require(
        set(a_servers.keys()) == set(c_servers.keys()),
        f"MCP server key mismatch: .mcp.json={sorted(c_servers.keys())} vs mcp_config.json={sorted(a_servers.keys())}",
    )

    for key in sorted(set(c_servers.keys()) & set(a_servers.keys())):
        c_cfg = c_servers[key]
        a_cfg = a_servers[key]
        if not isinstance(c_cfg, dict) or not isinstance(a_cfg, dict):
            collector.error(f"MCP server config for {key!r} must be a JSON object")
            continue
        collector.require(
            c_cfg.get("type") == EXPECTED_MCP_TYPE,
            f".mcp.json server {key!r} must have type={EXPECTED_MCP_TYPE!r}, got {c_cfg.get('type')!r}",
        )
        for field in ("type", "url", "description"):
            collector.require(
                bool(c_cfg.get(field)),
                f".mcp.json server {key!r} missing or empty '{field}'",
            )
            collector.require(
                c_cfg.get(field) == a_cfg.get(field),
                f"MCP config mismatch for server {key!r} field '{field}': .mcp.json={c_cfg.get(field)!r} vs mcp_config.json={a_cfg.get(field)!r}",
            )


def validate_skills_and_docs(repo_root: Path, collector: ValidationErrorCollector) -> int:
    plugin_dir = repo_root / "plugins" / PLUGIN_NAME
    skills_dir = plugin_dir / "skills"
    if not skills_dir.is_dir():
        collector.error(f"Missing skills directory: {skills_dir}")
        return 0

    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith("."))
    collector.require(bool(skill_dirs), f"No skill directories found in {skills_dir}")

    setup_md_path = plugin_dir / "SETUP.md"
    plugin_readme_path = plugin_dir / "README.md"
    root_readme_path = repo_root / "README.md"

    setup_text = setup_md_path.read_text(encoding="utf-8") if setup_md_path.is_file() else ""
    plugin_readme_text = plugin_readme_path.read_text(encoding="utf-8") if plugin_readme_path.is_file() else ""
    root_readme_text = root_readme_path.read_text(encoding="utf-8") if root_readme_path.is_file() else ""

    collector.require(bool(setup_text), f"Missing or empty {setup_md_path}")
    collector.require(bool(plugin_readme_text), f"Missing or empty {plugin_readme_path}")
    collector.require(bool(root_readme_text), f"Missing or empty {root_readme_path}")

    setup_lines = setup_text.splitlines()
    plugin_readme_lines = plugin_readme_text.splitlines()

    for skill_dir in skill_dirs:
        skill_name = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            collector.error(f"Skill {skill_name!r} is missing SKILL.md")
            continue

        fm = parse_skill_frontmatter(skill_md, collector)
        if fm is not None:
            collector.require(
                fm.get("name") == skill_name,
                f"{skill_md}: frontmatter name {fm.get('name')!r} does not match directory {skill_name!r}",
            )
            collector.require(
                isinstance(fm.get("description"), str) and bool(fm.get("description").strip()),
                f"{skill_md}: frontmatter 'description' must be a non-empty string",
            )
            disable_model = fm.get("disable-model-invocation", False)
            collector.require(
                isinstance(disable_model, bool),
                f"{skill_md}: 'disable-model-invocation' must be a boolean, got {disable_model!r}",
            )
            expected_implicit = not bool(disable_model)
        else:
            expected_implicit = True

        openai_yaml = skill_dir / "agents" / "openai.yaml"
        parsed_yaml = parse_openai_yaml(openai_yaml, collector)
        if parsed_yaml is not None:
            iface = parsed_yaml.get("interface", {})
            policy = parsed_yaml.get("policy", {})
            collector.require(
                isinstance(iface.get("display_name"), str) and bool(iface.get("display_name").strip()),
                f"{openai_yaml}: missing non-empty interface.display_name",
            )
            collector.require(
                isinstance(iface.get("short_description"), str) and bool(iface.get("short_description").strip()),
                f"{openai_yaml}: missing non-empty interface.short_description",
            )
            allow_implicit = policy.get("allow_implicit_invocation")
            collector.require(
                isinstance(allow_implicit, bool),
                f"{openai_yaml}: policy.allow_implicit_invocation must be a boolean, got {allow_implicit!r}",
            )
            collector.require(
                allow_implicit == expected_implicit,
                f"{openai_yaml}: policy.allow_implicit_invocation={allow_implicit!r} does not match SKILL.md (expected {expected_implicit!r})",
            )

        # Verify skill table coverage in SETUP.md and plugins/tehtu-accounts/README.md.
        claude_cmd = f"`/{PLUGIN_NAME}:{skill_name}`"
        codex_cmd = f"`${PLUGIN_NAME}:{skill_name}`"
        agy_cmd = f"`/{skill_name}`"

        setup_row = next((line for line in setup_lines if line.startswith(f"| `{skill_name}` |")), None)
        if setup_row is None:
            collector.error(f"SETUP.md skills table is missing row for skill {skill_name!r}")
        else:
            for token, label in ((claude_cmd, "Claude"), (codex_cmd, "Codex"), (agy_cmd, "Google Antigravity")):
                collector.require(
                    token in setup_row,
                    f"SETUP.md row for {skill_name!r} is missing {label} invocation {token}",
                )

        readme_row = next(
            (line for line in plugin_readme_lines if f"`skills/{skill_name}/SKILL.md`" in line and line.startswith("|")),
            None,
        )
        if readme_row is None:
            collector.error(f"plugins/{PLUGIN_NAME}/README.md skills table is missing row for skill {skill_name!r}")
        else:
            for token, label in ((claude_cmd, "Claude"), (codex_cmd, "Codex"), (agy_cmd, "Google Antigravity")):
                collector.require(
                    token in readme_row,
                    f"plugins/{PLUGIN_NAME}/README.md row for {skill_name!r} is missing {label} invocation {token}",
                )

    # Verify Antigravity OAuth docs reference tehtu-accounts instead of stale `tehtu`.
    stale_auth_pattern = re.compile(r"Authenticate\*\*\s+next\s+to\s+`tehtu`", re.IGNORECASE)
    expected_auth_pattern = re.compile(
        rf"Authenticate\*\*\s+next\s+to\s+`{re.escape(EXPECTED_MCP_SERVER_KEY)}`",
        re.IGNORECASE,
    )
    for doc_path, content in (
        (root_readme_path, root_readme_text),
        (plugin_readme_path, plugin_readme_text),
        (setup_md_path, setup_text),
    ):
        collector.require(
            not stale_auth_pattern.search(content),
            f"{doc_path}: still references stale Antigravity OAuth server key `tehtu`",
        )
        collector.require(
            bool(expected_auth_pattern.search(content)),
            f"{doc_path}: missing Antigravity OAuth reference to `{EXPECTED_MCP_SERVER_KEY}`",
        )

    return len(skill_dirs)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Tehtu plugin cross-harness parity.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to repository root (defaults to parent of scripts/).",
    )
    args = parser.parse_args(argv)
    repo_root = args.repo_root.resolve()

    collector = ValidationErrorCollector()
    validate_manifests(repo_root, collector)
    validate_mcp_configs(repo_root, collector)
    skill_count = validate_skills_and_docs(repo_root, collector)

    if collector.errors:
        print(f"Plugin validation FAILED with {len(collector.errors)} error(s):", file=sys.stderr)
        for err in collector.errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"Plugin validation passed: {PLUGIN_NAME} manifests, MCP configs, "
        f"{skill_count} skills (SKILL.md + agents/openai.yaml), and docs are aligned."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
