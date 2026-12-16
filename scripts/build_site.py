#!/usr/bin/env python3
"""Build the GitHub Pages site from prompts.json.

Each prompt is published under its id, not its file path, so files in the
repository can move without breaking the public URLs:

    <id>/      page with a copy button
    <id>.md    plain text
"""
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

STYLE = """
body { max-width: 52rem; margin: 2rem auto; padding: 0 1rem;
       font: 16px/1.6 system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; color: #222; }
a { color: #0b62c4; }
.item { border: 1px solid #ddd; border-radius: 8px; padding: .8rem 1rem; margin: 1rem 0; }
.item h2 { margin: 0 0 .3rem; font-size: 1.15rem; }
.item p { margin: .2rem 0; }
pre { white-space: pre-wrap; word-break: break-word; background: #f6f8fa;
      border: 1px solid #ddd; border-radius: 8px; padding: 1rem; }
button { font-size: 1rem; padding: .5rem 1.2rem; cursor: pointer; }
footer { margin-top: 2rem; color: #888; font-size: .85rem; }
"""

COPY_JS = """
const btn = document.getElementById('copy');
btn.addEventListener('click', async () => {
  const text = document.getElementById('prompt').textContent;
  try {
    await navigator.clipboard.writeText(text);
    btn.textContent = '已复制';
  } catch (e) {
    const range = document.createRange();
    range.selectNodeContents(document.getElementById('prompt'));
    const sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
    btn.textContent = '已选中，请按 Ctrl+C 复制';
  }
  setTimeout(() => { btn.textContent = '复制全文'; }, 3000);
});
"""


def load_prompts():
    data = json.loads((ROOT / "prompts.json").read_text(encoding="utf-8"))
    prompts = data.get("prompts", [])
    errors, seen = [], set()
    for p in prompts:
        pid = p.get("id", "")
        for key in ("id", "title", "description", "file"):
            if not p.get(key):
                errors.append(f"{pid or p}: missing {key}")
        if not ID_RE.match(pid):
            errors.append(f"bad id {pid!r}: use lowercase letters, digits and hyphens")
        if pid in seen:
            errors.append(f"duplicate id {pid!r}")
        seen.add(pid)
        path = (ROOT / p.get("file", "")).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            errors.append(f"{pid}: file not found: {p.get('file')}")
    if errors:
        sys.exit("prompts.json is invalid:\n  " + "\n  ".join(errors))
    return prompts


def footer():
    sha, repo = os.environ.get("GITHUB_SHA"), os.environ.get("GITHUB_REPOSITORY")
    if sha and repo:
        return f'<footer>版本 <a href="https://github.com/{repo}/commit/{sha}">{sha[:7]}</a></footer>'
    return "<footer>本地预览</footer>"


def page(title, body, script=""):
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{STYLE}</style>
</head>
<body>
{body}
{footer()}
{f"<script>{script}</script>" if script else ""}
</body>
</html>
"""


def main():
    prompts = load_prompts()
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()

    items, index = [], []
    for p in prompts:
        pid, title, desc = p["id"], p["title"], p["description"]
        text = (ROOT / p["file"]).read_text(encoding="utf-8")

        (OUT / f"{pid}.md").write_text(text, encoding="utf-8")
        (OUT / pid).mkdir()
        body = (
            f'<p><a href="../">← 全部提示词</a></p>\n'
            f"<h1>{html.escape(title)}</h1>\n"
            f"<p>{html.escape(desc)}</p>\n"
            f'<p><button id="copy">复制全文</button> · <a href="../{pid}.md">纯文本</a></p>\n'
            f'<pre id="prompt">{html.escape(text)}</pre>'
        )
        (OUT / pid / "index.html").write_text(page(title, body, COPY_JS), encoding="utf-8")

        items.append(
            f'<div class="item"><h2><a href="{pid}/">{html.escape(title)}</a></h2>'
            f"<p>{html.escape(desc)}</p>"
            f'<p><a href="{pid}/">查看并复制</a> · <a href="{pid}.md">纯文本</a></p></div>'
        )
        index.append({"id": pid, "title": title, "description": desc,
                      "page": f"{pid}/", "text": f"{pid}.md"})

    body = "<h1>提示词</h1>\n<p>打开一个提示词，点“复制全文”，粘贴给你的 AI 助手。</p>\n" + "\n".join(items)
    (OUT / "index.html").write_text(page("提示词", body), encoding="utf-8")
    (OUT / "prompts.json").write_text(
        json.dumps({"prompts": index}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"built {len(prompts)} prompt(s) into {OUT}")


if __name__ == "__main__":
    main()
