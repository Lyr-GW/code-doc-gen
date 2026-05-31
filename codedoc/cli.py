"""CLI interface for code-doc-gen.

Commands:
  init      Generate analysis spec scaffold for a module
  generate  Generate HTML report from spec
  index     Build/update docs/index.html
  run       Full pipeline (init → generate → index)
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime

import click

from codedoc.generator import (
    generate_report_from_spec,
    generate_index_html,
    get_docs_stats,
    DEFAULT_TEMPLATE,
)


@click.group()
@click.version_option(version="0.1.0", prog_name="codedoc")
def cli():
    """code-doc-gen: Generate beautiful HTML docs for code modules.

    Read → Analyze → HTML report → Index.
    """
    pass


@cli.command()
@click.argument("project", type=click.Path(exists=True, file_okay=False))
@click.argument("module_path", type=str)
@click.option("--output", "-o", default=None, help="Output spec path (default: docs/_analysis_spec.md)")
def init(project, module_path, output):
    """Generate analysis spec scaffold for a module.

    PROJECT is the path to the project root.
    MODULE_PATH is the Python module path (e.g. motor/coordinator/scheduler/policy/kv_cache_affinity).
    """
    project_dir = Path(project).resolve()
    docs_dir = project_dir / "docs"
    docs_dir.mkdir(exist_ok=True)

    spec_path = Path(output) if output else docs_dir / "_analysis_spec.md"

    # Find relevant files
    module_name = module_path.rstrip("/").split("/")[-1]
    mod_file = project_dir / module_path
    if mod_file.is_dir():
        mod_file = mod_file / "__init__.py"
        if not mod_file.exists():
            mod_file = mod_file.with_suffix(".py")

    click.echo(f"Scanning module: {module_path}")
    click.echo(f"Module file: {mod_file}")

    # List nearby files for context
    parent = mod_file.parent if mod_file.exists() else project_dir / module_path
    related = sorted(parent.rglob("*.py")) if parent.is_dir() else []

    # Check for tests
    test_parent = project_dir / "tests"
    test_files = []
    if test_parent.exists():
        rel_parent_str = str(parent.relative_to(project_dir))
        test_files = [
            t for t in test_parent.rglob("*.py")
            if rel_parent_str.replace("/", "_") in str(t)
            or module_name in t.name
        ]

    # Generate spec scaffold
    spec_content = f"""# {module_name} — 分析规格

> 自动生成: {datetime.now().strftime('%Y-%m-%d %H:%M')}
> 阅读以下源文件后，用 cursor-agent 生成 HTML 报告

## 分析范围

### 核心源文件
{chr(10).join(f'- {project_dir.name}/{f.relative_to(project_dir)}' for f in [mod_file] if f.exists())}

### 相关文件
{chr(10).join(f'- {project_dir.name}/{f.relative_to(project_dir)}' for f in related[:10])}

### 测试文件
{chr(10).join(f'- {project_dir.name}/{f.relative_to(project_dir)}' for f in test_files[:10])}

## 报告要求 (4 支柱)

### 1. 应用背景
- 解决什么业务/技术问题？
- 在整体架构中的定位
- 核心痛点与优化目标

### 2. 设计逻辑
- 架构图 (ASCII 组件图)
- 数据流时序图
- 设计决策与权衡 (至少 3 项)
- 容错与降级机制

### 3. 实现细节
- 核心类/函数逐行解释
- 关键字段表
- 代码段展示 (line-table 格式)
- 错误处理分析

### 4. 竞品分析
- 与同类实现对比 (vLLM / TGI / SGLang 等)
- 与项目内其他方案对比
- 优劣对比表

## 可视化要求
- 每个子节至少一个 ASCII 图或表格
- 彩色提示框标注设计权衡
- Python 语法高亮

