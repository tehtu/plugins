#!/usr/bin/env python3
"""Unit tests for scripts/generate_manifests.py."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts import generate_manifests as gm


class GenerateManifestsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo_root = gm.REPO_ROOT
        self.metadata = gm.load_canonical_metadata()

    def test_canonical_metadata_valid(self) -> None:
        errors = gm.validate_canonical_metadata(self.metadata)
        self.assertEqual(errors, [])

    def test_generation_is_deterministic(self) -> None:
        first = {k: gm.serialize_json(v) for k, v in gm.build_manifests(self.metadata).items()}
        second = {k: gm.serialize_json(v) for k, v in gm.build_manifests(self.metadata).items()}
        self.assertEqual(first, second)

    def test_repo_manifests_pass_parity_and_schema_check(self) -> None:
        exit_code = gm.main(["--check"])
        self.assertEqual(exit_code, 0)

    def test_parity_check_fails_on_version_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir) / "plugins"
            shutil.copytree(self.repo_root, tmp_root, ignore=shutil.ignore_patterns(".git"))

            # Tamper with one manifest's version
            claude_manifest = tmp_root / "plugins/tehtu-accounts/.claude-plugin/plugin.json"
            doc = json.loads(claude_manifest.read_text(encoding="utf-8"))
            doc["version"] = "0.0.1"
            claude_manifest.write_text(gm.serialize_json(doc), encoding="utf-8")

            exit_code = gm.main(
                [
                    "--check",
                    "--repo-root",
                    str(tmp_root),
                    "--metadata",
                    str(tmp_root / "plugin-metadata.json"),
                ]
            )
            self.assertNotEqual(exit_code, 0)

    def test_parity_check_fails_on_endpoint_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir) / "plugins"
            shutil.copytree(self.repo_root, tmp_root, ignore=shutil.ignore_patterns(".git"))

            # Tamper with Gemini extension httpUrl
            gemini_manifest = tmp_root / "plugins/tehtu-accounts/gemini-extension.json"
            doc = json.loads(gemini_manifest.read_text(encoding="utf-8"))
            doc["mcpServers"]["tehtu-accounts"]["httpUrl"] = "https://example.com/mcp"
            gemini_manifest.write_text(gm.serialize_json(doc), encoding="utf-8")

            exit_code = gm.main(
                [
                    "--check",
                    "--repo-root",
                    str(tmp_root),
                    "--metadata",
                    str(tmp_root / "plugin-metadata.json"),
                ]
            )
            self.assertNotEqual(exit_code, 0)

    def test_bundle_hygiene_rejects_script_in_plugin_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir) / "plugins"
            shutil.copytree(self.repo_root, tmp_root, ignore=shutil.ignore_patterns(".git"))

            bad_script = tmp_root / "plugins/tehtu-accounts/helper.py"
            bad_script.write_text("print('hi')\n", encoding="utf-8")

            manifests = gm.build_manifests(self.metadata)
            errors = gm.validate_generated_schemas(manifests, self.metadata, repo_root=tmp_root)
            self.assertTrue(
                any("Disallowed executable/script file" in err for err in errors),
                f"Expected disallowed script error, got: {errors}",
            )

    def test_harness_lockin_rejected_in_canonical_metadata(self) -> None:
        bad = json.loads(json.dumps(self.metadata))
        bad["plugin"]["mcp"]["description"] = (
            "Tehtu Accounts connects Claude, Codex, and Google Antigravity to Tehtu."
        )
        errors = gm.validate_canonical_metadata(bad)
        self.assertTrue(any("harness-agnostic" in err for err in errors))


if __name__ == "__main__":
    unittest.main()
