# PortalBook Core — GA-002

PortalBook converges the existing Golden Army runtime, immersive web module, local device bridge, AbsorbedInfinity coordinate canvas, TCCO perception, NEXUS command registry and ADAM evidence gates.

## Roles
- PWA/Cognition: browser command and visualization surface.
- Golden Army/Body: one Node.js daemon per device.
- AbsorbedInfinity/Canvas: interactive 4D coordinate projection.
- TCCO/Foresight: bounded trend heuristic over measured host load and memory pressure.
- NEXUS/Mesh: node identity, event envelopes, peer enrollment and provenance.
- ADAM: Observe → Propose → Validate → Promote.

## Start
Requirements: Node.js 18+; no npm dependencies.
\`\`\`bash
bash portalbook/install/bootstrap.sh
node portalbook/runtime/server.mjs
\`\`\`
Open http://127.0.0.1:9090. The service binds loopback only and has no shell execution endpoint.

## Reuse
- \`golden-army/GoldenArmy_Eternal_Runtime_v3_Forever.py\`: optional media worker; Pillow and FFmpeg required; not auto-started.
- \`golden-army/NEXUS_COMMAND_REGISTRY_v2.py\`: source registry/audit/release manifest.
- \`golden-army/web/GoldenArmy_Nexus_Synth_ImmersiveRuntime_v1.js\`: existing DreamEngine/NexusSynth; imported by the canvas.

## Device binaries
The audit script records local executable paths and SHA-256 digests. Git stores source/manifests, not host binaries. Package managers remain the trusted install authority. Optional tools are detected, not automatically installed. No credentials are collected.

## Boundary
The local bridge is not a remote mesh transport. Remote peers require explicit enrollment, signed Ed25519 events, replay protection, TLS/mTLS over an authenticated overlay and ADAM gates. GitHub Actions records provenance; it is not a real-time device bus. A device is online only after a fresh signed heartbeat receipt.
