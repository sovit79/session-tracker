![banner](docs/images/banner.png)

[한국어](README.md) · [English](README.en.md) · [中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

# sessiontracker

1回のインストールで全コーディングエージェント対応。**Hermes / Codex / Claude Code / OpenClaw** のセッションを30分ごとにスキャンし、**月ごと1つのMarkdownファイル**にまとめる。各エントリにはタイトル・最初のメッセージ要約・活動時間・そのまま貼り付けられる**再開コマンド**が入る。

```powershell
iwr https://raw.githubusercontent.com/sovit79/session-tracker/main/install.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/sovit79/session-tracker/main/install.sh | bash
```

## コマンド

| コマンド | 内容 |
|---|---|
| `sessiontracker` | 閲覧可能な月とセッション数の一覧 |
| `sessiontracker 2026-12` | その月のログをそのまま出力 |
| `sessiontracker view 2026-12 --agent hermes` | エージェント別フィルタ |
| `sessiontracker search <語>` | タイトル・内容・ID検索 |
| `sessiontracker sync` / `status` | 手動同期 / スケジュール状態 |
| `sessiontracker install` / `uninstall` | 30分ジョブの登録 / 削除 |

## 対応

| エージェント | 保存場所 | 再開コマンド | 実機検証 |
|---|---|---|---|
| Hermes | `%LOCALAPPDATA%\hermes\state.db` | `hermes --resume <id>` | 76件 ✓ |
| Codex | `~/.codex/sessions/**/*.jsonl(.zst)` | `codex resume <id>` | 53件 ✓ |
| Claude Code | `~/.claude/projects/*/*.jsonl` | `claude --resume <id>`（cd 要） | 11件 ✓ |
| Gemini / pi / Continue / jcode / OpenClaw / Roo / Cline / Kilo / Amazon Q / Qwen / iFlow | 各保存場所 | README.en 参照 | 21/4/1件 ✓ / Roo 8件 ✓ / 未導入あり |

データはデスクトップの `Desktop\session-tracker\<agent>\YYYY-MM.md`（OneDrive 移動も自動認識）。`~/.<name>/sessions` 規約の新生エージェントはコード不要で自動検出。

月をまたぐセッションは開始月のファイルに残り、最終活動時刻が同期ごとに更新される。新しい月は自動で新ファイル。

注意: 月ファイルは毎回全面再生成（手書きメモは消える）。Hermes のDBは read-only で開く。AIエージェントは [AI-INSTALL.md](AI-INSTALL.md) の往復契約に従うこと。

MIT。トークンは repository に含まれない。姉妹: [ditto-winv](https://github.com/sovit79/ditto-winv) · [gridtile](https://github.com/sovit79/gridtile)
