"""비밀 스캔: 전 파일에서 토큰성 문자열 패턴을 찾는다. 0건이어야 통과."""
import os
import re
import sys

PAT = re.compile(r"(sk-[A-Za-z0-9_\-]{12,}|Bearer\s+[A-Za-z0-9\-_.]{16,}|xox[bap]-[A-Za-z0-9\-]{10,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})", re.S)
hits = 0
for dirpath, dns, fns in os.walk(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))):
    dns[:] = [d for d in dns if d not in (".git", "__pycache__", "node_modules", "months", "bin")]
    for fn in fns:
        p = os.path.join(dirpath, fn)
        if os.path.getsize(p) > 2_000_000:
            continue
        try:
            t = open(p, "rb").read().decode("utf-8", "replace")
        except OSError:
            continue
        for m in PAT.finditer(t):
            hits += 1
            print("HIT %s: %s" % (p, m.group(0)[:40]))
print("secret scan:", "FAIL" if hits else "PASS (0 hits)")
sys.exit(1 if hits else 0)
