![banner](docs/images/banner.png)

[한국어](README.md) · [English](README.en.md) · [中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

# sessiontracker

Hermes · Codex · Claude Code · OpenClaw — 여러 코딩 에이전트를 쓰다 보면 "그 세션 어디로 가지?"가 문제다.
이 도구는 설치 한 번으로 **30분마다** 모든 에이전트의 세션을 스캔해 **월별 MD 파일 하나로** 정리한다.
각 세션마다 제목, 첫 메시지 요약, 활동 시간, 그리고 **복붙하면 바로 돌아가는 재개 명령어**가 들어간다.

```
~/session-tracker/
├── months/2026-11.md   ← 11월 세션 전부 (날짜별)
├── months/2026-12.md   ← 12월. 달이 바뀌면 새 파일이 자동으로 생긴다
└── index.json          ← 스캔 캐시 (재개 명령·검색의 원본)
```

## 설치 (링크 한 줄)

Windows PowerShell:

```powershell
iwr https://raw.githubusercontent.com/sovit79/session-tracker/main/install.ps1 | iex
```

macOS / Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/sovit79/session-tracker/main/install.sh | bash
```

설치가 하는 일: 저장소 받기 → 첫 동기화 → 30분 주기 스케줄 등록(Windows=Task Scheduler, POSIX=cron) → `sessiontracker` 명령을 PATH에 등록. AI 에이전트가 대신 설치한다면 [AI-INSTALL.md](AI-INSTALL.md)의 왕복 검증 계약을 따른다.

## 명령

| 명령 | 결과 |
|---|---|
| `sessiontracker` | 볼 수 있는 달 목록 + 세션 수 |
| `sessiontracker 2026-12` | 그 달 로그 전체 출력 (월을 쳐서 보는 것까지가 명령어다) |
| `sessiontracker view 2026-12 --agent hermes` | 에이전트별 필터 |
| `sessiontracker search 로고` | 제목·내용·id 전세션 검색 |
| `sessiontracker sync` | 수동 즉시 동기화 |
| `sessiontracker status` | 마지막 동기화·30분 작업 ON/OFF |
| `sessiontracker agents` | 에이전트별 감지된 세션 수 |
| `sessiontracker install` / `uninstall` | 스케줄 등록 / 제거 (제거해도 월 파일은 남는다) |

## 산출물 생김새

![terminal](docs/images/terminal.png)

```markdown
## 2026-12-07 (월)

### Hermes · 로컬 벡터 DB 세팅
- 내용: chroma 로컬에서 돌려보고 임베딩 붙여봐
- 재개: `hermes --resume local-3f2a9c...`
- 시간: 12-07 05:14 → 12-07 20:19 · model qwen3.8-flash · msgs 720
- 경로: `C:\Users\you\proj`

### Codex · Prohandz resume polish
- 재개: `codex resume 019f70e8-22e7-...`
- 시간: 12-05 21:31 → 12-06 00:12 · prompts 14
```

한 세션이 며칠에 걸치면 **시작한 날**에 뜨고, `→ 마지막 활동` 시각이 동기화마다 갱신된다.
다음 달에 같은 세션을 이어 쓰면 그 세션은 여전히 시작 월 파일에 있되 최근 활동 시각이 갱신된다 — 파일은 달마다 하나씩 추가된다.

## 지원하는 에이전트

| 에이전트 | 세션 저장 위치 | 재개 명령 | 이 PC 검증(2026-12-07) |
|---|---|---|---|
| Hermes | `%LOCALAPPDATA%\hermes\state.db` (sqlite) | `hermes --resume <id>` | 75세션 ✓ |
| Codex | `~/.codex/sessions/**/rollout-*.jsonl` + `history.jsonl` | `codex resume <id>` | 53세션 ✓ |
| Claude Code | `~/.claude/projects/<slug>/<uuid>.jsonl` | `cd <경로> && claude --resume <id>` | 11세션 ✓ |
| OpenClaw | `~/.openclaw/agents/*/sessions/*.jsonl` | `openclaw agent --session <id>` ※ | 0세션 (미사용) ※ |

※ OpenClaw는 이 PC에서 세션이 없어 재개 명령 실물 왕복을 못 했다. 대상 머신에서 `openclaw agent --help`로 확인 후 쓸 것. 어댑터 추가는 `sessiontracker/adapters/`에 파일 하나 + `REGISTRY` 한 줄이다.

## 검증 — 성공 판정은 결과물로만

| 주장 | 통과 조건 | 관찰 (2026-12-07, Windows 11 / python 3.13–3.14) |
|---|---|---|
| 전 에이전트 스캔 | sync 후 세션 > 0 | 139세션 → 월 파일 9개 (2026-03 ~ 2026-12) |
| 30분 자동 갱신 | 태스크 등록 + 실동작 | `SessionTracker-Sync` 등록, 강제 실행 후 `settings.json` mtime 10초 내 갱신, 다음 실행 +30분 |
| 멱등성 | 동기화 2회 산출물 동일 | 타임스탬프 줄 제외 diff 0 |
| 재개 가능한가 | MD의 명령 복붙 실행 | `- 재개:` 라인 18건/2026-12, 샘플 출력 확인 |
| 설치 왕복 | `scripts/verify.ps1` | exit 0, 5개 [OK] |

## 함정

1. **월 파일은 통째로 다시 쓰인다.** MD에 손으로 메모를 해두면 다음 동기화(≤30분)에서 사라진다. 메모는 별도 파일에.
2. `schtasks`는 한국어 Windows에서 cp949로 출력한다 — 이 도구는 모두 `errors="replace"`로 읽는다. 직접 스크립트를 짤 때 그대로 따라야 traceback이 안 난다.
3. Hermes의 `state.db`는 게이트웨이가 쓰는 중인 WAL sqlite다. **읽기도(read-only URI)** 로만 열 것 — 복사본 만들지 않아도 안전하다.
4. Codex rollout은 `.jsonl.zst`(zstd)로 압축된다. 풀지 않는다 — `history.jsonl`과 `session_index.jsonl`만으로 제목·요약·시간이 다 나온다. stdlib만으로 zstd를 못 푸는 게 이유의 절반이다.
5. Claude 첫 user 메시지는 `<command-name>`류 시스템 주입이 많다 — 필터링 안 하면 제목이 태그 덩어리가 된다.
6. 재개는 cwd가 필요할 수 있다(특히 Claude). MD의 `경로:` 라인을 먼저 `cd` 하고 실행한다.
7. `.ps1`에 한글이 있으면 **UTF-8 BOM 필수** — BOM 없으면 PowerShell 5.1이 cp949로 디코딩해서 한글 출력 전부 깨진다.

## 관련 저장소

[ditto-winv](https://github.com/sovit79/ditto-winv) · [gridtile](https://github.com/sovit79/gridtile) · [jcode-termux](https://github.com/sovit79/jcode-termux) · [lazzy-anthropic-alibaba](https://github.com/sovit79/lazzy-anthropic-alibaba) · [telegram-agent-live-chat](https://github.com/sovit79/telegram-agent-live-chat)

## 라이선스

MIT. 이 저장소는 한 대의 PC에서 검증한 절차만 담는다. 토큰은 저장소에 없다. 세션 내용(제목·첫 메시지)은 사용자 홈의 MD에만 존재하며 저장소로 올라가지 않는다.
