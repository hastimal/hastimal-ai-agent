# AGENTS.md

Guidelines for coding agents working in `hastimal-ai-agent`:

- **Single source of truth**: Never hardcode portfolio facts; always read from `knowledge.json`.
- **Read-only surface**: Only expose read-only portfolio tools. No write, shell, or arbitrary fetch tools.
- **No secrets in repo**: Use Google Cloud Run IAM / ADC for Vertex AI credentials.
- **Offline tests**: Unit tests must run offline without GCP credentials using `tests/fixtures/knowledge.json`.
- **Privacy**: Never store private workbooks, emails, Drive links, or confidential peer-review manuscripts.
