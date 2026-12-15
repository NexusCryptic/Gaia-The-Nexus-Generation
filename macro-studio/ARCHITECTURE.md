# GAIA Macro Studio architecture

## Runtime boundaries

- **UI:** browser workbenches served by the local Python HTTP service.
- **API:** bounded JSON requests on loopback only.
- **Domain:** scene validation, deterministic prompt composition, optical math, media receipts and workflow DAG validation.
- **Persistence:** SQLite presets and metadata-only media receipts.
- **Integrity:** SHA-256 source/output digests; local lattice and PortalBook event chains.
- **Adapters:** Golden Army command/audio/speech/visual adapters; platform accessibility adapters require injected native transports.
- **Operations:** standard-library tests, Node.js media/lattice/runtime tests, compile checks and CI.

## Workbench routes

- / — macro scene composer and studio navigation.
- /media/ — browser-local ingest, inspect, hash, Canvas image processing, MediaRecorder trim, export and receipt creation.
- /golden-army/ — pipe-through operator, Web Audio, browser speech, explicit screen capture, pointer tracking and media provenance.
- /lattice/ — guarded V11 graph, recovery snapshots, 60-tick governance and local receipt chain.
- /runtime/ — read-only ESM module delivery.
- http://127.0.0.1:9090/ — separate PortalBook local device daemon.

## Media pipeline

The source media file is selected locally in the browser. The browser reads metadata, computes SHA-256, and applies one of two operations:

1. Image: Canvas brightness/contrast/saturation adjustment → PNG output → SHA-256.
2. Video/audio: user-selected in/out points → captureStream() → MediaRecorder WebM output → SHA-256.

A metadata-only receipt is stored in SQLite. Source and output binaries are not uploaded to the Python server. Browser hashing is limited to 512 MiB per asset.

## Security and evidence rules

1. Local-first and explicit network boundaries.
2. Deterministic calculations with assumptions documented.
3. Persist metadata and provenance; never fabricate source evidence.
4. Workflow planning is distinct from workflow execution.
5. External providers are opt-in adapters with server-side credentials.
6. Native accessibility is not reported active without a real injected platform bridge.
7. No autonomous destructive actions. Backup and human approval precede future mutation workflows.
8. A local daemon is not a remote mesh; public links are not proof of deployment.

## Optical model limits

Macro DOF uses a first-order thin/symmetric-lens approximation. Real results depend on pupil magnification, focus breathing, sensor format, acceptable circle of confusion, diffraction, and lens design. Working distance is not inferred from focal length alone. The calculator exposes assumptions rather than claiming precision beyond its model.

## Level completion policy

Each roadmap level requires implementation, tests, documentation, and runtime evidence. A planned adapter or roadmap entry is not a completed capability.
