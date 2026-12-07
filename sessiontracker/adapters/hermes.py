"""Hermes Agent — 세션은 %LOCALAPPDATA%/hermes/state.db (sqlite) 에 있다."""
import os
import re
import sqlite3

NAME = "hermes"
MARK = "Hermes"


def _db_paths():
    home = os.path.expanduser("~")
    cands = [
        os.environ.get("HERMES_STATE_DB"),
        os.path.join(home, "AppData", "Local", "hermes", "state.db"),  # Windows 기본
        os.path.join(home, ".hermes", "state.db"),                     # POSIX
        os.path.join(home, ".local", "share", "hermes", "state.db"),
    ]
    # Hermes 프로필이 나뉘어 있으면(profiles/*/state.db) 그 모든 세션을 함께 읽는다 —
    # Hermes로 여는 모든 에이전트의 세션이 같은 달 파일에 모인다.
    for base in (os.path.join(home, "AppData", "Local", "hermes"),
                 os.path.join(home, ".hermes")):
        prof_dir = os.path.join(base, "profiles")
        if os.path.isdir(prof_dir):
            for pname in sorted(os.listdir(prof_dir)):
                cands.append(os.path.join(prof_dir, pname, "state.db"))
    seen, out = set(), []
    for c in cands:
        if c and c not in seen and os.path.isfile(c):
            seen.add(c)
            parent = os.path.basename(os.path.dirname(c))
            profile = "" if parent in ("hermes", ".hermes") else parent
            out.append((c, profile))
    return out


def _clean(text, limit):
    if not text:
        return ""
    t = re.sub(r"\s+", " ", str(text)).strip()
    # 프롬프트 주입/컨텍스트 덤프가 첫 메시지에 통째로 들어오는 경우 대비
    for marker in ("# Relevant memory", "<system", "[OUT-OF-BAND", "EXTREMELY_IMPORTANT"):
        i = t.find(marker)
        if i > 40:
            t = t[:i].strip()
    return (t[:limit] + "…") if len(t) > limit else t


def _collect_db(db, profile):
    uri = "file:" + db.replace("\\", "/") + "?mode=ro"
    con = sqlite3.connect(uri, uri=True, timeout=3)
    try:
        con.text_factory = str
        rows = con.execute(
            "select id, title, model, cwd, started_at, last_activity_at, "
            "message_count, source, hidden from sessions "
            "where coalesce(hidden,0)=0"
        ).fetchall()
        keep = [r for r in rows if r[0] and (r[6] or 0) >= 1 and (r[1] or r[6] or 0)]
        ids = [r[0] for r in keep]
        first_msg = {}
        if ids:
            # 세션별 첫 사용자 메시지 한 방 쿼리
            q = ("select m.session_id, m.content from messages m join "
                 "(select session_id, min(id) mid from messages "
                 "where role='user' group by session_id) x on m.id=x.mid "
                 "where m.session_id in (%s)" % ",".join("?" * len(ids)))
            for sid, content in con.execute(q, ids):
                first_msg[sid] = content
        out = []
        for sid, title, model, cwd, started, last, msgc, source, _h in keep:
            if not started:
                continue
            desc = _clean(first_msg.get(sid), 200)
            ttl = (title or "").strip() or desc[:60] or sid[:16]
            meta = {k: str(v) for k, v in
                    (("model", model), ("msgs", msgc), ("src", source)) if v}
            if profile:
                meta["profile"] = profile
            out.append({
                "agent": NAME, "id": sid,
                "title": _clean(ttl, 80), "desc": desc,
                "cwd": cwd or "", "start": float(started),
                "last": float(last or started),
                "resume": "hermes --resume %s" % sid,
                "meta": meta,
            })
        return out
    finally:
        con.close()


def collect():
    out, seen = [], set()
    for db, profile in _db_paths():
        try:
            for r in _collect_db(db, profile):
                if r["id"] in seen:
                    continue
                seen.add(r["id"])
                out.append(r)
        except sqlite3.Error:
            # 잠기거나 깨진 프로필 db는 건너뛰되 sync 전체는 살린다
            continue
    return out
