import os
import unittest
import tempfile
from pathlib import Path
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


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name)
        self.paths = main.StoragePaths(base / "core", base / "agents", base / "agents" / "agent-a", base / "models")

    def tearDown(self):
        self.temp.cleanup()

    def test_memory_add_requires_provenance_and_keeps_layer_separate(self):
        with self.assertRaises(ValueError):
            main.add_memory(self.paths, "A useful fact", "")
        result = main.add_memory(self.paths, "A useful fact", "owner_note", "secondary", 0.9)
        self.assertEqual(result["layer"], "secondary")
        self.assertEqual(main.list_memory(self.paths, "temporary"), [])
        self.assertEqual(len(main.list_memory(self.paths, "secondary")), 1)
        self.assertNotIn("content", main.list_memory(self.paths, "secondary")[0])

    def test_secret_like_content_is_blocked(self):
        with self.assertRaises(ValueError):
            main.add_memory(self.paths, "OPENAI_API_KEY=sk-abcdefghijklmnop12345", "test")

    def test_secret_like_source_and_tags_are_blocked(self):
        with self.assertRaises(ValueError):
            main.add_memory(self.paths, "harmless note", "OPENAI_API_KEY=sk-abcdefghijklmnop12345")
        with self.assertRaises(ValueError):
            main.add_memory(self.paths, "harmless note", "owner_note", tags=["Bearer abcdefghijklmnop123456"])

    def test_prime_promotion_requires_owner_approval_and_confidence(self):
        low = main.add_memory(self.paths, "Low confidence note", "source", "secondary", 0.5)
        with self.assertRaises(PermissionError):
            main.promote_memory(self.paths, low["id"])
        with self.assertRaises(ValueError):
            main.promote_memory(self.paths, low["id"], owner_approved=True)
        high = main.add_memory(self.paths, "Verified durable fact", "verified_source", "secondary", 0.95)
        promoted = main.promote_memory(self.paths, high["id"], owner_approved=True)
        self.assertEqual(promoted["layer"], "prime")
        self.assertTrue(promoted["promotion_approved"])
        self.assertEqual(len(main.list_memory(self.paths, "prime")), 1)
        self.assertEqual(len(main.list_memory(self.paths, "secondary")), 1)

    def test_search_and_archive(self):
        item = main.add_memory(self.paths, "XL PRIME memory architecture", "design_doc", "temporary", 0.7)
        matches = main.search_memory(self.paths, "memory architecture")
        self.assertEqual(matches[0]["id"], item["id"])
        archived = main.archive_memory(self.paths, item["id"], "temporary")
        self.assertEqual(archived["status"], "archived")
        self.assertEqual(main.list_memory(self.paths, "temporary"), [])

    def test_memory_mutations_create_version_snapshots(self):
        main.add_memory(self.paths, "First note", "source", "secondary", 0.8)
        main.add_memory(self.paths, "Second note", "source", "secondary", 0.8)
        versions = self.paths.agent / "memory" / "versions" / "SECONDARY"
        self.assertTrue(versions.is_dir())
        self.assertEqual(len(list(versions.glob("*.json"))), 1)


