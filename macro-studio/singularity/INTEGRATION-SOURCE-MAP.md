# Woven Singularity — integration source map

## Workspace references

| Workspace | Source reference | Current status |
|---|---|---|
| S.O.S | Google AI Studio app `6f015ad9-3029-45c2-b621-be21fae958a2` | External project; source export required |
| Cryptic | Google AI Studio app `ed825096-a487-4c95-ac84-9b1e8bb1c51d` | External project; source export required |
| Gemini Nexus | Gemini app `1accc19d4ab92cb9` | Reference conversation, not source code |
| Atlas | `macro-studio/atlas/` | Local code in this repository |
| WebTV OS | `macro-studio/webtv-os/` | Local-media sandbox |

## Integration policy

The launcher is a local sandbox. It opens the original AI Studio projects in separate tabs; it does not iframe, scrape, or impersonate their authenticated sessions. Source code from the two AI Studio apps must be exported by the owner and reviewed before being copied into this repository. Their current browser-visible action histories and file names are not a substitute for source files.

The Cryptic workspace contains a large module catalogue, including terminal, VGS, voice, visual, telemetry, and document surfaces. The S.O.S workspace includes a React/TypeScript app with system pages, a polyglot encoder, and VGS explorer. These are discovery notes from the visible workspace context, not runtime verification of every listed feature.

## Safety and integrity gates

- No auto-execution of uploaded/polyglot containers.
- No arbitrary shell, eval, or dynamic import path from the browser UI.
- Verify SHA-256 and provenance before importing each source bundle.
- Keep provider credentials out of source, browser storage, chat, and exported manifests.
- Require a reviewed adapter and contract tests before marking an external provider ready.
- Treat native accessibility and screen-capture permissions as explicit platform permissions.

## ChromeVox

The page uses landmarks, a skip link, ordered headings, descriptive external links, visible keyboard focus, and an `aria-live` status region. The manual ChromeVox smoke sequence is in the page itself. Automated DOM assertions do not prove that spoken output is correct; final confirmation must be performed in a ChromeOS session with ChromeVox enabled.
