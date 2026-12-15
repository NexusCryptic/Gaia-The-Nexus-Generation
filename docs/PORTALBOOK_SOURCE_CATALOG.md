# PortalBook Source Catalog and Cross-Repository Integration

This document records source repositories inspected for GAIA PortalBook. Each source is pinned to an observed commit and file blob. This is an integration map, not a claim that every listed module has been imported or deployed.

## Component roles

| Source | Component | Intended integration |
|---|---|---|
| Gaia-The-Nexus-Generation | Golden Army Forever Runtime | Optional media/segment worker; do not auto-start its continuous loop |
| Gaia-The-Nexus-Generation | NEXUS Command Registry v2 | Register executable artifacts and evidence levels |
| Gaia-The-Nexus-Generation | Golden Army Immersive Runtime | Reused DreamEngine visual source in PortalBook canvas |
| The-Golden-Atlas-Forge | Project Federation | Bounded event envelope and project registry contract |
| The-Golden-Atlas-Forge | Provenance Ledger | Candidate canonical append-only provenance implementation |
| The-Golden-Atlas-Forge | Crypto Commitments | Candidate domain-separated hash/Merkle implementation |
| Nexus_Core | Nexus Bridge | Gemini/Colab provider bridge reference; requires separate provider credentials and explicit operator invocation |
| NEXUS | Phase X20 Federation Manifest | Cross-repository lineage and partial-convergence record |
| NEXUS-SENTINEL-LEDGER | Repository Manifest | Mesh/repository inventory reference |

Exact commit and blob pins are recorded in portalbook/config/source-components.json.

## Integration discipline

1. Keep original repositories and source histories intact.
2. Import only reviewed source files and their complete dependency closure.
3. Do not copy a Python module without its imports, tests, license and runtime contract.
4. Do not execute discovered binaries or candidate source during inventory.
5. Keep source identity, source commit, blob SHA, license state, retrieval date and validation evidence with each adapter.
6. Promote only after deterministic contract tests and ADAM evidence review.

## Important source findings

- Golden Atlas Oracle describes Atlas as discovery/graph/orchestration and Oracle as deterministic policy/evidence core. Proposals remain pending; graph edges or scores are not authorization.
- Its federation adapter is bounded and read-only by default; it does not connect to Google AI Studio or execute candidate code.
- Its provenance ledger is single-writer and explicitly does not claim an external trust anchor. PortalBook's local JSONL ledger is therefore a node-local event receipt, not a replacement for the Oracle's canonical ledger.
- Nexus_Core's Gemini bridge invokes a provider through SSH stdin. PortalBook does not launch it automatically or embed provider credentials.
- The existing NEXUS mesh receiver is receipt-only. It remains unchanged until a separately reviewed v2 authenticated transport exists.
- The phase-X20 manifest records partial convergence and unresolved runtime verification. Listed components are not production-promoted merely because they are marked merged.

## Next adapter sequence

1. Build a typed adapter around ProjectFederation and its ProvenanceLedger dependency closure.
2. Add cross-language canonical JSON and cryptographic commitment compatibility tests.
3. Add the NEXUS Gemini provider bridge as an explicit, user-triggered provider adapter.
4. Add device enrollment and signed heartbeat transport over an authenticated overlay.
5. Bind source registry, ADAM gates and device evidence receipts into one release manifest.
