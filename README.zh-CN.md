![banner](docs/images/banner.png)

[한국어](README.md) · [English](README.en.md) · [中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

# sessiontracker

一次安装，覆盖所有编码代理。每 30 分钟扫描 **Hermes、Codex、Claude Code、OpenClaw** 的会话，写入**每月一个 Markdown 文件**：标题、首条消息摘要、活动时间，以及可直接复制的**恢复命令**。

```powershell
iwr https://raw.githubusercontent.com/sovit79/session-tracker/main/install.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/sovit79/session-tracker/main/install.sh | bash
```

## 命令

| 命令 | 作用 |
|---|---|
| `sessiontracker` | 列出可看的月份和会话数 |
| `sessiontracker 2026-12` | 直接输出该月日志 |
| `sessiontracker view 2026-12 --agent hermes` | 按代理过滤 |
| `sessiontracker search 关键词` | 搜索标题/内容/id |
| `sessiontracker sync` / `status` | 手动同步 / 查看调度状态 |
| `sessiontracker install` / `uninstall` | 注册 / 移除 30 分钟任务 |

## 支持

| 代理 | 存储位置 | 恢复命令 | 本机验证 |
|---|---|---|---|
| Hermes | `%LOCALAPPDATA%\hermes\state.db` | `hermes --resume <id>` | 76 会话 ✓ |
| Codex | `~/.codex/sessions/**/*.jsonl(.zst)` | `codex resume <id>` | 53 ✓ |
| Claude Code | `~/.claude/projects/*/*.jsonl` | `claude --resume <id>`（先 cd） | 11 ✓ |
| Gemini / pi / Continue / jcode / OpenClaw / Roo / Cline / Kilo / Amazon Q / Qwen / iFlow | 各自存储目录 | 见 README.en 表 | 21/4/1 ✓ / Roo 8 ✓ / 未装若干 |

数据在**桌面** `Desktop\session-tracker\<agent>\YYYY-MM.md`；符合 `~/.<name>/sessions` 约定的新代理**自动被发现**。

跨月会话保留在开始月份文件中，最近活动时间每次同步更新；新月份自动生成新文件。

## 注意

1. 月文件每次同步整体重写 — 不要手写备注在里面。
2. Hermes 的 state.db 是活动 WAL 数据库，只读打开。
3. Codex rollout 是 zstd 压缩的，标题/摘要改从 `history.jsonl` 读取。

MIT。仓库不含任何密钥；会话内容只存在于你的用户目录。AI 代理安装请遵守 [AI-INSTALL.md](AI-INSTALL.md)。

姊妹项目：[ditto-winv](https://github.com/sovit79/ditto-winv) · [gridtile](https://github.com/sovit79/gridtile)
