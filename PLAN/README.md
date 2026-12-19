# XL PRIME — Master Plan
Status: Planning baseline approved; implementation not started.
Repository: XLover-30/XL-prime
First runtime: Google Colab.

## Final decisions
- Drive: Separate roots for PRIME Core, each Agent, and Models.
- Sync: Automatic, journal-based, conflict-aware.
- Agent Memory: Isolated; Shared Prime Memory is brokered by PRIME Core.
- API Secrets: Hybrid — Colab Secrets/environment injection plus encrypted Drive Vault.
- GitHub: Source code, tests, public docs and explicitly approved public templates only.
- Colab-first; later Termux, Linux, Windows, macOS and cloud adapters.
- Owner approval for sensitive actions and production evolution.

## Plan files
00_MASTER_ROADMAP.md — phases, dependencies and milestones.
01_PRODUCT_VISION.md — product goals, scope and non-goals.
02_SYSTEM_ARCHITECTURE.md — Core, control systems and interfaces.
03_COLAB_RUNTIME.md — Colab bootstrap and notebooks.
04_STORAGE_ARCHITECTURE.md — Drive roots and portable storage.
05_MEMORY_SYSTEM.md — Temporary, Secondary and Prime Memory.
06_AGENT_FACTORY.md — Agent types, isolation and lifecycle.
07_SKILL_REGISTRY.md — reusable Skills and versioning.
08_SYNC_BACKUP_RECOVERY.md — auto sync, conflicts and restore.
09_API_VAULT_GOVERNANCE.md — secrets, permissions and approvals.
10_MODEL_TRAINING_LAB.md — datasets, fine-tuning and evaluation.
11_UNIVERSE_MANAGER.md — XL OVER 3.0 canon and continuity.
12_UI_CROSS_PLATFORM.md — adaptive UI and portability.
13_GITHUB_SECURITY_RELEASE.md — source-only GitHub policy.
14_TESTING_OPERATIONS.md — QA, monitoring and release gates.
15_DECISIONS_GLOSSARY.md — approved decisions and terminology.

## Working rule
Implement one phase at a time. Read its plan, implement, test, document and obtain Owner approval before moving to the next phase. Never store personal Memory, Agent state, API credentials, private datasets or private model artifacts in GitHub.
