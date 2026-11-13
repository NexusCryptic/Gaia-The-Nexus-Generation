# Provider adapter boundary

No media provider is enabled in the foundation. A real adapter must:

1. Declare provider name, supported operations, accepted media constraints, and version.
2. Read credentials only from server-side environment/secret storage.
3. Validate inputs and enforce explicit cost, size, and timeout budgets.
4. Return a provider request ID, actual output references, timestamps, model/version, and reproducibility metadata.
5. Distinguish queued, running, succeeded, failed, cancelled, and unknown outcomes.
6. Never report success until the provider confirms it and output bytes/URLs are validated.
7. Include contract tests with mocked HTTP transport only for unit testing, plus opt-in live integration tests clearly separated from CI.

Do not commit credentials or real user media. Do not treat a prompt receipt as evidence of generated media.
