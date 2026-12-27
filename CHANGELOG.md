# Release notes

## Unreleased · Windows review candidate

- Ported the local Tracker UI and matching workflow to an independent source tree with a per-user private storage location.
- Added Windows launchers, an offline two-job demonstration and an automated temporary-install test.
- Replaced installation-specific folder constants with checks against the user's configured streamed Drive folders.
- Removed a legacy first-job demo restriction. A pending decision now resumes before a new number is issued.
- Separated demo inbox and archive paths so the same containment checks apply to Trash and restore.
- Documented manual connector setup, verification, security boundaries and release packaging.

No migration of existing records, public repository, signed executable or hosted service is included. This candidate requires a Python installation. The portable live connector path still needs an independent end-to-end test with a consenting user's new inbox.
