# Web Terminal Contract

The browser terminal is a UI capability over Synapse, not a public raw shell.

```text
Browser/New Tab
  -> authenticated terminal UI
  -> Synapse session broker
  -> capability policy
  -> approved node adapter
  -> PTY/process
  -> append-only receipt
```

Required lifecycle: CREATE -> AUTHENTICATE -> ATTACH -> EXECUTE -> RECEIPT -> DETACH -> EXPIRE.

Hard requirements:
- no credential in HTML, URL, localStorage, repository, or Pages artifact;
- origin allowlist and CSRF/session protection;
- per-session capability grants;
- command/event receipts;
- idle and absolute expiry;
- filesystem roots explicitly scoped;
- public Pages is documentation/launcher only and MUST NOT embed an unrestricted shell.

Browser pinning/new-tab policy is deployment configuration and remains separate from the terminal security boundary.
