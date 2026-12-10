# 00_AIOS: who we are and how work is routed

Start at [the instance router](routing.md). This folder holds the company context every other folder reads.

| Path | Holds |
|---|---|
| `company/` | The Foundational 6: profile, avatar, market, offer economics, offer optimization, pitch and messaging. Each has a `_workspace.md`. |
| [`routing.md`](routing.md) | Which domain folder and method take a request. |
| [`decisions_log.md`](decisions_log.md) | Decisions with their date and owner. Superseded decisions stay, marked. |
| `review_queue/` | Work waiting for a person's review, with the QC rubric and preferences. |
| `systems/` | Connections, form registry and key registry (names and locations only, never secret values). |
| [`evergreen.json`](evergreen.json) | Which Evergreen source and revision this company reads methods from. |

Load only the file the task needs. Finished outputs go to the owning domain folder, not here.
