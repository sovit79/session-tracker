"""월별 MD 렌더. 매 sync 마다 인덱스 전체에서 월 파일을 재생성한다 —
업서트/이월/날짜 수정 문제가 "전부 다시 쓰기" 한 줄로 사라진다."""
import datetime as dt
import os
import re

from . import store

WEEKDAY_KO = ["월", "화", "수", "목", "금", "토", "일"]
AGENT_MARK = {"hermes": "Hermes", "codex": "Codex", "claude": "Claude",
              "openclaw": "OpenClaw", "jcode": "jcode", "gemini": "Gemini",
              "pi": "pi", "continue": "Continue", "roo": "Roo Code",
              "cline": "Cline", "kilo": "Kilo", "amazonq": "Amazon Q",
              "qwen": "Qwen Code", "iflow": "iFlow"}


def md_escape(s):
    if not s:
        return ""
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(s))
    return s.replace("|", "\\|")


def month_of(epoch):
    return dt.datetime.fromtimestamp(float(epoch)).strftime("%Y-%m")


def day_of(epoch):
    return dt.datetime.fromtimestamp(float(epoch)).strftime("%Y-%m-%d")


def render_entry(r):
    mark = AGENT_MARK.get(r["agent"], r["agent"].title())
    lines = ["### %s · %s" % (mark, md_escape(r.get("title") or r["id"][:12]))]
    if r.get("desc"):
        lines.append("- 내용: %s" % md_escape(r["desc"]))
    lines.append("- 재개: `%s`" % (r.get("resume") or r["id"]))
    span = "%s → %s" % (store.fmt_ts(r["start"], full=False),
                        store.fmt_ts(r["last"], full=False))
    meta = r.get("meta") or {}
    extras = ["%s %s" % (k, v) for k, v in meta.items() if v not in ("", None, 0)]
    lines.append("- 시간: %s%s" % (span, (" · " + " · ".join(extras)) if extras else ""))
    if r.get("cwd"):
        lines.append("- 경로: `%s`" % r["cwd"])
    return "\n".join(lines)


def render_month(month, agent, recs, warnings):
    days = {}
    for r in recs:
        days.setdefault(day_of(r["start"]), []).append(r)
    head = [
        "# %s · %s — 세션 로그" % (AGENT_MARK.get(agent, agent), month),
        "",
        "> 자동 생성: `sessiontracker sync` · 마지막 동기화 %s · 세션 %d개" % (
            store.now_iso().replace("T", " "), len(recs)),
        "> 이 파일을 손으로 편집하지 말 것 — 동기화마다 통째로 다시 쓰인다.",
    ]
    if warnings:
        head.append("> 이번 동기화 경고: %s" % "; ".join(warnings))
    body = []
    for day in sorted(days, reverse=True):
        d = dt.datetime.strptime(day, "%Y-%m-%d")
        body.append("\n## %s (%s)\n" % (day, WEEKDAY_KO[d.weekday()]))
        for r in sorted(days[day], key=lambda x: x["start"], reverse=True):
            body.append(render_entry(r) + "\n")
    return "\n".join(head) + "\n" + "\n".join(body) + ""


def write_all_months(records, warnings):
    """index 레코드 전체에서 <home>/<agent>/YYYY-MM.md 를 재생성. 구 파일 정리."""
    grouped = {}
    for r in records:
        try:
            m = month_of(r["start"])
        except (ValueError, OSError):
            continue
        grouped.setdefault(r["agent"], {}).setdefault(m, []).append(r)
    written = []
    for agent, months in sorted(grouped.items()):
        d = store.agent_dir(agent)
        for month, recs in sorted(months.items()):
            path = os.path.join(d, month + ".md")
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(render_month(month, agent, recs, warnings))
            written.append((agent, month, len(recs)))
        keep = {m + ".md" for m in months}
        for fn in os.listdir(d):
            if re.fullmatch(r"\d{4}-\d{2}\.md", fn) and fn not in keep:
                os.remove(os.path.join(d, fn))
    #이번 스캔에 아예 없는 에이전트 폴더의 월 파일도 정리
    home = store.data_home()
    if os.path.isdir(home):
        for entry in os.listdir(home):
            p = os.path.join(home, entry)
            if os.path.isdir(p) and entry not in grouped:
                for fn in os.listdir(p):
                    if re.fullmatch(r"\d{4}-\d{2}\.md", fn):
                        os.remove(os.path.join(p, fn))
    return written
