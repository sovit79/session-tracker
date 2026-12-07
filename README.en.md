![banner](docs/images/banner.png)

[한국어](README.md) · [English](README.en.md) · [中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

# sessiontracker

One install, every coding agent. It scans **Hermes, Codex, Claude Code, OpenClaw, jcode, Gemini CLI, pi, Continue** (and any agent following the `~/.<name>/sessions/` convention — auto-detected, no code needed) every 30 minutes and keeps them in **a folder per agent, a Markdown file per month** — each entry has a title, first-message summary, activity span, and a copy-paste **resume command**.

```
Desktop\session-tracker\           ← OneDrive-redirected desktop is auto-detected
├── hermes\2026-12.md              ← agent folder → month file
├── codex\2026-07.md ...
└── index.json
```

## Install (one line)

```powershell
iwr https://raw.githubusercontent.com/sovit79/session-tracker/main/install.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/sovit79/session-tracker/main/install.sh | bash
```

Registers a 30-minute scheduler (Task Scheduler / cron), runs the first sync, puts `sessiontracker` on PATH. Agents must follow the round-trip contract in [AI-INSTALL.md](AI-INSTALL.md).

## Commands

| Command | What you get |
|---|---|
| `sessiontracker` | list of months with session counts |
| `sessiontracker 2026-12` | that month's full log (type the month, see the month) |
| `sessiontracker view 2026-12 --agent hermes` | per-agent filter |
| `sessiontracker search logo` | search titles/content/ids |
| `sessiontracker sync` / `status` / `agents` | manual sync / scheduler state / detected sessions |
| `sessiontracker install` / `uninstall` | register / remove the 30-min job |

## Sample entry

```markdown
### Hermes · local vector db setup
- Resume: `hermes --resume local-3f2a9c...`
- Time: 12-07 05:14 → 12-07 20:19 · model qwen3.8-flash · msgs 720
```

A session that continues into next month stays in its start-month file; its last-activity time updates every sync. New months get new files automatically.

## Support

| Agent | Storage | Resume | Verified here |
|---|---|---|---|
| Hermes (all profiles) | `%LOCALAPPDATA%\hermes\state.db` + `profiles\*` | `hermes --resume <id>` | 76 sessions ✓ |
| Codex | `~/.codex/sessions/**/*.jsonl(.zst)` | `codex resume <id>` | 53 ✓ |
| Claude Code | `~/.claude/projects/*/*.jsonl` | `cd <cwd> && claude --resume <id>` | 11 ✓ |
| Gemini CLI | `~/.gemini/tmp/*/chats/session-*.json` | `gemini --resume <id>` ※ | 21 ✓ |
| pi | `~/.pi/agent/sessions/**` | `pi --session "<file>"` ※ | 4 ✓ |
| Roo / Cline / Kilo | VS Code-family `globalStorage/<ext>/tasks/_index.json` | reopen in the IDE extension | 8 ✓ |
| Amazon Q | `~/.aws/amazonq/history/chat-history-*.json` | reopen tab in extension | 1 ✓ |
| Continue | `~/.continue/sessions/` | open in IDE (no CLI) | 1 ✓ |
| Qwen Code / iFlow | same Gemini-fork layout under `~/.qwen`, `~/.iflow` | `<name> --resume <id>` ※ | wired |
| OpenClaw | `~/.openclaw/agents/*/sessions/*.jsonl` | `openclaw agent --session <id>` ※ | wired (0) |
| jcode | `~/.jcode/sessions/*.json` | `jcode --resume <id>` | per upstream docs (not installed) |
| convention agents | `~/.<name>/sessions` etc. | file path shown | **auto-detected** |

※ OpenClaw resume not round-trip verified (no sessions on the build machine) — check `openclaw agent --help` first.

## Verified (2026-12-07, Windows 11)

- 175 sessions, 8 agent folders → 19 month files in one sync (2025-03…2026-12)
- Task Scheduler job fired: data-file mtime moved within 10 s, next run exactly +30 min
- Idempotent: two syncs differ only in the timestamp line
- `scripts/verify.ps1` exits 0

## Traps

1. Month files are fully regenerated every sync — hand-written notes inside them will vanish.
2. Hermes `state.db` is a live WAL database: open read-only (`mode=ro`), never copy-then-read while the gateway runs.
3. Codex rollouts are zstd-compressed; titles/summaries come from `session_index.jsonl` + `history.jsonl` instead of decompressing.
4. Resume may need the recorded `cwd` first (especially Claude).
5. Korean in `.ps1` requires UTF-8 BOM or PowerShell 5.1 mangles it (cp949).

MIT. No tokens in this repo; your session text stays in your home directory.

Sisters: [ditto-winv](https://github.com/sovit79/ditto-winv) · [gridtile](https://github.com/sovit79/gridtile) · [jcode-termux](https://github.com/sovit79/jcode-termux) · [lazzy-anthropic-alibaba](https://github.com/sovit79/lazzy-anthropic-alibaba) · blog: [sovit79.tistory.com/201](https://sovit79.tistory.com/201)
