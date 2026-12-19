# TOP1% Builder Mind — Product-Builder Skills for AI Agents

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skills spec](https://img.shields.io/badge/Agent%20Skills-spec%20valid-3b82f6)](https://agentskills.io/specification)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)](https://code.claude.com/docs/en/plugins)

> Don't teach AI to write code faster. Teach it to **make product decisions like the top 1% of builders** — and to learn from real outcomes.

*[Đọc bản tiếng Việt đầy đủ](README.md)*

This repo packages a product-builder operating system for AI coding agents:

- **10 portable Agent Skills** (`skills/<name>/SKILL.md`) following the [Agent Skills specification](https://agentskills.io/specification).
- An always-on **`AGENTS.md`** playbook that works with Claude Code, Codex, Cursor, Copilot coding agent, OpenCode and other agents that read `AGENTS.md`.
- `mindset/`, `templates/`, and `memory/` for durable decision records.
- An eval rubric + before/after experiment (`evals/`, `scripts/`) and a generated dashboard (`report.html`).

Note: the skill bodies and mindset documents are written in Vietnamese.

## Install

**Claude Code plugin** (available in every project):

```text
/plugin install top1-builder-mind --marketplace MDC15/top1-builder-mind
```

**Any agent, per project** (copies `AGENTS.md`, `mindset/`, `templates/`, `memory/`, and skills into `.agents/skills` + `.claude/skills`):

```bash
curl -fsSL https://raw.githubusercontent.com/MDC15/top1-builder-mind/main/install.sh | bash -s -- .
```

**Skills only** via the `skills` CLI:

```bash
npx skills add MDC15/top1-builder-mind --all
```

**New project scaffold**:

```bash
git clone https://github.com/MDC15/top1-builder-mind.git
python3 top1-builder-mind/scripts/init.py "my product idea" --out my-product
```

Then ask your agent: *"Đọc AGENTS.md, chạy discover-problem cho ý tưởng của tôi."*

## The 10 skills

`discover-problem` · `working-backwards` · `scope-cutting` · `taste-review` · `ship-fast` · `engineering-excellence` · `growth-loop` · `pricing` · `council-review` · `self-evolve`

## Eval snapshot

On the same brief (*"Build a product like https://gpui.rs/"*), a rubric-scored simulated run went from **38/100** without skills to **85/100** with Builder Mind (+47.5).

> Honest caveat: these are rubric scores over simulated behavior descriptions, not an independent LLM-judge benchmark. See [`evals/rubric.md`](evals/rubric.md) and [`report.html`](report.html).

## Validate & tools

```bash
python3 scripts/score.py evals/cases/gpui-after.json
python3 scripts/evolve.py memory/decisions.jsonl
python3 scripts/visualize.py          # regenerates report.html
python3 scripts/validate.py --strict  # Agent Skills + Claude Code plugin checks
```

## Links

- [Full Vietnamese README](README.md)
- [Contributing](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)
- [MIT License](LICENSE)
