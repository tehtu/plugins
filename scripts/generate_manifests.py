#!/usr/bin/env python3
"""Deterministic manifest generator and parity/schema validator for tehtu/plugins.

Reads canonical plugin metadata from `plugin-metadata.json` at the repository
root and generates or validates all harness plugin manifests and MCP
configuration templates.

Usage:
    python3 scripts/generate_manifests.py          # Generate all manifests & templates
    python3 scripts/generate_manifests.py --check  # Verify parity, schemas & bundle hygiene
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import stat
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
CANONICAL_METADATA_PATH = REPO_ROOT / "plugin-metadata.json"

REQUIRED_CANONICAL_PLUGIN_FIELDS = (
    "name",
    "displayName",
    "sourcePath",
    "version",
    "description",
    "shortDescription",
    "longDescription",
    "author",
    "license",
    "homepage",
    "repository",
    "privacyPolicyUrl",
    "termsOfServiceUrl",
    "documentationUrl",
    "supportUrl",
    "category",
    "codexCategory",
    "brandColor",
    "icon",
    "claudeIcon",
    "skillsDir",
    "capabilities",
    "keywords",
    "defaultPrompts",
    "suggestedPrompts",
    "mcp",
)

FORBIDDEN_BUNDLE_EXTENSIONS = {
    ".sh",
    ".bash",
    ".zsh",
    ".py",
    ".js",
    ".mjs",
    ".cjs",
    ".ts",
    ".rb",
    ".pl",
    ".exe",
    ".bin",
    ".dll",
    ".so",
    ".dylib",
}

HARNESS_LOCKIN_PATTERN = re.compile(
    r"Claude,\s*(?:OpenAI\s+)?Codex,\s*and\s+Google\s+Antigravity",
    re.IGNORECASE,
)

SECRET_HEADER_PATTERN = re.compile(
    r'"(?:Authorization|X-API-Key|api_key|apiKey|client_secret|clientSecret|access_token|accessToken)"\s*:',
    re.IGNORECASE,
)

SEMVER_PATTERN = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def load_canonical_metadata(path: Path = CANONICAL_METADATA_PATH) -> dict[str, Any]:
    """Load and validate the canonical metadata JSON file."""
    if not path.is_file():
        raise ValueError(f"Canonical metadata file not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc

    errors = validate_canonical_metadata(data)
    if errors:
        raise ValueError(
            "Canonical metadata validation failed:\n"
            + "\n".join(f"  - {err}" for err in errors)
        )
    return data


def validate_canonical_metadata(data: dict[str, Any]) -> list[str]:
    """Validate structure and required fields of canonical plugin metadata."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Root canonical metadata must be a JSON object."]

    marketplace = data.get("marketplace")
    if not isinstance(marketplace, dict):
        errors.append("Missing or invalid 'marketplace' object.")
    else:
        for field in ("name", "displayName", "version", "description", "owner"):
            if not marketplace.get(field):
                errors.append(f"Missing 'marketplace.{field}'.")
        owner = marketplace.get("owner")
        if isinstance(owner, dict):
            for field in ("name", "url"):
                if not owner.get(field):
                    errors.append(f"Missing 'marketplace.owner.{field}'.")
        elif owner is not None:
            errors.append("'marketplace.owner' must be an object.")
        if isinstance(marketplace.get("description"), str) and HARNESS_LOCKIN_PATTERN.search(
            marketplace["description"]
        ):
            errors.append(
                "'marketplace.description' must use harness-agnostic language "
                "(do not restrict to Claude, Codex, and Google Antigravity)."
            )

    plugin = data.get("plugin")
    if not isinstance(plugin, dict):
        errors.append("Missing or invalid 'plugin' object.")
        return errors

    for field in REQUIRED_CANONICAL_PLUGIN_FIELDS:
        if field not in plugin or plugin[field] in (None, "", []):
            errors.append(f"Missing or empty 'plugin.{field}'.")

    version = plugin.get("version")
    if isinstance(version, str) and not SEMVER_PATTERN.match(version):
        errors.append(f"'plugin.version' must be valid SemVer, got: {version!r}")

    author = plugin.get("author")
    if isinstance(author, dict):
        for field in ("name", "url"):
            if not author.get(field):
                errors.append(f"Missing 'plugin.author.{field}'.")
    else:
        errors.append("'plugin.author' must be an object.")

    mcp = plugin.get("mcp")
    if isinstance(mcp, dict):
        endpoint = mcp.get("endpoint")
        if not isinstance(endpoint, str) or not endpoint.startswith("https://"):
            errors.append("'plugin.mcp.endpoint' must be an https:// URL.")
        for field in ("serverName", "antigravityServerName", "description"):
            if not mcp.get(field):
                errors.append(f"Missing 'plugin.mcp.{field}'.")
        if isinstance(mcp.get("description"), str) and HARNESS_LOCKIN_PATTERN.search(
            mcp["description"]
        ):
            errors.append(
                "'plugin.mcp.description' must use harness-agnostic language "
                "(do not restrict to Claude, Codex, and Google Antigravity)."
            )
    else:
        errors.append("'plugin.mcp' must be an object.")

    return errors


