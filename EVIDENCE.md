# Codex evidence pack

## Scope and provenance

The [problem statement and rationale](README.md#problem-statement) were reviewed by the owner. This is a new local Git repository for a portable Windows edition of an existing personal project. The initial commit adapts an existing codebase. It does not represent the start of the original project. No old commits were synthesized or backdated. The project-local author label is a release pseudonym, not a verified personal GitHub identity.

Codex assisted with source inspection, adaptation, Windows launcher and tests, documentation, privacy checks and packaging. Exact model identifiers, model switches, original session dates and a complete historical prompt log are unavailable. The evidence below describes observed work, not an internally generated usage attestation. No private conversation transcript, user account or original résumé is included.

## Development stages

| Local commit | Change | Evidence to inspect |
|---|---|---|
| 4202f64 | Adapted production modules and added a separate launcher and fixtures | Configuration in launch.py and the new source tree |
| 8c9382a | Added a fresh-directory Windows regression test and a controlled test shutdown | test_release.py starts the batch launcher and talks to its loopback interface |
| afb9ab3 | Fixed pending ordering on restart and separated the demo archive from the inbox | Candidate.py, launch.py, regression coverage |
| bc507c8 | Documented private onboarding and added fictional UI captures | [Pending](pending.png) and [Saved](saved.png) |

Later changes are recorded by Git. Run `git log --oneline --reverse` in the repository to inspect the actual sequence. A source ZIP excludes .git, so the ZIP alone cannot prove commit history.

## How the modules fit together

- **launch.py** checks the per-user state area, single instance, inbox and two folder identities. It opens the loopback server.
- **Candidate.py** matches names and allocates stable local numbers in SQLite. **Recurring.py** handles repeated intake, validation, timestamps, Cleanup and Trash.
- **Integrated.py** contains the browser interface, local HTTP handler, inert JD display, original archive and edit history. **Routing.py** verifies and moves the specific pair with a recovery journal.
- **fixtures.py** generates two fictional jobs locally. **test_release.py** exercises the launcher with temporary data. **package.py** reads committed files only and writes a ZIP plus SHA-256 sidecar.

## Recorded checks

Windows build 26300, Python 3.13.17, Git for Windows 2.54.0. Run `python -B test_release.py` from an extracted copy. No live provider is required. The optional Node check runs the same filter functions as the page. Node is not required to run Tracker.

| Check | Observed result |
|---|---|
| Fresh copy in a path with spaces, no configured private folder | Invalid input refused, no private records created |
| Duplicate launcher and unexpected HTTP origin | Second process refused and foreign Origin returned 403 |
| Same-size changed bytes and occupied destination | No approval, no overwrite |
| Restart with two pairs present | First Pending job and receipt preserved |
| Manual decision endpoints with fictional data | Exact downloaded PDF and exact Unicode JD matched. Only approved pair archived |
| Edit and detach, undo, optional portal | Original bytes retained and portal persisted |
| Missing links and Cancel | Pair moved to Cleanup without a saved archive. Requeue kept the same receipt |
| Repeated ingestion, restart, Trash and restore | No extra record. Restored original matched |
| Permanent local purge in a disposable test | Local archive removed and routed original unchanged |
| Folder replacement | Launch refused a new folder with the old name |
| Search | ID, partial company and role, date formats, IST midnight rollover, time and no-match cases passed |

The two screenshots were captured using an isolated Chromium profile against the fictional loopback demo. The screenshot clock is the testing machine's clock. Automated decisions used HTTP in the test sandbox. Screenshots demonstrate rendered states, not proof of a live provider transfer or a full manual browser test.

## Limits and review checklist

The original private workflow informed this edition. Old disposable prototypes are not part of the evidence. This release has no verified end-to-end test with a new user's Google Drive streaming mount, Claude permissions, provider sync or employer systems. No judging result, account qualification or challenge eligibility is claimed.

Before any challenge submission, verify the current organizer rules and eligibility directly, including any full-time experience requirement. The owner's requested checklist calls for a public GitHub repository with genuine history, AGENTS.md, runnable code, setup instructions and Codex evidence. Check whether the organizer also requires a specific license, recorded demonstration, prompt exports or proof of model use. Missing evidence must be marked unavailable. Review all commits and media, choose licensing and author attribution, and obtain approval for the exact repository and release assets before making anything public.
