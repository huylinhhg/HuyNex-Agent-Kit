# HuyNex Agent Kit — agent instructions

Public repo (MIT, Frozen Core v0.4.1). Governance, safety guardrails and token distillation for AI coding agents (Claude Code, Codex, Antigravity, Cursor). Read `README.md` and `ARCHITECTURE.md` first. **Never put private paths, names, credentials or business data in this repo.**

## Hard rule: Frozen Core
Do **not** edit: `scripts/install.py`, `install.sh`, `install.ps1`, `docs/DATA_SAFETY_CONTRACT.md`.
Exception only for a real data-safety defect (P0/P1) or a new agent adapter the core cannot yet support — and then the full test suite must pass. Everything else is extensible content.

## Where things live
- `rules/modules/01..09-*.md` — the 9 modular rules (installer converts them for each client).
- `.agents/skills/<name>/SKILL.md` — skills; adding a skill = adding a folder, no core change.
- `adapters/`, `templates/`, `packs/` — per-client output. `bin/huynex-distill` + `distill/` — token distiller. `lessons/`, `guides/`, `docs/` — reference.
- `scripts/`: `validate.py` (security/secret check), `guardrail.py`, `spec_gate.py`, `update.py`, `ci_multi_agent_smoke.py`.

## Safe checks (same as CI, `.github/workflows/ci.yml`)
```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -p "test_*.py" -v
bin/huynex-distill --benchmark
python3 scripts/install.py --check      # dry run only
```
`python3 scripts/install.py --all` / `--uninstall` **write to the user's real agent config directories** — run only when the user asks.

## Invariants
- Python standard library + POSIX shell + PowerShell only; no third-party dependencies.
- Conservation Gate: any compress/transform step must prove input→output parity and fail closed to raw data.
- Instructions are soft policy; hooks/filters are hard guards — never present a prompt rule as isolation.
- Version lives in `VERSION`; log changes in `CHANGELOG.md`.
