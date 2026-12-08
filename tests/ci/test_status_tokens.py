import unittest

from ci.status_tokens import get_status_token


AXIAL = "lm846802297-bit/axial-vector"
COLLIDER = "lm846802297-bit/ColliderAgent"
OFFSHELL = "lm846802297-bit/off-shell-vector-polarization"
THREE_LAYER = "lm846802297-bit/three-layer-fick-diffusion"
UNKNOWN = "lm846802297-bit/not-registered"


class StatusTokenSelectionTests(unittest.TestCase):
    def test_selects_token_for_matching_repository(self):
        env = {
            "TOKEN_AXIAL_VECTOR": "axial-only",
            "TOKEN_OFF_SHELL_VECTOR_POLARIZATION": "offshell-only",
        }
        self.assertEqual(get_status_token(AXIAL, env), "axial-only")
        self.assertEqual(get_status_token(OFFSHELL, env), "offshell-only")

    def test_selects_collider_agent_token_only_for_collider_agent(self):
        env = {
            "TOKEN_COLLIDER_AGENT": "collider-only",
            "TOKEN_AXIAL_VECTOR": "axial-only",
        }
        self.assertEqual(get_status_token(COLLIDER, env), "collider-only")
        self.assertEqual(get_status_token(AXIAL, env), "axial-only")

    def test_does_not_reuse_collider_agent_token_for_another_repository(self):
        env = {"TOKEN_COLLIDER_AGENT": "collider-only"}
        self.assertEqual(get_status_token(AXIAL, env), "")

    def test_does_not_reuse_another_repository_token(self):
        env = {"TOKEN_AXIAL_VECTOR": "axial-only"}
        self.assertEqual(get_status_token(OFFSHELL, env), "")

    def test_legacy_pilot_token_is_scoped_to_three_layer_only(self):
        env = {"TOKEN_LEGACY": "pilot-only"}
        self.assertEqual(get_status_token(THREE_LAYER, env), "pilot-only")
        self.assertEqual(get_status_token(AXIAL, env), "")

    def test_repository_specific_token_takes_precedence(self):
        env = {
            "TOKEN_THREE_LAYER_FICK_DIFFUSION": "new-pilot-token",
            "TOKEN_LEGACY": "old-pilot-token",
        }
        self.assertEqual(get_status_token(THREE_LAYER, env), "new-pilot-token")

    def test_unknown_repository_gets_no_token(self):
        env = {"TOKEN_LEGACY": "pilot-only", "TOKEN_AXIAL_VECTOR": "axial-only"}
        self.assertEqual(get_status_token(UNKNOWN, env), "")


if __name__ == "__main__":
    unittest.main()
