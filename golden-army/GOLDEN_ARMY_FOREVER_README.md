# Golden Army Eternal / Forever Engine

## v3.0
Run one segment:
`python3 GoldenArmy_Eternal_Runtime_v3_Forever.py --segments 1 --root ./runtime`

Run continuously:
`python3 GoldenArmy_Eternal_Runtime_v3_Forever.py --segments -1 --root ./runtime`

The runtime maintains checkpoints, event history, segment hashes, manifests, and a bounded active set.

## Registry
`python3 NEXUS_COMMAND_REGISTRY_v2.py register --id CMD-GA-FE-001 --name GoldenArmyForeverEngine --version 3.0 --type runtime-engine --source GoldenArmy_Eternal_Runtime_v3_Forever.py --evidence L2_EXECUTABLE`

Audit:
`python3 NEXUS_COMMAND_REGISTRY_v2.py audit .`

Freeze:
`python3 NEXUS_COMMAND_REGISTRY_v2.py freeze`

> “Forever” means indefinite logical continuity under finite storage policy; it does not mean infinite physical storage.

# Golden Army / GAIA Nexus — Copyright & Provenance

**© 2026 Hamilton Brandon / Golden Army Protocol - All Rights Reserved**

- Project: The Nexus Generation: GaiaSSoul
- Series: The Nexus of Gaia
- IP ID: `137451921129154222|040592|433855274`
- Canonical registry: `NEXUS_COMMAND_REGISTRY`
- Current engine: `GoldenArmy_Eternal_Runtime_v3_Forever.py`

## Evidence chain
`L0_CONCEPT → L1_SOURCE → L2_EXECUTABLE → L3_INTEGRATED → L4_RELEASE → L5_DISTRIBUTED`

Each registration records command ID, version, lineage, source, SHA-256, timestamp, evidence level, and later Git commit/release data.

Hashes establish byte-level integrity; Git history establishes repository chronology. These records do not by themselves constitute formal legal registration or a legal determination of ownership.

## v3 enhancements
- durable checkpoint/resume
- crash-safe event journal
- SHA-256 segment verification
- per-segment manifests
- bounded active/archive storage
- deterministic segment IDs
- explicit integrity ledger
- recoverable render-error continuation
- registry/provenance hooks
