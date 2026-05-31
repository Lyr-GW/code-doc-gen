"""HTML report generation and index builder for code-doc-gen."""

import os
import re
from datetime import datetime
from pathlib import Path
from typing import List


# ── CSS Template ──────────────────────────────────────────────

REPORT_CSS = r"""
:root {
  --bg:        #ffffff;
  --surface:   #f8f9fa;
  --text:      #2c3e50;
  --muted:     #6b7c93;
  --accent:    #2563eb;
  --accent2:   #7c3aed;
  --code-bg:   #f1f5f9;
  --border:    #e2e8f0;
  --bdr-acc:   #93c5fd;
  --hi-bg:     #eff6ff;
  --hi-bdr:    #3b82f6;
  --warn-bg:   #fffbeb;
  --warn-bdr:  #f59e0b;
  --err-bg:    #fef2f2;
  --err-bdr:   #ef4444;
  --green-bg:  #f0fdf4;
  --green-bdr: #22c55e;
  --shadow:    0 1px 3px rgba(0,0,0,.06);
}
* { margin:0; padding:0; box-sizing:border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.75;
  font-size: 15px;
  -webkit-font-smoothing: antialiased;
}
.page-wrapper { display: flex; max-width: 1400px; margin: 0 auto; position: relative; }
.container { flex: 1; max-width: 1060px; margin: 0 auto; padding: 56px 40px; }
h1 { font-size: 30px; font-weight: 800; color: #1e293b; letter-spacing: -0.02em; margin-bottom: 2px; }
h1.sub { font-size: 19px; font-weight: 500; color: var(--muted); margin-bottom: 6px; }
h2 { font-size: 20px; font-weight: 700; color: #1e293b; margin: 50px 0 18px; padding-bottom: 8px; border-bottom: 2px solid var(--accent); }
h3 { font-size: 17px; font-weight: 600; color: #334155; margin: 32px 0 12px; }
h4 { font-size: 15px; font-weight: 600; color: var(--accent); margin: 22px 0 8px; }
p, li { margin-bottom: 8px; }
ul, ol { padding-left: 22px; margin-bottom: 14px; }
li::marker { color: var(--accent); }
.meta { color: var(--muted); font-size: 13px; margin-bottom: 28px; }
pre {
  background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
  padding: 18px 20px; overflow-x: auto; font-size: 13px; line-height: 1.6;
  margin-bottom: 18px; box-shadow: var(--shadow);
}
pre code { font-family: 'SF Mono','JetBrains Mono','Fira Code','Cascadia Code',monospace; font-size: 13px; }
code {
  background: #f1f5f9; padding: 1px 6px; border-radius: 4px;
  font-family: 'SF Mono','JetBrains Mono','Fira Code',monospace;
  font-size: 0.92em; color: #1e293b;
}
pre code { background: none; padding: 0; border-radius: 0; }
.kw  { color: #7c3aed; font-weight:600; }
.fn  { color: #2563eb; }
.str { color: #059669; }
.cmt { color: #94a3b8; font-style:italic; }
.num { color: #d97706; }
.typ { color: #0891b2; }
.attr{ color: #6366f1; }
.deco{ color: #c026d3; }
.code-label {
  display: block; font-size: 11px; color: var(--muted); font-weight: 600;
  text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 4px;
}
.diagram {
  margin: 20px 0 28px; font-family: 'SF Mono','JetBrains Mono','Fira Code',monospace;
  font-size: 12.5px; line-height: 1.55; background: var(--surface);
  border: 1px solid var(--border); border-radius: 10px; padding: 22px 26px;
  overflow-x: auto; box-shadow: var(--shadow);
}
.diagram .box {
  display: inline-block; border: 2px solid var(--accent); border-radius: 6px;
  padding: 8px 14px; margin: 3px 2px; background: #fff; color: #1e293b;
  font-weight: 600; white-space: nowrap;
}
.diagram .box2 { border-color: var(--accent2); }
.diagram .box-ext { border-color: #d97706; background: #fffbeb; }
.diagram .arr  { color: var(--accent); font-weight:700; }
.diagram .lbl  { color: var(--muted); font-size:11px; font-family:inherit; }
.seq { margin: 20px 0 28px; }
.seq .step {
  display: flex; gap: 14px; align-items: flex-start;
  padding: 10px 0; border-bottom: 1px solid var(--border);
}
.seq .nr {
  flex-shrink:0; width:30px; height:30px; border-radius:50%;
  background: var(--accent); color: #fff; font-weight:700; font-size:14px;
  display:flex; align-items:center; justify-content:center;
}
.seq .nr.alt { background: var(--accent2); }
.seq .nr.warn { background: #f59e0b; }
.seq .ct { flex:1; padding-top:3px; }
.seq .ct strong { color: #1e293b; }
.info-box, .warn-box, .err-box, .ok-box {
  border-left: 4px solid; padding: 14px 18px;
  border-radius: 0 6px 6px 0; margin-bottom: 18px; font-size: 14px;
}
.info-box { background: var(--hi-bg);  border-color: var(--hi-bdr); }
.warn-box { background: var(--warn-bg); border-color: var(--warn-bdr); }
.err-box  { background: var(--err-bg);  border-color: var(--err-bdr); }
.ok-box   { background: var(--green-bg);border-color: var(--green-bdr); }
table {
  width: 100%; border-collapse: collapse; margin-bottom: 26px;
  font-size: 13.5px; box-shadow: var(--shadow); border-radius: 8px; overflow: hidden;
}
th {
  background: #f1f5f9; color: #1e293b; text-align: left; padding: 11px 14px;
  font-weight: 700; font-size: 12px; text-transform: uppercase;
  letter-spacing: 0.04em;
}
td { padding: 9px 14px; border-bottom: 1px solid var(--border); vertical-align: top; }
tr:last-child td { border-bottom: none; }
tr:hover td { background: #f8fafc; }
.badge {
  display: inline-block; padding: 2px 9px; border-radius: 10px;
  font-size: 11px; font-weight: 700;
}
.bg-green  { background:#dcfce7; color:#166534; }
.bg-blue   { background:#dbeafe; color:#1e40af; }
.bg-yellow { background:#fef3c7; color:#92400e; }
.bg-purple { background:#ede9fe; color:#5b21b6; }
.sidebar-toc {
  width: 260px; flex-shrink: 0; position: sticky; top: 30px; align-self: flex-start;
  max-height: calc(100vh - 60px); overflow-y: auto;
  padding: 28px 20px 20px; margin-right: 20px;
  border-right: 1px solid var(--border);
}
.sidebar-toc h3 {
  font-size: 12px; font-weight: 700; color: var(--muted);
  text-transform: uppercase; letter-spacing: 0.08em; margin: 0 0 16px;
}
.sidebar-toc a {
  display: block; color: #64748b; text-decoration: none;
  padding: 3px 0 3px 10px; font-size: 13px;
  border-left: 2px solid transparent; transition: color .15s, border-color .15s;
}
.sidebar-toc a:hover { color: var(--accent); }
.sidebar-toc a.active { color: var(--accent); border-left-color: var(--accent); font-weight: 600; }
"""

