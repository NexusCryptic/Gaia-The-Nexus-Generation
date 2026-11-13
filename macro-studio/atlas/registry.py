"""Capability registry with explicit discovered/configured/ready states."""
from __future__ import annotations
import os

CAPABILITIES = {
 "atlas": ["ingest.validate", "ingest.envelope", "scene.validate", "asset.digest", "capabilities.list"],
 "omniaudio_ava": ["audio.ingest", "audio.transcribe", "audio.analyze", "audio.enhance", "audio.speech", "audio.mix", "audio.sync"],
 "abracadabra_grimoire": ["scene.compose", "scene.project", "scene.timeline", "scene.audio_bindings", "scene.export"],
 "macro_image_studio": ["image.brief", "image.generate", "image.edit", "image.inspect", "image.export"],
 "tcco": ["integrity.sha256", "integrity.verify", "codec.qc_ldpc", "codec.reed_solomon_gf256", "telemetry.record"],
 "webtv_os": ["webtv.manifest", "webtv.playlist", "webtv.player", "webtv.remote_input"],
 "relay_airfoils": ["airfoil.naca4", "airfoil.validate", "relay.route", "relay.envelope"],
 "github": ["repository.inspect", "source.commit", "pull_request.create", "actions.status"],
}
ENV_KEYS = {
 "omniaudio_ava": "GAIA_OMNIAUDIO_ENDPOINT",
 "abracadabra_grimoire": "GAIA_GRIMOIRE_ENDPOINT",
 "macro_image_studio": "GAIA_IMAGE_PROVIDER_ENDPOINT",
 "tcco": "GAIA_TCCO_ENDPOINT",
 "webtv_os": "GAIA_WEBTV_ENDPOINT",
 "relay_airfoils": "GAIA_RELAY_ENDPOINT",
}
def snapshot() -> dict:
    items = []
    for provider, operations in CAPABILITIES.items():
        env_key = ENV_KEYS.get(provider)
        endpoint = os.environ.get(env_key, "") if env_key else ""
        configured = bool(endpoint)
        items.append({"provider": provider, "operations": operations,
                      "state": "configured" if configured else ("local" if provider in {"atlas","github","relay_airfoils","webtv_os"} else "discovered"),
                      "endpoint_configured": configured,
                      "credential_present": bool(os.environ.get(provider.upper() + "_TOKEN")) if env_key else False,
                      "execution_enabled": provider in {"atlas","relay_airfoils","webtv_os"} or configured})
    return {"registry_version":"1.0.0","providers":items,
            "policy":"Only configured adapters execute remote operations; discovery is not connectivity."}
