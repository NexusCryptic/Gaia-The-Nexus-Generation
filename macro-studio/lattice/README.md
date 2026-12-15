# GAIA V11 Cortex Lattice
Guarded, local-first cortex/lattice foundation for GAIA Macro Studio.

## Included
- Schema/size/count/ID/energy/neighbor validation and two-pass graph reconstruction.
- ID-based serialization prevents circular JSON failures.
- L1/L2/L3 snapshots with SHA-256 integrity and newest-valid recovery.
- Local append-only hash-chained receipts.
- L1 observe → L2 compare → L3 propose → ARB resolve every 60 ticks.
- A/B/C model adapter contract: propose, critique, improve.
- Evolution requires validation and explicit human approval before promotion.
- Browser visual operator surface for one local node.

## Honest boundary
This initial branch runs one browser-local node. Peer discovery, transport, distributed consensus, remote persistence, model-provider connectivity, deployment, and subjective-experience evidence are not implemented. The adapter contract accepts real providers when a server-side integration is configured; browser API keys are not used.

## Run
From the repository root:
\`\`\`sh
python3 -m http.server 8766 --directory macro-studio/lattice
\`\`\`
Open http://127.0.0.1:8766/.

## Test
With Node.js 20+:
\`\`\`sh
node --test macro-studio/lattice/tests/engine.test.mjs
\`\`\`

## Promotion
A proposal must pass its configured validator and then receive \`promote(id, { approved: true })\`. Validation is not approval. The host must define a constrained patch format and sandbox before executing any patch.
