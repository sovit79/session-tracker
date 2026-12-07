"""데이터 저장소: ~/session-tracker/ 에 index.json + months/YYYY-MM.md 를 둔다."""
import json
import os
import sys
import datetime as dt

APP_NAME = "session-tracker"
PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def data_home():
    env = os.environ.get("SESSIONTRACKER_HOME")
    if env:
        return os.path.abspath(env)
    return os.path.join(os.path.expanduser("~"), APP_NAME)


def months_dir():
    d = os.path.join(data_home(), "months")
    os.makedirs(d, exist_ok=True)
    return d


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
