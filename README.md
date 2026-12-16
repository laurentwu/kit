# 提示词

我的提示词合集。打开网页，点“复制全文”，粘贴给你的 AI 助手就能用。

## 固定地址

**网站：https://laurentwu.github.io/prompts/**

| 提示词 | 网页（可一键复制） | 纯文本 |
| --- | --- | --- |
| 帮我搭一套自动备份 | https://laurentwu.github.io/prompts/auto-backup/ | https://laurentwu.github.io/prompts/auto-backup.md |

仓库里的文件位置随时可能调整。分享时请用上面的网站地址，不要用 GitHub 上的文件链接。

## 维护

- 提示词正文放在 `prompts/` 下，子目录和文件名可以随时调整。
- `prompts.json` 登记每个提示词：
  - `id` 决定网址（`/<id>/` 和 `/<id>.md`），发布后不要再改；
  - `file` 是文件现在的位置，移动或改名后只改这里；
  - `title`、`description` 显示在网站上。
- 推送到 `main` 后，GitHub Actions 会自动重新发布网站。`prompts.json` 写错（文件找不到、`id` 重复）时发布会失败，线上仍是上一版。
- 本地预览：`python3 scripts/build_site.py && python3 -m http.server -d _site`
