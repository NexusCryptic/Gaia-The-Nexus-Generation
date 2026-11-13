# GAIA Macro Studio architecture

## Runtime boundaries

- **UI:** static browser client served by the local Python HTTP service.
- **API:** bounded JSON requests on loopback only.
- **Domain:** scene validation, deterministic prompt composition, optical math, workflow DAG validation.
- **Persistence:** SQLite presets and local asset catalog.
- **Integrity:** SHA-256 receipts for registered local assets.
- **Adapters:** provider contract documentation; no provider falsely marked as active.
- **Operations:** standard-library tests, compile check, CI workflow.

## Design rules

1. Local-first and explicit network boundaries.
2. Deterministic calculations with assumptions documented.
3. Persist metadata and provenance; never fabricate source evidence.
4. Workflow planning is distinct from workflow execution.
5. External providers are opt-in adapters with server-side credentials.
6. No autonomous destructive actions. Backup and human approval precede future mutation workflows.

## Optical model limits

Macro DOF uses a first-order thin/symmetric-lens approximation. Real results depend on pupil magnification, focus breathing, sensor format, acceptable circle of confusion, diffraction, and lens design. Working distance is not inferred from focal length alone. The calculator exposes assumptions rather than claiming precision beyond its model.

## Level completion policy

Each roadmap level requires implementation, tests, documentation, and runtime evidence. A planned adapter or roadmap entry is not a completed capability.
