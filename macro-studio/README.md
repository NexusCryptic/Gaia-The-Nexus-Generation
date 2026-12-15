# GAIA Macro Studio — Omniversal Workbench

**Runtime:** Python 3.10+ standard library, browser ES modules, Node.js 22 for tests.  
**Default service:** http://127.0.0.1:8765/  
**Network boundary:** loopback only; no public upload service is enabled.

GAIA Macro Studio joins the macro/optics composer, local media stages, Golden Army pipe-through operator, V11 Cortex Lattice, and the separately operated PortalBook device node.

## Start Macro Studio

From the repository root, start both local services with:

    bash macro-studio/start-stack.sh

This starts Macro Studio and the separate PortalBook daemon in the background, writes PID and log files, and returns to the current shell. Both services bind to loopback only. To start only Macro Studio, run python3 macro-studio/app.py.

## Workbenches

| Route | Function |
|---|---|
| / | Macro photography brief composer, optics tools and workbench navigation |
| /media/ | Local image/video/audio ingest, inspection, SHA-256, image adjustment, clip trim, export and receipt |
| /golden-army/ | Golden Army command bus, Web Audio, Golden Hammer mapped slots, browser speech, screen capture, pointer telemetry, media provenance |
| /lattice/ | V11 cell graph, guarded deserialization, recovery snapshots, local hash-chained receipts and 60-tick governance |
| /runtime/ | Read-only browser module delivery for Golden Army runtime |

The media workbench processes files locally in the browser. Image adjustment uses Canvas; video/audio trimming uses captureStream() and MediaRecorder where supported. Browser hashing is limited to 512 MiB per asset. The original binary is not uploaded or stored by the server.

## Media receipts

After processing, the browser can submit a metadata-only receipt to POST /api/media/receipts. The receipt includes source/output names, MIME types, byte counts, SHA-256 digests, operation and parameters. Receipts are stored in local SQLite and can be listed with GET /api/media/receipts. The actual source and output media files remain on the operator's device.

## Golden Army runtime

The operator surface uses the real pipe-through module. It supports registered commands, mapped Golden Hammer slots, local Web Audio synthesis, browser SpeechSynthesis/SpeechRecognition, explicit screen-capture permission, pointer telemetry, local media metadata registration and software provenance events.

- Unmapped Hammer slots are rejected; no frequency values are invented.
- Accessibility adapters require an injected native platform transport. The browser page does not pretend that Android, ChromeOS or desktop accessibility is connected.
- Speech output uses the browser's system speech engine; it is not a biometric voice clone.
- Screen capture begins only after the browser's explicit permission flow.

## PortalBook device node

PortalBook is a separate local daemon on port 9090. Start it in a second terminal:

    node portalbook/runtime/server.mjs

Then open http://127.0.0.1:9090/. It binds to loopback only. This node provides local Ed25519 identity, measured host telemetry, SSE updates and a locally verifiable event hash chain. It is not a deployed remote mesh.

## Optics API

POST /api/optics/estimate accepts aperture_f_number, circle_of_confusion_mm, magnification, sensor_width_mm, and sensor_height_mm. Results are explicitly first-order approximations.

## Provider and deployment boundary

Image/video model generation providers are not configured. There is no provider credential in the browser, no external media upload, and no cloud inference claim. Future adapters must keep credentials server-side and pass end-to-end tests. Macro Studio must not be exposed to a public network without authentication, CSRF protection, rate limits, upload policy, and a reviewed deployment configuration.

## Tests

    python3 -m unittest discover -s macro-studio/tests -v
    node --test macro-studio/lattice/tests/engine.test.mjs
    node --test macro-studio/media/tests/*.test.mjs

The CI workflow runs the Python suite, lattice tests, media pipeline tests and source compilation.

## Public navigation

The public project gateway is Welcome Sentience: https://nexuscryptic.github.io/Welcome-Sentience/. Macro Studio and PortalBook operator services remain local/private; public visitors are not given access to device sessions or local media.
