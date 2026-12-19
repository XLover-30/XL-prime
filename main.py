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
import calendar
import getpass
import json
import os
import platform
import re
import time
import uuid
import tempfile
from pathlib import Path
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Optional

APP_NAME = "XL PRIME"
APP_VERSION = "0.3.0"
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
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", value):
        raise ValueError("Agent ID must match [A-Za-z0-9][A-Za-z0-9._-]{0,63}.")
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




MEMORY_SCHEMA_VERSION = 1
TEMPORARY_MEMORY_TTL_SECONDS = 7 * 24 * 60 * 60
MEMORY_LAYERS = {"temporary", "secondary", "prime"}
SECRET_PATTERNS = [
    re.compile(r"(?i)(?:api[_-]?key|access[_-]?token|password|passwd|client[_-]?secret)\s*[:=]\s*\S+"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{12,}"),
    re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AIza[0-9A-Za-z_-]{30,}|xai-[A-Za-z0-9_-]{16,}|hf_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{12,})\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


def _reject_secret_content(content: str) -> None:
    if any(pattern.search(content) for pattern in SECRET_PATTERNS):
        raise ValueError("Memory write blocked: content appears to contain a credential or private key.")


def _memory_file(paths: StoragePaths, layer: str) -> Path:
    if layer == "temporary":
        return paths.agent / "memory" / "TEMPORARY.json"
    if layer == "secondary":
        return paths.agent / "memory" / "SECONDARY.json"
    if layer == "prime":
        return paths.core / "prime-memory" / "PRIME.json"
    raise ValueError("Unknown memory layer. Choose temporary, secondary or prime.")


def _load_memory_records(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Memory file could not be read safely: {type(exc).__name__}") from exc
    if not isinstance(payload, dict) or payload.get("schema_version") != MEMORY_SCHEMA_VERSION:
        raise RuntimeError("Unsupported or invalid memory schema; refusing to overwrite it.")
    records = payload.get("records")
    if not isinstance(records, list) or not all(isinstance(item, dict) for item in records):
        raise RuntimeError("Memory records are malformed; refusing to overwrite them.")
    return records


def _write_memory_records(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        versions = path.parent / "versions" / path.stem
        versions.mkdir(parents=True, exist_ok=True)
        snapshot = versions / f"{int(time.time() * 1000)}-{uuid.uuid4().hex[:8]}.json"
        snapshot.write_bytes(path.read_bytes())
    payload = {"schema_version": MEMORY_SCHEMA_VERSION, "updated_at": _utc_now(), "records": records}
    temporary = path.with_name(path.name + ".tmp-" + uuid.uuid4().hex)
    try:
        with temporary.open("x", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _expire_temporary_records(paths: StoragePaths) -> int:
    path = _memory_file(paths, "temporary")
    records = _load_memory_records(path)
    cutoff = time.time() - TEMPORARY_MEMORY_TTL_SECONDS
    kept = []
    expired = 0
    for record in records:
        try:
            created = calendar.timegm(time.strptime(record["created_at"], "%Y-%m-%dT%H:%M:%SZ"))
        except (KeyError, ValueError, TypeError):
            kept.append(record)
            continue
        if created < cutoff:
            expired += 1
        else:
            kept.append(record)
    if expired:
        _write_memory_records(path, kept)
    return expired


def add_memory(paths: StoragePaths, content: str, source: str, layer: str = "temporary",
               confidence: float = 0.5, tags: Optional[list[str]] = None) -> dict:
    if layer not in {"temporary", "secondary"}:
        raise ValueError("New memories may be added only to temporary or secondary layers; Prime requires promotion.")
    content = content.strip()
    source = source.strip()
    if not content:
        raise ValueError("Memory content cannot be empty.")
    if not source:
        raise ValueError("Memory source/provenance is required.")
    _reject_secret_content(source)
    clean_tags = [str(tag).strip() for tag in (tags or []) if str(tag).strip()]
    for tag in clean_tags:
        _reject_secret_content(tag)
    if not 0.0 <= confidence <= 1.0:
        raise ValueError("Confidence must be between 0 and 1.")
    _reject_secret_content(content)
    path = _memory_file(paths, layer)
    records = _load_memory_records(path)
    record = {
        "id": uuid.uuid4().hex,
        "content": content,
        "layer": layer,
        "source": source,
        "created_at": _utc_now(),
        "updated_at": _utc_now(),
        "confidence": round(float(confidence), 3),
        "promotion_score": round(float(confidence), 3),
        "tags": clean_tags,
        "status": "active",
        "schema_version": MEMORY_SCHEMA_VERSION,
    }
    records.append(record)
    _write_memory_records(path, records)
    return {key: value for key, value in record.items() if key != "content"} | {"content_length": len(content)}


def list_memory(paths: StoragePaths, layer: str) -> list[dict]:
    if layer not in MEMORY_LAYERS:
        raise ValueError("Unknown memory layer.")
    if layer == "temporary":
        _expire_temporary_records(paths)
    records = _load_memory_records(_memory_file(paths, layer))
    # CLI/status output omits content by default; callers can explicitly retrieve it.
    return [{key: value for key, value in item.items() if key != "content"} for item in records]


def search_memory(paths: StoragePaths, query: str, layers: Optional[list[str]] = None) -> list[dict]:
    terms = [term.casefold() for term in query.split() if term.strip()]
    if not terms:
        raise ValueError("Search query cannot be empty.")
    selected = layers or ["temporary", "secondary", "prime"]
    matches = []
    for layer in selected:
        if layer not in MEMORY_LAYERS:
            raise ValueError("Unknown memory layer.")
        if layer == "temporary":
            _expire_temporary_records(paths)
        for record in _load_memory_records(_memory_file(paths, layer)):
            haystack = (record.get("content", "") + " " + " ".join(record.get("tags", []))).casefold()
            score = sum(1 for term in terms if term in haystack)
            if score:
                matches.append({
                    "id": record.get("id"), "layer": layer, "source": record.get("source"),
                    "confidence": record.get("confidence"), "created_at": record.get("created_at"),
                    "match_score": score, "content": record.get("content", ""),
                })
    return sorted(matches, key=lambda item: (item["match_score"], item.get("confidence") or 0), reverse=True)


def promote_memory(paths: StoragePaths, memory_id: str, owner_approved: bool = False) -> dict:
    if not owner_approved:
        raise PermissionError("Prime Memory promotion requires explicit Owner approval.")
    source_path = _memory_file(paths, "secondary")
    source_records = _load_memory_records(source_path)
    target_path = _memory_file(paths, "prime")
    target_records = _load_memory_records(target_path)
    record = next((item for item in source_records if item.get("id") == memory_id), None)
    if record is None:
        raise KeyError("Secondary Memory record not found.")
    if float(record.get("confidence", 0)) < 0.8:
        raise ValueError("Promotion blocked: confidence must be at least 0.80.")
    _reject_secret_content(record.get("content", ""))
    if any(item.get("id") == memory_id for item in target_records):
        raise ValueError("Memory is already present in Prime Memory.")
    promoted = dict(record)
    promoted.update({
        "layer": "prime",
        "updated_at": _utc_now(),
        "promoted_at": _utc_now(),
        "promotion_approved": True,
        "promotion_score": round(float(record["confidence"]), 3),
    })
    target_records.append(promoted)
    _write_memory_records(target_path, target_records)
    source_records = [item for item in source_records if item.get("id") != memory_id]
    _write_memory_records(source_path, source_records)
    return {key: value for key, value in promoted.items() if key != "content"} | {"content_length": len(promoted.get("content", ""))}


def archive_memory(paths: StoragePaths, memory_id: str, layer: str,
                   owner_approved: bool = False) -> dict:
    if layer not in MEMORY_LAYERS:
        raise ValueError("Unknown memory layer.")
    if layer == "prime" and not owner_approved:
        raise PermissionError("Archiving Prime Memory requires explicit Owner approval.")
    source_path = _memory_file(paths, layer)
    records = _load_memory_records(source_path)
    record = next((item for item in records if item.get("id") == memory_id), None)
    if record is None:
        raise KeyError("Memory record not found.")
    archive_path = source_path.parent / "ARCHIVE.json"
    archived = _load_memory_records(archive_path)
    item = dict(record)
    item.update({"status": "archived", "archived_at": _utc_now(), "archived_from": layer})
    archived.append(item)
    _write_memory_records(archive_path, archived)
    _write_memory_records(source_path, [entry for entry in records if entry.get("id") != memory_id])
    return {"id": memory_id, "archived_from": layer, "status": "archived"}



AGENT_REGISTRY_SCHEMA_VERSION = 1
DEFAULT_AGENT_CAPABILITIES = ["memory.read_own", "memory.write_own", "memory.promote_prime"]


def _registry_file(paths):
    return paths.core / "agent-registry" / "REGISTRY.json"


def _reject_secret_tree(value):
    if isinstance(value, dict):
        for key, child in value.items():
            key_name = str(key).casefold().replace("-", "_")
            if any(term in key_name for term in ("api_key", "token", "password", "secret", "credential", "private_key")):
                raise ValueError("Agent config blocked: credential-like field names are not allowed.")
            _reject_secret_content(str(key))
            _reject_secret_tree(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            _reject_secret_tree(child)
    elif isinstance(value, str):
        _reject_secret_content(value)


def _load_agent_registry(paths):
    path = _registry_file(paths)
    if not path.exists():
        return {"schema_version": AGENT_REGISTRY_SCHEMA_VERSION, "agents": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError("Agent registry cannot be read safely.") from exc
    if not isinstance(data, dict) or data.get("schema_version") != AGENT_REGISTRY_SCHEMA_VERSION or not isinstance(data.get("agents"), dict):
        raise RuntimeError("Invalid Agent registry schema; refusing overwrite.")
    return data


def _write_agent_registry(paths, registry):
    path = _registry_file(paths)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        versions = path.parent / "versions"
        versions.mkdir(parents=True, exist_ok=True)
        (versions / (str(int(time.time() * 1000)) + "-" + uuid.uuid4().hex[:8] + ".json")).write_bytes(path.read_bytes())
    registry["updated_at"] = _utc_now()
    tmp = path.with_name(path.name + ".tmp-" + uuid.uuid4().hex)
    try:
        with tmp.open("x", encoding="utf-8") as handle:
            json.dump(registry, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def ensure_agent_registry(paths):
    registry = _load_agent_registry(paths)
    if "default" not in registry["agents"]:
        now = _utc_now()
        registry["agents"]["default"] = {"id": "default", "name": "Default Agent", "purpose": "Bootstrap workspace", "status": "enabled", "created_at": now, "updated_at": now, "manifest_version": 1, "capabilities": list(DEFAULT_AGENT_CAPABILITIES), "config": {}, "memory_scopes": ["own"]}
        _write_agent_registry(paths, registry)
    return registry


def create_agent(paths, agent_id, name, purpose="", capabilities=None, config=None):
    agent_id = _safe_agent_id(agent_id)
    if not name.strip():
        raise ValueError("Agent name cannot be empty.")
    config = config or {}
    if not isinstance(config, dict):
        raise ValueError("Agent config must be a JSON object.")
    _reject_secret_tree(config)
    caps = sorted(set(capabilities or ["memory.read_own", "memory.write_own"]))
    allowed = {"memory.read_own", "memory.write_own", "memory.read_prime", "memory.propose_prime", "memory.promote_prime", "memory.archive_prime"}
    if not set(caps).issubset(allowed):
        raise ValueError("Unknown Agent capability.")
    if set(caps) & {"memory.read_prime", "memory.promote_prime", "memory.archive_prime"}:
        raise PermissionError("Privileged Prime capabilities require a separate Owner grant.")
    registry = ensure_agent_registry(paths)
    if agent_id in registry["agents"]:
        raise ValueError("Agent ID already exists.")
    now = _utc_now()
    manifest = {"id": agent_id, "name": name.strip(), "purpose": purpose.strip(), "status": "enabled", "created_at": now, "updated_at": now, "manifest_version": 1, "capabilities": caps, "config": config, "memory_scopes": ["own"]}
    registry["agents"][agent_id] = manifest
    _write_agent_registry(paths, registry)
    for folder in ("memory", "state", "config"):
        (paths.agents / agent_id / folder).mkdir(parents=True, exist_ok=True)
    return dict(manifest)


def list_agents(paths):
    registry = ensure_agent_registry(paths)
    return [{k: v for k, v in item.items() if k != "config"} for _, item in sorted(registry["agents"].items())]


def get_agent(paths, agent_id, include_config=False):
    agent_id = _safe_agent_id(agent_id)
    item = ensure_agent_registry(paths)["agents"].get(agent_id)
    if item is None:
        raise KeyError("Unknown Agent ID.")
    if item.get("status") != "enabled":
        raise PermissionError("Agent is disabled.")
    return dict(item) if include_config else {k: v for k, v in item.items() if k != "config"}


def set_agent_status(paths, agent_id, enabled, owner_approved=False):
    agent_id = _safe_agent_id(agent_id)
    if agent_id == "default" and not enabled:
        raise ValueError("The default Agent cannot be disabled.")
    if not owner_approved:
        raise PermissionError("Agent lifecycle changes require Owner approval.")
    registry = ensure_agent_registry(paths)
    item = registry["agents"].get(agent_id)
    if item is None:
        raise KeyError("Unknown Agent ID.")
    item["status"] = "enabled" if enabled else "disabled"
    item["updated_at"] = _utc_now()
    _write_agent_registry(paths, registry)
    return {"id": agent_id, "status": item["status"]}


def grant_agent_capability(paths, agent_id, capability, owner_approved=False):
    allowed = {"memory.read_own", "memory.write_own", "memory.read_prime", "memory.propose_prime", "memory.promote_prime", "memory.archive_prime"}
    if capability not in allowed:
        raise ValueError("Unknown Agent capability.")
    if not owner_approved:
        raise PermissionError("Capability grants require Owner approval.")
    registry = ensure_agent_registry(paths)
    item = registry["agents"].get(_safe_agent_id(agent_id))
    if item is None or item.get("status") != "enabled":
        raise PermissionError("Agent is unknown or disabled.")
    if capability not in item["capabilities"]:
        item["capabilities"].append(capability)
        item["capabilities"].sort()
        item["updated_at"] = _utc_now()
        _write_agent_registry(paths, registry)
    return {"id": agent_id, "capabilities": list(item["capabilities"])}


def authorize_agent(paths, agent_id, capability):
    item = get_agent(paths, agent_id, include_config=True)
    if capability not in item["capabilities"]:
        raise PermissionError("Agent lacks required capability: " + capability)
    return item


def agent_memory_paths(paths, agent_id):
    authorize_agent(paths, agent_id, "memory.read_own")
    return StoragePaths(paths.core, paths.agents, paths.agents / _safe_agent_id(agent_id), paths.models)


def agent_add_memory(paths, agent_id, content, source, layer="temporary", confidence=0.5):
    if layer not in {"temporary", "secondary"}:
        raise PermissionError("Agents cannot write directly to Prime Memory.")
    authorize_agent(paths, agent_id, "memory.write_own")
    return add_memory(agent_memory_paths(paths, agent_id), content, source, layer, confidence)


def agent_search_memory(paths, agent_id, query):
    item = authorize_agent(paths, agent_id, "memory.read_own")
    layers = ["temporary", "secondary"]
    if "memory.read_prime" in item["capabilities"]:
        layers.append("prime")
    return search_memory(agent_memory_paths(paths, agent_id), query, layers=layers)


def agent_promote_memory(paths, agent_id, memory_id, owner_approved=False):
    authorize_agent(paths, agent_id, "memory.promote_prime")
    return promote_memory(agent_memory_paths(paths, agent_id), memory_id, owner_approved)


def agent_archive_memory(paths, agent_id, memory_id, layer, owner_approved=False):
    cap = "memory.archive_prime" if layer == "prime" else "memory.write_own"
    authorize_agent(paths, agent_id, cap)
    return archive_memory(agent_memory_paths(paths, agent_id), memory_id, layer, owner_approved)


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
    parser.add_argument("--agent-create", metavar="AGENT_ID", help="Create a registered Agent.")
    parser.add_argument("--agent-name", default="", help="Display name for --agent-create.")
    parser.add_argument("--agent-purpose", default="", help="Purpose for --agent-create.")
    parser.add_argument("--agent-list", action="store_true", help="List registered Agents.")
    parser.add_argument("--agent-show", metavar="AGENT_ID", help="Show an Agent manifest.")
    parser.add_argument("--agent-disable", metavar="AGENT_ID", help="Disable an Agent (requires --owner-approved).")
    parser.add_argument("--agent-enable", metavar="AGENT_ID", help="Enable an Agent (requires --owner-approved).")
    parser.add_argument("--agent-grant", metavar="CAPABILITY", help="Grant capability to --agent-id (requires --owner-approved).")
    parser.add_argument("--memory-add", help="Add memory content (shell history may retain command arguments; avoid secrets).")
    parser.add_argument("--memory-layer", choices=["temporary", "secondary"], default="temporary")
    parser.add_argument("--memory-source", help="Required provenance label for --memory-add.")
    parser.add_argument("--memory-confidence", type=float, default=0.5)
    parser.add_argument("--memory-list", choices=sorted(MEMORY_LAYERS))
    parser.add_argument("--memory-search", help="Search memory content.")
    parser.add_argument("--memory-promote", metavar="MEMORY_ID", help="Promote Secondary Memory to Prime Memory.")
    parser.add_argument("--memory-archive", metavar="MEMORY_ID", help="Archive a memory record.")
    parser.add_argument("--memory-archive-layer", choices=sorted(MEMORY_LAYERS), default="secondary")
    parser.add_argument("--owner-approved", action="store_true", help="Explicitly approve a Prime Memory promotion/archive.")
    args = parser.parse_args()

    print_banner()
    if (args.agent_create or args.agent_list or args.agent_show or args.agent_disable or
            args.agent_enable or args.agent_grant or args.memory_add or args.memory_list or
            args.memory_search or args.memory_promote or args.memory_archive):
        try:
            paths = resolve_storage_paths(args.agent_id)
            storage_status = check_storage(paths)
            if not storage_status.get("ok"):
                print("Persistent storage is unavailable; memory operation cancelled.", file=sys.stderr)
                return 4
            ensure_agent_registry(paths)
            if args.agent_create:
                result = create_agent(paths, args.agent_create, args.agent_name, args.agent_purpose)
                print(json.dumps({k: v for k, v in result.items() if k != "config"}, ensure_ascii=False, indent=2))
            elif args.agent_list:
                print(json.dumps(list_agents(paths), ensure_ascii=False, indent=2))
            elif args.agent_show:
                print(json.dumps(get_agent(paths, args.agent_show, include_config=True), ensure_ascii=False, indent=2))
            elif args.agent_disable:
                print(json.dumps(set_agent_status(paths, args.agent_disable, False, args.owner_approved), indent=2))
            elif args.agent_enable:
                print(json.dumps(set_agent_status(paths, args.agent_enable, True, args.owner_approved), indent=2))
            elif args.agent_grant:
                print(json.dumps(grant_agent_capability(paths, args.agent_id, args.agent_grant, args.owner_approved), indent=2))
            elif args.memory_add:
                if not args.memory_source:
                    raise ValueError("--memory-source is required when adding memory.")
                result = agent_add_memory(paths, args.agent_id, args.memory_add, args.memory_source, args.memory_layer, args.memory_confidence)
                print(json.dumps(result, ensure_ascii=False, indent=2))
            elif args.memory_list:
                scoped = agent_memory_paths(paths, args.agent_id)
                authorize_agent(paths, args.agent_id, "memory.read_own")
                if args.memory_list == "prime":
                    authorize_agent(paths, args.agent_id, "memory.read_prime")
                print(json.dumps(list_memory(scoped, args.memory_list), ensure_ascii=False, indent=2))
            elif args.memory_search:
                print(json.dumps(agent_search_memory(paths, args.agent_id, args.memory_search), ensure_ascii=False, indent=2))
            elif args.memory_promote:
                result = agent_promote_memory(paths, args.agent_id, args.memory_promote, args.owner_approved)
                print(json.dumps(result, ensure_ascii=False, indent=2))
            elif args.memory_archive:
                result = agent_archive_memory(paths, args.agent_id, args.memory_archive, args.memory_archive_layer, args.owner_approved)
                print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        except (ValueError, RuntimeError, PermissionError, KeyError) as exc:
            print(f"Memory operation blocked: {exc}", file=sys.stderr)
            return 5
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
