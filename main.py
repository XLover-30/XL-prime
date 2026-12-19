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
    args = parser.parse_args()

    print_banner()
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
