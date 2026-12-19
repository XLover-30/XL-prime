# 03 — Colab Runtime
## Purpose
Google Colab is the first runtime. Its local filesystem is ephemeral; persistent user data must be stored on mounted Google Drive.

## Startup
1. Start notebook and check packages.
2. Mount Drive and validate read/write.
3. Clone or update approved GitHub source.
4. Detect Colab runtime.
5. Resolve Core, Agent and Model roots.
6. Validate schema and storage.
7. Initialize secrets and Governance.
8. Select Agent ID and load only its permitted data.
9. Recover journal and start services.

## Paths
Source: /content/XL-prime
Drive mount: /content/drive
Core: /content/drive/MyDrive/XL-PRIME-CORE
Agents: /content/drive/MyDrive/XL-PRIME-AGENTS/<agent_id>
Models: /content/drive/MyDrive/XL-PRIME-MODELS
Ephemeral cache: /content/prime-runtime

## Notebooks
prime_core.ipynb, memory_agent.ipynb, universe_agent.ipynb, creative_agent.ipynb, research_agent.ipynb, agent_factory.ipynb and training_lab.ipynb.

Every notebook identifies Agent ID and unique runtime session. No hard-coded credentials. Startup fails safely if persistent storage is unavailable. Shutdown performs bounded sync; interrupted writes are recovered from durable journal entries.

## Limitations
Colab sessions reset, GPU availability varies, Drive I/O can be slow, and Colab is not an always-on server. Heavy training may need another GPU host later.

## Tests
Missing Drive blocks persistent mode; read-only Drive disables writes; reset restores state; separate Agent IDs resolve separate roots.
