# Changelog

## v1.0.0 — 2026-12-19

First public release.

- 10 Agent Skills under `skills/<name>/SKILL.md`, validated against the
  [Agent Skills specification](https://agentskills.io/specification) and
  `skills-ref validate`.
- Claude Code plugin + marketplace manifests (`.claude-plugin/plugin.json`,
  `.claude-plugin/marketplace.json`) and a `SessionStart` hook that loads
  `AGENTS.md` in plugin mode.
- `AGENTS.md` always-on playbook, `mindset/` (12 principles, council,
  decision engine, anti-patterns), `templates/`, `memory/`.
- Evals rubric (7 dimensions, 100 points), 4 cases including the
  before/after `gpui.rs` experiment (38 → 85), `scripts/score.py`,
  `scripts/evolve.py`, `scripts/visualize.py` → `report.html`.
- Installers: `install.sh` (local clone or `curl | bash`), `scripts/init.py`,
  `npx skills add`, Claude Code marketplace install.
- `scripts/validate.py` + CI workflow + GitHub Pages landing page.
