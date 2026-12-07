"""Continue (IDE 에이전트) — ~/.continue/sessions/sessions.json + <id>.json.

CLI 재개가 없다 — 세션은 IDE에서 연다. resume 필드는 그 사실을 적는다.
"""
import json
import os
import re

NAME = "continue"
MARK = "Continue"


def _root():
    r = os.path.join(os.path.expanduser("~"), ".continue", "sessions")
    return r if os.path.isdir(r) else None


def collect():
    root = _root()
    if not root:
        return []
    idx = os.path.join(root, "sessions.json")
    if not os.path.isfile(idx):
        return []
    try:
        items = json.load(open(idx, encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return []
    out = []
    for d in items if isinstance(items, list) else []:
        sid = d.get("sessionId") or ""
        if not sid:
            continue
        try:
            start = float(d.get("dateCreated") or 0) / 1000.0
        except (TypeError, ValueError):
            start = 0.0
        if not start:
            continue
        desc = ""
        p = os.path.join(root, sid + ".json")
        try:
            s = json.load(open(p, encoding="utf-8", errors="replace"))
            for m in (s.get("messages") or []):
                if m.get("role") != "user":
                    continue
                c = m.get("content")
                if isinstance(c, list):
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                c = re.sub(r"\s+", " ", str(c or "")).strip()
                if c and not c.startswith("<"):
                    desc = c[:200]
                    break
        except (OSError, ValueError):
            pass
        title = (d.get("title") or desc[:60] or sid[:8]).strip()
        last = os.path.getmtime(p) if os.path.isfile(p) else start
        out.append({
            "agent": NAME, "id": sid, "title": title[:80], "desc": desc,
            "cwd": d.get("workspaceDirectory") or "",
            "start": start, "last": max(last, start),
            "resume": "IDE(Continue 확장)에서 세션 %s 열기" % sid[:8],
            "meta": {},
        })
    return out
