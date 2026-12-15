# PortalBook Mesh Integration — GA-002

## Architecture
\`\`\`text
NEXUS / ADAM control plane (task queue, policy, evidence)
              | GitHub CI + signed receipts
       PortalBook PWA / cognition
              | local API + SSE
       Golden Army Node daemon (one per device)
              | measured telemetry
       TCCO trend perception + local hash-chain ledger
              | signed mesh envelope / authenticated overlay
     Chromebook Crostini — Android Termux — Windows GaiasWindow
              |
       AbsorbedInfinity shared coordinate canvas
\`\`\`

## Existing components retained
- \`golden-army/GoldenArmy_Eternal_Runtime_v3_Forever.py\`: optional media/segment worker; Pillow and FFmpeg dependencies.
- \`golden-army/NEXUS_COMMAND_REGISTRY_v2.py\`: command provenance, audit and freeze.
- \`golden-army/web/GoldenArmy_Nexus_Synth_ImmersiveRuntime_v1.js\`: existing DreamEngine/NexusSynth immersive module.
- \`.github/nexus/\`: role-scoped delegation/task queue.
- \`.github/workflows/nexus-mesh-receive.yml\`: existing v1 receipt-only receiver; preserved.
- \`docs/FEDERATED_COMPUTE_STORAGE.md\` and \`docs/DATA_EXPORT_INGESTION.md\`: storage and evidence-first ingestion contracts.

## Device lifecycle
DISCOVER → INVENTORY → HASH → CLASSIFY → VERIFY → PROPOSE → ADAM GATES → INSTALL/CONFIGURE → HEARTBEAT → TELEMETRY → RECEIPT → LEDGER → REVIEW.

Each node runs a local daemon and reports observed capabilities. Ed25519 private keys stay on the node (mode 0600). Node IDs derive from public keys. No private key, token, cookie or unrestricted shell capability enters Git or telemetry.

## Mesh security contract
The mesh event schema is in \`portalbook/schemas/mesh-event.schema.json\`. Production transport must require administrator-approved enrollment, public-key binding, TLS/mTLS over Tailscale/WireGuard, signature and digest verification, replay protection, expiry, sequence monotonicity, peer allowlists and receipt-before-mutation. GA-002 local HTTP is loopback-only; do not expose it to LAN/public internet. GitHub Actions is a provenance/control plane, not a real-time bus.

## TCCO semantics
TCCO reports STABLE/WATCH/RESOURCE_PRESSURE from measured normalized host load and memory pressure. The 30-second horizon is a bounded trend heuristic. Confidence display is sample-count-derived, not a calibrated probability or trained-model accuracy claim.

## Binary sourcing
Git stores source, manifests, scripts and checksums, not OS binaries. The device audit records executable path/version/hash locally. Platform package managers remain installation authority. Future binary downloads require pinned version, official URL, SHA-256/signature verification and platform/architecture match.

## Status
Implemented by this PR: local loopback daemon, PWA canvas, 4D geometry, SSE telemetry, local Ed25519 identity, hash-chained event ledger, binary inventory, tests and CI.
Reused: Golden Army media engine, command registry, immersive runtime, Nexus delegation and mesh receipt workflow.
Not yet deployed/verified: live Chromebook/Android/Windows enrollment, remote mTLS transport, Drive sync, ChromeOS desktop integration, background startup on physical devices and cross-node state replication.
