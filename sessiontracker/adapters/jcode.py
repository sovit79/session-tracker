"""jcode (1jehuang/jcode) — 세션 스냅샷은 ~/.jcode/sessions/*.json, 재개는 `jcode --resume <id>`.

저장 레이아웃은 upstream 문서(Server Architecture / Session Persistence)로 확인.
jcode 미설치 머신에서는 조용히 no-op. 필드명이 버전마다 다를 수 있어 관대하게 파싱한다.
"""
import datetime as dt
import json
import os
import re

NAME = "jcode"
MARK = "jcode"

TIME_KEYS = ("updated_at", "modified_at", "created_at", "started_at",
             "last_activity", "timestamp", "ts", "mtime")
TITLE_KEYS = ("name", "label", "title", "session_name", "summary")
ID_KEYS = ("id", "session_id", "uuid")
CWD_KEYS = ("cwd", "workspace", "working_dir", "project_dir", "dir")


def _root():
    r = os.path.join(os.path.expanduser("~"), ".jcode", "sessions")
    return r if os.path.isdir(r) else None


def _as_epoch(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v) / 1000.0 if v > 1e12 else float(v)
    try:
        return dt.datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp()
    except ValueError:
        try:
            return float(v) / 1000.0 if float(v) > 1e12 else float(v)
        except ValueError:
            return None


def _first_text(obj):
    """messages/history 리스트에서 첫 사용자 텍스트."""
    for key in ("messages", "history", "items"):
        arr = obj.get(key)
        if isinstance(arr, list):
            for m in arr:
                if not isinstance(m, dict):
                    continue
                if m.get("role") not in (None, "user"):
                    continue
                c = m.get("content") or m.get("text")
                if isinstance(c, list):
                    c = " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                if isinstance(c, str) and c.strip():
                    t = re.sub(r"\s+", " ", c).strip()
                    if not t.startswith("<"):
                        return t[:200]
    return ""


def collect():
    root = _root()
    if not root:
        return []
    out = []
    for dirpath, _dn, filenames in os.walk(root):
        for fn in filenames:
            if not fn.endswith(".json") or fn.endswith(".journal.jsonl"):
                continue
            path = os.path.join(dirpath, fn)
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    obj = json.load(f)
            except (OSError, ValueError):
                obj = {}
            if not isinstance(obj, dict):
                continue
            sid = ""
            for k in ID_KEYS:
                if obj.get(k):
                    sid = str(obj[k])
                    break
            sid = sid or os.path.splitext(fn)[0]
            times = [t for t in (_as_epoch(obj.get(k)) for k in TIME_KEYS) if t]
            mtime = os.path.getmtime(path)
            start = min(times) if times else mtime
            last = max(times + [mtime])
            title = ""
            for k in TITLE_KEYS:
                if obj.get(k):
                    title = str(obj[k]).strip()
                    break
            desc = _first_text(obj)
            cwd = ""
            for k in CWD_KEYS:
                if obj.get(k):
                    cwd = str(obj[k])
                    break
            out.append({
                "agent": NAME, "id": sid,
                "title": re.sub(r"\s+", " ", (title or desc[:60] or sid))[:80],
                "desc": desc, "cwd": cwd,
                "start": start, "last": max(last, start),
                "resume": "jcode --resume %s" % sid,
                "meta": {"file": os.path.basename(fn)[:40]},
            })
    return out
