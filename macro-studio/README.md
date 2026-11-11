# GAIA Macro Studio — Omniversal

**Version:** 0.1.0 foundation  
**Integration:** Gaia-The-Nexus-Generation  
**Runtime:** Python 3.10+ standard library; browser UI; Termux-compatible

GAIA Macro Studio is a local-first workspace for planning macro and nature imagery. The initial foundation provides a real HTTP service, SQLite-backed preset storage, deterministic prompt composition, health reporting, and automated tests.

## Start

```sh
python3 macro-studio/app.py
```

Open http://127.0.0.1:8765/ in a browser. The server binds to loopback only.

For Termux, run the same command from the repository root. No pip packages are required.

## Current verified scope

- Local HTTP server and health endpoint
- SQLite preset persistence in `macro-studio/data/`
- Deterministic prompt composition from structured scene parameters
- Input validation and bounded request bodies
- Responsive browser interface
- Unit tests using Python's standard library

## Optical API

`POST /api/optics/estimate` accepts `aperture_f_number`, `circle_of_confusion_mm`, `magnification`, `sensor_width_mm`, and `sensor_height_mm`. It returns an explicitly approximate macro depth-of-field and object-space field-of-view estimate.

## Provider boundary

Image and video generation are not yet connected. The UI identifies these capabilities as **not configured** rather than pretending a generation has occurred. Add a provider adapter only when its API, authentication, terms, and real integration tests are available. Secrets must remain server-side and must never be committed.

## Test

```sh
python3 -m unittest discover -s macro-studio/tests -v
```

## Data and privacy

The service binds to `127.0.0.1`, stores presets in a local SQLite database, and does not upload images or prompts. Do not expose this development server to a public network without adding authentication, CSRF protection, rate limits, and a reviewed deployment configuration.

## Next milestones

See [ROADMAP.md](ROADMAP.md). A roadmap item is not considered implemented until code, tests, documentation, and runtime evidence exist.

---
The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul  
SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274
