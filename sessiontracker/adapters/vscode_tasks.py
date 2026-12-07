"""VS Code 파생 에디터의 에이전트 확장 — Roo Code / Cline / Kilo Code.

%APPDATA%/<Code|Cursor|VSCodium|Windsurf|Trae>/User/globalStorage/<ext-id>/tasks/
_index.json 이 세션 인덱스: {id, ts(ms), task(첫 프롬프트), tokensIn/Out, totalCost, workspace}
(이 PC의 Roo 실측: 46M 토큰 "전체를 flutter로 다시 구현…" 같은 항목이 통째로 들어 있다)
"""
import glob
import json
import os

NAME_MARKS = [
    ("roo", ("rooveterinaryinc.roo-cline",)),
    ("cline", ("saoudrizwan.claude-dev",)),
    ("kilo", ("kilocode.kilo-code", "kilocode")),
]
APPS = ("Code", "Cursor", "VSCodium", "Windsurf", "Trae")


def _entries(path):
    try:
        d = json.load(open(path, encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return []
    return d.get("entries") or []


def collect():
    appdata = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming")
    out = []
    seen = set()
    for agent, ext_ids in NAME_MARKS:
        for app in APPS:
            for ext in ext_ids:
                tasks = os.path.join(appdata, app, "User", "globalStorage", ext, "tasks")
                idx = os.path.join(tasks, "_index.json")
                recs = _entries(idx) if os.path.isfile(idx) else []
                if not recs:
                    # 인덱스가 없으면 디렉터리 산책
                    for md in glob.glob(os.path.join(tasks, "*", "history_item.json")):
                        try:
                            recs.append(json.load(open(md, encoding="utf-8", errors="replace")))
                        except (OSError, ValueError):
                            continue
                for e in recs:
                    sid = str(e.get("id") or "")
                    if not sid or (agent, sid) in seen:
                        continue
                    seen.add((agent, sid))
                    try:
                        start = float(e.get("ts") or 0) / 1000.0
                    except (TypeError, ValueError):
                        start = 0.0
                    if not start:
                        continue
                    task = str(e.get("task") or "").strip().replace("\n", " ")
                    meta = {}
                    if e.get("tokensIn"):
                        meta["tokens"] = "%s/%s" % (e.get("tokensIn"), e.get("tokensOut"))
                    if e.get("totalCost"):
                        try:
                            meta["cost"] = "$%.2f" % float(e["totalCost"])
                        except (TypeError, ValueError):
                            pass
                    out.append({
                        "agent": agent, "id": sid,
                        "title": task[:60] or sid[:8], "desc": task[:200],
                        "cwd": str(e.get("workspace") or ""),
                        "start": start, "last": start,
                        "resume": "%s는 IDE 확장에서 이력을 열어 재개 (CLI 없음)" % agent.title(),
                        "meta": meta,
                    })
    return out


NAME = "vscode_tasks"
