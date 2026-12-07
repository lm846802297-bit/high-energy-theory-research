import json
import tempfile
import unittest
from pathlib import Path

from ci.validate_dispatch import validate_request

OWNER = "lm846802297-bit"
SHA = "a" * 40
REPO = OWNER + "/three-layer-fick-diffusion"
REGISTRY = {
    "owner": OWNER,
    "repositories": {
        REPO: {
            "visibility": "public",
            "allowed_profiles": ["python"],
            "max_timeout_minutes": 20,
        }
    },
}


class DispatchTests(unittest.TestCase):
    def test_valid_public_dispatch_is_normalized(self):
        result = validate_request(
            "repository_dispatch",
            {"client_payload": {"repository": REPO, "sha": SHA.upper()}},
            REGISTRY,
        )
        self.assertEqual(result["repository"], REPO)
        self.assertEqual(result["sha"], SHA)
        self.assertEqual(result["visibility"], "public")
        self.assertEqual(result["profiles"], ["python"])

    def test_unknown_repository_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "not registered"):
            validate_request(
                "repository_dispatch",
                {"client_payload": {"repository": OWNER + "/unknown", "sha": SHA}},
                REGISTRY,
            )

    def test_wrong_owner_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "owner"):
            validate_request(
                "repository_dispatch",
                {"client_payload": {"repository": "someone-else/project", "sha": SHA}},
                REGISTRY,
            )

    def test_short_sha_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "40-character"):
            validate_request(
                "repository_dispatch",
                {"client_payload": {"repository": REPO, "sha": "abc"}},
                REGISTRY,
            )

    def test_private_repository_can_only_use_repository_dispatch(self):
        private = json.dumps([{
            "repository": OWNER + "/secret-project",
            "allowed_profiles": ["python"],
            "max_timeout_minutes": 20,
        }])
        result = validate_request(
            "repository_dispatch",
            {"client_payload": {"repository": OWNER + "/secret-project", "sha": SHA}},
            REGISTRY,
            private,
        )
        self.assertEqual(result["visibility"], "private")
        with self.assertRaisesRegex(ValueError, "repository_dispatch"):
            validate_request(
                "workflow_dispatch",
                {"inputs": {"repository": OWNER + "/secret-project", "sha": SHA}},
                REGISTRY,
                private,
            )

    def test_invalid_private_allowlist_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "valid JSON"):
            validate_request(
                "repository_dispatch",
                {"client_payload": {"repository": REPO, "sha": SHA}},
                REGISTRY,
                "{",
            )

    def test_invalid_timeout_is_rejected(self):
        bad = json.loads(json.dumps(REGISTRY))
        bad["repositories"][REPO]["max_timeout_minutes"] = True
        with self.assertRaisesRegex(ValueError, "timeout"):
            validate_request(
                "repository_dispatch",
                {"client_payload": {"repository": REPO, "sha": SHA}},
                bad,
            )


if __name__ == "__main__":
    unittest.main()
