"""#28: the winch is on a hardware shelf, and the shelf is the one the player means.

usage: python -I Yoink/tests/shop.py <slot>
Needs a running slot with the Yoink DEBUG build and a loaded save.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import check, finish, log_grep, run  # noqa: E402

slot = sys.argv[1] if len(sys.argv) > 1 else "mptest2"

out = run(slot, "yoink shops")
print(out)
listed = [l for l in out.splitlines() if "[winch]" in l and "[Unity]" not in l]
names = [re.sub(r".*\[winch\]\s*", "", l).split(" (")[0].strip() for l in listed]

check("winch is registered as an item", "winch registered" in log_grep(slot, "winch registered"))
check("the listing step logged its result", "[Shop] winch listed in" in log_grep(slot, "[Shop]"))
check("winch is on at least one shelf", len(names) >= 1, ", ".join(names))
check("winch is in a hardware shop", any("hardware" in n.lower() for n in names), ", ".join(names))
check("no listing error in the log", "listing failed" not in log_grep(slot, "[Shop]"))
finish()
