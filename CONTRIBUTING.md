# Contributing to Novel TBM

Thank you for contributing to `novel-tbm`. This project is built around a strict engineering principle: **maximize long-form fiction quality at equal or lower token cost, using zero-dependency deterministic tooling wherever possible.**

## Core Design Guardrails

Before opening a pull request, please verify that your proposal respects these invariants:

1. **Zero Third-Party Dependencies in `tools/`**: All scripts under `tools/` must run on stock Python 3.10+ standard library only.
2. **No Token-Stuffing Anti-Patterns**: Proposals that depend on full-manuscript context injection, Best-of-N parallel drafting, heavy vector RAG dumps, or multi-model roundtable debates (V1-V7 in [`docs/DEFECTS_AND_IMPROVEMENTS.md`](docs/DEFECTS_AND_IMPROVEMENTS.md)) will not be merged into the core pipeline.
3. **Preserve Standard Exit-Code Contracts**:
   - `0` = pass
   - `1` = soft review hint / asynchronous queue digest
   - `2` = hard block / abort / mandatory human pause
4. **English-Only & Neutral Examples**: Keep all repository prose, comments, CLI messages, templates, and example fixtures in clear English using neutral synthetic placeholders (no personal paths, private manuscripts, or credentials).

## How to Submit Changes

1. Fork the repository and create a focused branch (`feat/...`, `fix/...`, or `docs/...`).
2. Update relevant templates in `templates/` or documentation in `docs/` alongside any script changes.
3. Verify every script against `examples/minimal-project/`:
   - `python -m py_compile tools/*.py`
   - Run the full Quick Start sequence in [`examples/minimal-project/README.md`](examples/minimal-project/README.md) and confirm clean exit codes and zero unintended modifications to tracked example chapters.
4. Open a pull request describing the defect or capability, its token/runtime cost impact, and verification output.
