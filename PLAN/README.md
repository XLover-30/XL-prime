# XL PRIME — Master Plan

Status: Initial implementation started — Phase 1 (single-file bootstrap and device-local API connection).
Repository: XLover-30/XL-prime
First runtime: Google Colab.
Application entry point: `main.py`.

## Final decisions
- Drive: Separate roots for PRIME Core, each Agent, and Models.
- Sync: Automatic, journal-based, conflict-aware.
- Agent Memory: Isolated; Shared Prime Memory is brokered by PRIME Core.
- API connection code is in GitHub; API key values are never in GitHub.
- Google Colab reads provider keys from Colab Secrets after cloning.
- Termux and desktop platforms use keys configured locally on that device.
- Credentials are not synchronized between devices or stored in PRIME Memory/Drive.
- One shared `main.py` entry point; runtime adapters provide device-specific services.
- GitHub: Source code, tests, public docs and explicitly approved public templates only.
- Colab-first; later Termux, Linux, Windows, macOS and cloud adapters.
- Owner approval for sensitive actions and production evolution.

## Quick start
See repository-root `README.md`. In Colab, add the provider key to the Colab Secrets panel, enable notebook access, clone the repository, then run `python main.py --provider openai --check`.

## Plan files
00_MASTER_ROADMAP.md — phases, dependencies and milestones.
01_PRODUCT_VISION.md — product goals, scope and non-goals.
02_SYSTEM_ARCHITECTURE.md — Core, control systems and interfaces.
03_COLAB_RUNTIME.md — Colab bootstrap and device-local secret retrieval.
04_STORAGE_ARCHITECTURE.md — Drive roots and portable storage.
05_MEMORY_SYSTEM.md — Temporary, Secondary and Prime Memory.
06_AGENT_FACTORY.md — Agent types, isolation and lifecycle.
07_SKILL_REGISTRY.md — reusable Skills and versioning.
08_SYNC_BACKUP_RECOVERY.md — auto sync, conflicts and restore.
09_API_VAULT_GOVERNANCE.md — credential sources, permissions and approvals.
10_MODEL_TRAINING_LAB.md — datasets, fine-tuning and evaluation.
11_UNIVERSE_MANAGER.md — XL OVER 3.0 canon and continuity.
12_UI_CROSS_PLATFORM.md — adaptive UI and portability.
13_GITHUB_SECURITY_RELEASE.md — source-only GitHub and secret exclusion.
14_TESTING_OPERATIONS.md — QA, monitoring and release gates.
15_DECISIONS_GLOSSARY.md — approved decisions and terminology.

## Working rule
Implement one phase at a time. Read its plan, implement, test, document and obtain Owner approval before moving to the next phase. Never store personal Memory, Agent state, API credentials, private datasets or private model artifacts in GitHub.
