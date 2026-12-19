# 02 — System Architecture
## Four control systems
1. PRIME BRAIN: intent, planning, task decomposition, routing, execution and evaluation.
2. PRIME MEMORY: three-layer memory, retrieval, indexing, consolidation and knowledge graph.
3. PRIME WORKFORCE: Agent Registry, Agent Factory, Skills, Models and execution.
4. PRIME GOVERNANCE: identity, permissions, API Vault, budgets, approvals, audit and policy enforcement.

## Request lifecycle
Receive input → identify session/owner → classify intent and risk → retrieve authorized Memory → plan → select Agent/Skill/Model → authorize tools → execute with limits → validate output → create learning candidates → journal and audit → return result.

## Modules
prime_core, memory_engine, agent_factory, skill_registry, model_engine, governance, api_connectors, sync_engine, storage, universe and future UI.

## Interface rules
Modules use documented APIs rather than arbitrary file access. Core brokers Memory access. Governance checks every external tool call. Provider APIs use adapters. Storage can change without rewriting business logic. Events include unique ID, timestamp, actor and schema version.

## Knowledge Graph
Entities include topics, facts, projects, characters, eras, decisions, Agents, Skills and Models. Relations include depends_on, contradicts, supersedes, created_by and used_by. Graph relationships are not proof of truth.

## Reliability
Explicit timeouts, bounded retries, idempotent events, structured errors, health checks and safe degraded mode. No silent fallback to ephemeral storage.