class StorageTests(unittest.TestCase):
    def test_storage_roots_are_separate_and_writable(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            paths = main.StoragePaths(
                core=base / "core",
                agents=base / "agents",
                agent=base / "agents" / "agent-a",
                models=base / "models",
            )
            status = main.check_storage(paths)
            self.assertTrue(status["ok"])
            self.assertTrue(status["core"]["ok"])
            self.assertTrue(status["agents"]["ok"])
            self.assertTrue(status["models"]["ok"])
            self.assertEqual(list(paths.core.iterdir()), [])
            self.assertEqual(list(paths.agent.iterdir()), [])

    def test_agent_id_rejects_path_traversal(self):
        with self.assertRaises(ValueError):
            main.resolve_storage_paths("../outside")

    def test_storage_probe_does_not_leave_files(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            paths = main.StoragePaths(base / "core", base / "agents", base / "agents" / "a", base / "models")
            main.check_storage(paths)
            for folder in (paths.core, paths.agent, paths.models):
                self.assertEqual(list(folder.iterdir()), [])


class AgentRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name)
        self.paths = main.StoragePaths(base / "core", base / "agents", base / "agents" / "default", base / "models")

    def tearDown(self):
        self.temp.cleanup()

    def test_default_agent_bootstraps_with_limited_permissions(self):
        manifest = main.get_agent(self.paths, "default")
        self.assertEqual(manifest["status"], "enabled")
        self.assertIn("memory.read_own", manifest["capabilities"])
        self.assertNotIn("memory.read_prime", manifest["capabilities"])

    def test_unknown_agent_cannot_access_storage_or_memory(self):
        with self.assertRaises(KeyError):
            main.agent_add_memory(self.paths, "ghost", "private note", "test")
        with self.assertRaises(KeyError):
            main.agent_memory_paths(self.paths, "ghost")

    def test_agents_have_separate_private_memory(self):
        main.ensure_agent_registry(self.paths)
        main.create_agent(self.paths, "agent-b", "Agent B")
        main.agent_add_memory(self.paths, "default", "alpha private", "test")
        main.agent_add_memory(self.paths, "agent-b", "beta private", "test")
        a = main.agent_search_memory(self.paths, "default", "alpha")
        b = main.agent_search_memory(self.paths, "agent-b", "alpha")
        self.assertEqual(len(a), 1)
        self.assertEqual(b, [])

    def test_agent_prime_search_is_scoped_until_explicit_grant(self):
        main.ensure_agent_registry(self.paths)
        prime_record = {"id": "shared-1", "content": "shared durable knowledge", "layer": "prime",
                        "source": "test_fixture", "created_at": main._utc_now(), "confidence": 1.0,
                        "tags": [], "status": "active", "schema_version": main.MEMORY_SCHEMA_VERSION}
        main._write_memory_records(main._memory_file(self.paths, "prime"), [prime_record])
        self.assertEqual(main.agent_search_memory(self.paths, "default", "shared"), [])
        main.grant_agent_capability(self.paths, "default", "memory.read_prime", owner_approved=True)
        matches = main.agent_search_memory(self.paths, "default", "shared")
        self.assertEqual([item["id"] for item in matches], ["shared-1"])

    def test_agent_cannot_write_prime_directly(self):
        with self.assertRaises(PermissionError):
            main.agent_add_memory(self.paths, "default", "direct prime", "test", layer="prime")

    def test_secret_values_and_credential_field_names_are_rejected_from_agent_config(self):
        with self.assertRaises(ValueError):
            main.create_agent(self.paths, "unsafe", "Unsafe", config={"nested": {"api_key": "sk-abcdefghijklmnop12345"}})
        with self.assertRaises(ValueError):
            main.create_agent(self.paths, "unsafe2", "Unsafe", config={"api_key": "placeholder"})

    def test_unknown_capability_and_unapproved_grant_are_denied(self):
        main.ensure_agent_registry(self.paths)
        with self.assertRaises(ValueError):
            main.grant_agent_capability(self.paths, "default", "filesystem.root")
        with self.assertRaises(PermissionError):
            main.grant_agent_capability(self.paths, "default", "memory.read_prime")

    def test_disabled_agent_is_denied_and_can_be_reenabled(self):
        main.ensure_agent_registry(self.paths)
        main.create_agent(self.paths, "worker-1", "Worker")
        main.set_agent_status(self.paths, "worker-1", False, owner_approved=True)
        with self.assertRaises(PermissionError):
            main.agent_add_memory(self.paths, "worker-1", "blocked", "test")
        main.set_agent_status(self.paths, "worker-1", True, owner_approved=True)
        self.assertEqual(main.get_agent(self.paths, "worker-1")["status"], "enabled")

    def test_default_agent_cannot_be_disabled_and_ids_are_strict(self):
        with self.assertRaises(ValueError):
            main.set_agent_status(self.paths, "default", False, owner_approved=True)
        with self.assertRaises(ValueError):
            main.create_agent(self.paths, "../escape", "Bad")


if __name__ == "__main__":
    unittest.main()
