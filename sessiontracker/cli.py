"""sessiontracker CLI."""
import argparse
import glob
import os
import re
import subprocess
import sys

from . import __version__, sched, store
from .adapters import REGISTRY, scan_all
from .render import write_all_months

MONTH_RE = re.compile(r"^\d{4}-\d{2}$")


def _out(s=""):
    try:
        print(s)
    except UnicodeEncodeError:
        print(s.encode("utf-8", "replace").decode("utf-8", "replace"))


def do_sync(quiet=False):
    warnings = []

    def warn(m):
        warnings.append(m)

    records = scan_all(warn)
    if not records and not quiet:
        _out("세션을 하나도 찾지 못했다 — 지원 에이전트설치가 없거나 경로가 다르다.")
    index = store.load_index()
    merged = store.merge_records(index.get("sessions", []), records)
    live = {store.key_of(r) for r in records}
    # 에이전트에서 사라진(삭제된) 세션은 인덱스에서도 제거
    merged = [r for r in merged if store.key_of(r) in live]
    index = {"updated": store.now_iso(), "sessions": merged}
    store.save_index(index)
    written = write_all_months(merged, warnings)
    s = store.load_settings()
    s["last_sync"] = index["updated"]
    s["warnings"] = warnings
    store.save_settings(s)
    if not quiet:
        total = len(merged)
        _out("동기화 완료: 세션 %d개 → %s" % (
            total,
            ", ".join("%s/%s:%d" % w for w in written) or "없음"))
        _out("위치: %s" % store.data_home())
        if warnings:
            _out("경고: " + "; ".join(warnings))
    return 0


def do_months():
    home = store.data_home()
    rows = []
    if os.path.isdir(home):
        for agent in sorted(os.listdir(home)):
            d = os.path.join(home, agent)
            if not os.path.isdir(d):
                continue
            files = sorted(glob.glob(os.path.join(d, "*.md")))
            if files:
                rows.append((agent, files, d))
    if not rows:
        _out("월 파일이 없다 (%s). 먼저 `sessiontracker sync` 를 실행할 것." % home)
        return 1
    _out("저장 위치: %s" % home)
    _out("")
    for agent, files, d in rows:
        total = 0
        parts = []
        for p in files:
            with open(p, encoding="utf-8") as f:
                n = f.read().count("\n### ")
            total += n
            parts.append("%s(%d)" % (os.path.basename(p)[:-3], n))
        _out("  %-9s %3d세션  %s" % (agent, total, " ".join(parts)))
        _out("            → sessiontracker view <월> --agent %s" % agent)
    return 0


def _load(path, agent=None):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not agent:
        return text
    kept, drop = [], False
    for line in text.splitlines(keepends=True):
        if line.startswith("### "):
            drop = not line.lower().startswith("### %s " % agent.lower()) \
                and ("· %s " % agent).lower() not in line.lower() \
                and (agent.lower() + " ·") not in line.lower()
        if not drop:
            kept.append(line)
    return "".join(kept)


def do_view(month, agent=None):
    if not MONTH_RE.match(month):
        _out("형식: YYYY-MM (예: %s)" % store.now_iso()[:7])
        return 2
    home = store.data_home()
    fn = month + ".md"
    if agent:
        d = os.path.join(home, agent.lower())
        p = os.path.join(d, fn)
        if not os.path.isfile(p):
            _out("그 달 파일이 없다: %s  (`sessiontracker` 로 목록)" % p)
            return 1
        _out(_load(p))
        return 0
    found = []
    if os.path.isdir(home):
        for a in sorted(os.listdir(home)):
            p = os.path.join(home, a, fn)
            if os.path.isfile(p):
                found.append((a, p))
    if not found:
        _out("%s 월 세션이 없다 (%s)  — `sessiontracker` 로 월 목록 확인" % (month, home))
        return 1
    out = []
    for a, p in found:
        out.append(_load(p))
        out.append("")
    _out("\n".join(out))
    return 0


def do_search(term, month=None):
    index = store.load_index()
    t = term.lower()
    hits = [r for r in index.get("sessions", [])
            if t in (r.get("title", "") + " " + r.get("desc", "") + " " + r.get("id", "")).lower()
            and (not month or store.month_of(r["start"]) == month)]
    if not hits:
        _out("검색 결과 없음: %s" % term)
        return 1
    for r in sorted(hits, key=lambda x: x["start"], reverse=True)[:40]:
        _out("[%-8s] %s  %s" % (r["agent"], store.fmt_ts(r["start"]), r.get("title", "")))
        _out("           %s" % (r.get("resume") or ""))
    _out("\n총 %d건" % len(hits))
    return 0


