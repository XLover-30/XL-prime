# 05 — Three-layer Memory
## Temporary Memory
Active session context, current task state and short-lived working notes. Configurable retention. No automatic promotion.

## Secondary Memory
Summaries, decisions, project notes, task outcomes and candidate knowledge. Records include source, timestamp, confidence, sensitivity, Agent/project scope and version.

## Prime Memory
Curated durable knowledge: verified facts, stable preferences, project canon, decisions and reusable knowledge. Not a raw transcript dump.

## Promotion
Capture → normalize → deduplicate → classify → verify provenance → score → check contradictions → request approval if required → promote → index → audit.

## Scoring
Frequency, relevance, source reliability, confidence, utility, recency, contradiction state and sensitivity. Frequency alone never proves truth. High-impact facts may require Owner approval.

## Record fields
memory_id, layer, content, source_ref, source_type, timestamps, confidence, sensitivity, owner_scope, agent_scope, project_id, topic_ids, version, status and supersedes.

## Retrieval
Apply access scope before relevance ranking. Return provenance and confidence. Agent-private Memory is never visible to other Agents. Shared Prime Memory is brokered by Core.

## Maintenance
Deduplicate, review stale facts, resolve contradictions, archive, export and perform approved deletion. Preserve version/audit requirements.

## Tests
No silent Temporary-to-Prime promotion; provenance survives promotion; low-confidence facts remain marked; scope filters prevent unauthorized retrieval.
