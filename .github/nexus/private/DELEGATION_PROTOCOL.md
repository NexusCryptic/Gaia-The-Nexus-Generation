# Private Delegation Protocol

## Worker contract
Each worker receives a scoped packet:
- objective
- context
- allowed paths
- prohibited paths
- dependencies
- validation commands
- expected artifact
- handoff recipient
- escalation conditions

## Parallelism
Independent targets may run concurrently. Shared files are serialized. A worker must never overwrite another worker's active branch.

## Handoff
Workers do not silently assume completion. They emit a handoff record and create/update a PR or artifact.

## Editorial authority
The editorial role reconstructs the canonical narrative from accepted evidence; it does not rewrite evidence to hide failures.

## External AI adapters
Adapter identities are configured outside this repository. This repository contains role instructions, not credentials or vendor secrets.
