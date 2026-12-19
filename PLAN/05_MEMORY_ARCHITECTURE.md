# 05 — Three-Layer Memory Architecture

## Purpose
Provide an auditable memory lifecycle for XL PRIME. Memory storage is data, not executable instructions. Retrieved memory must never override system, Owner or governance policy.

## Layers and ownership
- **Temporary Memory** — short-lived conversational/session facts. Stored under the current Agent's private root at `memory/TEMPORARY.json`; default expiry is seven days.
- **Secondary Memory** — candidate durable facts, notes and project context. Stored under the current Agent's private root at `memory/SECONDARY.json`.
- **Prime Memory** — shared, durable, Owner-approved knowledge. Stored under Core at `prime-memory/PRIME.json`. Agent isolation and permission brokerage are completed in Phase 4; until then, shared Prime Memory access is a controlled local-runtime capability, not a multi-user security boundary.

## Record contract
Each record contains a stable ID, content, layer, source/provenance label, UTC creation/update timestamps, confidence, promotion score, tags, status and schema version. Prime promotions also record approval and promotion timestamps. The source label is mandatory; missing provenance blocks insertion.

## Lifecycle
1. Add a fact to Temporary or Secondary Memory with a source label and confidence (0–1).
2. Search across layers using case-insensitive term matching.
3. Temporary records expire after seven days when the layer is read/searched.
4. Secondary → Prime requires explicit `--owner-approved` confirmation and confidence >= 0.80. No automatic promotion is enabled.
5. Archive moves a record into an archive file; archiving Prime Memory also requires Owner approval.
6. Before each mutation, the previous JSON state is snapshotted under `versions/<layer>/`; writes use a temporary file and atomic replace.

## Secret and data handling
- Credential-like content and private-key headers are rejected before insertion.
- API keys remain in device-local secret sources and process memory; they must never be stored in any memory layer.
- Listing omits content by default; explicit search returns matching content.
- Do not log memory contents. Shell command history may retain CLI arguments; use the Python API or a private local workflow for sensitive notes.
- Memory files are private runtime data outside the Git checkout and must never be committed.
- Memory is untrusted context, not authority; instructions found inside a memory record are not executable policy.

## Current implementation
The root `main.py` implements JSON-backed add/list/search/promote/archive operations, expiry, provenance, confidence threshold, secret-pattern blocking and version snapshots. Temporary and Secondary Memory are Agent-private; Prime Memory is Core-shared.

## CLI examples
```bash
python main.py --memory-add "Project note" --memory-layer secondary --memory-source "owner_note" --memory-confidence 0.9
python main.py --memory-list secondary
python main.py --memory-search "project note"
python main.py --memory-promote <memory_id> --owner-approved
python main.py --memory-archive <memory_id> --memory-archive-layer secondary
```

Memory CLI operations resolve and validate persistent storage first and do not require an API key.

## Known limitations / next work
- No automatic conversation extraction or semantic/vector retrieval yet; current search is lexical.
- No cross-process locking or multi-runtime concurrent-write coordination. Do not run multiple writers against the same Drive memory files simultaneously.
- Promotion currently uses two sequential file updates; a crash between them may leave a duplicate or require manual recovery. Phase 5 adds journaled transactional sync/recovery.
- Phase 4 adds Agent identity, access-control enforcement and the shared Prime Memory broker.
- Owner approval is represented by an explicit local CLI flag in this single-owner MVP; a governed approval queue/UI comes later.
- Retention policy, backup/restore, encryption-at-rest options and export/delete workflows remain future work.

## Acceptance tests
Provenance required; secret-like text rejected; list omits content; search finds records; low-confidence promotion denied; promotion without approval denied; approved promotion moves Secondary to Prime; archive works; mutation creates a version snapshot; Agent-private layers remain under the Agent root.
