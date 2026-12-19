# 00 — Master Roadmap

## Phase 0 — Planning & Security Baseline
Approve architecture, device-local credential policy, data boundaries, interfaces and acceptance criteria. Exit: no unresolved secret-storage design.

## Phase 1 — Single-file Bootstrap & API Connection (MERGED BASELINE)
Implement repository-root `main.py` as the common Python entry point. Detect Colab/Termux/desktop runtime; resolve credentials from Colab Secrets or device-local environment/secret source; validate without logging or persisting keys; initialize provider adapters. Add `.gitignore`, setup documentation and synthetic credential tests. Exit: Colab Secret can be read after clone; missing key fails safely; repository contains no key; same CLI works on a local device with environment injection.

## Phase 2 — Colab Runtime & Storage (MVP MERGED; MANUAL ACCEPTANCE OUTSTANDING)
`main.py` now resolves separate Core/Agent/Model roots for Colab and local platforms, rejects unsafe Agent IDs, checks read/write by a temporary probe, and fails safely when Colab Drive is not mounted. Colab launcher runs the storage check. CI compiles Python and runs unit tests. Remaining exit criteria: verify real Colab Drive mount/read-only behavior, restart persistence, and Owner acceptance.

## Phase 3 — Three-layer Memory (MVP MERGED; EXTENSIONS OUTSTANDING)
`main.py` implements Agent-private Temporary (seven-day expiry) and Secondary Memory, Core-shared Prime Memory, provenance/confidence metadata, lexical search, secret-pattern rejection, version snapshots, archive and explicit Owner-approved promotion at confidence >= 0.80. Remaining: automatic conversation extraction, semantic retrieval, concurrent-writer safety, transactional promotion/recovery and Owner acceptance.

## Phase 4 — Agent Registry & Isolation (MVP MERGED; SECURITY HARDENING OUTSTANDING)
Core-persisted Agent manifests, create/list/show/enable/disable lifecycle, dedicated memory/state/config roots, strict Agent IDs, recursive secret rejection in config, capability grants, and API-level scoped memory access. Unknown/disabled Agents are denied; own Temporary/Secondary are isolated; Prime read requires an explicit grant; direct Prime writes are denied. Remaining: authenticated Owner identity, transactional registry operations, multi-writer locking and end-to-end adversarial acceptance.

## Phase 5 — Sync, Journal & Recovery (NEXT — NOT STARTED)

Local working copies, append-only journal, event IDs, serialized coordinator, conflict detection, snapshots and restore. Exit: replay, interruption and recovery tests pass.

## Phase 6 — Governance & Provider Expansion
Default-deny permissions, provider adapters, budgets, audit and Owner approvals. Keys remain device-local; no API key sync or GitHub storage. Exit: secrets are never logged and policy tests pass.

## Phase 7 — Skill Registry
Reusable Skill manifests, interfaces, tests, scopes and versioning. Exit: shared Skills survive Agent deletion.

## Phase 8 — Agent Factory
Rule, Prompt, RAG and fine-tuned Agent creation; sandbox, evaluation, approval and rollback. Exit: Agent can be built, tested, registered and rolled back.

## Phase 9 — Model Training Lab
Dataset lineage, base model registry, LoRA/QLoRA, evaluation and artifacts. Exit: failed evaluation blocks deployment.

## Phase 10 — XL Universe Manager
Canon database, eras, characters, relationships, channels and continuity validation. Exit: canon tests pass.

## Phase 11 — Adaptive Web UI / PWA
Owner workspace, Chat, Memory, Agent, Skill, Model, Universe and Governance views. Exit: UI uses governed Core APIs.

## Phase 12 — Cross-platform
Termux, Linux, macOS, Windows and cloud storage/runtime adapters. Exit: portability tests pass; each device uses its own credential source.

## Phase 13 — Controlled Evolution
Improvement proposals, sandbox experiments, evaluations, Owner approval, staged rollout and rollback. Exit: no silent production self-modification.

## Dependency
Phase 0 → 1 → 2 → 3 → 4 → 5/6 → 7 → 8 → 9 → 10 → 11 → 12 → 13. Identity, secret handling, authorization and recovery foundations are required before public services or autonomous actions.
