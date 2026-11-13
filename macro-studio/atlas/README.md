# GAIA Atlas — native multimodal I/O and dependency orchestration

Atlas is the shared contract, input/output, and dispatch boundary for Omniaudio AVA, Abracadabra Grimoire, Macro Image Studio, TCCO, WebTV OS, Relay Airfoils, and GitHub workflows.

## Run
From the repository root:
`PYTHONPATH=macro-studio python3 -m atlas.server`

Then open:
- Health: `http://127.0.0.1:8770/api/atlas/health`
- WebTV OS: `http://127.0.0.1:8770/webtv/`\n- Woven Singularity sandbox: `http://127.0.0.1:8770/singularity/`
- Capability registry: `http://127.0.0.1:8770/api/atlas/capabilities`
- Native dependency interlocks: `http://127.0.0.1:8770/api/atlas/dependencies`

## Universal I/O and dispatch
- `POST /api/atlas/io/decode` — normalize text, JSON, bounded base64 media, or credential-free HTTPS references.
- `POST /api/atlas/io/encode` — serialize JSON, text, or bounded base64 media.
- `POST /api/atlas/io/envelope` — create a versioned, SHA-256-addressed event envelope.
- `POST /api/atlas/io/validate` — verify envelope schema and digest.
- `POST /api/atlas/plan` — resolve an operation and its dependency chain without executing it.
- `POST /api/atlas/dispatch` — execute only the explicit local allowlist after dependency checks. It does not use eval, import user modules, or run shell commands. Unsupported capabilities return `unimplemented`; unavailable dependencies return `blocked`.
- Payloads are capped at 2 MiB. Remote references are validated, never fetched by Atlas.

Example:
`curl -sS -X POST http://127.0.0.1:8770/api/atlas/dispatch -H 'Content-Type: application/json' -d '{"operation":"airfoil.naca4","payload":{"designation":"0012","points":51}}'`

## Dependency interlocks
- `GET /api/atlas/dependencies` — inspect the validated dependency DAG and readiness of every subsystem.
- Operation-level gates are more precise than provider-wide gates: local NACA geometry is independent, while relay-envelope signing explicitly requires TCCO integrity.
- Unknown operations are rejected. A configured endpoint is **not** considered ready until a real adapter has been implemented and registered.
- Current local executors: Atlas contract/I/O, WebTV local player shell, and Relay Airfoil geometry/graph validation. GitHub operations remain connector-side rather than exposed as arbitrary local execution.

## Other APIs
- `POST /api/relay/validate`
- `POST /api/airfoils/naca4`
- `POST /api/tcco/sha256`
- `GET /api/webtv/manifest`
- `GET /api/webtv/playlist`

## Integration and production gates
Provider-specific adapters must implement the declared capability contract and be activated only after endpoint validation, authentication, consent, rate/cost limits, timeouts, privacy/retention policy, health checks, and live contract tests. Credentials belong in deployment secrets, never source control. Non-loopback binding requires a 32+ character `GAIA_ATLAS_TOKEN`.

TCCO's SHA-256 endpoint is a digest primitive only. The required QC-LDPC implementation and recursive Reed–Solomon over GF(256), followed by reverification, remain explicit integration gates; random sparse LDPC is not an acceptable substitute.

## Relay Airfoils
The module contains a NACA four-digit 2D coordinate generator and a separate directed relay graph validator. Geometry output is an idealized engineering aid, not CFD, structural analysis, flight control, or flight-safety certification.

## Woven Singularity sandbox\n\nOpen `/singularity/` for the accessible local launcher. It links to the S.O.S and Cryptic Google AI Studio workspaces and the Gemini Nexus reference. The page is local-only and does not claim the external project source has been merged. Exported source bundles must be reviewed and hash-verified before native import.\n\nThe launcher includes semantic landmarks, keyboard focus, skip navigation, and an ARIA live status region. Its ChromeVox smoke steps require a real ChromeOS screen-reader session; CI checks the markup, not spoken output.\n\n## WebTV OS
The current shell plays user-selected local media. No channels are preloaded and no third-party streams are scraped. Remote media sources require authorized provider adapters and rights-aware source configuration.
