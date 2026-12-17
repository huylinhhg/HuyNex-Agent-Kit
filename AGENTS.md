# HuyNex Agent Kit
> Public MIT governance, safety guardrails, and semantic token distillation toolkit for AI coding agents (Claude Code, Codex, Antigravity, Cursor). Python stdlib + POSIX shell + PowerShell only.

## 1. Commands & Verification
- Security & secret audit: `python3 scripts/validate.py`
- Full test suite: `python3 -m unittest discover -s tests -p "test_*.py" -v`
- Token distillation benchmark: `bin/huynex-distill --benchmark`
- Installer dry-run: `python3 scripts/install.py --check`
- Multi-agent smoke test: `python3 scripts/ci_multi_agent_smoke.py`
- **Side-effect warning:** `python3 scripts/install.py --all` and `--uninstall` mutate the user's real client config directories — run **only** when explicitly requested.

## 2. Repository Map & Docs
- `README.md`, `README.vi.md`, `ARCHITECTURE.md` (read before structural changes), `COMPATIBILITY.md`.
- `VERSION`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, `BENCHMARKS.md`.
- `rules/modules/01..09-*.md`: extensible modular rules converted per client by the installer.
- `.agents/skills/<name>/SKILL.md`: extensible skills (adding a skill = adding a folder here, zero core edits).
- `scripts/` (`install.py`, `guardrail.py`, `spec_gate.py`, `update.py`, `validate.py`), `bin/huynex-distill` + `distill/`.
- `adapters/`, `templates/`, `packs/`, `docs/DATA_SAFETY_CONTRACT.md`, `tests/`, `lessons/`, `guides/`.

## 3. Project Rules & Pitfalls
- **Frozen Core (strict):** do **not** edit `scripts/install.py`, `install.sh`, `install.ps1`, or `docs/DATA_SAFETY_CONTRACT.md` unless fixing a real data-safety defect (P0/P1) or adding an unsupported agent adapter — and all tests must pass.
- **Public repo hygiene:** **never** commit private paths, personal names, credentials, or internal business data (`scripts/validate.py` must stay green).
- **Zero external dependencies:** use Python standard library, POSIX shell, and PowerShell only.
- **Invariants:** any compression/transformation must enforce Conservation Gate (fail closed to raw data on uncertainty); distinguish soft prompt rules from deterministic runtime hooks.
- `CLAUDE.md` points to `@AGENTS.md`.
