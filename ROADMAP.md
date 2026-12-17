# Roadmap

Planned evolution for **HuyNex Agent Kit** (current Frozen Core: `v0.4.1`, MIT).

## Completed (v0.4.x)
- OS-level kernel file locking (`fcntl.flock` / `msvcrt.locking`) with permanent lockfile inode stability and symlink isolation (`docs/DATA_SAFETY_CONTRACT.md`).
- Modular cross-client rule sync, deterministic guardrails (`scripts/guardrail.py`, `scripts/spec_gate.py`), and `huynex-distill` token distiller.
- Adversarial subprocess concurrency tests, `scripts/validate.py`, and multi-agent CI smoke tests.

## Next
- [ ] Expand `huynex-distill` output parsers while preserving strict Conservation Gate parity (`bin/huynex-distill --benchmark`).
- [ ] Maintain zero-dependency Python stdlib compatibility across POSIX and Windows adapters (`scripts/ci_multi_agent_smoke.py`).
- [ ] Keep `scripts/validate.py` passing with zero private paths, tokens, or PII across all releases.
