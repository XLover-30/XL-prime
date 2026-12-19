# 15 — Decisions & Glossary

## Approved Architecture Decision Records

ADR-001 Colab-first: Google Colab is first runtime; Drive stores persistent PRIME application data because runtime filesystem is ephemeral.

ADR-002 Separate Drive roots: Core, Agents and Models have independent roots; each Agent has its own subfolder.

ADR-003 Automatic sync: journal-based, coordinator-mediated sync; no uncontrolled concurrent shared database writes.

ADR-004 Isolated Agent Memory: private Agent memory/state; Core brokers approved Shared Prime Memory.

ADR-005 Device-local API credentials: GitHub stores only API connection code and public configuration metadata. Real API keys never enter the repository or Git history.

ADR-006 Colab credential source: Google Colab Secrets is the source of provider API keys. After cloning, `main.py` reads the selected Secret at runtime through `google.colab.userdata`; the value is never printed or persisted by XL PRIME.

ADR-007 Multi-device credential isolation: Termux, Windows, Linux, macOS and future runtimes use credentials configured locally on that device through their supported environment/OS secret store. Keys are not synced between devices by GitHub or PRIME data sync.

ADR-008 Single application entry point: repository-root `main.py` is the common Python entry point. Runtime-specific adapters supply secrets, storage and compute; business logic remains shared.

ADR-009 Source-only GitHub: source, tests, docs and approved public templates only; no personal/runtime data or credentials.

ADR-010 Owner-controlled evolution: sandbox, evaluate, Owner approve, staged deploy and rollback; no silent production self-modification.

## Glossary
PRIME Core: central orchestration and authorization.
Prime Memory: curated long-term knowledge.
Secondary Memory: extracted summaries, decisions and candidate knowledge.
Temporary Memory: active session/task context.
Agent: specialized execution unit with scoped permissions and private state.
Skill: reusable capability independent of an Agent's private Memory.
Model Adapter: provider/local-model integration interface.
Credential Provider: runtime-specific secure source for API credentials.
Device-local credential: API key configured on one device/runtime and not synchronized to GitHub.
Journal: append-only change record.
Sync Coordinator: serialized validator/applier of journal events.
Data Root: persistent storage location.
RAG: retrieval-augmented generation.
LoRA/QLoRA: parameter-efficient fine-tuning methods.
PWA: Progressive Web App.
ADR: Architecture Decision Record.

## Change control
Any approved decision change must document reason, impact, migration, security implications, rollback and Owner approval. Update this file and affected plan files together.
