import os
import unittest
from unittest.mock import patch

import main


class CredentialTests(unittest.TestCase):
    def test_environment_key_is_loaded(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key-123456"}, clear=True):
            self.assertEqual(main.resolve_api_key("openai", interactive=False), "test-key-123456")

    def test_generic_key_override(self):
        with patch.dict(os.environ, {"XLPRIME_API_KEY": "generic-test-key"}, clear=True):
            self.assertEqual(main.resolve_api_key("groq", interactive=False), "generic-test-key")

    def test_missing_key_returns_none_noninteractive(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch.object(main, "_colab_secret", return_value=None):
                self.assertIsNone(main.resolve_api_key("openai", interactive=False))

    def test_safe_status_never_contains_key(self):
        connection = main.APIConnection("openai", "super-secret-test-value", "https://api.openai.com/v1", "gpt-4o-mini")
        status = main.safe_status(connection)
        self.assertNotIn("api_key", status)
        self.assertNotIn("super-secret-test-value", str(status))

    def test_custom_provider_requires_https_for_live_test(self):
        connection = main.APIConnection("custom", "custom-secret-key", "http://example.test/v1", "model")
        ok, _ = main.run_openai_compatible_test(connection)
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
