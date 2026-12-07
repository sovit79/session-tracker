"""Gemini CLI — ~/.gemini/tmp/<project>/chats/session-*.json.

저장 포맷 실물 확인(sessionId/startTime/lastUpdated/messages[type=user]).
재개: `gemini --resume <sessionId>` — 버전에 따라 flag가 달라 대상 머신 확인 권장(※).
"""
import datetime as dt
import glob
import json
import os
import re

NAME = "gemini"
MARK = "Gemini"


def _iso(s):
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except (ValueError, AttributeError, TypeError):
        return None


def collect():
    home = os.path.expanduser("~")
    root = os.path.join(home, ".gemini", "tmp")
    if not os.path.isdir(root):
        return []
    out = []
    for path in glob.glob(os.path.join(root, "*", "chats", "session-*.json")):
        proj = os.path.basename(os.path.dirname(os.path.dirname(path)))
        try:
            d = json.load(open(path, encoding="utf-8", errors="replace"))
        except (OSError, ValueError):
            continue
        sid = d.get("sessionId") or os.path.basename(path)
        start = _iso(d.get("startTime")) or os.path.getmtime(path)
        last = _iso(d.get("lastUpdated")) or start
        desc = ""
        n = 0
        for m in d.get("messages") or []:
            if m.get("type") != "user":
                continue
            c = m.get("content")
            if isinstance(c, list):
                c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
            c = re.sub(r"\s+", " ", str(c or "")).strip()
            if c and not c.startswith("<"):
                n += 1
                if not desc:
                    desc = c[:200]
        if not n:
            continue
        out.append({
            "agent": NAME, "id": sid,
            "title": desc[:60] or (proj if proj != "unknown" else sid[:8]),
            "desc": desc, "cwd": proj if len(proj) < 40 else "",
            "start": start, "last": max(last, start),
            "resume": "gemini --resume %s" % sid,
            "meta": {"project": proj[:40], "prompts": n},
        })
    return out
