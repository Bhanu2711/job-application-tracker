# Contributing

Feedback and bug reports are welcome. Use fictional examples and omit personal data. Get prior written permission from the copyright holder before modifying the project or submitting a patch. See [LICENSE](LICENSE).

## For authorized contributors

Read [AGENTS.md](AGENTS.md). Use Windows and a separate clone. No real accounts are required for development.

1. Reproduce with **Offline Demo.cmd** or a disposable fixture.
2. Make a small change and add a regression test. Preserve manual approval, original bytes and contained, non-overwriting moves.
3. Run `python -B test_release.py` from the repository root. Check both screenshots against the affected UI with fictional data.
4. Review `git status --short`, `git diff --cached` and the exact file list. Include a clear summary, test output and remaining limitations. Do not force-add ignored files.
5. After review and commit, run `python -B package.py`. This checks the allowlist and builds a ZIP from committed files. Test the extracted ZIP in a fresh directory. Do not publish without explicit owner approval.
