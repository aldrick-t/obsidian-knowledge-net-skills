# Obsidian Knowledge Net Skills

Portable Agent Skills for using Obsidian as a provenance-aware development knowledge bank.

This repository contains the custom `obsidian-knowledge-net` skill. It is structured according to the [Agent Skills specification](https://agentskills.io/specification): each skill is a directory with a required `SKILL.md` and optional scripts, references, and agent metadata.

## Included skill

```text
skills/
└── obsidian-knowledge-net/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── references/
    │   ├── safety.md
    │   ├── schema.md
    │   └── workflows.md
    └── scripts/
        ├── conflict_check.py
        ├── link_audit.py
        ├── obsidian_cli.py
        └── vault_preflight.py
```

The skill supports five conversational modes:

- `retrieve` — search and answer from linked knowledge notes;
- `capture` — record a development event, incident, thread, or workflow run;
- `synthesize` — derive reusable patterns and runbooks;
- `update` — make a targeted, conflict-safe note update;
- `audit` — check metadata, links, IDs, lifecycle, and graph health.

## Runtime dependencies

Required:

1. Obsidian Desktop 1.12.7 or newer.
2. Obsidian CLI enabled in **Settings → General → Command line interface**.
3. Obsidian Desktop already running while the skill operates.
4. Python 3.10 or newer for the bundled helper scripts.
5. A registered Obsidian vault. Operations require its explicit absolute path.

The runtime helpers use only the Python standard library. No Python package installation is required for normal vault operations.

The skill composes with these companion Agent Skills:

| Companion | Required | Additional dependency |
| --- | --- | --- |
| `obsidian-cli` | Yes | Obsidian Desktop and its registered CLI |
| `obsidian-markdown` | Yes | None beyond Obsidian |
| `obsidian-bases` | Optional | Obsidian Bases support in the target vault |
| `defuddle` | Optional | Defuddle CLI; install with `npm install -g defuddle` |
| `json-canvas` | Optional | None; uses the JSON Canvas file format |

Install the companion skills from [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills). They are intentionally documented as dependencies instead of vendored here, so their upstream updates and licenses remain independently managed.

Agent clients discover each companion skill independently. All selected companion skill directories must therefore be installed into the same skills directory as `obsidian-knowledge-net`.

## Installation for Codex

From this repository:

```bash
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
mkdir -p "$CODEX_HOME/skills"
cp -R skills/obsidian-knowledge-net "$CODEX_HOME/skills/"
```

Install the companion skills using the upstream repository’s Codex-compatible layout:

```bash
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
git clone https://github.com/kepano/obsidian-skills /tmp/obsidian-skills
cp -R /tmp/obsidian-skills/skills/* "$CODEX_HOME/skills/"
```

If the companion skills are already installed, do not copy them again. Confirm the expected directories exist:

```bash
ls "$CODEX_HOME/skills/obsidian-knowledge-net"
ls "$CODEX_HOME/skills/obsidian-cli"
ls "$CODEX_HOME/skills/obsidian-markdown"
```

Restart or refresh the agent client after installing skills so it reloads the skill catalog.

## Obsidian setup

No new Obsidian plugin is required.

Before the first write:

1. Open Obsidian Desktop.
2. Confirm the target vault is registered:

   ```bash
   obsidian vaults verbose
   ```

3. Confirm the target vault path explicitly.
4. Enable **Automatically update internal links** before using rename or move operations.
5. Leave `.obsidian/` unchanged during normal knowledge capture.

The skill does not use Obsidian Sync as an iCloud conflict mechanism. iCloud synchronization is handled by the filesystem, so updates use content hashes and abort when a note changes between read and write.

## Usage

Invoke the skill conversationally and always provide the vault path:

```text
Use $obsidian-knowledge-net with vault "/absolute/path/to/vault" to audit Knowledge.
```

Examples:

```text
Use $obsidian-knowledge-net with vault "/Users/me/Library/Mobile Documents/iCloud~md~obsidian/Documents/atad" to retrieve the runbook for a failed release workflow.

Use $obsidian-knowledge-net with vault "/absolute/path/to/vault" to capture this Codex thread as a provisional development event, preserving the source link.

Use $obsidian-knowledge-net with vault "/absolute/path/to/vault" to synthesize reusable patterns from the release incident notes.

Use $obsidian-knowledge-net with vault "/absolute/path/to/vault" to update the note with stable ID kn-example after showing me the dry-run.

Use $obsidian-knowledge-net with vault "/absolute/path/to/vault" to audit only the Knowledge namespace and report proposed repairs without applying them.
```

Generated notes use this namespace:

```text
Knowledge/
├── Indexes/
├── Events/
├── Patterns/
├── Runbooks/
└── Sources/
```

Every generated note has a stable ID, type, lifecycle status, confidence, dates, topics, sources, and related-note references. Internal notes use `[[wikilinks]]`; external sources use Markdown URLs.

## Direct helper usage

The helper scripts are useful for explicit checks and automation outside an agent conversation.

### Vault preflight

```bash
python3 skills/obsidian-knowledge-net/scripts/vault_preflight.py \
  --vault-path "/absolute/path/to/vault"
```

This verifies that Obsidian is reachable, the path maps to one registered vault, and collects basic vault diagnostics.

### Knowledge link audit

```bash
python3 skills/obsidian-knowledge-net/scripts/link_audit.py \
  --vault-path "/absolute/path/to/vault" \
  --scope Knowledge
```

Exit status `0` means the scoped audit is clean. Exit status `3` means findings were detected.

### Conflict check

```bash
python3 skills/obsidian-knowledge-net/scripts/conflict_check.py \
  --file "/absolute/path/to/vault/Knowledge/Events/example.md"
```

To enforce a pre-read hash:

```bash
python3 skills/obsidian-knowledge-net/scripts/conflict_check.py \
  --file "/absolute/path/to/vault/Knowledge/Events/example.md" \
  --expected-sha256 "<hash from the pre-read>"
```

Exit status `3` means the file no longer matches the expected hash.

## Development and validation

The custom skill is intentionally dependency-light. Run the repository tests with:

```bash
python3 -m unittest discover -s tests -v
```

Compile the helper sources without creating bytecode files:

```bash
python3 -B - <<'PY'
from pathlib import Path

for path in Path("skills").rglob("*.py"):
    compile(path.read_text(), str(path), "exec")

print("Python source compilation passed")
PY
```

Validate the Agent Skills frontmatter with the Skill Creator validator. The validator requires PyYAML:

```bash
python3 -m pip install pyyaml
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" \
  skills/obsidian-knowledge-net
```

The skill must pass validation, the helper tests, and a read-only preflight before it is used against an iCloud-backed vault.

## Safety boundaries

- No vault path means no vault write.
- Writes are limited to the selected vault and normally to `Knowledge/`.
- Existing stable IDs are never silently overwritten.
- Broad repairs, renames, moves, and deletions require explicit confirmation.
- A changed file aborts an update rather than being overwritten.
- Audits report proposed repairs without applying them.
- Source links and concise evidence are preserved; secrets and complete transcripts are not stored by default.

## License

This repository is released under the MIT License. See [LICENSE](LICENSE).