def do_status():
    s = store.load_settings()
    found, detail = sched.task_status()
    d = store.data_home()
    files = sorted(glob.glob(os.path.join(d, "*", "*.md")))
    _out("sessiontracker %s" % __version__)
    _out("데이터     : %s" % d)
    _out("월 파일    : %s" % (", ".join(
        "%s/%s" % (os.path.basename(os.path.dirname(p)), os.path.basename(p)[:-3])
        for p in files) or "없음"))
    _out("마지막 sync: %s" % s.get("last_sync", "실행적 없음"))
    if s.get("warnings"):
        _out("마지막 경고: %s" % "; ".join(s["warnings"]))
    _out("30분 자동동기화: %s (%s)" % ("ON" if found else "OFF", detail))
    if not found:
        _out("  등록: sessiontracker install")
    return 0


def do_agents():
    for mod in REGISTRY:
        try:
            n = len(mod.collect())
            _out("  %-9s %d 세션" % (mod.NAME, n))
        except Exception as e:
            _out("  %-9s 확인 불가: %s" % (mod.NAME, e))
    return 0


def do_install(interval):
    rc = do_sync()
    if os.name == "nt":
        ok, msg, wrapper = sched.install_windows(interval)
    else:
        ok, msg, wrapper = sched.install_posix(interval)
    _out("스케줄(%d분): %s — %s" % (interval, "OK" if ok else "실패", msg))
    shim_dir = sched.bin_dir()
    os.makedirs(shim_dir, exist_ok=True)
    if os.name == "nt":
        shim = os.path.join(shim_dir, "sessiontracker.cmd")
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        py = sys.executable or "python"
        with open(shim, "w", encoding="mbcs") as f:
            f.write("@echo off\r\nset PYTHONPATH=%s\r\n\"%s\" -X utf8 -m sessiontracker %%*\r\n"
                    % (root, py))
    else:
        shim = os.path.join(shim_dir, "sessiontracker")
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(shim, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\nPYTHONPATH=%s exec %s -m sessiontracker \"$@\"\n"
                    % (root, sys.executable or "python3"))
        os.chmod(shim, 0o755)
    _out("shim: %s  ← 이 폴더를 PATH 에 추가하면 된다" % shim)
    return rc if ok else 1


def do_uninstall():
    ok, msg = sched.uninstall_windows() if os.name == "nt" else sched.uninstall_posix()
    _out("스케줄 제거: %s — %s" % ("OK" if ok else "실패", msg))
    return 0


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    argv = list(sys.argv[1:] if argv is None else argv)
    # 편이: 맨 인자가 YYYY-MM 이면 view 로 Treat
    if argv and MONTH_RE.match(argv[0]):
        argv = ["view"] + argv
    if argv and argv[0] in ("--version", "-V"):
        _out(__version__)
        return 0
    ap = argparse.ArgumentParser(
        prog="sessiontracker",
        description="모든 코딩 에이전트(Hermes/Codex/Claude/OpenClaw)의 세션을 "
                    "월별 MD로 추적·재개. 월을 치면 그 달 로그가 나온다: `sessiontracker 2026-12`")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("sync", help="전체 스캔 후 월 파일 재생성")
    p.add_argument("--quiet", action="store_true")
    p = sub.add_parser("view", help="그 달 MD 출력")
    p.add_argument("month")
    p.add_argument("--agent", help="에이전트로 필터 (hermes|codex|claude|openclaw)")
    p = sub.add_parser("search", help="제목/내용/id 검색")
    p.add_argument("term")
    p.add_argument("-m", "--month")
    sub.add_parser("months", help="볼 수 있는 달 목록 (기본)")
    sub.add_parser("status", help="마지막 동기화·스케줄 확인")
    sub.add_parser("agents", help="감지된 에이전트/세션 수")
    p = sub.add_parser("install", help="첫 동기화 + %d분 주기 스케줄 등록" % 30)
    p.add_argument("--interval", type=int, default=30, help="분 (기본 30)")
    sub.add_parser("uninstall", help="스케줄 제거 (데이터는 남긴다)")
    sub.add_parser("path", help="데이터 폴더 열어보기")
    a = ap.parse_args(argv)
    if a.cmd in (None, "months"):
        return do_months()
    if a.cmd == "sync":
        return do_sync(a.quiet)
    if a.cmd == "view":
        return do_view(a.month, a.agent)
    if a.cmd == "search":
        return do_search(a.term, a.month)
    if a.cmd == "status":
        return do_status()
    if a.cmd == "agents":
        return do_agents()
    if a.cmd == "install":
        return do_install(a.interval)
    if a.cmd == "uninstall":
        return do_uninstall()
    if a.cmd == "path":
        d = store.data_home()
        _out(d)
        opener = "start" if os.name == "nt" else ("open" if sys.platform == "darwin" else "xdg-open")
        subprocess.Popen("%s %s" % (opener, '"%s"' % d), shell=True)
        return 0
    ap.print_help()
    return 2
