"""OpenAI Codex CLI — ~/.codex/sessions/**/*.jsonl[.zst] + session_index.jsonl + history.jsonl."""
import datetime as dt
import json
import os
import re

NAME = "codex"
MARK = "Codex"
UUID_RE = re.compile(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})")
TS_RE = re.compile(r"rollout-(\d{4}-\d{2}-\d{2})T(\d{2})-(\d{2})-(\d{2})")


def _root():
    r = os.path.join(os.path.expanduser("~"), ".codex")
    return r if os.path.isdir(r) else None


def _iter_jsonl(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except ValueError:
                    continue
    except OSError:
        return


def _epoch(iso):
    try:
        return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()
    except (ValueError, AttributeError):
        return None


def collect():
    root = _root()
    if not root:
        return []
    names, updated = {}, {}
    for d in _iter_jsonl(os.path.join(root, "session_index.jsonl")):
        i = d.get("id")
        if i:
            names[i] = d.get("thread_name") or names.get(i)
            updated[i] = _epoch(d.get("updated_at")) or updated.get(i)
    first_text, last_ts, count = {}, {}, {}
    for d in _iter_jsonl(os.path.join(root, "history.jsonl")):
        i, ts, text = d.get("session_id"), d.get("ts"), (d.get("text") or "").strip()
        if not i or not text:
            continue
        first_text.setdefault(i, re.sub(r"\s+", " ", text)[:200])
        if ts:
            last_ts[i] = max(last_ts.get(i, 0), float(ts))
        count[i] = count.get(i, 0) + 1
    sess_dir = os.path.join(root, "sessions")
    out, seen = [], set()
    if os.path.isdir(sess_dir):
        for dirpath, _dn, filenames in os.walk(sess_dir):
            for fn in filenames:
                if not fn.startswith("rollout-") or ".jsonl" not in fn:
                    continue
                m = UUID_RE.search(fn)
                if not m:
                    continue
                sid = m.group(1)
                tsm = TS_RE.search(fn)
                start = 0.0
                if tsm:
                    try:
                        start = dt.datetime.strptime(
                            tsm.group(1) + " " + tsm.group(2) + ":" + tsm.group(3) + ":" + tsm.group(4),
                            "%Y-%m-%d %H:%M:%S").timestamp()
                    except ValueError:
                        pass
                if not start:
                    continue
                seen.add(sid)
                desc = first_text.get(sid, "")
                title = (names.get(sid) or "").strip() or desc[:60] or sid[:8]
                out.append({
                    "agent": NAME, "id": sid,
                    "title": title[:80], "desc": desc,
                    "cwd": "", "start": start,
                    "last": max(updated.get(sid) or 0, last_ts.get(sid) or 0, start),
                    "resume": "codex resume %s" % sid,
                    "meta": {"prompts": count[sid]} if count.get(sid) else {},
                })
    # 세션 파일은 지워졌지만 index/history 에만 남은 것
    for sid in set(names) | set(first_text):
        if sid in seen:
            continue
        start = updated.get(sid) or last_ts.get(sid)
        if not start:
            continue
        desc = first_text.get(sid, "")
        title = (names.get(sid) or "").strip() or desc[:60] or sid[:8]
        out.append({
            "agent": NAME, "id": sid, "title": title[:80], "desc": desc,
            "cwd": "", "start": start,
            "last": max(updated.get(sid) or 0, last_ts.get(sid) or 0),
            "resume": "codex resume %s" % sid, "meta": {"note": "rollout file 없음"},
        })
    return out
