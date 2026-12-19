# 15 — Decisions & Glossary
## Approved Architecture Decision Records

ADR-001 Colab-first: Google Colab is first runtime; Drive stores persistent data because runtime filesystem is ephemeral.

ADR-002 Separate Drive roots: Core, Agents and Models have independent roots; each Agent has its own subfolder.

ADR-003 Automatic sync: journal-based, coordinator-mediated sync; no uncontrolled concurrent shared database writes.

ADR-004 Isolated Agent Memory: private Agent memory/state; Core brokers approved Shared Prime Memory.

ADR-005 Hybrid API Secrets: Colab Secrets/environment injection plus encrypted Drive Vault.

ADR-006 Source-only GitHub: source, tests, docs and approved public templates only; no personal/runtime data.

ADR-007 Owner-controlled evolution: sandbox, evaluate, Owner approve, staged deploy and rollback; no silent production self-modification.

## Glossary
PRIME Core: central orchestration and authorization.
Prime Memory: curated long-term knowledge.
Secondary Memory: extracted summaries, decisions and candidate knowledge.
Temporary Memory: active session/task context.
Agent: specialized execution unit with scoped permissions and private state.
Skill: reusable capability independent of an Agent's private Memory.
Model Adapter: provider/local-model integration interface.
Journal: append-only change record.
Sync Coordinator: serialized validator/applier of journal events.
Data Root: persistent storage location.
RAG: retrieval-augmented generation.
LoRA/QLoRA: parameter-efficient fine-tuning methods.
PWA: Progressive Web App.
ADR: Architecture Decision Record.

## Change control
Any approved decision change must document reason, impact, migration, security implications, rollback and Owner approval. Update this file and affected plan files together.
