import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from ci.run_manifest import main, validate_manifest


class ManifestValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "tests").mkdir()
        self.manifest = {
            "schema_version": 1,
            "profile": "python",
            "timeout_minutes": 20,
            "steps": [{
                "name": "unit tests",
                "run": "python -m unittest discover -s tests -v",
                "working_directory": ".",
                "timeout_minutes": 10,
            }],
            "artifacts": ["results/*.json"],
        }

    def tearDown(self):
        self.temp.cleanup()

    def validate(self, manifest=None):
        return validate_manifest(manifest or self.manifest, ["python"], 20, self.root)

    def test_valid_manifest(self):
        result = self.validate()
        self.assertEqual(result["profile"], "python")
        self.assertEqual(result["timeout"], 20)
        self.assertEqual(len(result["steps"]), 1)

    def test_unknown_top_level_fields_are_rejected(self):
        bad = dict(self.manifest, secret="unexpected")
        with self.assertRaisesRegex(ValueError, "unsupported top-level"):
            self.validate(bad)

    def test_unregistered_profile_is_rejected(self):
        bad = dict(self.manifest, profile="unknown")
        with self.assertRaisesRegex(ValueError, "not centrally allowlisted"):
            self.validate(bad)

    def test_working_directory_escape_is_rejected(self):
        bad = json.loads(json.dumps(self.manifest))
        bad["steps"][0]["working_directory"] = "../"
        with self.assertRaisesRegex(ValueError, "escapes"):
            self.validate(bad)

    def test_reserved_environment_is_rejected(self):
        bad = json.loads(json.dumps(self.manifest))
        bad["steps"][0]["env"] = {"PATH": "/tmp/evil"}
        with self.assertRaisesRegex(ValueError, "protected"):
            self.validate(bad)

    def test_step_timeouts_must_fit_total(self):
        bad = json.loads(json.dumps(self.manifest))
        bad["steps"][0]["timeout_minutes"] = 21
        with self.assertRaisesRegex(ValueError, "timeout_minutes"):
            self.validate(bad)

    def test_artifact_parent_traversal_is_rejected(self):
        bad = dict(self.manifest, artifacts=["../secret.txt"])
        with self.assertRaisesRegex(ValueError, "escapes"):
            self.validate(bad)

    def test_symlink_artifact_is_rejected(self):
        (self.root / "results").mkdir()
        outside = self.root.parent / "outside-ci-secret.txt"
        outside.write_text("not for export", encoding="utf-8")
        link = self.root / "results" / "secret.txt"
        link.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "symlink"):
            from ci.run_manifest import _copy_artifacts
            _copy_artifacts(self.root, self.root / "out", ["results/*.txt"])


class ManifestExecutionTests(unittest.TestCase):
    def test_public_manifest_executes_and_exports_artifact(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "source"
            central = Path(temp) / "central"
            root.mkdir()
            central.mkdir()
            (root / ".central-ci.json").write_text(json.dumps({
                "schema_version": 1,
                "profile": "python",
                "timeout_minutes": 5,
                "steps": [{"name": "write result", "run": "printf 'ok\\n' > result.txt; python -c \"import os; open('central-root.txt','w').write(os.environ['CI_CENTRAL_ROOT'])\"", "timeout_minutes": 1}],
                "artifacts": ["result.txt", "central-root.txt"],
            }), encoding="utf-8")
            env = {
                "SOURCE": str(root),
                "VISIBILITY": "public",
                "PROFILES": "python",
                "MAX_TIMEOUT": "5",
                "SOURCE_SHA": "a" * 40,
                "SOURCE_REPOSITORY": "lm846802297-bit/example",
                "CENTRAL_COMMIT": "c" * 40,
                "GITHUB_WORKSPACE": str(central),
                "RUNNER_TEMP": temp,
                "GITHUB_OUTPUT": str(Path(temp) / "output.txt"),
                "GITHUB_STEP_SUMMARY": str(Path(temp) / "summary.md"),
            }
            with patch.dict(os.environ, env, clear=False), redirect_stdout(StringIO()):
                with self.assertRaises(SystemExit) as caught:
                    main()
            self.assertEqual(caught.exception.code, 0)
            result_dir = Path(temp) / "central-ci-results"
            self.assertEqual((result_dir / "artifacts" / "result.txt").read_text(), "ok\n")
            self.assertEqual((result_dir / "artifacts" / "central-root.txt").read_text(), str(central))
            summary = json.loads((result_dir / "summary.json").read_text())
            self.assertEqual(summary["status"], "passed")
            self.assertEqual(summary["source_commit"], "a" * 40)
            self.assertEqual(summary["source_repository"], "lm846802297-bit/example")
            self.assertEqual(summary["central_commit"], "c" * 40)
            self.assertEqual(len(summary["manifest_sha256"]), 64)
            self.assertEqual(len(summary["steps"][0]["command_sha256"]), 64)

    def test_private_failure_does_not_export_public_details(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "source"
            root.mkdir()
            (root / ".central-ci.json").write_text(json.dumps({
                "schema_version": 1,
                "profile": "python",
                "timeout_minutes": 5,
                "steps": [{"name": "secret task name", "run": "echo private; exit 2", "timeout_minutes": 1}],
                "artifacts": [],
            }), encoding="utf-8")
            env = {
                "SOURCE": str(root),
                "VISIBILITY": "private",
                "PROFILES": "python",
                "MAX_TIMEOUT": "5",
                "SOURCE_SHA": "b" * 40,
                "RUNNER_TEMP": temp,
                "GITHUB_OUTPUT": str(Path(temp) / "output.txt"),
                "GITHUB_STEP_SUMMARY": str(Path(temp) / "summary.md"),
            }
            output = StringIO()
            with patch.dict(os.environ, env, clear=False), redirect_stdout(output):
                with self.assertRaises(SystemExit) as caught:
                    main()
            self.assertEqual(caught.exception.code, 1)
            summary = json.loads((Path(temp) / "central-ci-results" / "summary.json").read_text())
            self.assertNotIn("failure_reason", summary)
            self.assertNotIn("secret task name", json.dumps(summary))
            self.assertNotIn("secret task name", output.getvalue())
            self.assertNotIn("echo private", output.getvalue())


if __name__ == "__main__":
    unittest.main()
