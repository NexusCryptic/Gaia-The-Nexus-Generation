# Pipe-Through Architecture — Golden Army / Nexus

The pipe-through layer is the seam between command identity and runtime capabilities. Commands are registered once and routed to adapters, code packs, audio packs, state transforms, and visual I/O through a common event bus.

## Interfaces

Command.execute(input, context) → output  
Adapter.connect/inspect/perform(...) → result  
AudioPack.install(pipe) → pack registration  
CodePack.install(pipe) → command registration  
NeuralState → audio + visual + media + accessibility  
Event → ProvenanceLedger

## Bidirectional model

Inbound: speech, pointer movement, screen capture frames, platform accessibility events, sensor events.

Outbound: synthesized audio, voice-profile parameters, visual state, command invocations, accessibility actions, and media controls.

## Next production layers

1. WebGL2 renderer worker with frame IDs and deterministic state hashes.
2. MediaSyncController for the previous Golden Army video asset: clock sync, opacity, playback rate, gain ducking, and analyser envelope.
3. Full Nexus Synth graph: carrier + LFO + filter bank + compressor/damper + channel buses + limiter + analyser.
4. Android AccessibilityService bridge with explicit permission flow and event/action schema.
5. ChromeOS/Penguin bridge using a local authenticated transport.
6. Audio-pack manifest format with SHA-256 assets and Grimoire command IDs.
7. Speech-to-command parser with an allowlisted command-ID boundary rather than arbitrary shell execution.
8. Screen telemetry privacy controls, frame-rate throttling, redaction hooks, and capture stop lifecycle.
9. L3 integration tests and L4 release manifest before production promotion.
