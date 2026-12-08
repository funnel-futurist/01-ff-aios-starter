# Starter 3.9.0: AGENTS.md becomes the one entry (approved)

This is an **approved** release record (`status: approved`).
- Phoenix approved this exact payload and record in founder direction D10, at 2026-12-08T12:07:57Z: "I authorize you to approve Starter 3.9.0 at fbfd71dc and merge #104 + #105".
- The approval authorizes no live client upgrades.
- The payload is pinned to `fbfd71dcced99e00ab9e522033ad518c6e297d8a`, which is Starter main after #102.
- The record is not tagged yet. The tag goes on the commit that records the approval, after it merges, following the maintainer steps.
- Nothing here changes the published `starter-3.8.0` record.

## What the package holds

The package holds 197 files: 123 managed, 74 seed. It also contains 25 canonical skills. Its path list is identical to 3.8.0's.

**Changed since 3.8.0 (8 files):**
- `AGENTS.md` (seed) is now the authoritative entry for every host. It carries the four startup safety rules.
- `CLAUDE.md` (seed) is now a one-line pointer, `@AGENTS.md`.
- These managed files changed:
  - `.aios/operator_core/OPERATOR_CORE.md` and `.aios/operator_core/manifest.json` (Operator Core 1.2.1)
  - `.template_version.json` (3.9.0)
  - `docs/INSTALL_AND_UPGRADE.md` (new section "Upgrading to 3.9")
  - `scripts/aios/aios.py` and `scripts/aios/aioslib/adapters.py` (`adapters adopt-entry`)
- **Seed lines:** the three `@` lines (Operator Core, folder map, output routing) now go into `AGENTS.md` instead of `CLAUDE.md`.

**Unchanged:**
- the folder layout;
- `min_upgrade_from: 2.6.0`;
- the four optional credential references, copied from 3.8.0;
- `client_owned`;
- the null AIOS-release link.

## Upgrade behaviour

An upgrade keeps the client's own bytes.
- A stock `CLAUDE.md` becomes the pointer and its rules move to `AGENTS.md`.
- A custom `AGENTS.md` is refused, not overwritten.
- Rollback refuses until `AGENTS.md` is moved aside.

These cases are documented and tested in #102.

## Approval route

This repository's maintainer steps are in `docs/INSTALL_AND_UPGRADE.md`, under "For maintainers: approving a release":
1. Phoenix approves this exact commit in his own words (done: D10).
2. That approval is recorded in `releases/starter-3.9.0.json` (`status: approved`, `approval.*`) and merged.
3. The recording commit is tagged and checked with `release check-tag`.

Starter 3.10 (#104, Evergreen skill stubs) is not part of this payload.
