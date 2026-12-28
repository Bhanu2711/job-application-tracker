# Release notes

## Unreleased · Windows review candidate

- Ported the local Tracker UI and matching workflow to an independent source tree with a per-user private storage location.
- Added Windows launchers, an offline two-job demonstration and an automated temporary-install test.
- Replaced installation-specific folder constants with checks against the user's configured streamed Drive folders.
- Removed a legacy first-job demo restriction. A pending decision now resumes before a new number is issued.
- Separated demo inbox and archive paths so the same containment checks apply to Trash and restore.
- Documented manual connector setup, verification, security boundaries and release packaging.

No migration of existing records, public repository, signed executable or hosted service is included. This candidate requires a Python installation. See the [reported second-laptop test](EVIDENCE.md#second-laptop-check) of `a7f0818` on Windows with Python 3.10.5. Both fictional pairs reached their intended Drive folders. The revised guide now explains how to fill in one unsent prompt and send it once. The second-laptop test predates this guide revision.
