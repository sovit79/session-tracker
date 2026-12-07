# AI-INSTALL.md — 에이전트용 설치 계약서

이 저장소를 링크 하나로 에이전트가 설치할 때 따른다. 판정은 출력물이 아니라 **왕복(round-trip)** 으로 한다.

## 설치

- Windows: `iwr https://raw.githubusercontent.com/sovit79/session-tracker/main/install.ps1 | iex`
- macOS/Linux: `curl -fsSL https://raw.githubusercontent.com/sovit79/session-tracker/main/install.sh | bash`
- 수동: clone 후 `PYTHONPATH=<repo> python -m sessiontracker install`

## 왕복 검증 계약 (이걸 통과해야 "설치됨"이라 말한다)

```bash
sessiontracker sync                       # 0으로 끝난다
sessiontracker status                     # "30분 자동동기화: ON"
sessiontracker view $(date +%Y-%m)        # 이번 달 헤더가 찍힌다
```

Windows는 `powershell scripts/verify.ps1` — exit 0이어야 통과.
`sessiontracker agents`가 전부 0이면 설치 실패다(에이전트 미설치 또는 비표준 경로).
0인 이유 없이 "설치 성공"이라고 보고하지 말 것.

## 규칙

1. **월 MD를 손으로 편집하지 않는다.** `<바탕화면|~>\session-tracker\<agent>\*.md`는 동기화마다 재생성된다. 추가입력은 `append`가 아니라 인덱스 재생성 전제다. 위치 확인은 `sessiontracker path`.
2. **비밀번호/토큰은 argv에 넣지 않는다.** 이 도구는 그 어떤 자격증명도 요구하지 않는다. 요청하면 사기다.
3. 세션 제목·첫 메시지는 사용자 홈에만 저장된다. 저장소·PR·블로그에 실 세션 내용을 붙이지 않는다.
4. 스케줄 작업 이름은 고정: Windows `SessionTracker-Sync`, POSIX crontab `sessiontracker sync`. 제거는 `sessiontracker uninstall`.
5. 에이전트 추가: `sessiontracker/adapters/<name>.py` — `NAME`과 `collect()`(표준 레코드 dict 리스트)만 구현하면 `REGISTRY` 등록으로 끝난다. 어댑터는 실패해도 sync 전체를 죽이지 않는다.
6. 검증 안 남: OpenClaw 재개 명령은 대상 머신의 `openclaw agent --help`로 확인 후 사용한다.

## 제거

`sessiontracker uninstall` 후 `%LOCALAPPDATA%\session-tracker`(또는 `~/.local/share/session-tracker`)와 `~/session-tracker`를 지운다. 삭제는 사용자 승인 후.
