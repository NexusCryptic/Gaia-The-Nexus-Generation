# Gaia Nexus Operating Model

## Prime directive
Documentation is a release gate. Every implementation change must have a corresponding intent, decision record, validation evidence, and editorial record.

## Collaboration model
The GitHub repository is the coordination hub. AI systems are treated as role-based workers, not as unrestricted agents. Work is delegated through versioned instruction packets and returned as artifacts/PRs.

## Safety boundaries
- Never place credentials, tokens, private keys, or personal data in instruction files.
- Never expose an unrestricted public shell.
- External agents receive least-privilege, task-scoped instructions.
- Production changes require validation and human approval unless an explicit repository policy says otherwise.
- Private instructions stay under `.github/nexus/private/`.

## Work states
INTAKE -> SPECIFIED -> DELEGATED -> IN_PROGRESS -> REVIEW -> EDITORIAL -> VALIDATED -> RELEASED -> ACADEMIC

## Evidence rule
No task is considered complete without a machine-readable status record and a human-readable document.