# ── Default Report Template ──────────────────────────────────

DEFAULT_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
{styles}
</style>
</head>
<body>

<div class="page-wrapper">
<nav class="sidebar-toc" id="sidebar">
<h3>目录</h3>
{toc_links}
</nav>

<div class="container">

<h1>{title}</h1>
<p class="meta">{subtitle}</p>

{content}

<div class="meta" style="margin-top:48px; text-align:center; font-size:12px;">
  Generated by code-doc-gen (Hermes Agent → Cursor Agent)
</div>

</div>
</div>

<script>
(function(){{
  var links = document.querySelectorAll('#sidebar a');
  var sections = [];
  links.forEach(function(a) {{
    var id = a.getAttribute('href').slice(1);
    var el = document.getElementById(id);
    if (el) sections.push({{ el: el, a: a }});
  }});
  function onScroll() {{
    var current = sections[0];
    var scrollY = window.scrollY + 120;
    for (var i = 0; i < sections.length; i++) {{
      if (sections[i].el.offsetTop <= scrollY) current = sections[i];
    }}
    for (var i = 0; i < links.length; i++) links[i].classList.remove('active');
    if (current) current.a.classList.add('active');
  }}
  window.addEventListener('scroll', onScroll, {{ passive: true }});
  onScroll();
}})();
</script>
</body>
</html>
"""


def generate_report_from_spec(spec_content: str) -> str:
    """Generate a complete HTML report from spec content.

    This is a simple wrapper. For production use, call cursor-agent
    with the spec as context to generate the actual content.
    """
    # Extract title
    title_match = re.search(r'^#\s+(.+)$', spec_content, re.MULTILINE)
    title = title_match.group(1) if title_match else "Code Module Analysis"

    # Build basic structure
    sections_html = _parse_spec_to_html(spec_content)

    return DEFAULT_TEMPLATE.format(
        title=title,
        styles=REPORT_CSS,
        subtitle=f"Technical Analysis Report — {datetime.now().strftime('%Y-%m-%d')}",
        toc_links=_build_toc(spec_content),
        content=sections_html,
    )


def _parse_spec_to_html(spec_content: str) -> str:
    """Basic markdown-to-HTML conversion for spec content."""
    html_parts = []
    for line in spec_content.strip().split("\n"):
        line = line.rstrip()
        if line.startswith("### "):
            html_parts.append(f"<h3>{line[4:]}</h3>")
        elif line.startswith("## "):
            html_parts.append(f"<h2>{line[3:]}</h2>")
        elif line.startswith("# "):
            pass  # title handled separately
        elif line.startswith("- "):
            html_parts.append(f"<li>{line[2:]}</li>")
        elif line.strip() == "":
            html_parts.append("")
        else:
            html_parts.append(f"<p>{line}</p>")
    return "\n".join(html_parts)


def _build_toc(spec_content: str) -> str:
    """Build sidebar TOC from spec headings."""
    links = []
    for line in spec_content.split("\n"):
        if line.startswith("## "):
            title = line.strip("# ")
            anchor = title.lower().replace(" ", "-").replace("(", "").replace(")", "")
            links.append(f'<a href="#{anchor}">{title}</a>')
        elif line.startswith("### "):
            title = line.strip("# ")
            anchor = title.lower().replace(" ", "-").replace("(", "").replace(")", "")
            links.append(f'<a href="#{anchor}" style="padding-left:20px;font-size:12px;">{title}</a>')
    return "\n".join(links)


# ── Index Generator ──────────────────────────────────────────

INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{docs_label} — 学习文档索引</title>
<style>
{styles}
</style>
</head>
<body>
<div class="container">

<h1>📚 {docs_label} — 学习文档索引</h1>
<p class="sub" style="font-size:19px;color:var(--muted);margin-bottom:6px;">
统一索引所有技术分析 HTML 文档，方便回顾与交叉查阅</p>
<p class="meta">更新: {date} · 文档均位于 {docs_label}/ 目录</p>

<div class="stats" style="display:flex;gap:20px;margin-bottom:32px;flex-wrap:wrap;">
  <div class="stat-box" style="flex:1;min-width:120px;background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:16px 20px;text-align:center;">
    <div class="stat-num" style="font-size:28px;font-weight:800;color:var(--accent);">{count}</div>
    <div class="stat-label" style="font-size:12px;color:var(--muted);margin-top:2px;">文档总数</div>
  </div>
  <div class="stat-box" style="flex:1;min-width:120px;background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:16px 20px;text-align:center;">
    <div class="stat-num" style="font-size:28px;font-weight:800;color:var(--accent);">{total_kb} KB</div>
    <div class="stat-label" style="font-size:12px;color:var(--muted);margin-top:2px;">总大小</div>
  </div>
</div>

<h2>技术分析文档</h2>

{cards}

<p style="text-align:center;color:var(--muted);font-size:12px;margin-top:48px;padding-top:24px;border-top:1px solid var(--border);">
  Generated by code-doc-gen — AI-powered structured documentation<br>
  Update: <code>codedoc index ./docs</code>
</p>

</div>
</body>
</html>
"""


