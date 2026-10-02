# Cross-context ingestion — 2026-10-02

Newly reconciled project context:
- Azazeleous is available as a second GitHub identity; historical project policy distinguishes public/final-draft and private development roles. Repository authority must be determined per target, not inferred from account name.
- crypticnews.org is the verified domain intended for the public/control-plane experience.
- Chromebook target role: headless ChromeOS compute node with durable storage externalized to the NAS/cloud plane.
- OneDrive and Google Drive participate in the shared-storage bridge with GaiasWindow.
- Samsung remains a controller/edge device and is a target for synchronization receipts.
- Provider data export is expected and should enter the evidence-first ingestion pipeline.
- GitHub scheduled workflows are orchestration mechanisms, but successful execution is evidence, not configuration alone.

Important current observation: recent continuity/heartbeat automation history contains failures. New automation must therefore be small, secret-free, validation-first, and must not claim device synchronization until an authenticated runner/agent produces a receipt.
