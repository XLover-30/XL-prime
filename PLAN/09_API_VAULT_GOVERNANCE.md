# 09 — API Connection & Governance

## Fundamental decision: keys are device-local
GitHub contains the API connection *system* (provider registry, credential-source adapters, validation, safe status and documentation), but NEVER contains API key values. No key may appear in source, notebooks, Git history, Issues, Actions logs, README examples, committed configuration, tests or screenshots.

The application is designed around one Core and multiple device-local credential sources. A key belongs to the device/runtime where the Owner configures it. Cloning the repository does not transfer or retrieve credentials from GitHub.

## Credential source by runtime
| Runtime | Credential source | Persistence |
|---|---|---|
| Google Colab | Colab Secrets via `google.colab.userdata` | Managed by Colab; not copied to Drive/GitHub |
| Termux (future) | Termux environment or Android-supported local secret store | Device-local |
| Linux/macOS (future) | Environment or OS secret manager/keychain | Device-local |
| Windows (future) | Environment or Windows Credential Manager | Device-local |
| Custom runtime | Environment/secret-provider adapter | Runtime-local |

For local interactive use, `main.py` may accept a hidden `getpass` prompt and hold the key in process memory only. The initial implementation does not write prompted keys to disk. Do not use a plaintext `.env` file as the default credential store.

## Initial provider names
- OpenAI: `OPENAI_API_KEY`
- Gemini: `GEMINI_API_KEY`
- Anthropic: `ANTHROPIC_API_KEY`
- Groq: `GROQ_API_KEY`
- OpenRouter: `OPENROUTER_API_KEY`
- Generic/custom: `XLPRIME_API_KEY`; custom endpoint via `XLPRIME_BASE_URL`

Generic override: `XLPRIME_API_KEY`. Provider/model selection may use non-secret environment variables `XLPRIME_PROVIDER` and `XLPRIME_MODEL`.

## Connection lifecycle
Runtime detection → credential-source selection → secret retrieval → in-memory validation → provider adapter initialization → optional HTTPS connectivity test → governed model request. Credential values must never be returned by status APIs, exceptions, telemetry or logs.

## API connection system in GitHub
Public code may contain provider identifiers, environment-variable *names*, non-secret default endpoint URLs, model identifiers, interfaces, tests with synthetic keys and setup instructions. It must not contain real credentials or private endpoint tokens. A connection UI/CLI is a way to enter/select a device-local key; it is not a place to upload the key to GitHub.

## Storage policy
API keys are not PRIME Memory, not Agent Memory, not project data, and not Google Drive application data. The first implementation keeps interactive credentials in process memory. A future OS secret-store adapter may provide local persistence with explicit Owner consent. Encrypted Drive Vault is not the default location for provider keys and must not be introduced without a separate key-management threat review.

## Provider adapters
OpenAI, Gemini, Anthropic, Groq, Hugging Face, OpenRouter, custom API and local endpoints can be added incrementally behind a common interface. Each adapter must enforce HTTPS for remote credentials, timeout, bounded retries, redacted errors and provider-specific authentication.

## Permission levels
P0 Deny; P1 Read; P2 specific execute/API call; P3 specific create/update; P4 sensitive action requiring Owner approval. Default deny. Scope by Agent, provider, model, endpoint, data class, budget and time window.

## Hierarchy
Hard Security Rules → Owner Rules → Project Rules → Agent Rules. Lower levels cannot override higher-level restrictions. Agents cannot self-elevate.

## Owner approval
Required for permanent deletion, account changes, financial actions, public publishing, irreversible external actions, security policy changes and production deployment of generated changes.

## Audit
Record actor, action, target, permission decision, approval reference, timestamp, result and correlation ID. Never log plaintext secrets, authorization headers or sensitive payloads.

## Threats
Leaked notebook output, compromised runtime, prompt injection, malicious tool output, dependency compromise, accidental Git commit, cross-Agent access and sync tampering.

## Tests
Secret redaction, unauthorized API denial, budget enforcement, P4 approval gate, no-key-in-repository scan, no-key-in-logs test and immutable hard security rules.
