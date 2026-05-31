# code-doc-generator 📄

**Hermes Agent skill: Generate structured HTML documentation for any codebase module.**

A ready-to-use [Hermes Agent](https://hermes-agent.nousresearch.com) skill that produces beautiful, self-contained HTML reports with architecture diagrams, design decisions, implementation walkthroughs, and competitive analysis.

## Quick Start

```bash
# Install the skill in Hermes Agent
hermes skill install https://github.com/Lyr-GW/code-doc-gen

# Or manually copy skill/SKILL.md to ~/.hermes/skills/
```

Then in any Hermes session, say:

> "帮我学习这个项目的 kv_cache_affinity 模块，生成 HTML 文档"

Hermes will auto-load the skill and run the full workflow.

## What It Produces

```
<project>/
  docs/
    index.html                   ← Unified index page
    <module>_deep_analysis.html  ← Full analysis report
```

Each report is a self-contained HTML file (all CSS inline) with:

| Section | What It Covers |
|---------|---------------|
| **应用背景** | Business/tech problem, architecture context, KPIs |
| **设计逻辑** | Component diagrams, data flow, design tradeoffs |
| **实现细节** | Code walkthrough, key data structures, error handling |
| **竞品分析** | Comparison with vLLM, TGI, SGLang, and internal alternatives |

Reports include ASCII diagrams, color-coded code blocks, comparison tables, and a sidebar table of contents.

## Example

| Module | Generated Report |
|--------|-----------------|
| `kv_cache_affinity` | `docs/kv_cache_affinity_deep_analysis.html` (8 chapters, 779 lines, 43 KB) |

## Skill Details

- **AI Model**: cursor-agent with `composer-2.5-fast` (fast, cost-effective)
- **Design**: All CSS inline, zero external dependencies
- **Index**: Auto-maintained `docs/index.html` with file stats
- **Language**: Chinese (adjustable in spec)

## Workflow

```
User Request → Read Codebase → Write Spec → cursor-agent → HTML Report → Update Index
```

## Contents

- `skill/SKILL.md` — The Hermes Agent skill file
- `examples/` — Sample output HTML

## License

MIT
