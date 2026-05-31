# code-doc-gen 🔍📄

**AI-powered structured HTML documentation for any codebase module.**

Read a module → understand architecture → generate beautiful, self-contained HTML reports with application background, design logic, implementation details, and competitive analysis. Built for developer learning and team knowledge sharing.

## Features

- **4-Pillar Analysis** — Every report covers: 应用背景 (why), 设计逻辑 (how designed), 实现细节 (how implemented), 竞品分析 (alternatives)
- **Visual by Default** — ASCII architecture diagrams, sequence flows, comparison tables, color-coded syntax highlighting
- **Self-Contained HTML** — All CSS inline, zero dependencies, opens directly in any browser
- **Unified Index** — Auto-managed `docs/index.html` with stats and tag-based navigation
- **Plugin Architecture** — Bring your own LLM (cursor-agent, Claude Code, Codex CLI) or use the built-in templates
- **Hermes Agent Integration** — Ships with a ready-to-use skill for Hermes Agent users

## Quick Start

```bash
# Install
pip install code-doc-gen

# Or run directly
python -m codedoc --help
```

### Generate Docs for a Module

```bash
# Generate analysis spec
codedoc init ./my-project motor/coordinator/scheduler/policy/kv_cache_affinity

# Generate HTML report (uses cursor-agent by default)
codedoc generate ./my-project docs/_analysis_spec.md

# Build/update index page
codedoc index ./my-project/docs
```

### One-Shot with AI

```bash
# Full pipeline with cursor-agent
codedoc run ./my-project \
  --module motor/coordinator/scheduler/policy/kv_cache_affinity \
  --ai cursor-agent \
  --model composer-2.5-fast
```

## Output Structure

```
<project>/
  docs/
    index.html                    ← Unified index (auto-updated)
    <module>_deep_analysis.html   ← Generated report
    _analysis_spec.md             ← Analysis spec (auto-cleaned)
```

## Report Sections

| # | Section | Description |
|---|---------|-------------|
| 1 | **应用背景** | Business/tech problem context, architecture background |
| 2 | **系统架构与设计逻辑** | Component diagram, data flow, design decisions & tradeoffs |
| 3 | **核心实现细节** | Code walkthrough with annotated snippets, data structures |
| 4 | **Mooncake / Integration** | External dependency integration analysis |
| 5 | **部署配置** | Deployment templates, config chain, ports |
| 6 | **测试策略** | Unit test coverage matrix, E2E scenario analysis |
| 7 | **竞品分析** | Comparison with vLLM, TGI, SGLang, etc. |
| 8 | **代码设计洞察** | Design patterns, singleton, error handling, configuration |

## Usage with Hermes Agent

The `skill/SKILL.md` file in this repo is a ready-to-use Hermes Agent skill. Load it in Hermes:

```bash
# In a Hermes session
hermes skill install https://github.com/Lyr-GW/code-doc-gen
```

Then simply say:

> "学习这个项目的 kv_cache_affinity 模块，生成 HTML 文档"

Hermes will automatically follow the full workflow.

## Templates

Customize the HTML output by providing your own templates:

```bash
codedoc init --template ./my-template.html ./project module/path
```

The template uses Jinja2 with these variables: `title`, `content`, `sections`, `generated_at`, `footer_text`.

## CLI Reference

```
Usage: codedoc [OPTIONS] COMMAND [ARGS]...

Commands:
  init      Generate analysis spec scaffold for a module
  generate  Generate HTML report from spec
  index     Build/update docs/index.html
  run       Full pipeline (init → generate → index)
  template  Manage HTML templates

Options:
  --help  Show this message and exit.
```

## How It Works

```
User Request
    │
    ▼
┌─────────────┐     ┌───────────────────┐
│  code-doc   │────▶│ Read Codebase     │
│  (CLI)      │     │ (scan + read src) │
└─────────────┘     └─────────┬─────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │ Write Spec        │
                    │ (_analysis_spec.md)│
                    └─────────┬─────────┘
                              │
                              ▼
                    ┌───────────────────┐     ┌────────────────┐
                    │ AI Generation     │────▶│ cursor-agent   │
                    │ (pluggable)       │     │ Claude Code    │
                    └─────────┬─────────┘     │ Codex CLI      │
                              │               │ Any LLM API    │
                              ▼               └────────────────┘
                    ┌───────────────────┐
                    │ Self-Contained    │
                    │ HTML Report       │
                    └─────────┬─────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │ Update Index      │
                    │ (docs/index.html)  │
                    └───────────────────┘
```

## License

MIT License — see [LICENSE](LICENSE).

## Related Projects

- [Hermes Agent](https://hermes-agent.nousresearch.com) — The AI agent that inspired this workflow
- [Cursor Agent](https://cursor.com) — AI coding agent used for document generation
