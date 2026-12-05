# Starter 3.8.0: Core Bridge thin client removed (draft candidate)

This is a **draft** release record (`status: draft`). Nobody has approved it.
It is unsigned and has no tag. Nothing here publishes, installs or changes the published `starter-3.7.0` release.
The payload (the exact set of files this release ships) is pinned to commit `89ef79d6146be16017b5fd7a47803b41324d29d1`: Starter main after #100.
Phoenix's exact approval of this payload and record is the protected step that remains. It is separate from the already-settled Core Bridge deletion decision (03a #241).

## Identity and version

The name is `starter-3.8.0`.
The version follows semver (semantic versioning: MAJOR.MINOR.PATCH).
This release changes no folder layout, so it follows the repository's "next unused minor after the published release" pattern (3.5.0, 3.6.0, 3.7.0): 3.8.0 after published 3.7.0.
It removes a managed capability rather than adding one: the Core thin client, whose hosted service no longer exists.
If the approver classifies that removal as breaking, the same pin can be rebuilt as `4.0.0`. The file list stays identical, and only `version` and `release_id` change.
The repository's own generator logic (`scripts/aios/aioslib/release.py`, `build()`) produced the manifest. It wrote `status: draft` and blank approval fields.

## What the package holds

The manifest selects 197 files: 124 managed (the installer owns and replaces them on upgrade) and 73 seed (written once, then the workspace's own). Canonical skills: 25.

**Compared with the approved 3.7.0 record (`40cf6efb`, source `1ef1f223`):**
- **Removed:** 4 managed files: `.aios/core_bridge/README.md`, `core_call.py`, `instance.example.json` and `manifest.json`.
- **Changed:** 2 managed files and 2 seeds.
  - Managed: `.env.example` (the optional `FF_CORE_KEY` block is gone) and `docs/INSTALL_AND_UPGRADE.md` (the removal note).
  - Seeds: `README.md` and `00_AIOS/systems/key_registry.md`.
- **Added:** none.
- **Credentials:** the credential references drop the optional `FF_CORE_KEY`. Four optional references remain.
- **Unchanged:** the folder layout, `min_upgrade_from: 2.6.0`, the seed lines, `client_owned` and the null AIOS-release link.

The client-owned `.aios/core_bridge/instance.json` stays in `client_owned`. The installer never writes, replaces, verifies or removes it.

## What has changed since 3.7.0

- #99: recorded the 3.7.0 approval (`releases/` only; not shipped).
- #100: deleted the Core Bridge thin client, its two test files and the optional key and adapter references. This is source only. Root received it on Starter main at 05:20:08 UTC on December 5 ([Root RETURN](https://github.com/funnel-futurist/03a-ff-ai-augmented-team-intelligence/issues/241#issuecomment-7432650118)).

## What install, upgrade and rollback do

- **Fresh install:** writes the 124 managed and 73 seed files, with no `.aios/core_bridge/` folder.
- **Upgrade from 3.7.0:**
  - replaces `.env.example` and `docs/INSTALL_AND_UPGRADE.md`;
  - removes the 4 managed `.aios/core_bridge/` files;
  - removes the folder only if nothing else is left in it.
- **What the upgrade leaves alone:**
  - A client's own `instance.json`, saved reports and any other client file in that folder stay byte for byte.
  - Seeds the client already has, including `README.md` and `key_registry.md`, keep the client's text. They may still mention Core, and the client may edit them.
  - A client's real `.env` is never touched. An unused `FF_CORE_KEY` line there can be deleted by the client.
- **Hand-edited managed file:** if a managed file, including `core_call.py`, was edited by hand, the upgrade refuses (exit 6) and changes nothing.
- **Hand-deleted Bridge file:** if a client already deleted one of the 4 managed `.aios/core_bridge/` files by hand, the upgrade also treats it as drift and refuses (exit 6), changing nothing. Revert the deletion, the guide's "revert it" route, then upgrade; the upgrade removes the file itself.
- **Rollback to 3.7.0:** restores the 4 managed files and the earlier `.env.example` and guide, and leaves `instance.json` alone.

For a client on 3.7.0, after approval and tagging only, follow `docs/INSTALL_AND_UPGRADE.md` from the Starter clone:
1. `git fetch --tags origin`
2. `python3 scripts/aios/aios.py release check-tag starter-3.8.0 --release-id starter-3.8.0`
3. `git checkout starter-3.8.0`
4. `python3 scripts/aios/aios.py upgrade --release releases/starter-3.8.0.json --target ../my-workspace --dry-run`
5. The same command without `--dry-run`.

## Candidate verification (synthetic only, 2026-12-05)

**How the record was built:**
- The record was built by the maintained `release.build()` for the real pin `89ef79d6`.
- Its tree reads came from GitHub's archive of that commit. Every path, mode and git blob id was cross-checked against the GitHub tree API (all paths matched).
- No local checkout of the Starter was made.

**Draft checks:**
- `check_shape` reports no problems.
- The approval check refuses the draft for install, as D3 requires.

**Fixture setup:** a throwaway scratch fixture held the real 3.7.0 payload tree and this candidate's tree as two commits. It used the Starter's own installer and test harness at `89ef79d6`, with fixture-only approvals that are never published.

**Fixture results:**
- **Record rebuild:** rebuilding both records there gave file lists identical to this draft and to the approved 3.7.0 record.
- **Fresh install of 3.8.0:** verified clean. It reported `starter-3.8.0`, with no `.aios/core_bridge/`.
- **Upgrade from 3.7.0, with a client `instance.json` and an edited seed:**
  - The dry run planned exactly 2 changed managed files, the 4 removed files and 122 unchanged, and wrote nothing.
  - The real upgrade removed the 4 files. It kept `instance.json` byte for byte and kept the seed edit, and `.env.example` lost `FF_CORE_KEY`.
  - Verify was clean.
- **Rollback:** restored the 4 files and kept `instance.json`. Verify was clean, reporting `starter-3.7.0`.
- **Upgrade with no client file in the folder:** the empty `.aios/core_bridge/` folder was removed, and verify was clean.
- **Hand-edited `core_call.py`:** the upgrade refused with exit 6, and all 4 files stayed unchanged.
- **Install of the unapproved draft:** refused with exit 2.

Installer and release code is unchanged from 3.7.0, so its accepted proof is reused. Only the changed payload was exercised. The reopening scripts and outputs are kept in the release builder's private build cache, not in this repository.

## Remaining gates, in order

1. **Independent nonauthor review** of this exact candidate, routed by Root. Release-source review [6201046875](https://github.com/funnel-futurist/01-ff-aios-starter/pull/101#pullrequestreview-6201046875) approved `b5aeba561c93a1196a5e22a6a44d2fb7823143df`. It approves no record field and chooses no version. This BRIEF-only update needs the same reviewer's bounded recheck at its new head.
2. **Protected-text scan: run on 2026-12-05, 0 unresolved.** The maintainer's existing scanner ran offline with FF's private list (sha256 `33eba38ac5ebc94cee40235fa61c2af498edc666928e8cbc41524ff73f6b08ef`) and the protected-layer declaration (sha256 `d3aef948540e7a7d3a4eab36f0c5d090c829f593f513033332bf611c05bf7a18`, 11 selectors, Creative Engine excluded). It scanned the full source tree of `b5aeba56` (tree `ac55242682e3a0c439975ee879d22a3f7e6e4ec5`): payload `89ef79d6` plus this record and BRIEF.
   - Coverage: 15,408 protected blobs, 5 streamed over the size limit, 0 unscanned, 0 PDF failures. No baseline was subtracted, and no list, allow-list or suppression was changed.
   - Reverse pass: 460 pairs, 140 at or over the 3-window rule (report sha256 `3310eb77b7f84942b29af9f1be41c1007b7cec00e3a696a77a1b7ddd8b669eea`). Supplement pass: 46 rows, 0 pairs (report sha256 `a0b7caddd11406fed6a3d4d399d3897c22f4364c0575bf0c49ea5afa31aca786`).
   - Classification against the 142 classified 3.7.0 findings: 137 carry their exact 3.7.0 classification unchanged. 3 (`.env.example`, `releases/starter-3.7.0.json` and `releases/starter-3.8.0.json`) share only windows already in the approved 3.7.0 source, 0 new. 0 are unresolved. Five 3.7.0 pairs are gone with the deleted Core Bridge tests and the old `.env.example`.
   - Raw reports and classifications stay private with the maintainer (private receipt sha256 `19396d5478ac6a91856978b373b23b6d0110753aa7f9879fe82751c3901fd735`). The scan matches exact 12-word windows only, so it does not prove the absence of paraphrased protected text or ideas.
3. **Founder approval:** Phoenix approves this exact payload and record. The approval carrier sets `status: approved` and `approval.approved_by`, `approval.approved_at` and `approval.basis`, and changes nothing else in this record.
4. **Merge the carrier:** after review, merge the carrier to `main` and call that commit `<carrier>`. Then check two things:
   - `git diff --name-only 89ef79d6146be16017b5fd7a47803b41324d29d1 <carrier>` lists only `releases/starter-3.8.0.json` and `releases/starter-3.8.0.BRIEF.md`.
   - `python3 scripts/aios/aios.py release verify releases/starter-3.8.0.json` at `<carrier>` says installable.
5. **Tag:** `git tag -a starter-3.8.0 <carrier> -m "Approved Starter 3.8.0 release"`. Then `python3 scripts/aios/aios.py release check-tag --release-id starter-3.8.0 starter-3.8.0` must pass before the tag is pushed with the FF Agents App identity. Never move a published tag.
6. **Upgrade and acceptance:** any client upgrade starts only with that workspace's entitled owner, through the guarded `upgrade --dry-run` first. Acceptance in use is separate.

This draft authorizes none of these steps.
