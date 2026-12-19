# 09 — API Vault & Governance
## Hybrid secrets decision
Colab Secrets/environment injection provides runtime master secret or provider credentials. Encrypted Drive Vault stores encrypted credential records where needed. Plaintext exists only in authorized runtime memory during use.

## Secret rules
Never commit keys/tokens/certificates; never print in notebook output; never store in Memory, prompts or logs; mask diagnostics; support rotation/revocation; prefer short-lived tokens.

## Provider adapters
OpenAI, Gemini, Anthropic, Groq, Hugging Face, OpenRouter, custom API and local endpoints can be added incrementally behind a common interface.

## Permission levels
P0 Deny; P1 Read; P2 specific execute/API call; P3 specific create/update; P4 sensitive action requiring Owner approval. Default deny. Scope by Agent, provider, model, endpoint, data class, budget and time window.

## Hierarchy
Hard Security Rules → Owner Rules → Project Rules → Agent Rules. Lower levels cannot override higher-level restrictions. Agents cannot self-elevate.

## Owner approval
Required for permanent deletion, account changes, financial actions, public publishing, irreversible external actions, security policy changes and production deployment of generated changes.

## Audit
Record actor, action, target, permission decision, approval reference, timestamp, result and correlation ID. Never log plaintext secrets or sensitive payloads.

## Threats
Leaked notebook output, compromised runtime, prompt injection, malicious tool output, dependency compromise, accidental Git commit, cross-Agent access and sync tampering.

## Tests
Secret redaction, unauthorized API denial, budget enforcement, P4 approval gate and immutable hard security rules.
