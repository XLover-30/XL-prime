# XL PRIME

Owner-controlled, modular AI runtime. The repository contains **source code and public documentation only**. API keys and private runtime data must remain on the device or in that runtime's secret manager.

## Quick start

```bash
python main.py
```

The entry point detects the runtime and loads credentials without saving them. If no credential is found in a non-interactive session, setup stops safely.

## API key policy — mandatory

- Never put API keys in GitHub, source files, notebooks, README files, Issues, commits, or screenshots.
- Never create a committed `.env` file containing a real key.
- XL PRIME does not write API keys to disk. Credentials are held in process memory only.
- Configure credentials independently on every device/runtime.
- Use HTTPS endpoints only.
- Rotate/revoke a key immediately if it is exposed.

### Google Colab

1. Open the notebook in Colab and clone this repository.
2. In Colab, open the **Secrets** (key icon) panel.
3. Add a secret named `OPENAI_API_KEY` (or `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`).
4. Enable notebook access for that secret.
5. Run:

```python
!git clone https://github.com/XLover-30/XL-prime.git
%cd XL-prime
!python main.py --storage-check --agent-id default
!python main.py --provider openai --model gpt-4o-mini --check
```

Colab Secret values are read through `google.colab.userdata`; they are not copied into the repository or printed. The first implementation supports credential discovery and safe validation. Live API testing is currently implemented for OpenAI-compatible endpoints using `--test-api`.

### Termux / Linux / macOS / Windows

Set the provider key in the device's environment, then run `python main.py`. Example for a temporary shell session:

```bash
export OPENAI_API_KEY='paste-your-key-in-your-private-terminal'
python main.py --provider openai --model gpt-4o-mini --check
```

PowerShell:

```powershell
$env:OPENAI_API_KEY = Read-Host "OpenAI API key"
python .\main.py --provider openai --model gpt-4o-mini --check
```

Do not paste a real key into GitHub or a shared notebook cell. For persistent local setup, use the operating system's secret manager or private shell environment configuration; never commit those files.

## Supported provider credential names

| Provider | Environment / Colab Secret |
|---|---|
| OpenAI | `OPENAI_API_KEY` |
| Gemini | `GEMINI_API_KEY` |
| Anthropic | `ANTHROPIC_API_KEY` |
| Groq | `GROQ_API_KEY` |
| OpenRouter | `OPENROUTER_API_KEY` |
| Custom | `XLPRIME_API_KEY` + `XLPRIME_BASE_URL` |

Generic override: `XLPRIME_API_KEY`. Provider selection: `XLPRIME_PROVIDER`. Model selection: `XLPRIME_MODEL`.

## Storage layout

`--storage-check` creates and verifies separate persistent roots outside the Git checkout:

- Colab: `/content/drive/MyDrive/XL-PRIME-CORE`, `XL-PRIME-AGENTS/<agent_id>`, `XL-PRIME-MODELS`.
- Termux: `~/xl-prime-data/` with the same three subfolders.
- Linux/macOS: `~/.xl-prime/data/` with the same three subfolders.
- Windows: `%LOCALAPPDATA%/XLPrime/data/` with the same three subfolders.

Override with `XLPRIME_DATA_ROOT`, or set `XLPRIME_CORE_ROOT`, `XLPRIME_AGENTS_ROOT`, and `XLPRIME_MODELS_ROOT` independently. On Colab, Drive must already be mounted; the check fails safely if it is not. The health probe creates a temporary file, reads it back, then removes it.

## Commands

- `python main.py` — start setup, prompt for a key securely if needed.
- `python main.py --check` — validate credential presence without a network call.
- `python main.py --storage-check --agent-id default` — create and verify Core, Agent and Model storage roots without requiring an API key.
- `python main.py --test-api` — live HTTPS check for OpenAI-compatible providers.
- `python main.py --provider groq --model llama-3.3-70b-versatile --check`

## Three-layer Memory (Phase 3)

The single `main.py` entry point supports:

- Add Temporary or Secondary records with required source/provenance and confidence.
- List a layer (content is omitted from list output), search all layers, archive records and inspect stable IDs.
- Promote Secondary → Prime only with `--owner-approved` and confidence >= 0.80.
- Temporary records expire after seven days when read/searched. Mutations snapshot the previous JSON state before atomic replacement.
- Credential-like content/private-key blocks are rejected. Memory is stored outside the Git checkout: Temporary/Secondary under the Agent root; Prime under the shared Core root.

Examples:

```bash
python main.py --memory-add "Project note" --memory-layer secondary --memory-source "owner_note" --memory-confidence 0.9
python main.py --memory-list secondary
python main.py --memory-search "project note"
python main.py --memory-promote MEMORY_ID --owner-approved
python main.py --memory-archive MEMORY_ID --memory-archive-layer secondary
```

Do not put sensitive notes in shell command arguments: terminal history may retain them. Multiple simultaneous writers to the same Drive memory files are not supported yet. Search is lexical; semantic retrieval and automatic extraction are future work.

## Agent Registry & Isolation (Phase 4 MVP)

Agents are registered in the Core registry at `agent-registry/REGISTRY.json`. Each Agent receives a private data root under `XL-PRIME-AGENTS/<agent_id>`, with separate memory, state and config directories. The registry stores non-secret manifests only.

Examples:

```bash
python main.py --agent-list
python main.py --agent-create research --agent-name "Research Agent" --agent-purpose "Research and synthesis"
python main.py --agent-show research
python main.py --agent-disable research --owner-approved
python main.py --agent-enable research --owner-approved
python main.py --agent-grant memory.read_prime --agent-id research --owner-approved
```

Agent memory operations are scoped to the registered, enabled Agent. Unknown/disabled Agents are denied; Temporary and Secondary Memory remain private; Prime Memory read access requires an explicit capability grant; Agents cannot write directly to Prime. Capability grants and lifecycle changes require the local `--owner-approved` flag. This is a single-owner MVP, not authenticated multi-user security. The runtime operator can bypass local CLI controls, and concurrent registry/memory writers are not yet supported.

## Current implementation boundary

The bootstrap, device-local API credential plumbing, storage-root resolution and read/write health checks are implemented. Automatic memory extraction, semantic retrieval, Sync/recovery, backup/restore, full governance, Skill/Agent factories, training and Universe/UI modules are not implemented yet. Unsupported provider live-test adapters will be added separately. No key is persisted by this version.
