# Federated Compute + Storage Plane

## Verified design inputs
- Chromebook is moving toward a headless ChromeOS compute role.
- Persistent data belongs in the NAS/cloud storage plane rather than local Chromebook storage.
- OneDrive and Google Drive are transport/storage providers, not the canonical authority.
- GaiasWindow participates in the shared-storage bridge.
- Samsung remains a controller/edge node.

## Separation of concerns
```text
CONTROL: Samsung / Web Terminal / GitHub desired state
COMPUTE: Chromebook / GaiasWindow / approved workers
STORAGE: NAS cloud + OneDrive + Google Drive
PROVENANCE: GitHub ledger + ADAM evidence
```

## Mount contract
Any rclone/native-drive mount MUST:
1. use provider-native authentication or secret references;
2. keep credentials outside Git;
3. declare read/write scope;
4. log mount target and health, never tokens;
5. fail closed when the remote cannot be verified;
6. avoid treating a mount/junction as provenance.

The cloud filesystem is capacity; Git/ADAM establish identity and evidence.
