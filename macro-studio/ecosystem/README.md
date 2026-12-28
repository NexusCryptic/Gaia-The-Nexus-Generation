# GAIA Ecosystem Simulator · OpenAI mirror

The ecosystem workbench is served by Macro Studio at:

- `http://127.0.0.1:8765/ecosystem/`
- Provider status: `/api/ecosystem/status`

## Configure OpenAI

Set the API key in the environment of the machine that runs Macro Studio. Never place it in HTML, JavaScript, source control, or browser storage.

```bash
export OPENAI_API_KEY="YOUR_PROJECT_API_KEY"
export OPENAI_ECOSYSTEM_MODEL="gpt-6-luna"
export OPENAI_IMAGE_MODEL="gpt-image-1"
export OPENAI_SPEECH_MODEL="gpt-4o-mini-tts"
bash macro-studio/start-stack.sh
```

The model variables are configurable because model availability can vary by project and account. The defaults use the OpenAI Responses API for text, the Images API for snapshots, and the Audio Speech API for voice. The current Speech API model default (`gpt-4o-mini-tts`) is scheduled for shutdown on 2027-01-06; after that, browser-local speech synthesis remains available as a fallback until the adapter is migrated to the Realtime API. API usage is billed separately from a ChatGPT subscription.

## Mirrored capabilities

| Gemini-side capability | OpenAI-side implementation |
|---|---|
| Ask ecosystem questions | Responses API |
| Full ecosystem report | Responses API |
| Environmental event JSON | Responses API JSON mode + server-side range checks |
| Species evolution JSON | Responses API JSON mode + server-side color/speed checks |
| Conditional future projection | Responses API |
| Generated voice | Audio Speech API |
| Ecosystem snapshot | Images API |

## Safety and execution boundaries

- The API key is read only by the Python server process.
- Macro Studio currently binds to `127.0.0.1`; do not expose it to an untrusted network without adding authentication, CSRF protection, rate limits, and HTTPS.
- Model-proposed event modifiers, speed multipliers, and colors are validated before being applied.
- The simulator is an illustrative toy model, not a calibrated ecological model.
- AI projections are conditional scenarios, not certainty.
- No autonomous timer modifies the world; interventions are user-triggered.
- Generated audio and image bytes are returned to the local browser and are not written to the server's durable ledger by this module.

## API routes

- `GET /api/ecosystem/status`
- `POST /api/ecosystem/openai/text`
- `POST /api/ecosystem/openai/report`
- `POST /api/ecosystem/openai/event`
- `POST /api/ecosystem/openai/evolution`
- `POST /api/ecosystem/openai/prophecy`
- `POST /api/ecosystem/openai/speech`
- `POST /api/ecosystem/openai/image`

The Python adapter uses the standard library only.
