# GAIA Atlas — universal multimodal I/O

Atlas is the shared contract and routing boundary for Omniaudio AVA, Abracadabra Grimoire, Macro Image Studio, TCCO, WebTV OS, and Relay Airfoils.

## Run
From the repository root:
`python3 -m macro-studio.atlas.server` is not a valid Python module name because of the hyphenated directory. Use:
`PYTHONPATH=macro-studio python3 -m atlas.server`
Then open `http://127.0.0.1:8770/api/atlas/health` and the WebTV OS at `http://127.0.0.1:8770/webtv/`.

## API
- `GET /api/atlas/health`
- `GET /api/atlas/capabilities`
- `POST /api/atlas/io/envelope`
- `POST /api/atlas/io/validate`
- `POST /api/relay/validate`
- `POST /api/airfoils/naca4`
- `POST /api/tcco/sha256`
- `GET /api/webtv/manifest`
- `GET /api/webtv/playlist`

Atlas validates and records canonical envelopes; it does not silently execute arbitrary code or infer provider connectivity. Remote provider endpoints must be configured server-side and credentials must never be committed. Non-loopback binding requires a 32+ character `GAIA_ATLAS_TOKEN`.

## Integration boundary
Provider-specific adapters must implement the declared capability contract and be activated only after endpoint, authentication, consent, limits, and live contract tests are verified. The registry labels missing services as discovered, not connected. TCCO's SHA-256 endpoint is a digest primitive only; QC-LDPC and RS(GF(256)) must be provided by separately tested codec modules before those capabilities are marked operational.

## Relay Airfoils
The module contains a NACA four-digit 2D coordinate generator and a separate directed relay graph validator. The geometry is an idealized engineering aid, not CFD, structural analysis, or flight-safety certification.
