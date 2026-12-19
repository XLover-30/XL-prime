# 00 — Master Roadmap
## Phase 0 — Planning
Approved architecture decisions and module plans. Exit: scope, dependencies and acceptance criteria reviewed.

## Phase 1 — Colab Bootstrap & Storage
Clone source, mount Drive, validate read/write, detect runtime, resolve separate Core/Agent/Model roots, implement storage adapter and health checks. Exit: restart persistence works; missing Drive causes safe failure.

## Phase 2 — Three-layer Memory
Implement Temporary, Secondary and Prime Memory, metadata/provenance, extraction, scoring, promotion, retrieval, archive and versioning. Exit: promotion and provenance tests pass.

## Phase 3 — Agent Registry & Isolation
Agent manifests, lifecycle, dedicated memory/state/config, shared Prime Memory broker. Exit: unauthorized cross-Agent access is denied.

## Phase 4 — Auto Sync & Recovery
Local working copies, append-only journal, event IDs, serialized coordinator, conflict detection, snapshots and restore. Exit: replay, interruption and recovery tests pass.

## Phase 5 — API Vault & Governance
Colab Secrets, encrypted vault, provider adapters, default-deny permissions, budgets, audit and Owner approvals. Exit: secrets are never logged and policy tests pass.

## Phase 6 — Skill Registry
Reusable Skill manifests, interfaces, tests, scopes and versioning. Exit: shared Skills survive Agent deletion.

## Phase 7 — Agent Factory
Rule, Prompt, RAG and fine-tuned Agent creation; sandbox, evaluation, approval and rollback. Exit: Agent can be built, tested, registered and rolled back.

## Phase 8 — Model Training Lab
Dataset lineage, base model registry, LoRA/QLoRA, evaluation and artifacts. Exit: failed evaluation blocks deployment.

## Phase 9 — XL Universe Manager
Canon database, eras, characters, relationships, channels and continuity validation. Exit: canon tests pass.

## Phase 10 — Adaptive Web UI / PWA
Owner workspace, Chat, Memory, Agent, Skill, Model, Universe and Governance views. Exit: UI uses governed Core APIs.

## Phase 11 — Cross-platform
Termux, Linux, macOS, Windows and cloud storage/runtime adapters. Exit: portability tests pass.

## Phase 12 — Controlled Evolution
Improvement proposals, sandbox experiments, evaluations, Owner approval, staged rollout and rollback. Exit: no silent production self-modification.

## Dependency
Phase 1 → 2 → 3 → 4/5 → 6 → 7 → 8 → 9 → 10 → 11 → 12. Security and recovery foundations must be stable before public services or autonomous actions.
