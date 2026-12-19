#!/usr/bin/env python3
"""XL PRIME — single-file bootstrap and device-local API connection manager.

API keys are NEVER written to this repository, config files, logs, or runtime data.
Credential lookup order:
  1. XLPRIME_API_KEY environment variable
  2. Provider-specific environment variable (for example OPENAI_API_KEY)
  3. Google Colab Secrets (when running in Colab)
  4. Interactive getpass prompt (memory-only for this process)

The same entry point is intended for Colab, Termux, Linux, macOS and Windows.
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import platform
import tempfile
from pathlib import Path
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Optional

APP_NAME = "XL PRIME"
APP_VERSION = "0.1.0"
PROVIDERS = {
    "openai": {"env": "OPENAI_API_KEY", "base_url": "https://api.openai.com/v1"},
    "gemini": {"env": "GEMINI_API_KEY", "base_url": "https://generativelanguage.googleapis.com/v1beta"},
    "anthropic": {"env": "ANTHROPIC_API_KEY", "base_url": "https://api.anthropic.com/v1"},
    "groq": {"env": "GROQ_API_KEY", "base_url": "https://api.groq.com/openai/v1"},
    "openrouter": {"env": "OPENROUTER_API_KEY", "base_url": "https://openrouter.ai/api/v1"},
    "custom": {"env": "XLPRIME_API_KEY", "base_url": ""},
}


@dataclass
class APIConnection:
    provider: str
    api_key: str
    base_url: str
    model: str


def detect_runtime() -> str:
    if "COLAB_RELEASE_TAG" in os.environ:
        return "colab"
    if "TERMUX_VERSION" in os.environ or os.path.isdir("/data/data/com.termux"):
        return "termux"
    return platform.system().lower()


@dataclass
class StoragePaths:
    core: Path
    agents: Path
    agent: Path
    models: Path


def _safe_agent_id(agent_id: str) -> str:
    value = agent_id.strip()
    if not value or value in {".", ".."} or any(ch in value for ch in ("/", "\\", "\\0")):
        raise ValueError("Agent ID must be a simple folder name (letters, numbers, dot, underscore or hyphen).")
    if not all(ch.isalnum() or ch in "._-" for ch in value):
        raise ValueError("Agent ID contains unsupported characters.")
    return value


def resolve_storage_paths(agent_id: str = "default") -> StoragePaths:
    """Resolve independent persistent roots; never place runtime data in the source checkout."""
    agent_id = _safe_agent_id(agent_id)
    runtime = detect_runtime()
    if runtime == "colab":
        base = Path(os.getenv("XLPRIME_DATA_ROOT", "/content/drive/MyDrive"))
        defaults = {
            "core": base / "XL-PRIME-CORE",
            "agents": base / "XL-PRIME-AGENTS",
            "models": base / "XL-PRIME-MODELS",
        }
    elif runtime == "termux":
        base = Path(os.getenv("XLPRIME_DATA_ROOT", str(Path.home() / "xl-prime-data")))
        defaults = {"core": base / "XL-PRIME-CORE", "agents": base / "XL-PRIME-AGENTS", "models": base / "XL-PRIME-MODELS"}
    elif runtime == "windows":
        local = os.getenv("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))
        base = Path(os.getenv("XLPRIME_DATA_ROOT", str(Path(local) / "XLPrime" / "data")))
        defaults = {"core": base / "XL-PRIME-CORE", "agents": base / "XL-PRIME-AGENTS", "models": base / "XL-PRIME-MODELS"}
    else:
        base = Path(os.getenv("XLPRIME_DATA_ROOT", str(Path.home() / ".xl-prime" / "data")))
        defaults = {"core": base / "XL-PRIME-CORE", "agents": base / "XL-PRIME-AGENTS", "models": base / "XL-PRIME-MODELS"}

    core = Path(os.getenv("XLPRIME_CORE_ROOT", str(defaults["core"]))).expanduser()
    agents = Path(os.getenv("XLPRIME_AGENTS_ROOT", str(defaults["agents"]))).expanduser()
    models = Path(os.getenv("XLPRIME_MODELS_ROOT", str(defaults["models"]))).expanduser()
    return StoragePaths(core=core, agents=agents, agent=agents / agent_id, models=models)


def check_storage(paths: StoragePaths, create: bool = True) -> dict:
    """Create roots if requested and verify each with a temporary write/read/delete probe."""
    results = {}
    if detect_runtime() == "colab" and not Path("/content/drive/MyDrive").is_dir():
        return {
            "ok": False,
            "runtime": "colab",
            "drive_mounted": False,
            "error": "Google Drive is not mounted; mount Drive before creating persistent storage roots.",
        }
    for label, path in (("core", paths.core), ("agents", paths.agent), ("models", paths.models)):
        try:
            if create:
                path.mkdir(parents=True, exist_ok=True)
            if not path.is_dir():
                raise OSError("directory does not exist")
            with tempfile.NamedTemporaryFile(prefix=".xlprime-health-", dir=str(path), delete=False) as handle:
                probe = Path(handle.name)
                handle.write(b"xl-prime-storage-health")
                handle.flush()
                os.fsync(handle.fileno())
            try:
                if probe.read_bytes() != b"xl-prime-storage-health":
                    raise OSError("read-back verification failed")
            finally:
                probe.unlink(missing_ok=True)
            results[label] = {"ok": True, "path": str(path), "read_write": True}
        except Exception as exc:
            results[label] = {"ok": False, "path": str(path), "error": type(exc).__name__}
    results["ok"] = all(item["ok"] for item in results.values() if isinstance(item, dict))
    results["runtime"] = detect_runtime()
    return results


def _colab_secret(names: list[str]) -> Optional[str]:
    """Read a Colab Secret without printing it. Missing/inaccessible secrets are ignored."""
    if detect_runtime() != "colab":
        return None
    try:
        from google.colab import userdata  # type: ignore
        for name in names:
            try:
                value = userdata.get(name)
                if value and value.strip():
                    return value.strip()
            except Exception:
                continue
    except Exception:
        return None
    return None


def resolve_api_key(provider: str, interactive: bool = True) -> Optional[str]:
    provider = provider.lower().strip()
    if provider not in PROVIDERS:
        raise ValueError(f"Unsupported provider: {provider}")
    names = ["XLPRIME_API_KEY", PROVIDERS[provider]["env"]]
    # Environment variables work on every platform and are the preferred local
    # injection mechanism. Values are never persisted by XL PRIME.
    for name in names:
        value = os.environ.get(name)
        if value and value.strip():
            return value.strip()
    value = _colab_secret(names)
    if value:
        return value
    if interactive and sys.stdin.isatty():
        value = getpass.getpass(f"Enter {provider} API key (input hidden; memory-only): ").strip()
        return value or None
    return None


def build_connection(provider: str, model: str, base_url: Optional[str] = None,
                     interactive: bool = True) -> APIConnection:
    provider = provider.lower().strip()
    if provider not in PROVIDERS:
        raise ValueError(f"Unsupported provider '{provider}'. Choose: {', '.join(PROVIDERS)}")
    key = resolve_api_key(provider, interactive=interactive)
    if not key:
        raise RuntimeError(
            f"No API key found for {provider}. Add it to Colab Secrets, set "
            f"{PROVIDERS[provider]['env']} (or XLPRIME_API_KEY) on this device, "
            "or run interactively to enter it securely."
        )
    return APIConnection(provider, key, (base_url or PROVIDERS[provider]["base_url"]).rstrip("/"), model)


def validate_connection(connection: APIConnection) -> tuple[bool, str]:
    """Validate credential presence without sending the key to a provider."""
    if not connection.api_key or len(connection.api_key.strip()) < 8:
        return False, "API key is empty or suspiciously short."
    if connection.provider == "custom" and not connection.base_url:
        return False, "Custom provider requires XLPRIME_BASE_URL or --base-url."
    if not connection.model:
        return False, "A model name is required."
    return True, "Credential loaded in process memory. No key was saved."


def safe_status(connection: APIConnection) -> dict:
    """Return metadata only; deliberately never include the credential."""
    return {
        "provider": connection.provider,
        "model": connection.model,
        "base_url": connection.base_url,
        "credential_loaded": bool(connection.api_key),
        "credential_storage": "process_memory_only",
        "runtime": detect_runtime(),
    }


def run_openai_compatible_test(connection: APIConnection) -> tuple[bool, str]:
    """Optional live check for OpenAI-compatible providers (OpenAI/Groq/OpenRouter/custom).

    The key is sent only to the configured HTTPS API endpoint. It is never logged.
    """
    if connection.provider not in {"openai", "groq", "openrouter", "custom"}:
        return False, "Live test adapter is not implemented for this provider yet; credential presence was checked."
    if not connection.base_url.startswith("https://"):
        return False, "Refusing to send credentials to a non-HTTPS endpoint."
    request = urllib.request.Request(
        connection.base_url + "/models",
        headers={"Authorization": "Bearer " + connection.api_key, "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            if 200 <= response.status < 300:
                return True, "Provider endpoint responded successfully."
            return False, f"Provider returned HTTP {response.status}."
    except urllib.error.HTTPError as exc:
        return False, f"Provider rejected the request (HTTP {exc.code}); verify key permissions."
    except Exception as exc:
        return False, f"Connection failed: {type(exc).__name__}. Check network and endpoint."


def print_banner() -> None:
    print(f"\n{APP_NAME} v{APP_VERSION}")
    print("Device-local API credentials • No secrets in GitHub")
    print(f"Runtime: {detect_runtime()} | Python: {platform.python_version()}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Start XL PRIME and configure a device-local model API.")
    parser.add_argument("--provider", choices=sorted(PROVIDERS), default=os.getenv("XLPRIME_PROVIDER", "openai"))
    parser.add_argument("--model", default=os.getenv("XLPRIME_MODEL", "gpt-4o-mini"))
    parser.add_argument("--base-url", default=os.getenv("XLPRIME_BASE_URL"))
    parser.add_argument("--check", action="store_true", help="Check credentials and print safe connection metadata.")
    parser.add_argument("--test-api", action="store_true", help="Make a live HTTPS /models check for supported providers.")
    parser.add_argument("--storage-check", action="store_true", help="Create and verify the Core, Agent and Model data roots.")
    parser.add_argument("--agent-id", default=os.getenv("XLPRIME_AGENT_ID", "default"), help="Agent-specific private storage folder name.")
    args = parser.parse_args()

    print_banner()
    if args.storage_check:
        try:
            paths = resolve_storage_paths(args.agent_id)
            status = check_storage(paths)
            print(json.dumps(status, indent=2))
            if not status["ok"]:
                if detect_runtime() == "colab":
                    print("Drive storage is unavailable. Mount Google Drive and grant access, then retry.", file=sys.stderr)
                return 4
            return 0
        except (ValueError, OSError) as exc:
            print(f"Storage setup error: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 4
    try:
        connection = build_connection(args.provider, args.model, args.base_url, interactive=True)
        valid, message = validate_connection(connection)
        print(message)
        if not valid:
            return 2
        print(json.dumps(safe_status(connection), indent=2))
        if args.test_api:
            ok, detail = run_openai_compatible_test(connection)
            print(("PASS: " if ok else "NOTICE: ") + detail)
            if not ok:
                return 3
        elif not args.check:
            print("\nAPI connection is ready. PRIME application modules will be initialized in subsequent development phases.")
        return 0
    except (ValueError, RuntimeError) as exc:
        print(f"Setup error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