## 输出
- 文件: docs/{module_name}_deep_analysis.html
- 自包含 HTML (CSS 内联)
- 侧边目录导航
"""
    spec_path.write_text(spec_content)
    click.echo(f"Spec created: {spec_path}")
    click.echo(f"\nNext: edit {spec_path.name} with specific analysis requirements,")
    click.echo(f"then run: codedoc generate {project} {spec_path}")


@cli.command()
@click.argument("project", type=click.Path(exists=True, file_okay=False))
@click.argument("spec", type=click.Path(exists=True, dir_okay=False))
@click.option("--ai", default="cursor-agent", help="AI tool to use (cursor-agent, claude-code, codex)")
@click.option("--model", default="composer-2.5-fast", help="Model for the AI tool")
@click.option("--output", "-o", default=None, help="Output HTML path")
def generate(project, spec, ai, model, output):
    """Generate HTML report from an analysis spec.

    Delegates to an AI agent (cursor-agent by default).
    """
    project_dir = Path(project).resolve()
    spec_path = Path(spec).resolve()
    docs_dir = project_dir / "docs"

    # Determine output path
    if output:
        output_path = Path(output)
    else:
        module_name = spec_path.stem.replace("_analysis_spec", "").replace("_spec", "").strip("_")
        if not module_name:
            module_name = "report"
        output_path = docs_dir / f"{module_name}_deep_analysis.html"

    click.echo(f"Project: {project_dir}")
    click.echo(f"Spec:    {spec_path}")
    click.echo(f"Output:  {output_path}")
    click.echo(f"AI:      {ai} ({model})")
    click.echo("")

    if ai == "cursor-agent":
        prompt = (
            f"请根据规格文件 {spec_path} 的要求生成 HTML 分析报告到 {output_path}。"
            f"先阅读 _analysis_spec.md 了解所有要求, "
            f"然后依次阅读所有在分析范围中列出的源文件。"
            f"生成符合规格的分析报告 HTML。"
        )
        cmd = [
            "cursor-agent",
            "--print", "--yolo",
            "--model", model,
            "--workspace", str(project_dir),
            prompt,
        ]
        click.echo(f"Running: {' '.join(cmd)}")
        click.echo("This may take 1-3 minutes...")

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600,
            )
            if result.returncode == 0:
                click.echo(f"\n✅ Report generated: {output_path}")
                if result.stdout:
                    click.echo(result.stdout[:2000])
            else:
                click.echo(f"\n❌ AI agent failed (exit={result.returncode})")
                if result.stderr:
                    click.echo(f"Error: {result.stderr[:1000]}")
        except subprocess.TimeoutExpired:
            click.echo("\n❌ Timeout after 600s. The AI agent is still running.")
        except FileNotFoundError:
            click.echo("\n❌ 'cursor-agent' not found. Install it or use a different --ai tool.")
    else:
        click.echo(f"AI tool '{ai}' support coming soon. Currently only 'cursor-agent' is supported.")
        sys.exit(1)


@cli.command()
@click.argument("docs_dir", type=click.Path(exists=True, file_okay=False))
@click.option("--output", "-o", default="index.html", help="Output filename (default: index.html)")
def index(docs_dir, output):
    """Build or update docs/index.html with a unified index of all HTML reports."""
    docs_path = Path(docs_dir).resolve()
    output_path = docs_path / output

    html_files = sorted(docs_path.glob("*.html"))
    html_files = [f for f in html_files if f.name != output]

    if not html_files:
        click.echo("No HTML files found in docs/")
        return

    click.echo(f"Found {len(html_files)} HTML files")
    for f in html_files:
        stats = f.stat()
        click.echo(f"  {f.name} ({stats.st_size / 1024:.0f} KB)")

    content = generate_index_html(html_files, docs_path.name)
    output_path.write_text(content)
    click.echo(f"\n✅ Index updated: {output_path}")


@cli.command()
@click.argument("project", type=click.Path(exists=True, file_okay=False))
@click.argument("module_path", type=str)
@click.option("--ai", default="cursor-agent", help="AI tool")
@click.option("--model", default="composer-2.5-fast", help="Model")
@click.option("--output", "-o", default=None, help="Output HTML path")
def run(project, module_path, ai, model, output):
    """Full pipeline: init → generate → index."""
    project_dir = Path(project).resolve()
    docs_dir = project_dir / "docs"

    # Step 1: Init
    click.echo("━━━ Step 1/3: Init — generating spec scaffold ━━━")
    init.callback(project, module_path, str(docs_dir / "_analysis_spec.md"))

    spec_path = docs_dir / "_analysis_spec.md"
    if not spec_path.exists():
        click.echo("❌ Spec not created, aborting")
        return

    # Step 2: Generate
    click.echo("\n━━━ Step 2/3: Generate — AI-powered HTML report ━━━")
    generate.callback(project, str(spec_path), ai, model, output)

    # Step 3: Index
    click.echo("\n━━━ Step 3/3: Index — updating docs index ━━━")
    index.callback(str(docs_dir), "index.html")

    click.echo("\n━━━ ✅ Done ━━━")
    click.echo(f"Report: {docs_dir}/<module>_deep_analysis.html")
    click.echo(f"Index:  {docs_dir}/index.html")
