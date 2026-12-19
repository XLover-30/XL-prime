# 03 — Colab Runtime

## Purpose
Google Colab is the first runtime. Its local filesystem is ephemeral; persistent user data must be stored on mounted Google Drive. The single supported application entry point is repository-root `main.py`; notebooks are launch/setup surfaces, not separate application implementations.

## Startup
1. Open the Colab notebook and clone/update the public source repository.
2. Mount Drive and validate read/write; persistent storage mode fails safely if Drive is not mounted.
3. Detect Colab runtime.
4. Read provider credentials from Colab Secrets through `google.colab.userdata`.
5. Validate credential presence without printing or persisting the value.
6. Initialize the API connector and selected provider adapter.
7. Resolve Core, Agent and Model roots.
8. Validate schema/storage, initialize Governance, recover session and start available modules.

## Colab API setup — mandatory
- In Colab's Secrets panel, create `OPENAI_API_KEY` (or `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`).
- Enable notebook access for the selected secret.
- Clone the repository, then run `!python main.py --provider openai --model gpt-4o-mini --check`.
- The code reads the secret at runtime. It must never be copied into a notebook cell, source file, Drive config, GitHub, log or output.
- If the secret is unavailable, fail safely with setup instructions. Never silently switch to a key stored in GitHub.
- Live API connectivity test is optional and must use HTTPS.

## Paths
Source: /content/XL-prime
Drive mount: /content/drive
Core: /content/drive/MyDrive/XL-PRIME-CORE
Agents: /content/drive/MyDrive/XL-PRIME-AGENTS/<agent_id>
Models: /content/drive/MyDrive/XL-PRIME-MODELS
Ephemeral cache: /content/prime-runtime

## Storage health check
After mounting Drive, run `!python main.py --storage-check --agent-id default`. The command creates/verifies Core, Agent and Model roots and uses a temporary probe file that is deleted immediately. It does not require an API key. If Drive is not mounted or writable, the command exits non-zero and does not pretend that ephemeral storage is persistent.

## Entry point
`main.py` is the one-file application bootstrap. It detects runtime, resolves the credential source, validates the connection and dispatches to Core modules as they are implemented. Do not create separate platform-specific copies of PRIME business logic.

## Limitations
Colab sessions reset, GPU availability varies, Drive I/O can be slow, and Colab is not an always-on server. Heavy training may need another GPU host later. Colab Secrets access requires the notebook user to explicitly grant access.

## Tests
Missing Drive blocks persistent mode; read-only Drive fails the write probe; storage roots remain outside source checkout; missing Colab Secret produces a safe setup error; no credential is printed or written to disk.
