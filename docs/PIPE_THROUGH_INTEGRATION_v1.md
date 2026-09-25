# Golden Army / Nexus Pipe-Through Integration v1

This milestone merges the Eternal/Forever runtime concepts with the Nexus Synth, Grimoire-style audio packs, neural state routing, visual bidirectional I/O, screen tracking, speech recognition, human-like voice-profile synthesis scaffolding, and platform accessibility adapters.

## Canonical data path

Command Registry → PipeThrough bus → Command / Code Pack / Audio Pack → NeuralState → audio + visual + media + accessibility adapters → ProvenanceLedger.

## Permission boundaries

- Screen capture uses the browser's explicit getDisplayMedia() permission flow.
- Accessibility actions are adapter calls. The browser runtime does not silently grant OS accessibility privileges.
- Android, ChromeOS, and desktop implementations are bridge points; native privileged code belongs in the corresponding platform layer.
- Speech recognition uses SpeechRecognition when available and a platform adapter when unavailable.

## Voice profile model

VoiceProfile stores controllable synthesis parameters such as base frequency, range, breath, warmth, brightness, rate, and pitch. NexusSynth converts the profile and neural state into oscillator, modulation, filter, compressor, panner, and damping stages.

This is a synthesis/profile system, not a claim of biometric identity cloning. Any future voice-cloning adapter should require explicit rights/consent for the source voice.

## Pipe-through commands

- CMD-PIPE-EXEC-001 — invoke a registered command through the pipe.
- CMD-NEURAL-STATE-001 — update canonical neural state and modulate the audio graph.
- CMD-VOICE-PROFILE-001 — create/update a voice profile.
- CMD-SPEECH-001 — start speech recognition.

## Proof-of-work

Artifact SHA-256: 0aed29cb056d52faec925dd52648b590ab2be2f45ce7e5d325aff98a146d225b

Evidence level: L2_EXECUTABLE for the browser module; platform permissions and native accessibility bridges require runtime integration tests before promotion.
