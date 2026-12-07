"""데이터 저장소.

기본: 바탕화면\\session-tracker (바탕화면이 없으면 ~/session-tracker)
구조: <home>/<agent>/YYYY-MM.md — 에이전트(hermes/codex/claude/openclaw) 폴더 안에 월별 파일.
SESSIONTRACKER_HOME 환경변수로 덮어쓸 수 있다.
"""
import json
import os
import sys
import datetime as dt

APP_NAME = "session-tracker"
PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _desktop():
    if sys.platform == "win32":
        try:
            import ctypes
            import ctypes.wintypes as wt
            buf = ctypes.create_unicode_buffer(wt.MAX_PATH)
            # CSIDL_DESKTOPDIRECTORY = 0x10 — OneDrive 리디렉션까지 반영
            if ctypes.windll.shell32.SHGetFolderPathW(0, 0x10, 0, 0, buf) == 0:
                if buf.value and os.path.isdir(buf.value):
                    return buf.value
        except Exception:
            pass
    for name in ("Desktop", "바탕화면"):
        d = os.path.join(os.path.expanduser("~"), name)
        if os.path.isdir(d):
            return d
    return None


def data_home():
    env = os.environ.get("SESSIONTRACKER_HOME")
    if env:
        return os.path.abspath(env)
    desk = _desktop()
    if desk:
        return os.path.join(desk, APP_NAME)
    return os.path.join(os.path.expanduser("~"), APP_NAME)


def agent_dir(agent):
    d = os.path.join(data_home(), agent)
    os.makedirs(d, exist_ok=True)
    return d


def months_dir(agent):
    return agent_dir(agent)


def index_path():
    return os.path.join(data_home(), "index.json")


def settings_path():
    return os.path.join(data_home(), "settings.json")


def load_settings():
    try:
        with open(settings_path(), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_settings(s):
    os.makedirs(data_home(), exist_ok=True)
    with open(settings_path(), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)


def load_index():
    try:
        with open(index_path(), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"updated": None, "sessions": []}


def save_index(index):
    os.makedirs(data_home(), exist_ok=True)
    tmp = index_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=0)
    os.replace(tmp, index_path())


def key_of(rec):
    return "%s|%s" % (rec["agent"], rec["id"])


def merge_records(old, new):
    """같은 (agent,id) 키로 병합. 새 레코드가 항상 승리한다(세션은 계속 자라기 때문)."""
    out = {key_of(r): r for r in old}
    for r in new:
        out[key_of(r)] = r
    return list(out.values())


def now_iso():
    return dt.datetime.now().isoformat(timespec="seconds")


def fmt_ts(epoch, full=True):
    if not epoch:
        return "?"
    d = dt.datetime.fromtimestamp(float(epoch))
    return d.strftime("%Y-%m-%d %H:%M" if full else "%m-%d %H:%M")