def generate_index_html(html_files: List[Path], docs_label: str = "docs") -> str:
    """Generate an HTML index page listing all reports in a docs directory."""
    total_bytes = sum(f.stat().st_size for f in html_files)
    total_kb = round(total_bytes / 1024)

    cards = []
    for f in html_files:
        size = f.stat().st_size
        size_str = f"{size / 1024:.0f} KB" if size > 1024 else f"{size} B"
        name = f.stem.replace("_deep_analysis", "").replace("_report", "").replace("_summary_interview", "").replace("_", " ").strip()
        name = name.title() if name else f.stem

        cards.append(f"""<div class="doc-card" style="display:flex;gap:18px;align-items:flex-start;padding:20px 22px;background:var(--surface);border:1px solid var(--border);border-radius:10px;margin-bottom:16px;box-shadow:var(--shadow);">
  <div style="flex-shrink:0;width:44px;height:44px;background:var(--hi-bg);border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:20px;color:var(--accent);">📄</div>
  <div style="flex:1;min-width:0;">
    <a style="font-size:16px;font-weight:700;color:#1e293b;text-decoration:none;" href="{f.name}" target="_blank">{name}</a>
    <div style="color:var(--muted);font-size:12px;margin-top:4px;">{size_str}</div>
  </div>
</div>""")

    return INDEX_TEMPLATE.format(
        docs_label=docs_label,
        styles=REPORT_CSS + """
.container { max-width: 960px; margin: 0 auto; padding: 56px 40px; }
""",
        date=datetime.now().strftime("%Y-%m-%d %H:%M"),
        count=len(html_files),
        total_kb=total_kb,
        cards="\n".join(cards),
    )


def get_docs_stats(docs_dir: Path) -> dict:
    """Get statistics about HTML files in a docs directory."""
    html_files = sorted(docs_dir.glob("*.html"))
    html_files = [f for f in html_files if f.name != "index.html"]

    total_bytes = sum(f.stat().st_size for f in html_files)
    total_lines = 0
    for f in html_files:
        try:
            total_lines += len(f.read_text().split("\n"))
        except Exception:
            pass

    return {
        "count": len(html_files),
        "total_bytes": total_bytes,
        "total_kb": round(total_bytes / 1024),
        "total_lines": total_lines,
        "files": [{"name": f.name, "size": f.stat().st_size} for f in html_files],
    }
