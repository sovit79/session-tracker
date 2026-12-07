"""Claude Code — ~/.claude/projects/<slug>/<uuid>.jsonl (ai-title, user 메시지, cwd 포함)."""
import datetime as dt
import json
import os
import re

NAME = "claude"
MARK = "Claude"


def _root():
    r = os.path.join(os.path.expanduser("~"), ".claude", "projects")
    return r if os.path.isdir(r) else None


def _iso_epoch(s):
    if not s:
        return None
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _text_of(content):
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        for b in content:
            if isinstance(b, dict) and b.get("type") == "text":
                t = (b.get("text") or "").strip()
                if t:
                    return t
    return ""


def collect():
    root = _root()
    if not root:
        return []
    out = []
    for dirpath, _dn, filenames in os.walk(root):
        for fn in filenames:
            if not fn.endswith(".jsonl"):
                continue
            path = os.path.join(dirpath, fn)
            sid = fn[:-6]
            title, desc, cwd, branch = "", "", "", ""
            start = last = None
            n_user = 0
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    for line in f:
                        if '"ai-title"' in line:
                            try:
                                title = json.loads(line).get("aiTitle") or title
                            except ValueError:
                                pass
                        elif '"type":"user"' in line or '"type": "user"' in line:
                            try:
                                d = json.loads(line)
                            except ValueError:
                                continue
                            if d.get("isSidechain") or d.get("isMeta"):
                                continue
                            ts = _iso_epoch(d.get("timestamp"))
                            if ts:
                                start = min(start, ts) if start else ts
                                last = max(last, ts) if last else ts
                            if not cwd:
                                cwd = d.get("cwd") or ""
                            if not branch:
                                branch = d.get("gitBranch") or ""
                            txt = _text_of((d.get("message") or {}).get("content"))
                            if txt:
                                n_user += 1
                                if not desc or (desc.startswith("<") and len(desc) > 120):
                                    desc = re.sub(r"\s+", " ", txt)[:200]
                        elif '"timestamp"' in line:
                            try:
                                ts = _iso_epoch(json.loads(line).get("timestamp"))
                            except ValueError:
                                ts = None
                            if ts:
                                last = max(last, ts) if last else ts
                                start = min(start, ts) if start else ts
            except OSError:
                continue
            if not start or n_user == 0:
                continue
            out.append({
                "agent": NAME, "id": sid,
                "title": (title or desc[:60] or sid[:8]).strip()[:80],
                "desc": desc, "cwd": cwd,
                "start": start, "last": last or start,
                "resume": ("cd %s && " % cwd if cwd else "") + "claude --resume " + sid,
                "meta": {"prompts": n_user, "branch": branch},
            })
    return out
