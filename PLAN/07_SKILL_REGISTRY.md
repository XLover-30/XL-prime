# 07 — Skill Registry
## Purpose
Skills are reusable capabilities stored separately from Agent memory/state. Multiple authorized Agents may reference one shared Skill.

## Manifest
Skill ID, name, version, description, input/output schema, instructions/implementation, dependencies, permissions, examples, tests, compatibility, scope and provenance.

## Storage
Shared private Skills in Core shared_skills; Agent-private Skills in that Agent's data root. Generic public templates may be committed only after explicit review. Learned private data never enters GitHub.

## Lifecycle
Draft → schema validation → tests → security review → Owner approval → registry publish → Agent reference → version/deprecate.

## Safety
Skill declares required permissions but cannot grant them. Runtime enforces permissions. Dependencies are pinned and reviewed. Sandbox untrusted code.

## Tests
Two authorized Agents can use shared Skill; unauthorized Agent is denied; version updates do not rewrite old runs; Agent deletion leaves shared Skill intact.
