"""Shared helpers for the Yoink in-game checks: drive a running slot through Workspace/tools/bridge/s1.py.

Run with the Yoink DEBUG build in the slot (session.ps1 / duo.ps1 -Build Yoink builds it). Every check prints
PASS or FAIL; the script exits 1 when any check failed.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S1 = os.path.join(ROOT, "Workspace", "tools", "bridge", "s1.py")

_results = []


def s1(slot, *args, timeout=60):
    """Runs s1.py against a slot and returns its stdout (stderr appended)."""
    proc = subprocess.run([sys.executable, "-I", S1, "--slot", slot, *args],
                          capture_output=True, text=True, timeout=timeout)
    return (proc.stdout or "") + (proc.stderr or "")


def run(slot, command):
    """Console command, waits for it and returns the log lines it wrote."""
    return s1(slot, "run", command)


def log_grep(slot, pattern, n=4000):
    return s1(slot, "log", "--grep", pattern, "-n", str(n))


def check(name, ok, detail=""):
    _results.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + name + ("  - " + detail if detail else ""))
    return bool(ok)


def finish():
    failed = _results.count(False)
    print("===== %d PASS, %d FAIL" % (len(_results) - failed, failed))
    sys.exit(1 if failed else 0)


def cars(slot, count=6):
    """Rows of `yoink cars`: dict(dist, name, pos, nid, flags) nearest first."""
    out = run(slot, "yoink cars %d" % count)
    rows = []
    seen = set()
    for line in out.splitlines():
        m = re.search(r"\[Yoink\]\s+(\d+)m (\S+) @(-?[\d.]+),(-?[\d.]+),(-?[\d.]+) nid=(-?\d+)(.*)", line)
        if not m or "[Unity]" in line:
            continue
        key = (m.group(2), m.group(6))
        if key in seen:
            continue
        seen.add(key)
        rows.append({"dist": int(m.group(1)), "name": m.group(2),
                     "pos": (float(m.group(3)), float(m.group(4)), float(m.group(5))),
                     "nid": int(m.group(6)), "flags": m.group(7)})
    return rows
