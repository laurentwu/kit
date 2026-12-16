#!/usr/bin/env python3
"""Build the GitHub Pages site from site.json.

Every item is published at the URL written in site.json, not at its file
path, so files in the repository can move without breaking public links:

    <url>/          page (text files get a copy button)
    <url><suffix>   the file itself, e.g. prompts/auto-backup.md
    <section>/      list of the section's items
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
SEGMENT = r"[a-z0-9]+(?:-[a-z0-9]+)*"
URL_RE = re.compile(rf"^{SEGMENT}(?:/{SEGMENT})+$")
TEXT_SUFFIXES = {".md", ".txt"}

STYLE = """
body { max-width: 52rem; margin: 2rem auto; padding: 0 1rem;
       font: 16px/1.6 system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; color: #222; }
a { color: #0b62c4; }
.item { border: 1px solid #ddd; border-radius: 8px; padding: .8rem 1rem; margin: 1rem 0; }
.item h3 { margin: 0 0 .3rem; font-size: 1.1rem; }
.item p { margin: .2rem 0; }
pre { white-space: pre-wrap; word-break: break-word; background: #f6f8fa;
      border: 1px solid #ddd; border-radius: 8px; padding: 1rem; }
button { font-size: 1rem; padding: .5rem 1.2rem; cursor: pointer; }
footer { margin-top: 2rem; color: #888; font-size: .85rem; }
"""

COPY_JS = """
const btn = document.getElementById('copy');
btn.addEventListener('click', async () => {
  const box = document.getElementById('content');
  try {
    await navigator.clipboard.writeText(box.textContent);
    btn.textContent = '已复制';
  } catch (e) {
    const range = document.createRange();
    range.selectNodeContents(box);
    const sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
    btn.textContent = '已选中，请按 Ctrl+C 复制';
  }
  setTimeout(() => { btn.textContent = '复制全文'; }, 3000);
});
"""


def load_site():
    data = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    sections, items = data.get("sections", {}), data.get("items", [])
    errors, seen = [], set()
    for it in items:
        url = it.get("url", "")
        for key in ("url", "title", "description", "file"):
            if not it.get(key):
                errors.append(f"{url or it}: missing {key}")
        if not URL_RE.match(url):
            errors.append(f"bad url {url!r}: use <section>/<name>, lowercase letters, digits and hyphens")
        elif url.split("/")[0] not in sections:
            errors.append(f"{url}: section {url.split('/')[0]!r} is not listed in sections")
        if url in seen:
            errors.append(f"duplicate url {url!r}")
        seen.add(url)
        path = (ROOT / it.get("file", "")).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            errors.append(f"{url}: file not found: {it.get('file')}")
    if errors:
        sys.exit("site.json is invalid:\n  " + "\n  ".join(errors))
    return sections, items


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


def write(rel, text):
    path = OUT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def card(it, prefix):
    raw = it["url"] + Path(it["file"]).suffix
    return (f'<div class="item"><h3><a href="{prefix}{it["url"]}/">{html.escape(it["title"])}</a></h3>'
            f'<p>{html.escape(it["description"])}</p>'
            f'<p><a href="{prefix}{it["url"]}/">打开</a> · <a href="{prefix}{raw}">原文件</a></p></div>')


def main():
    sections, items = load_site()
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()

    index = []
    for it in items:
        url, src = it["url"], ROOT / it["file"]
        raw = url + src.suffix
        up = "../" * len(url.split("/"))
        (OUT / raw).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, OUT / raw)

        name = raw.rsplit("/", 1)[-1]
        head = (f'<p><a href="{up}">全部</a> / <a href="{up}{url.split("/")[0]}/">'
                f'{html.escape(sections[url.split("/")[0]])}</a></p>\n'
                f'<h1>{html.escape(it["title"])}</h1>\n<p>{html.escape(it["description"])}</p>\n')
        if src.suffix in TEXT_SUFFIXES:
            body = (head + f'<p><button id="copy">复制全文</button> · <a href="../{name}">原文件</a></p>\n'
                    f'<pre id="content">{html.escape(src.read_text(encoding="utf-8"))}</pre>')
            write(f"{url}/index.html", page(it["title"], body, COPY_JS))
        else:
            body = head + f'<p><a href="../{name}" download>下载 {html.escape(name)}</a></p>'
            write(f"{url}/index.html", page(it["title"], body))
        index.append({"url": f"{url}/", "file": raw, "title": it["title"], "description": it["description"]})

    home = ["<h1>kit</h1>\n<p>我视频里开源的提示词和其他资料。</p>"]
    for sec, label in sections.items():
        mine = [it for it in items if it["url"].split("/")[0] == sec]
        if not mine:
            continue
        home.append(f'<h2><a href="{sec}/">{html.escape(label)}</a></h2>')
        home += [card(it, "") for it in mine]
        write(f"{sec}/index.html", page(label, f'<p><a href="../">全部</a></p>\n<h1>{html.escape(label)}</h1>\n'
                                         + "\n".join(card(it, "../") for it in mine)))
    write("index.html", page("kit", "\n".join(home)))
    write("site.json", json.dumps({"items": index}, ensure_ascii=False, indent=2) + "\n")
    print(f"built {len(items)} item(s) into {OUT}")


if __name__ == "__main__":
    main()
