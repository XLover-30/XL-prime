# 06 — Agent Factory
## Agent types
Rule Agent, Prompt Agent, RAG Agent and Fine-tuned Agent. Prefer Rule/Prompt/RAG; fine-tune only when quality evidence, suitable licensed data and evaluation sets justify it.

## Manifest
Agent ID, name, description, version, type, owner, status, instructions, config, memory scope, Skill allowlist, model policy, tool allowlist, permissions, budget and evaluation profile.

## Dedicated Agent storage
Each Agent has its own memory, state, config, evaluations, versions and private operational logs under XL-PRIME-AGENTS/<agent_id>.

## Lifecycle
Draft → configure → validate → sandbox test → evaluate → Owner approve → register → deploy → monitor → update/rollback → archive/delete.

## Isolation
No direct filesystem access to another Agent root. Core brokers approved shared Memory. Agent messages pass through Core. Tools are allowlisted and permission-checked. Agents cannot elevate permissions or alter hard security rules.

## Builder
Collect purpose, inputs/outputs, tools, Memory scope, Skills, model, budget, tests and risk. Generate manifest and tests before registration.

## Deletion
Agent deletion does not delete shared Skills or shared Prime Memory. Private Agent data follows Owner-approved retention policy.

## Tests
Unique IDs, cross-Agent denial, disabled Agent cannot execute, rollback restores prior version, shared Skills survive Agent deletion.
