# kit

我视频里开源的提示词和其他资料。提示词可以直接把链接发给 AI 助手，或者打开后复制全文粘贴给它。

## 固定地址

**网站：https://laurentwu.github.io/kit/**

| 内容 | 地址 |
| --- | --- |
| 帮我搭一套自动备份 | https://laurentwu.github.io/kit/prompts/auto-backup.md |

仓库里的文件位置随时可能调整。分享时请用上面的网站地址，不要用 GitHub 上的文件链接。

## 维护

- 文件放在仓库里哪个目录都行，随时可以调整。
- `site.json` 登记要发布的内容：
  - `sections`：网址里的分类和它的中文名，例如 `"prompts": "提示词"`；
  - `items` 里每一项：
    - `url` 决定网址 `/kit/<url>`，格式是“分类/名字.扩展名”，例如 `prompts/auto-backup.md`，发布后不要再改；
    - `file` 是文件现在的位置，移动或改名后只改这里；
    - `title`、`description` 显示在网站上。
- 每一项都原样发布成那个网址上的文件，不加任何网页样式；首页和分类页列出所有内容。
- 推送到 `main` 后，GitHub Actions 会自动重新发布网站。`site.json` 写错（文件找不到、网址重复、分类没登记）时发布会失败，线上仍是上一版。
- 本地预览：`python3 scripts/build_site.py && python3 -m http.server -d _site`
