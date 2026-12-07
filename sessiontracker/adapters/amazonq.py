"""Amazon Q — ~/.aws/amazonq/history/chat-history-*.json (IDE 확장 탭 대화 인덱스).

collections[].data[] = {historyId, updatedAt, title, conversations[].messages[].body}
"""
import glob
import json
import os
import re

NAME = "amazonq"
MARK = "AmazonQ"


def collect():
    root = os.path.join(os.path.expanduser("~"), ".aws", "amazonq", "history")
    files = glob.glob(os.path.join(root, "chat-history-*.json"))
    if not files:
        return []
    out = []
    for path in files:
        try:
            d = json.load(open(path, encoding="utf-8", errors="replace"))
        except (OSError, ValueError):
            continue
        for col in d.get("collections") or []:
            if col.get("name") != "tabs":
                continue
            for tab in col.get("data") or []:
                hid = tab.get("historyId") or ""
                if not hid:
                    continue
                try:
                    last = float(tab.get("updatedAt") or 0) / 1000.0
                except (TypeError, ValueError):
                    last = 0.0
                first_body = ""
                start = last
                for conv in tab.get("conversations") or []:
                    for m in conv.get("messages") or []:
                        body = str(m.get("body") or "").strip()
                        if not body or m.get("type") not in ("prompt", "user", None):
                            if not body:
                                continue
                        if body:
                            body = re.sub(r"\s+", " ", body)[:200]
                            if not first_body:
                                first_body = body
                            break
                    try:
                        for k in ("createdAt", "updatedAt"):
                            v = conv.get(k)
                            if v:
                                ts = float(v) / 1000.0
                                start = min(start, ts) if start else ts
                    except (TypeError, ValueError):
                        pass
                    if first_body:
                        break
                title = (tab.get("title") or first_body[:60] or hid[:8]).strip()
                out.append({
                    "agent": NAME, "id": hid,
                    "title": title[:80], "desc": first_body,
                    "cwd": "", "start": start or last, "last": last or start,
                    "resume": "Amazon Q 확장 히스토리에서 탭 '%s' 열기" % title[:20],
                    "meta": {},
                })
    return out
