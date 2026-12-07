"""pi agent — ~/.pi/agent/sessions/<cwd-slug>/<iso>_<uuid>.jsonl.

세션 라인의 id/cwd/timestamp와 첫 user 메시지 실물 확인.
재개: `pi --session "<파일경로>"` ※ 대상 머신 `pi --help` 확인.
"""
import datetime as dt
import json
import os
import re

NAME = "pi"
MARK = "pi"

_TS = re.compile(r"(\d{4}-\d{2}-\d{2})T(\d{2})-(\d{2})-(\d{2})")


def _root():
    r = os.path.join(os.path.expanduser("~"), ".pi", "agent", "sessions")
    return r if os.path.isdir(r) else None


def _iso(s):
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except (ValueError, AttributeError, TypeError):
        return None


def collect():
    root = _root()
    if not root:
        return []
    out = []
    for dirpath, _dn, fns in os.walk(root):
        for fn in fns:
            if not fn.endswith(".jsonl"):
                continue
            path = os.path.join(dirpath, fn)
            sid = ""
            cwd = ""
            start = None
            desc = ""
            n = 0
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    for line in f:
                        if '"type":"session"' in line or '"type": "session"' in line:
                            try:
                                d = json.loads(line)
                            except ValueError:
                                continue
                            sid = d.get("id") or sid
                            cwd = d.get("cwd") or cwd
                            start = _iso(d.get("timestamp")) or start
                        elif not desc and ('"role":"user"' in line
                                           or '"type":"message"' in line):
                            try:
                                d = json.loads(line)
                            except ValueError:
                                continue
                            m = d.get("message") or d
                            if m.get("role") != "user":
                                continue
                            c = m.get("content")
                            if isinstance(c, list):
                                c = " ".join(b.get("text", "") for b in c
                                             if isinstance(b, dict))
                            c = re.sub(r"\s+", " ", str(c or "")).strip()
                            if c and not c.startswith("<"):
                                n += 1
                                if not desc:
                                    desc = c[:200]
                        if start and desc and sid and n >= 3:
                            break
            except OSError:
                continue
            if not start:
                m = _TS.search(fn)
                if m:
                    try:
                        start = dt.datetime.strptime(
                            m.group(1) + " " + m.group(2) + ":" + m.group(3) + ":" + m.group(4),
                            "%Y-%m-%d %H:%M:%S").timestamp()
                    except ValueError:
                        start = None
            start = start or os.path.getctime(path)
            out.append({
                "agent": NAME, "id": sid or os.path.splitext(fn)[0][-36:],
                "title": desc[:60] or fn[:40], "desc": desc, "cwd": cwd,
                "start": start, "last": os.path.getmtime(path),
                "resume": 'pi --session "%s"' % path,
                "meta": {"prompts": n} if n else {},
            })
    return out
