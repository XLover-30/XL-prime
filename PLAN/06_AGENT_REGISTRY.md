# 06 — Agent Registry & Isolation

## Purpose
Give every XL PRIME Agent a stable identity and private storage boundary while keeping Prime Memory shared only through explicit capabilities.

## Storage
- Registry: Core/agent-registry/REGISTRY.json.
- Private root: XL-PRIME-AGENTS/<agent_id>/.
- Private subdirectories: memory/, state/, config/.
- Registry mutations snapshot the previous JSON document and use temporary-file + atomic replacement.
- Manifests contain identity, purpose, lifecycle state, version, capability list, non-secret config and memory scopes.

## Identity and lifecycle
- Agent IDs: [A-Za-z0-9][A-Za-z0-9._-]{0,63}; path traversal and arbitrary path fragments are rejected.
- The default Agent is bootstrapped with least-privilege own-memory capabilities and cannot be disabled.
- New Agents start enabled with own-memory access only.
- Disable is soft retirement; data is retained. Re-enable is Owner-approved.
- No hard-delete operation is provided in this MVP.

## Authorization
- memory.read_own and memory.write_own scope Temporary/Secondary to the Agent's own root.
- memory.read_prime is granted explicitly by the Owner.
- memory.promote_prime is required to request Secondary-to-Prime promotion; the existing explicit approval and confidence threshold still apply.
- memory.archive_prime is required for Prime archive, in addition to Owner approval.
- Agents cannot write directly to Prime.
- Unknown and disabled Agents are denied before scoped memory operations.
- Registry/config values are recursively checked for credential-like patterns.

## CLI
- --agent-list
- --agent-create ID --agent-name NAME [--agent-purpose PURPOSE]
- --agent-show ID
- --agent-disable ID --owner-approved
- --agent-enable ID --owner-approved
- --agent-grant CAPABILITY --agent-id ID --owner-approved

## Security boundary and limitations
This is a local single-owner MVP. The --owner-approved flag is a user assertion, not cryptographic authentication. A person or process controlling the runtime can alter local files or invoke Python functions directly. It is not a multi-user security boundary. Registry and memory files do not yet have cross-process locks; concurrent writers are unsupported. Prime Memory brokered multi-Agent writes, authenticated Owner identity, audit ledger and transactional recovery are future work.

## Acceptance
Unit tests cover default bootstrap, unknown Agent denial, private-memory separation, Prime read grant, direct Prime-write denial, secret rejection, capability denial, disabled Agent denial, re-enable and strict IDs.
