# 13 — GitHub Security & Release

## Repository purpose
XLover-30/XL-prime contains source code, tests, public docs, provider connection logic and explicitly approved generic templates only. GitHub distributes the mechanism for connecting APIs, never the API credentials themselves.

## Allowed
Source, interfaces, provider names, non-secret environment-variable names, public endpoint defaults, synthetic tests, public docs, approved generic templates, dependency manifests, CI configuration and clean notebook launchers.

## Prohibited
Personal Memory/chat exports; Agent private memory/state/logs; API keys/tokens/certificates; plaintext or encrypted credential exports; private datasets/user files; private model weights/adapters/checkpoints; runtime databases, backups and sync journals.

## Credential invariant
No API key may be committed, pushed, placed in a notebook cell, embedded in a URL, printed in CI, written to logs, stored in a test fixture as a real value, or included in a GitHub Release. The `.gitignore` rules are defense-in-depth, not the security boundary. Keys are configured separately on each device/runtime.

## Push gate
Inspect staged files → secret scan → private-data/path scan → notebook output/metadata scan → large/binary file check → diff review → Owner confirmation. No automatic push of Memory, Agent state, API credentials or model artifacts.

## Repository layout
Keep source modules inside checkout and all runtime data roots outside it. Gitignore is defense-in-depth, not the sole security boundary.

## Release
Use feature branches for work, reviewed changes for architecture, semantic version tags when stable, changelog and migration notes. Avoid rewriting shared history.

## Notebook hygiene
Clear outputs; no mounted Drive content, secrets or private sample data. Colab setup must retrieve credentials from Colab Secrets at runtime; never paste secret values into cells.

## Incident response
If a credential is committed or exposed, revoke/rotate immediately, audit usage, remove exposure where appropriate and notify Owner. Deleting the file or rewriting Git history alone does not invalidate a leaked key.

## Tests
Secret and private-data fixtures fail push gate; synthetic tests pass; runtime data path remains outside repository; repository secret scan reports no live credentials.
