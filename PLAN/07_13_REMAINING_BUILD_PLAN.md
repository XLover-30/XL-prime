# 07 — Remaining Build Plan (Phases 5–13)

This plan continues the single-root-entry architecture: users launch XL PRIME through repository-root `main.py`. Internal modules may be introduced only behind that entry point. Runtime data, model artifacts, private memory and credentials never belong in GitHub.

## Phase 5 — Sync, Journal & Recovery
**Goal:** safely coordinate local device state with persistent storage without silent overwrites.

1. Define versioned event envelope: event_id, agent_id, device_id, sequence, created_at, entity_type, operation, payload_hash and schema_version.
2. Add append-only per-device journal; journal payloads must be secret-scanned before persistence.
3. Add single-writer coordinator/lock with stale-lock detection and explicit recovery; do not assume Drive filesystem locks are reliable.
4. Make replay idempotent using event IDs and monotonic per-device sequence numbers.
5. Detect concurrent edits with base-version/hash comparison; surface conflicts rather than last-write-wins.
6. Add checkpoint snapshots, verified restore and dry-run recovery.
7. Add crash-injection tests around journal append, apply, checkpoint and restore.

**Exit gate:** duplicate replay is harmless; interrupted operations recover deterministically; conflicts are visible; two writers cannot silently corrupt shared state. Colab Drive restart and offline/online acceptance must be tested manually.

## Phase 6 — Governance & Provider Runtime
**Goal:** centralize permissions, approvals, budgets, audit and provider-specific inference.

1. Define a default-deny policy engine and typed capability catalog.
2. Establish authenticated Owner identity; replace the local `--owner-approved` assertion for privileged operations.
3. Add immutable append-only audit events for grants, denials, approvals, model calls and data export.
4. Add provider adapters behind one interface: OpenAI, Gemini, Anthropic, Groq, OpenRouter and custom HTTPS endpoint.
5. Implement provider-specific request/response handling, timeout, retry, rate-limit and error normalization.
6. Add per-Agent/provider/model token and spend budgets, hard stop thresholds and safe usage accounting.
7. Add secret redaction in exception paths and test that credentials never appear in logs, traces, audit or error messages.

**Exit gate:** all privileged operations are policy checked; provider adapters pass mocked contract tests; budget exhaustion blocks calls; secret-leak tests pass. Live provider checks remain opt-in and require device-local credentials.

## Phase 7 — Skill Registry
**Goal:** reusable, versioned capabilities independent of Agent lifecycle.

1. Define Skill manifest: id, version, description, input/output schema, required capabilities, runtime requirements and test entry.
2. Store shared Skill packages in a Core-owned registry, separate from Agent roots.
3. Add register, validate, list, pin-version, deprecate and rollback operations.
4. Add dependency and compatibility validation.
5. Enforce capability scopes before Skill execution; never treat Skill content as policy.
6. Add deterministic contract tests and a minimal sample Skill.

**Exit gate:** Skills can be installed/updated/version-pinned; removing an Agent does not remove shared Skills; unauthorized Skill calls are denied.

## Phase 8 — Agent Factory
**Goal:** create Agents from approved templates with reproducible configuration.

1. Define Agent templates for Rule, Prompt, RAG and fine-tuned model-backed Agents.
2. Build a factory that validates manifest, capabilities, data scope and provider/model compatibility before registration.
3. Run generated Agents in a restricted sandbox with bounded filesystem, network and tool access.
4. Add evaluation suites, quality/safety thresholds and test reports.
5. Require Owner approval before promotion from draft to enabled.
6. Store immutable build metadata and support rollback to the previous manifest/version.

**Exit gate:** create → sandbox → evaluate → approve → register → rollback works end-to-end; failed evaluation cannot be deployed.

## Phase 9 — Model Training Lab
**Goal:** manage reproducible datasets, training runs and model artifacts.

1. Define dataset registry with provenance, license, consent, sensitivity, hash and version.
2. Add PII/secret scanning and dataset validation before training.
3. Track base model, tokenizer, code/config versions, hyperparameters, hardware and random seeds.
4. Implement LoRA/QLoRA adapters as optional backend integrations; do not make GPU availability a core runtime assumption.
5. Record training metrics and held-out evaluation, regression and safety results.
6. Store artifacts outside GitHub in model storage with hashes and access policy.
7. Block deployment when evaluation gates fail; support artifact rollback.

**Exit gate:** every model artifact is reproducible and traceable to dataset lineage; failed evaluation blocks registration/deployment.

## Phase 10 — XL Universe Manager
**Goal:** maintain structured canon and continuity for XL OVER 3.0.

1. Define schemas for eras, characters, relationships, channels, events, locations and timeline facts.
2. Store canon as versioned structured data with provenance and explicit owner approval for canon changes.
3. Implement timeline/age calculation and relationship constraints.
4. Add continuity validators for era dates, character roles, relationship status and channel ownership.
5. Provide search and retrieval APIs for content generation; canon data is reference context, not executable instructions.
6. Add regression fixtures for known canon facts and contradiction cases.

**Exit gate:** timeline and relationship constraints pass automated tests; conflicting canon updates are rejected or explicitly resolved by Owner.

## Phase 11 — Adaptive Web UI / PWA
**Goal:** provide a governed Owner workspace over Core APIs.

1. Define API contracts before UI implementation; UI must never read or write storage files directly.
2. Build authentication/session handling and role-aware navigation.
3. Add Chat, Memory, Agent, Skill, Model, Universe and Governance workspaces.
4. Add approval queues, audit viewer, budget controls and safe secret-entry flow.
5. Support responsive PWA behavior, accessible controls, offline-safe read-only views and clear sync state.
6. Add API integration tests and UI end-to-end tests.

**Exit gate:** every mutation routes through authorized Core APIs; UI cannot bypass governance; authentication, audit and accessibility checks pass.

## Phase 12 — Cross-platform Runtime
**Goal:** consistent behavior across Colab, Termux, Linux, macOS, Windows and supported cloud storage.

1. Define runtime and storage adapter interfaces.
2. Keep provider credentials local to each runtime's secret source; never sync credentials.
3. Add platform-specific secure credential providers and path/permission handling.
4. Add capability detection for filesystem atomicity, locking, symlinks and available hardware.
5. Test fresh install, upgrade, restart persistence, offline mode and backup/restore per platform.
6. Document unsupported platform/filesystem combinations explicitly.

**Exit gate:** portability suite passes on supported environments; each device uses its own credential source; no key or private runtime data is committed.

## Phase 13 — Controlled Evolution
**Goal:** allow improvement proposals without autonomous production mutation.

1. Store improvement proposals with rationale, scope, expected impact, risk and rollback plan.
2. Execute experiments only in isolated sandboxes with resource budgets.
3. Evaluate against regression, safety, performance and cost baselines.
4. Require authenticated Owner approval for deployment.
5. Roll out in stages with health checks and automatic rollback triggers.
6. Preserve immutable change history and reproducible release artifacts.

**Exit gate:** no silent self-modification; every production change is evaluated, approved, auditable and reversible.

## Global engineering gates
- Root `main.py` remains the single supported launch entry.
- No API key values, private runtime data, datasets or model weights in GitHub.
- All persistent schemas are versioned and have migration tests.
- All privileged operations are default-deny and auditable.
- Unit, integration, security and recovery tests are required per phase.
- Do not start a dependent phase until its prerequisite exit gates are accepted.