def serialize_json(obj: dict[str, Any]) -> str:
    """Serialize JSON deterministically with 2-space indent and trailing newline."""
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def build_manifests(metadata: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Build all harness plugin manifests and MCP configuration templates."""
    mp = metadata["marketplace"]
    p = metadata["plugin"]
    mcp = p["mcp"]
    plugin_rel = p["sourcePath"].lstrip("./")

    claude_marketplace: dict[str, Any] = {
        "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
        "name": mp["name"],
        "description": mp["description"],
        "version": mp["version"],
        "owner": {
            "name": mp["owner"]["name"],
            "url": mp["owner"]["url"],
        },
        "plugins": [
            {
                "name": p["name"],
                "displayName": p["displayName"],
                "source": p["sourcePath"],
                "description": p["description"],
                "homepage": p["homepage"],
                "repository": p["repository"],
                "version": p["version"],
                "license": p["license"],
                "category": p["category"],
                "tags": list(p["keywords"]),
            }
        ],
    }

    agents_marketplace: dict[str, Any] = {
        "name": mp["name"],
        "interface": {
            "displayName": mp["displayName"],
        },
        "plugins": [
            {
                "name": p["name"],
                "source": {
                    "source": "local",
                    "path": p["sourcePath"],
                },
                "policy": {
                    "installation": "AVAILABLE",
                    "authentication": "ON_INSTALL",
                },
                "category": p["codexCategory"],
            }
        ],
    }

    cursor_marketplace: dict[str, Any] = {
        "name": mp["name"],
        "owner": {
            "name": mp["owner"]["name"],
            "url": mp["owner"]["url"],
        },
        "metadata": {
            "description": mp["description"],
            "version": mp["version"],
        },
        "plugins": [
            {
                "name": p["name"],
                "source": p["sourcePath"],
                "description": p["description"],
                "version": p["version"],
                "category": p["category"],
                "tags": list(p["keywords"]),
            }
        ],
    }

    claude_plugin: dict[str, Any] = {
        "$schema": "https://json.schemastore.org/claude-code-plugin-manifest.json",
        "name": p["name"],
        "displayName": p["displayName"],
        "version": p["version"],
        "description": p["description"],
        "author": {
            "name": p["author"]["name"],
            "url": p["author"]["url"],
        },
        "homepage": p["homepage"],
        "repository": p["repository"],
        "license": p["license"],
        "keywords": list(p["keywords"]),
        "icon": p["claudeIcon"],
        "privacyPolicyUrl": p["privacyPolicyUrl"],
        "termsOfServiceUrl": p["termsOfServiceUrl"],
        "documentationUrl": p["documentationUrl"],
        "supportUrl": p["supportUrl"],
    }

    codex_plugin: dict[str, Any] = {
        "name": p["name"],
        "version": p["version"],
        "description": p["description"],
        "author": {
            "name": p["author"]["name"],
            "url": p["author"]["url"],
        },
        "homepage": p["homepage"],
        "repository": p["repository"],
        "license": p["license"],
        "keywords": list(p["keywords"]),
        "skills": p["skillsDir"],
        "mcpServers": "./.mcp.json",
        "interface": {
            "displayName": p["displayName"],
            "shortDescription": p["shortDescription"],
            "longDescription": p["longDescription"],
            "developerName": p["author"]["name"],
            "category": p["codexCategory"],
            "capabilities": list(p["capabilities"]),
            "websiteURL": p["homepage"],
            "privacyPolicyURL": p["privacyPolicyUrl"],
            "termsOfServiceURL": p["termsOfServiceUrl"],
            "supportURL": p["supportUrl"],
            "defaultPrompt": list(p["defaultPrompts"]),
            "composerIcon": f"./{p['icon']}",
            "logo": f"./{p['icon']}",
            "screenshots": [],
            "brandColor": p["brandColor"],
        },
    }

    antigravity_plugin: dict[str, Any] = {
        "name": p["name"],
        "displayName": p["displayName"],
        "version": p["version"],
        "description": p["description"],
        "logo": p["icon"],
        "suggestedPrompts": list(p["suggestedPrompts"]),
        "author": {
            "name": p["author"]["name"],
            "url": p["author"]["url"],
        },
        "homepage": p["homepage"],
        "repository": p["repository"],
    }

    cursor_plugin: dict[str, Any] = {
        "name": p["name"],
        "displayName": p["displayName"],
        "version": p["version"],
        "description": p["description"],
        "author": {
            "name": p["author"]["name"],
            "url": p["author"]["url"],
        },
        "homepage": p["homepage"],
        "repository": p["repository"],
        "license": p["license"],
        "keywords": list(p["keywords"]),
        "logo": p["icon"],
        "skills": p["skillsDir"],
        "mcpServers": "./.mcp.json",
    }

    gemini_extension: dict[str, Any] = {
        "name": p["name"],
        "version": p["version"],
        "description": p["description"],
        "mcpServers": {
            mcp["serverName"]: {
                "httpUrl": mcp["endpoint"],
                "description": mcp["description"],
            }
        },
    }

    mcp_json: dict[str, Any] = {
        "mcpServers": {
            mcp["serverName"]: {
                "type": "http",
                "url": mcp["endpoint"],
                "description": mcp["description"],
            }
        }
    }

    antigravity_mcp_config: dict[str, Any] = {
        "mcpServers": {
            mcp["antigravityServerName"]: {
                "url": mcp["endpoint"],
            }
        }
    }

    vscode_mcp_template: dict[str, Any] = {
        "servers": {
            mcp["serverName"]: {
                "type": "http",
                "url": mcp["endpoint"],
            }
        }
    }

    opencode_template: dict[str, Any] = {
        "$schema": "https://opencode.ai/config.json",
        "mcp": {
            mcp["serverName"]: {
                "type": "remote",
                "url": mcp["endpoint"],
                "enabled": True,
                "oauth": {},
            }
        },
    }

    cline_template: dict[str, Any] = {
        "mcpServers": {
            mcp["serverName"]: {
                "type": "streamableHttp",
                "url": mcp["endpoint"],
                "disabled": False,
            }
        }
    }

    return {
        ".claude-plugin/marketplace.json": claude_marketplace,
        ".agents/plugins/marketplace.json": agents_marketplace,
        ".cursor-plugin/marketplace.json": cursor_marketplace,
        f"{plugin_rel}/.claude-plugin/plugin.json": claude_plugin,
        f"{plugin_rel}/.codex-plugin/plugin.json": codex_plugin,
        f"{plugin_rel}/.antigravity-plugin/plugin.json": antigravity_plugin,
        f"{plugin_rel}/.cursor-plugin/plugin.json": cursor_plugin,
        f"{plugin_rel}/gemini-extension.json": gemini_extension,
        f"{plugin_rel}/.mcp.json": mcp_json,
        f"{plugin_rel}/mcp_config.json": antigravity_mcp_config,
        "templates/vscode/mcp.json": vscode_mcp_template,
        "templates/opencode/opencode.json": opencode_template,
        "templates/cline/cline_mcp_settings.json": cline_template,
    }


def validate_generated_schemas(
    manifests: dict[str, dict[str, Any]],
    metadata: dict[str, Any],
    repo_root: Path = REPO_ROOT,
) -> list[str]:
    """Validate harness-specific schema contracts and cross-manifest invariants."""
    errors: list[str] = []
    p = metadata["plugin"]
    mcp = p["mcp"]
    plugin_rel = p["sourcePath"].lstrip("./")
    plugin_dir = repo_root / plugin_rel

    # 1. Verify version, name, and description parity across all plugin manifests
    plugin_manifest_paths = [
        f"{plugin_rel}/.claude-plugin/plugin.json",
        f"{plugin_rel}/.codex-plugin/plugin.json",
        f"{plugin_rel}/.antigravity-plugin/plugin.json",
        f"{plugin_rel}/.cursor-plugin/plugin.json",
        f"{plugin_rel}/gemini-extension.json",
    ]
    for rel_path in plugin_manifest_paths:
        doc = manifests[rel_path]
        if doc.get("name") != p["name"]:
            errors.append(f"{rel_path}: 'name' does not match canonical metadata.")
        if doc.get("version") != p["version"]:
            errors.append(f"{rel_path}: 'version' does not match canonical metadata.")
        if doc.get("description") != p["description"]:
            errors.append(f"{rel_path}: 'description' does not match canonical metadata.")

    # 2. Verify Gemini CLI extension uses `httpUrl` and sits beside `skills/`
    gemini_doc = manifests[f"{plugin_rel}/gemini-extension.json"]
    gemini_server = gemini_doc.get("mcpServers", {}).get(mcp["serverName"], {})
    if gemini_server.get("httpUrl") != mcp["endpoint"]:
        errors.append(
            f"{plugin_rel}/gemini-extension.json: mcpServers.{mcp['serverName']}.httpUrl "
            f"must equal {mcp['endpoint']!r}."
        )
    if "url" in gemini_server:
        errors.append(
            f"{plugin_rel}/gemini-extension.json: use 'httpUrl' (not 'url') for Gemini CLI Streamable HTTP MCP."
        )

    # 3. Verify Cursor / Grok Build plugin manifest points to skills and .mcp.json
    cursor_doc = manifests[f"{plugin_rel}/.cursor-plugin/plugin.json"]
    if cursor_doc.get("skills") != p["skillsDir"]:
        errors.append(f"{plugin_rel}/.cursor-plugin/plugin.json: 'skills' must be {p['skillsDir']!r}.")
    if cursor_doc.get("mcpServers") != "./.mcp.json":
        errors.append(f"{plugin_rel}/.cursor-plugin/plugin.json: 'mcpServers' must be './.mcp.json'.")

    # 4. Verify MCP config templates
    vscode_doc = manifests["templates/vscode/mcp.json"]
    vscode_server = vscode_doc.get("servers", {}).get(mcp["serverName"], {})
    if vscode_server.get("type") != "http" or vscode_server.get("url") != mcp["endpoint"]:
        errors.append("templates/vscode/mcp.json: invalid VS Code MCP server definition.")

    opencode_doc = manifests["templates/opencode/opencode.json"]
    opencode_server = opencode_doc.get("mcp", {}).get(mcp["serverName"], {})
    if (
        opencode_server.get("type") != "remote"
        or opencode_server.get("url") != mcp["endpoint"]
        or opencode_server.get("enabled") is not True
        or not isinstance(opencode_server.get("oauth"), dict)
    ):
        errors.append("templates/opencode/opencode.json: invalid OpenCode remote OAuth MCP definition.")

    cline_doc = manifests["templates/cline/cline_mcp_settings.json"]
    cline_server = cline_doc.get("mcpServers", {}).get(mcp["serverName"], {})
    if (
        cline_server.get("type") != "streamableHttp"
        or cline_server.get("url") != mcp["endpoint"]
        or cline_server.get("disabled") is not False
    ):
        errors.append("templates/cline/cline_mcp_settings.json: invalid Cline Streamable HTTP MCP definition.")

    # 5. Verify referenced icon/logo files exist
    for rel_asset in (p["icon"], p["claudeIcon"]):
        asset_path = (plugin_dir / rel_asset).resolve()
        if not asset_path.is_file():
            errors.append(f"Referenced asset does not exist: {asset_path}")

    # 6. Verify shared skills directory exists and every skill has valid frontmatter
    skills_dir = (plugin_dir / p["skillsDir"]).resolve()
    if not skills_dir.is_dir():
        errors.append(f"Shared skills directory not found: {skills_dir}")
    else:
        skill_dirs = sorted(d for d in skills_dir.iterdir() if d.is_dir())
        if not skill_dirs:
            errors.append(f"No skills found under {skills_dir}")
        for skill_dir in skill_dirs:
            skill_md = skill_dir / "SKILL.md"
            if not skill_md.is_file():
                errors.append(f"Missing SKILL.md in {skill_dir.relative_to(repo_root)}")
                continue
            content = skill_md.read_text(encoding="utf-8")
            if not content.startswith("---\n"):
                errors.append(f"{skill_md.relative_to(repo_root)}: missing YAML frontmatter.")

    # 7. Verify bundle hygiene under plugins/tehtu-accounts/ (no executables, scripts, or embedded secrets)
    if plugin_dir.is_dir():
        for root, _dirs, files in os.walk(plugin_dir):
            for filename in files:
                file_path = Path(root) / filename
                rel = file_path.relative_to(repo_root)
                if file_path.suffix.lower() in FORBIDDEN_BUNDLE_EXTENSIONS:
                    errors.append(
                        f"Disallowed executable/script file inside plugin bundle: {rel}"
                    )
                mode = file_path.stat().st_mode
                if mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH):
                    errors.append(
                        f"Executable permission bit set on file inside plugin bundle: {rel}"
                    )
                if file_path.suffix.lower() == ".json":
                    raw = file_path.read_text(encoding="utf-8")
                    if SECRET_HEADER_PATTERN.search(raw):
                        errors.append(
                            f"Possible embedded credential/header found in {rel}"
                        )

    # 8. Verify no hardcoded three-harness lock-in in generated .mcp.json or marketplace.json
    for check_path in (".claude-plugin/marketplace.json", f"{plugin_rel}/.mcp.json"):
        serialized = serialize_json(manifests[check_path])
        if HARNESS_LOCKIN_PATTERN.search(serialized):
            errors.append(
                f"{check_path}: contains hardcoded three-harness restriction."
            )

    return errors


def write_manifests(
    manifests: dict[str, dict[str, Any]],
    repo_root: Path = REPO_ROOT,
) -> list[str]:
    """Write all generated manifests to disk and return list of relative paths written."""
    written: list[str] = []
    for rel_path, content_obj in manifests.items():
        target = repo_root / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        serialized = serialize_json(content_obj)
        if not target.exists() or target.read_text(encoding="utf-8") != serialized:
            target.write_text(serialized, encoding="utf-8")
            written.append(rel_path)
    return written


def check_parity(
    manifests: dict[str, dict[str, Any]],
    repo_root: Path = REPO_ROOT,
) -> list[str]:
    """Compare generated manifests byte-for-byte against files on disk."""
    diffs: list[str] = []
    for rel_path, content_obj in manifests.items():
        target = repo_root / rel_path
        expected = serialize_json(content_obj)
        if not target.is_file():
            diffs.append(f"MISSING: {rel_path} (run `python3 scripts/generate_manifests.py`)")
            continue
        actual = target.read_text(encoding="utf-8")
        if actual != expected:
            diff_lines = list(
                difflib.unified_diff(
                    actual.splitlines(keepends=True),
                    expected.splitlines(keepends=True),
                    fromfile=f"a/{rel_path} (on disk)",
                    tofile=f"b/{rel_path} (expected from plugin-metadata.json)",
                )
            )
            diffs.append(f"DRIFT in {rel_path}:\n" + "".join(diff_lines))
    return diffs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate or validate tehtu/plugins harness manifests from plugin-metadata.json."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check that all generated manifests match plugin-metadata.json and pass schema/hygiene validation.",
    )
    parser.add_argument(
        "--metadata",
        type=Path,
        default=CANONICAL_METADATA_PATH,
        help="Path to canonical plugin-metadata.json (default: repo root).",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=REPO_ROOT,
        help="Repository root directory (default: parent of scripts/).",
    )
    args = parser.parse_args(argv)

    try:
        metadata = load_canonical_metadata(args.metadata)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    manifests = build_manifests(metadata)
    schema_errors = validate_generated_schemas(manifests, metadata, repo_root=args.repo_root)

    if args.check:
        parity_errors = check_parity(manifests, repo_root=args.repo_root)
        all_errors = schema_errors + parity_errors
        if all_errors:
            print("Manifest validation FAILED:\n", file=sys.stderr)
            for err in all_errors:
                print(err, file=sys.stderr)
            return 1
        print(
            f"OK: {len(manifests)} manifests and templates match plugin-metadata.json "
            f"(v{metadata['plugin']['version']}) and passed all schema and bundle hygiene checks."
        )
        return 0

    if schema_errors:
        print("Schema/hygiene validation FAILED:\n", file=sys.stderr)
        for err in schema_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    written = write_manifests(manifests, repo_root=args.repo_root)
    if written:
        print(f"Updated {len(written)} file(s):")
        for path in written:
            print(f"  - {path}")
    else:
        print(f"All {len(manifests)} manifests and templates are already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
