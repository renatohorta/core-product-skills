# DevOps and Operations — Core Product Skills

> Updated 2026-12-16 (RUP family, flat `skills/` layout — ADR-0010; plugin and published site — ADR-0030).

## Status

- [x] Done (current operation documented)
- CI on GitHub Actions (tests, validator, routing block); deploy is manual: `install.sh` for the skills, the Claude Code plugin from this repository, and `site/deploy.sh` for coreproduct.io

## "Deploy" model

There is no server: the "deploy" is the **propagation of the skills** from this
repository to the agents' skills directories.

```
skills/cp-*/  ──[ scripts/install.sh ]──►  Hermes:  $HERMES_SKILLS_DIR/creative/<skill>/
                                                            └─►  Claude:  $CLAUDE_SKILLS_DIR/<skill>/
                                                                 (+ _shared at the skills root, in both)
```

### Commands

```bash
./scripts/install.sh                          # Hermes + Claude
./scripts/install.sh --hermes                 # only Hermes
./scripts/install.sh --claude                 # only Claude
./scripts/install.sh --skill cp-requirements # only one skill
./scripts/install.sh --dry-run                # simulates, does not copy
```

### As a Claude Code plugin

```text
/plugin marketplace add renatohorta/core-product-skills
/plugin install core-product-skills@core-product
```

`.claude-plugin/plugin.json` and `marketplace.json` describe it; `claude plugin validate .` checks them, and the
validator (`tools/validate.py`) keeps the two manifests consistent. The plugin carries the 21 skills and the
`cp-reviewer` agent (`agents/`). Do not install the plugin and copy the skills to `~/.claude/skills` at the same time:
the skills would appear twice. Kiro reads the same folders: `CLAUDE_SKILLS_DIR=~/.kiro/skills ./scripts/install.sh --claude`.

### Destinations and overrides

| Env var | Default (Windows) | Default (Linux/macOS) |
|---------|-------------------|----------------------|
| `HERMES_SKILLS_DIR` | `%LOCALAPPDATA%\hermes\skills` | `~/.hermes/skills` |
| `CLAUDE_SKILLS_DIR` | `~/.claude/skills` | `~/.claude/skills` |

In Hermes the skills go to the `creative/` category; in Claude they stay flat.
`_shared` is **not** a skill — it goes to the skills root in both destinations;
each `run.py` looks for it next to the skill and one level up. Only directories
with a `SKILL.md` are installed.

### Copy semantics

`install.sh` does `rm -rf "$dst"` and re-copies: the install is **disposable** and
always reflects the repository. Never edit the installed copy — it will be lost.
After copying, `__pycache__/` and `outputs/` are removed from the destination.

## Execution environment

| Item | Situation |
|------|-----------|
| Runtime | Python 3.10+ (3.12 in CI) |
| Runtime dependencies | **None** — standard library only (ADR-0012) |
| The LLM | The agent running the skill (Claude Code, Kiro, Hermes) — no key, no endpoint |
| External data (optional) | `cp-analytics --fetch` reads Google Sheets and Metabase; the key or token is read from an environment variable named in `.context/analytics/sources.json` (e.g. `METABASE_API_KEY`, `GOOGLE_TOKEN`) |
| `install.sh` shell | bash (Git Bash on Windows) |
| Configuration | Optional `RUP_CONTEXT_DIR`; nothing else |

### Pitfall — encoding on Windows

The Windows console uses cp1252. The skills call `setup_console()` to force
UTF-8; for other scripts, set `PYTHONUTF8=1 PYTHONIOENCODING=utf-8`.

### Pitfall — intermittent bash relay on Windows

`execvpe(/bin/bash) failed: No such file or directory` (WSL relay). Use Git Bash
explicitly (`"C:\Program Files\Git\bin\bash.exe" scripts/install.sh`).

## The published site (coreproduct.io)

`landing/` (TanStack Start, prerendered to static files, fonts self-hosted) and `site/` (deck, share image, hosting) are
published to a private S3 bucket behind CloudFront in a personal AWS account:

```bash
AWS_PROFILE=<profile> EXPECTED_ACCOUNT=<account id> DOMAIN_NAME=… CERTIFICATE_ARN=… ALT_DOMAIN_NAME=… HOSTED_ZONE_ID=… bash site/deploy.sh
```

`deploy.sh` stops unless the account is the expected one, builds the landing, hashes its inline scripts
(`site/tools/csp_hashes.py`) into the CSP (`script-src 'self' <hashes>`, never `unsafe-inline`), updates the
CloudFormation stack, syncs the bucket and invalidates the cache. After a count or text change, regenerate
`site/deck/core-product-skills.pdf` and `site/og.png` (headless Chrome, see `site/README.md`).

## Observability

| Signal | Where |
|--------|-------|
| Work packets | stdout of `run.py` |
| Artifacts | `.context/docs/<NN-phase>/cp-<skill>.md` |
| Artifact log | `.context/tracking/rup-log.md` |
| Iteration progress | `cp-orchestrator --status --phase P` |
| Project progress | `.context/tracking/progress.md` |

There are no aggregated metrics, alerts or log retention — appropriate for local use.

## Runbook

| Situation | Action |
|-----------|--------|
| Skill does not appear in Claude | Confirm `~/.claude/skills/<skill>/SKILL.md` (or the plugin with `claude plugin list`); restart the agent |
| Skill does not appear in Hermes | Confirm `$HERMES_SKILLS_DIR/creative/<skill>/`; reloads on the next turn |
| `--record` says artifacts are missing | Add a `## <Artifact>` section for each listed artifact and record again |
| Exit 4 | `.context/` not writable — fix permissions or set `--context-dir` / `RUP_CONTEXT_DIR` |
| Exit 5 | `.context/` has no `.rup-standard` marker — ask the user; on approval `cp-context --init --authorized-by "<name>"` |
| `Delivery rejected:` (exit 1) | Fix each listed problem (missing test, no criterion link, trivial test, missing red evidence) and rerun `cp-build --finish` |
| `UnicodeEncodeError` | Run with `PYTHONUTF8=1 PYTHONIOENCODING=utf-8` |
| `ModuleNotFoundError: _shared` | `_shared/` missing in the agent — rerun the full `install.sh` |
| Iteration interrupted | `cp-orchestrator --status --phase P` shows the next pending step; continue from its packet command |
| `Permission denied` on install | `chmod +x scripts/install.sh` (Linux/macOS) |
| `cp-analytics --fetch` fails | The message names the cause: a missing environment variable, a 401/403 (key without access), a sheet not shared by link, a host or size limit; the key is never printed |
| Change "without effect" | Check which clone of the repo the process is running from |

## Pending items

- None for operations. Product items in `.context/inbox/`.

## Decisions

- Distribution by directory copy (not an installable package): keeps the
  edit→propagate cycle in one command and without a build.
