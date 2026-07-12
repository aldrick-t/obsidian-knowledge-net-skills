# Safety and Conflict Handling

## Vault boundary

Require an absolute vault path. Resolve it against `obsidian vaults verbose` and reject paths that are not registered, are ambiguous, or point inside `.obsidian/`.

## App state

The Obsidian desktop app must already be running. Do not launch, restart, switch vaults, install plugins, enable plugins, or change settings as a side effect of knowledge capture.

## Writes

- Use the CLI for normal note creation and updates.
- Do not overwrite an existing stable ID.
- Do not delete or broadly rewrite notes without confirmation.
- Use `silent` for CLI writes so the operation does not change the user interface unnecessarily.
- Read back every changed note.

## iCloud

Obsidian Sync status does not describe iCloud Drive synchronization. Use a content hash and file metadata for optimistic concurrency. If the content changes between preflight and write, abort and ask the user to reconcile the conflict.

## Evidence and secrets

Keep source links and concise evidence. Do not store credentials, access tokens, private keys, or sensitive logs in the vault. Redact secrets before capture.
