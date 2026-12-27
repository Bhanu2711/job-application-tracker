# Contributor instructions

Work only in a disposable clone. Keep user state outside this repository. Use a temporary LOCALAPPDATA and fictional inputs for tests. Never access a real Drive folder, chat, PDF, database or credential during development. Never submit applications or automate consent.

Preserve the loopback host, Origin and token checks. Treat file names and job text as untrusted. Preserve the exact PDF and UTF-8 JD, verify both before routing, refuse overwrites and keep human decisions separate from employer submission. Do not relax containment, file identity, PDF validation or hash checks to make a test pass.

Run python -B test_release.py on Windows. Run python -B package.py only after reviewing staged changes and committing. Review the ZIP independently before distribution. Never stage generated documents, archives, personal evidence, account identifiers, .env files or runtime state. Record real changes and actual test results in EVIDENCE.md. Do not recreate missing historical evidence.
