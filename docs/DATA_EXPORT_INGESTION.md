# Provider Export Ingestion

Provider exports are treated as untrusted evidence packages until normalized and verified.

Pipeline:
DISCOVER -> INVENTORY -> HASH -> CLASSIFY -> REDACT/QUARANTINE -> NORMALIZE -> REGISTER -> CROSS-REFERENCE -> ADAM VERIFY -> ARCHIVE

Rules:
- preserve the untouched export as immutable source material;
- compute hashes before transformation;
- do not commit credentials, tokens, cookies, private keys, or raw sensitive exports to public repositories;
- extracted project artifacts receive source reference, timestamp, content hash, lineage and confidence;
- contradictions remain recorded rather than silently overwritten;
- canonical promotion requires evidence.

This follows the NEXUS_COMMAND_REGISTRY canonicalization model while adding an explicit quarantine/redaction gate for provider exports.
