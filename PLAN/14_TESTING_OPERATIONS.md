# 14 — Testing & Operations
## Automated CI
GitHub Actions runs Python 3.11 compile checks and `unittest` discovery on pushes to `main`/feature branches and pull requests targeting `main`. CI uses synthetic credentials only and has no provider API secret.

## Test layers
Unit, integration, security, recovery, regression, portability and Owner acceptance tests.

## Test data
Use synthetic non-sensitive fixtures in GitHub. Never copy private production data into tests or logs.

## Observability
Structured logs with correlation ID, Agent ID, session ID, event ID, latency, status and error category. Redact secrets and sensitive content; define retention.

## Health dashboard
Runtime health, Drive read/write health, pending sync events, conflicts, Memory counts by layer, Agent status, API budget, model evaluation, backup freshness and approval queue.

## Phase 3 coverage
Unit tests cover required provenance, secret-pattern rejection, list redaction, lexical search, confidence threshold, explicit Owner approval, Secondary-to-Prime movement, archive behavior and version snapshots. Multi-runtime concurrency, crash recovery during promotion and real Colab Drive persistence remain unverified.

## Phase 2 coverage
Current unit coverage includes storage root read/write probes, cleanup of temporary probe files, and rejection of Agent path traversal. Real Colab Drive permission and restart-persistence checks require a Colab runtime and remain manual acceptance tests.

## Release gate
A phase is complete only when scope is implemented, acceptance tests pass, relevant security/recovery checks pass, docs are updated, limitations are recorded and Owner approves.

## Runbooks
Colab startup failure; Drive permission failure; sync conflict; backup restore; secret rotation; Agent disable/archive; model rollback; data export/deletion; GitHub secret incident.

## MVP
Colab bootstrap, separate Drive storage, three-layer Memory foundation, isolated Agent registry, basic sync/recovery and safe governance baseline. MVP does not imply complete UI, every provider, fine-tuning or public services.
