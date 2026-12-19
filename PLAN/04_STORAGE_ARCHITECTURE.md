# 04 — Storage Architecture
## Approved layout
Google Drive contains three independent roots:
- XL-PRIME-CORE: shared Prime Memory, registries, shared Skills, projects, vault metadata, sync, backups and audit.
- XL-PRIME-AGENTS/<agent_id>: each Agent's private memory, state, config, evaluations and versions.
- XL-PRIME-MODELS: base model references, adapters, checkpoints, datasets and evaluations.

## Data classes
GitHub source; private persistent data; secrets; ephemeral runtime cache; Owner-approved public exports. Keep these classes separate.

## Storage adapter API
Environment detection, root resolution, read/write validation, object read/write, atomic write, version listing, snapshot, restore and health status.

## Paths
Colab uses the three Drive roots above. Termux default: ~/xl-prime-data. Linux/macOS default: ~/.xl-prime/data. Windows default: %LOCALAPPDATA%/XLPrime/data. All configurable.

## Formats
Versioned JSON/YAML for metadata; database abstraction for queryable records; files plus manifests/checksums for large artifacts; append-only journal for changes. Do not assume multiple Colab runtimes can safely share one live SQLite WAL database on Drive.

## Lifecycle
Create → validate → persist → index → version → backup → archive/delete under policy. Destructive operations require Owner approval.

## Tests
Roots resolve independently; private data stays outside source checkout; write health is validated; backup checksums and export/import are verified.
