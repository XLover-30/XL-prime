# 08 — Auto Sync, Backup & Recovery
## Approved policy
Automatic sync through local working stores and append-only journals. No uncontrolled concurrent writes to one shared Drive database.

## Event fields
Unique event ID, session ID, Agent ID, actor, object type/ID, operation, payload reference, schema version, timestamp, base/result version, checksum and sync status.

## Write flow
Notebook → local working store → journal → validation/authorization → queue → serialized coordinator → Drive persistence → acknowledgement.

## Concurrency
Unique session IDs; isolated Agent write namespaces; lease/lock and optimistic version checks for same-Agent sessions; explicit conflict state. Do not assume Drive locks or SQLite WAL work reliably across runtimes.

## Retry
Bounded backoff, idempotent replay, dead-letter queue for permanent failures. Status values: pending, syncing, synced, conflict, failed.

## Backup
Automatic snapshots plus manual Owner backup; manifests, timestamps, schema versions and checksums; encrypted sensitive backups; retention policy; periodic restore tests.

## Recovery
Validate snapshot → restore to isolated workspace → replay valid journal → detect gaps/conflicts → integrity check → Owner approval for destructive reconciliation → promote recovered state.

## Tests
Network interruption, duplicate replay, concurrent update, corrupt snapshot and restore to clean root.
