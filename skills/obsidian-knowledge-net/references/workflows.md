# Knowledge Net Workflows

## Retrieve

1. Preflight the explicit vault path.
2. Search `Knowledge/` using the Obsidian CLI.
3. Read the hub and the most relevant linked notes.
4. Prefer validated, high-confidence patterns and runbooks.
5. Include provisional or superseded material only when it explains uncertainty or history.
6. Return internal note links and source links with the answer.

## Capture an event

1. Identify the event, date, project, symptoms, and source material.
2. Separate confirmed facts, inferences, hypotheses, actions, and verification.
3. Assign `status: provisional` unless the evidence supports validation.
4. Prepare a dry-run note and proposed links.
5. Write only after explicit confirmation or an explicit capture request.
6. Read back the note and audit the namespace.

## Synthesize reusable knowledge

1. Read the relevant event notes and source evidence.
2. Group recurring failure modes, decisions, and procedures.
3. Create or update a pattern and/or runbook.
4. Link every conclusion to supporting event notes.
5. Mark guidance as validated only when evidence is sufficient.
6. Preserve superseded guidance with a link to the replacement.

## Update a note

1. Resolve the target by stable ID, then confirm its exact path.
2. Read the current content and calculate its hash.
3. Prepare a minimal diff.
4. Re-read and compare the hash immediately before writing.
5. Abort if the file changed.
6. Write through the CLI, read back, and audit.

## Audit

Check:

- duplicate or missing stable IDs;
- missing required frontmatter;
- unresolved internal links;
- orphaned notes and dead-end notes;
- missing hub/index references;
- invalid lifecycle transitions;
- source links missing from notes that make factual claims;
- patterns or runbooks without event evidence.

Audits report proposed repairs but do not apply them automatically.
