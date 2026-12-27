# Contributing

Read [AGENTS.md](AGENTS.md). Use Windows and a separate clone. No real accounts are required for development.

1. Reproduce with **Offline Demo.cmd** or a disposable fixture.
2. Make a small change and add a regression test. Preserve manual approval, original bytes and contained, non-overwriting moves.
3. Run `python -B test_release.py` from the repository root. Check both screenshots against the affected UI with fictional data.
4. Review `git status --short`, `git diff --cached` and the exact file list. Include a clear summary, test output and remaining limitations. Do not force-add ignored files.
5. After review and commit, run `python -B package.py`. This checks the allowlist and builds a ZIP from committed files. Test the extracted ZIP in a fresh directory. Do not publish without explicit owner approval.

## License decision

The owner has not chosen a license. Until a decision is recorded, no general permission to use, modify or redistribute the code is granted. Review ownership of the code and icon before selecting one.

- **MIT** offers a short permissive license with attribution and a warranty disclaimer.
- **Apache-2.0** adds explicit patent terms and notice responsibilities.
- **GPL-3.0** requires corresponding source and compatible licensing for distributed derivatives under its terms.

These are options only. No license has been selected or applied.
