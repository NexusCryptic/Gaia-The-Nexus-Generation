# GAIA Atlas integration matrix

Atlas is the canonical boundary for all data ingress and egress. Internal modules publish and consume versioned envelopes; provider adapters are activated only when a real endpoint and credentials are configured.

| Domain | Atlas input | Atlas output | Current implementation |
|---|---|---|---|
| Omniaudio AVA | audio asset/reference + transcript/analysis requests | transcript, chapters, mix/export asset references | capability contract and endpoint slot; provider not connected |
| Abracadabra Grimoire | scene graph, layer assets, cue sheet | validated scene, projection manifest, export references | capability contract and shared envelope |
| Macro Image Studio | structured brief, source image reference | prompt/asset receipt and image output reference | existing local brief/optics foundation; external generation not connected |
| TCCO | canonical payload, integrity manifest | SHA-256 receipt; codec result only when codec adapter exists | SHA-256 available; QC-LDPC and RS(GF(256)) not yet wired into this branch |
| WebTV OS | user-selected local audio/video | browser playback surface, manifest and playlist API | local media playback UI served by Atlas |
| Relay Airfoils | NACA 4-digit designation and relay graph | 2D coordinate series and validated directed graph | implemented, with engineering limitations documented |
| GitHub | source changes, issue/PR metadata, CI results | commits, PRs, release evidence | current integration branch and PR workflow |

## Universal I/O endpoints
- `POST /api/atlas/io/envelope`: create a canonical event envelope.
- `POST /api/atlas/io/validate`: validate envelope and SHA-256.
- `POST /api/atlas/io/decode`: normalize text, JSON, bounded base64 media, or HTTPS references.
- `POST /api/atlas/io/encode`: serialize JSON, text, or bounded base64 media.
- `GET /api/atlas/capabilities`: current provider readiness snapshot.

Binary bodies are limited to 2 MiB in this initial API. Larger media should use a separately authenticated object-storage adapter with streaming, quotas, malware scanning, and signed short-lived references.

## Production connection gates
A provider moves from discovered to configured to executable only after: endpoint validation; secret injection outside source control; least-privilege scope review; schema/contract tests; rate and cost limits; timeout and retry policy; privacy/retention review; live health check; and provenance receipt validation. No connector is marked connected based only on its name appearing in a catalog.

## WebTV OS
WebTV is a same-origin browser/PWA shell. It plays user-selected local media; it does not scrape or bundle television streams. A remote relay requires an authorized upstream source and a configured relay adapter. Deploy behind HTTPS, authenticated sessions, origin/CSRF controls, and a reverse proxy before network exposure.

## Relay Airfoils
NACA 4-digit coordinate output is an idealized two-dimensional profile. The relay graph is a distinct directed routing topology. Neither constitutes CFD, structural validation, certification, or an autonomous flight-control system.
