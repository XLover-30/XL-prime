# 13 — GitHub Security & Release
## Repository purpose
XLover-30/XL-prime contains source code, tests, public documentation and explicitly approved generic templates only.

## Allowed
Source, interfaces, synthetic tests, public docs, approved generic templates, dependency manifests, CI configuration and clean notebook launchers.

## Prohibited
Personal Memory/chat exports; Agent private memory/state/logs; API keys/tokens/vault plaintext; private datasets/user files; private model weights/adapters/checkpoints; runtime databases, backups and sync journals.

## Push gate
Inspect staged files → secret scan → private-data/path scan → notebook output/metadata scan → large/binary file check → diff review → Owner confirmation. No automatic push of Memory, Agent state or model artifacts.

## Repository layout
Keep source modules inside checkout and all runtime data roots outside it. Gitignore is defense-in-depth, not the sole security boundary.

## Release
Use feature branches for work, reviewed changes for architecture, semantic version tags when stable, changelog and migration notes. Avoid rewriting shared history.

## Notebook hygiene
Clear outputs; no mounted Drive content, secrets or private sample data. Use synthetic fixtures.

## Incident response
If a credential is committed, revoke/rotate immediately, audit usage, remove exposure where appropriate and notify Owner. Deleting the file alone does not invalidate a leaked key.

## Tests
Secret and private-data fixtures fail push gate; synthetic tests pass; runtime data path remains outside repository.
