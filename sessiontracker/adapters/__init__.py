"""어댑터 레지스트리. 각 어댑터는 list[dict] 를 반환한다.

레코드 필드 (모두 옵션은 id/agent/start 만 필수):
  agent   : "hermes" | "codex" | "claude" | "openclaw" | ...
  id      : 재개에 쓰는 세션 id (없으면 파일명 stem)
  title   : 한 줄 제목
  desc    : 첫 사용자 메시지 요약
  cwd     : 작업 디렉토리
  start   : 시작 epoch 초 (float)
  last    : 마지막 활동 epoch 초 (float)
  resume  : 복붙 가능한 재개 명령어
  meta    : 모델/메시지수 등 임의 문자열 dict
"""

from . import (hermes, codex, claude, openclaw, jcode, gemini, pi, concontinue,
               vscode_tasks, amazonq, auto)

REGISTRY = [hermes, codex, claude, openclaw, jcode, gemini, pi, concontinue,
            vscode_tasks, amazonq, auto]


def scan_all(warn):
    """모든 어댑터를 돈다. 하나 실패해도 전체가 죽지 않는다 — warn 에 사유를 남긴다."""
    records = []
    for mod in REGISTRY:
        try:
            records.extend(mod.collect())
        except Exception as e:  # 어댑터는 선택품, 없는 에이전트는 조용히 스킵
            warn("%s: %s" % (mod.NAME, e))
    return records
