"""30분 주기 스케줄 등록. Windows=Task Scheduler(schtasks), POSIX=cron."""
import os
import subprocess
import sys

TASK_NAME = "SessionTracker-Sync"


def runner_cmd():
    """sync 를 실행하는 단일 커맨드 문자열 (파이썬 절대경로 + PYTHONPATH 포함)."""
    py = sys.executable
    if not py:
        py = "python"
    return '"%s" -X utf8 -m sessiontracker sync --quiet' % py, py


def bin_dir():
    return os.path.join(store_home(), "bin")


def store_home():
    from . import store
    return store.data_home()


def install_windows(interval_min):
    tr, py = runner_cmd()
    bd = bin_dir()
    os.makedirs(bd, exist_ok=True)
    wrapper = os.path.join(bd, "sync.cmd")
    with open(wrapper, "w", encoding="ascii") as f:
        f.write("@echo off\r\nset PYTHONPATH=%s\r\n%s\r\n" % (
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), tr))
    r = subprocess.run(
        ["schtasks", "/create", "/f", "/tn", TASK_NAME,
         "/tr", '"%s"' % wrapper, "/sc", "minute", "/mo", str(interval_min)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = r.returncode == 0
    return ok, (r.stdout or r.stderr).strip(), wrapper


def install_posix(interval_min):
    line = "*/%d * * * * PYTHONPATH=%s %s -m sessiontracker sync --quiet" % (
        interval_min, os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        sys.executable or "python3")
    cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    existing = cur.stdout if cur.returncode == 0 else ""
    if "sessiontracker sync" in existing:
        return True, "cron 항목 이미 존재", line
    new = existing.rstrip("\n") + "\n" + line + "\n"
    p = subprocess.run(["crontab", "-"], input=new, text=True, capture_output=True)
    return p.returncode == 0, p.stderr.strip() or "등록됨", line


def uninstall_windows():
    r = subprocess.run(["schtasks", "/delete", "/f", "/tn", TASK_NAME],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode == 0, (r.stdout or r.stderr).strip()


def uninstall_posix():
    cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    if cur.returncode != 0:
        return True, "cron 항목 없음"
    kept = [l for l in cur.stdout.splitlines() if "sessiontracker sync" not in l]
    p = subprocess.run(["crontab", "-"], input="\n".join(kept) + "\n",
                       text=True, capture_output=True)
    return p.returncode == 0, "제거됨"


def task_status():
    if os.name != "nt":
        cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        found = cur.returncode == 0 and "sessiontracker sync" in cur.stdout
        return found, "cron" if found else "cron 항목 없음"
    r = subprocess.run(["schtasks", "/query", "/tn", TASK_NAME],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode == 0, TASK_NAME if r.returncode == 0 else "작업 없음"
