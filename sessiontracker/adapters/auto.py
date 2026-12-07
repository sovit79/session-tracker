"""자동 탐지 — 전용 어댑터가 없는 에이전트도 홈의 `~/.<name>/sessions|chats|history`
폴더 규약을 보면 잡는다. future-proof: 새 에이전트가 규약을 지키면 코드 없이 트래킹된다.

재개 명령은 알 수 없으므로 세션 파일 경로를 알려준다.
"""
import datetime as dt
import json
import os
import re

NAME = "_generic"

SKIP_DIRS = {
    ".claude", ".codex", ".gemini", ".openclaw", ".jcode", ".continue", ".pi",
    ".npm", ".nvm", ".ssh", ".gnupg", ".aws", ".azure", ".docker", ".config",
    ".cache", ".vs", ".vscode", ".gradle", ".m2", ".cargo", ".rustup", ".git",
    ".conda", ".virtualenvs", ".android", ".gcloud", ".kube", ".dotnet",
    ".local", ".real", ".thumbnails", ".p2", ".sh", ".windowsPowerShell",
    ".cups", ".lesshst", ".python_history", ".hermes",
    # XDG/AppData 베이스에서 에이전트가 아닌 것들
    "hermes", "hermes-agent", "Microsoft", "Google", "Packages", "Programs",
    "Temp", "Comms", "ConnectedDevices", "PeerReflect", "Publishers",
    "PlaceholderTileLogoFolder", "fontconfig", "pip", "uv", "pnpm", "bun",
    "npm-cache", "pnpm-cache",
}
SESSION_SUBDIRS = ("sessions", "chats", "history", "chat-sessions")
_TIMEISH = re.compile(r"(\d{4})-(\d{2})-(\d{2})")


def _scan_obj(obj, depth=0):
    """dict/list에서 첫 사용자성 텍스트 하나 + 시간 후보를 더듬는다."""
    text = None
    if depth > 4 or not isinstance(obj, (dict, list)):
        return None
    if isinstance(obj, dict):
        role = str(obj.get("role", obj.get("type", ""))).lower()
        c = obj.get("content") or obj.get("text") or obj.get("prompt")
        if role in ("user", "human") and isinstance(c, str) and c.strip():
            return c
        if isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and isinstance(b.get("text"), str) and b["text"].strip():
                    return b["text"]
        for v in obj.values():
            r = _scan_obj(v, depth + 1)
            if r:
                return r
    else:
        for v in obj[:20]:
            r = _scan_obj(v, depth + 1)
            if r:
                return r
    return text


def collect():
    home = os.path.expanduser("~")
    out = []
    bases = [home]
    # XDG 데이터 폴더(goose/opencode/crush 류)도 같은 규약으로 훑는다
    for xd in (os.path.join(home, ".local", "share"),
               os.path.join(os.environ.get("LOCALAPPDATA", ""), "")):
        if xd and os.path.isdir(xd):
            bases.append(xd)
    scanned = set()
    for base in bases:
        try:
            entries = sorted(os.listdir(base))
        except OSError:
            continue
        for name in entries:
            d = os.path.join(base, name)
            if base == home:
                if not name.startswith(".") or name in SKIP_DIRS or not os.path.isdir(d):
                    continue
                agent = name[1:]
            else:
                if name in SKIP_DIRS or not os.path.isdir(d):
                    continue
                agent = name
            if (base, agent) in scanned:
                continue
            scanned.add((base, agent))
            found = None
            for sub in SESSION_SUBDIRS:
                p = os.path.join(d, sub)
                if os.path.isdir(p):
                    found = p
                    break
            if not found:
                continue
            n = 0
            for dirpath, dns, fns in os.walk(found):
                dns[:] = [x for x in dns if not x.startswith("__")]
                for fn in fns:
                    if not fn.endswith((".json", ".jsonl")) or n >= 200:
                        continue
                    path = os.path.join(dirpath, fn)
                    try:
                        if os.path.getsize(path) > 5_000_000:
                            continue
                        if fn.endswith(".jsonl"):
                            obj = None
                            with open(path, encoding="utf-8", errors="replace") as f:
                                for line in f:
                                    try:
                                        obj = json.loads(line)
                                        break
                                    except ValueError:
                                        continue
                        else:
                            obj = json.load(open(path, encoding="utf-8", errors="replace"))
                    except (OSError, ValueError):
                        continue
                    desc = _scan_obj(obj) or ""
                    desc = re.sub(r"\s+", " ", str(desc)).strip()[:200]
                    if not desc:
                        continue
                    start = os.path.getctime(path)
                    m = _TIMEISH.search(fn)
                    if m:
                        try:
                            start = dt.datetime.strptime("-".join(m.groups()), "%Y-%m-%d").timestamp()
                        except ValueError:
                            pass
                    out.append({
                        "agent": agent, "id": os.path.splitext(fn)[0][:48],
                        "title": desc[:60], "desc": desc, "cwd": "",
                        "start": start, "last": os.path.getmtime(path),
                        "resume": "# 파일: %s" % path,
                        "meta": {"auto": True},
                    })
                    n += 1
    return out
