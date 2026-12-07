"""OpenClaw — ~/.openclaw/agents/<agent>/sessions/*.jsonl (없으면 조용히 스킵).

재개 명령 `openclaw agent --session <key>` 은 대상 머신에서 `openclaw agent --help`로
확인 후 써야 한다(AI-INSTALL 규칙: 왕복 검증 전까지 미확인 표시).
"""
import datetime as dt
import json
import os
import re

NAME = "openclaw"
MARK = "OpenClaw"


def _roots():
    home = os.path.expanduser("~")
    cands = [
        os.environ.get("OPENCLAW_STATE_DIR"),
        os.path.join(home, ".openclaw"),
        os.path.join(home, ".openclaw-dev"),
    ]
    return [c for c in cands if c and os.path.isdir(c)]


def _iso(s):
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except (ValueError, AttributeError):
        return None


def collect():
    out = []
    for root in _roots():
        sess_dirs = [os.path.join(root, "agents")]
        for adir in sess_dirs:
            if not os.path.isdir(adir):
                continue
            for dirpath, _dn, filenames in os.walk(adir):
                if os.path.basename(dirpath) != "sessions":
                    continue
                agent = os.path.basename(os.path.dirname(dirpath))
                for fn in filenames:
                    if not fn.endswith(".jsonl"):
                        continue
                    sid = fn[:-6]
                    title = desc = ""
                    start = last = None
                    n = 0
                    try:
                        with open(os.path.join(dirpath, fn),
                                  encoding="utf-8", errors="replace") as f:
                            for line in f:
                                if not line.strip():
                                    continue
                                try:
                                    d = json.loads(line)
                                except ValueError:
                                    continue
                                ts = _iso(d.get("timestamp"))
                                if ts:
                                    start = min(start, ts) if start else ts
                                    last = max(last, ts) if last else ts
                                if d.get("type") == "session" and not title:
                                    title = d.get("title") or ""
                                msg = d.get("message") or {}
                                role = d.get("role") or msg.get("role")
                                if role == "user" and not desc:
                                    c = msg.get("content") or d.get("content") or ""
                                    if isinstance(c, list):
                                        c = " ".join(
                                            b.get("text", "") for b in c
                                            if isinstance(b, dict))
                                    c = re.sub(r"\s+", " ", str(c)).strip()
                                    if c and not c.startswith("<"):
                                        desc = c[:200]
                                        n += 1
                    except OSError:
                        continue
                    if not start:
                        continue
                    out.append({
                        "agent": NAME, "id": sid,
                        "title": (title or desc[:60] or sid[:12])[:80],
                        "desc": desc, "cwd": "",
                        "start": start, "last": last or start,
                        "resume": "openclaw agent --session %s" % sid,
                        "meta": {"agent_name": agent, "prompts": n},
                    })
    return out
