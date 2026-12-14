# Contributing

By contributing, you agree to license your contribution under AGPL-3.0-only. Submit only material you are authorised to share. Search existing issues first. Describe one problem per report and communicate respectfully. Use original synthetic examples only. Never post student details, exam material, logs, local paths or private branding. See [security reporting](SECURITY.md).

From the repository root after creating the environment in the [README](README.md), run

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\ruff.exe check --select E9,F811,F821
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip_audit --progress-spinner off
```

The Windows workflow uses the same checks. Ruff covers syntax and selected name errors. Qt tests run offscreen and cannot certify visual typesetting or print quality.

For changes, branch from the reviewed baseline, reproduce the problem with a failing test and keep the fix focused. Explain migration effects. Inspect staged files for generated material. Update dependencies in a clean environment and review advisories and licence changes before merging.
