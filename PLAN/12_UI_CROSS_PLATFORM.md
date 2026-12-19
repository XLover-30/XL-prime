# 12 — UI & Cross-platform
## Direction
Responsive Web/PWA first, later native app options. UI uses governed Core APIs and never bypasses backend permission checks.

## Visual/language
Dark black/purple theme; Bengali-first with English and Hindi; accessible contrast, clear status and restrained accent colors.

## Workspaces
General Chat, PRIME Dashboard, Universe Studio, Agent Lab, Memory Lab, Skill Library, Model/Training Lab, Research, Creative Studio, Business/Projects, Developer Console, Governance/Approvals and Settings/Storage/Backup.

## Responsive
Phone: focused single column. Tablet: split panes where useful. Desktop: multi-panel workspace. PWA: installable web experience.

## Runtime adapters
Colab/Drive first; Termux/local Android; Linux/macOS/Windows local data roots; cloud persistent storage and secret provider.

## Offline mode
Cached data is explicitly marked stale. Queued actions are visible. Sensitive external actions remain disabled until authorization and connectivity return.

## Tests
Phone/tablet/desktop layouts, three languages, clear permission denials, visible sync/storage state and no cross-Agent data leakage.
