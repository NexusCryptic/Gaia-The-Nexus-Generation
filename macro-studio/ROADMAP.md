# GAIA Macro Studio — 100-level roadmap

**Rule:** a level is complete only when implementation, automated tests, documentation, and runtime evidence exist. Roadmap entries alone are not completion evidence.

## Phase I — Foundation and reliability (1–10)
1 Canonical project/config schema · 2 Bootstrap and health endpoint · 3 Typed subject/scene model · 4 Taxonomy registry · 5 Search/filter/tags · 6 Photography parameter schema · 7 Deterministic prompt composer · 8 Provider capability discovery · 9 Structured logs and request IDs · 10 Automated tests and release manifest.

## Phase II — Nature intelligence (11–20)
11 Taxonomy packs · 12 Habitat/season/time metadata · 13 Anatomical and botanical profiles · 14 Scale references · 15 Color/material/texture vocabulary · 16 Conservation metadata · 17 Reference ingestion with consent · 18 Rights/provenance metadata · 19 Composition recipes · 20 Taxonomy validation and interchange.

## Phase III — Optics (21–30)
21 Lens library · 22 Aperture/DOF model · 23 Working-distance and magnification calculator · 24 Focus-plane/stack planning · 25 Lighting geometry · 26 Backlight/rim/diffusion/reflection · 27 Camera/film profile metadata · 28 Grain/halation/tone curves · 29 Bokeh/background distance · 30 Optical consistency validator.

## Phase IV — Image generation (31–40)
31 Provider-neutral generation API · 32 Provider/model registry · 33 Server-side credential handling · 34 Queue/progress/cancel · 35 Aspect/resolution adaptation · 36 Reference edit workflow · 37 Prompt linting · 38 Bounded retries/idempotency · 39 Generation receipts · 40 End-to-end provider tests.

## Phase V — Motion (41–50)
41 Animation project/shot list · 42 Camera-motion recipes · 43 Ken Burns renderer · 44 FFmpeg presets/inspection · 45 Frame-rate/duration controls · 46 Interpolation adapter · 47 Image-to-video adapter · 48 Temporal consistency evaluation · 49 Generated-vs-camera motion provenance · 50 Export/preview/validation.

## Phase VI — Visual intelligence (51–60)
51 Image metadata validation · 52 Sharpness/exposure/clipping diagnostics · 53 Composition scoring · 54 Human review checklist · 55 Optional embedding search · 56 Duplicate detection · 57 Variant comparison · 58 Parameter experiments · 59 User-approved preference learning · 60 Explainable quality dashboard.

## Phase VII — Archive (61–70)
61 SQLite asset catalog · 62 Collections/tags · 63 Searchable history · 64 Immutable receipts · 65 SHA-256 integrity · 66 Version lineage · 67 Project bundle export · 68 Backup/restore/migrations · 69 Quotas/retention · 70 Reproducibility manifests.

## Phase VIII — Workflow automation (71–80)
71 Workflow graph schema · 72 Templates · 73 Conditional routing/gates · 74 Batch generation/rate limits · 75 Consent-based schedules · 76 Webhooks · 77 Human approval checkpoints · 78 Resumable recovery · 79 Audit trail · 80 Execution-vs-planning distinction.

## Phase IX — Platform (81–90)
81 Responsive UI · 82 PWA · 83 Local-first API/OpenAPI · 84 Termux launch/health scripts · 85 Desktop/Electron packaging · 86 Plugin SDK/capability manifests · 87 Cloud storage adapters · 88 Authentication/RBAC · 89 CSRF/rate/security controls · 90 Observability/support bundle.

## Phase X — Orchestration and governance (91–100)
91 Multi-provider routing · 92 Compute/cost budgets · 93 Rights/policy checks · 94 Bounded planner · 95 Diagnostics and repair proposals · 96 Canary/rollback · 97 Multi-device sync/conflicts · 98 Distributed workers/leases · 99 Governance ledger · 100 Production release.

## Current evidence ledger

| Capability | State | Evidence |
|---|---|---|
| Local HTTP server | Implemented in foundation | `app.py` |
| Health endpoint | Implemented in foundation | `GET /api/health` |
| Structured scene validation | Implemented in foundation | `validate_scene` |
| Deterministic prompt composer | Implemented in foundation | `compose_prompt` |
| SQLite preset persistence | Implemented in foundation | `/api/presets` |
| Browser interface | Implemented in foundation | `index.html` |
| Automated unit tests | Added; run in CI/local | `tests/test_app.py` |
| Media generation providers | Not configured | No provider credentials or adapter |
| Motion/render pipeline | Planned | Levels 41–50 |
| Electron packaging | Planned | Level 85 |

---
The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul  
SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274
