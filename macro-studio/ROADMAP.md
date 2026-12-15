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
41 Animation project/shot list · 42 Camera-motion recipes · 43 Browser MediaRecorder clip trimming · 44 FFmpeg presets/inspection · 45 Frame-rate/duration controls · 46 Interpolation adapter · 47 Image-to-video adapter · 48 Temporal consistency evaluation · 49 Generated-vs-camera motion provenance · 50 Export/preview/validation.

## Phase VI — Visual intelligence (51–60)
51 Image metadata validation · 52 Source/output SHA-256 and media metadata · 53 Sharpness/exposure/clipping diagnostics · 54 Human review checklist · 55 Optional embedding search · 56 Duplicate detection · 57 Variant comparison · 58 Parameter experiments · 59 User-approved preference learning · 60 Explainable quality dashboard.

## Phase VII — Archive (61–70)
61 SQLite media receipt catalog · 62 Collections/tags · 63 Searchable history · 64 Local receipt records · 65 SHA-256 integrity · 66 Version lineage · 67 Project bundle export · 68 Backup/restore/migrations · 69 Quotas/retention · 70 Reproducibility manifests.

## Phase VIII — Workflow automation (71–80)
71 Workflow graph schema · 72 Templates · 73 Conditional routing/gates · 74 Batch generation/rate limits · 75 Consent-based schedules · 76 Webhooks · 77 Human approval checkpoints · 78 Resumable recovery · 79 Audit trail · 80 Execution-vs-planning distinction.

## Phase IX — Platform (81–90)
81 Responsive workbench UI · 82 PWA · 83 Local API and static route mounts · 84 Termux launcher · 85 Electron packaging · 86 Plugin SDK/capability manifests · 87 Cloud storage adapters · 88 Authentication/RBAC · 89 CSRF/rate/security controls · 90 Observability/support bundle.

## Phase X — Orchestration and governance (91–100)
91 Multi-provider routing · 92 Compute/cost budgets · 93 Rights/policy checks · 94 Bounded planner · 95 Diagnostics and repair proposals · 96 Canary/rollback · 97 Multi-device sync/conflicts · 98 Distributed workers/leases · 99 Governance ledger · 100 Production release.

## Current evidence ledger

| Capability | State | Evidence |
|---|---|---|
| Local HTTP server, health and SQLite presets | Implemented | app.py and Python tests |
| Deterministic prompt composer and optics estimates | Implemented | compose_prompt and optics.py |
| Local media ingest and metadata inspection | Implemented in browser | media/app.mjs |
| Image adjustment | Implemented with Canvas | media/pipeline.mjs |
| Video/audio clip trim | Implemented with MediaRecorder where supported | recordMediaRange |
| Source/output SHA-256 | Implemented in browser | sha256Blob |
| Local media receipt persistence | Implemented | POST/GET /api/media/receipts and SQLite tests |
| Golden Army pipe-through operator | Implemented browser capabilities | golden-army/index.html and runtime tests |
| V11 Cortex Lattice | Implemented local node | lattice/ and CI |
| PortalBook local node | Implemented loopback daemon | portalbook/runtime/server.mjs and runtime smoke tests |
| Image/video model generation | Not configured | No provider adapter or credentials |
| Native accessibility bridges | Not configured | Requires platform transport injection |
| Cross-device mesh transport | Not deployed | Enrollment and authenticated transport still required |
| Distributed consensus / public proof of subjective experience | Not established | Separate research and independent evidence required |

A capability remains partial until its runtime evidence and external dependencies are verified. A local browser tool is not a cloud generation provider; a local daemon is not a remote mesh.
