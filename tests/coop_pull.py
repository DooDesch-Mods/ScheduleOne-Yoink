"""#23: the host resolves, and moves, a car a co-op client pulls with the winch.

usage: python -I Yoink/tests/coop_pull.py <host slot> <client slot>
Needs a co-op pair (duo.ps1 -Build Yoink -Join) with the Yoink DEBUG build in both slots.

Round 1: the host stands on open ground and spawns a car 8 m ahead (`yoink test 8`, a networked spawn). The client
stands 9 m from it, hooks the nearest car (`yoink nearest 15`) and pulls (`yoink pull 4`).
Round 2: the same with a car that came with the save. The pull target is whichever car the client's hook took, found
by its network id, so a neighbouring car cannot be mistaken for it.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import cars, check, finish, log_grep, run, s1  # noqa: E402

host = sys.argv[1] if len(sys.argv) > 1 else "mptest2"
client = sys.argv[2] if len(sys.argv) > 2 else "mptest3"

OPEN_GROUND = ("60", "6", "-100")   # a sidewalk with room for a car in every direction


def client_pulls_nearest(label):
    """The client hooks the nearest car and pulls. Returns that car (as the client lists it) and the host's logged lines."""
    near = cars(client, 1)
    if not check(label + ": the client sees a car next to it", len(near) >= 1):
        return None, []
    car = near[0]
    start = pos_on_host(car["nid"])
    run(client, "yoink drop")
    run(client, "yoink set break 60")
    mark = len(log_grep(host, "[Net]").splitlines())
    hooked = run(client, "yoink nearest 15")
    check(label + ": client hooked a vehicle", "hooked" in hooked and "vehicle" in hooked,
          hooked.strip().splitlines()[0] if hooked.strip() else "")
    pulled = run(client, "yoink pull 4")
    check(label + ": client handed the pull to the host", "[host pulls]" in pulled)
    time.sleep(6)
    run(client, "yoink drop")
    end = pos_on_host(car["nid"])
    car["moved"] = math.dist(start, end) if start and end else -1
    return car, log_grep(host, "[Net]").splitlines()[mark:]


def pos_on_host(nid):
    found = [c for c in cars(host, 60) if c["nid"] == nid]
    return found[0]["pos"] if found else None


def stand_client_near(pos, others, gap=7):
    """Puts the client `gap` m from `pos`, on the side with the most room to every other car."""
    x, y, z = pos
    spots = [(x + gap, z), (x - gap, z), (x, z + gap), (x, z - gap)]
    best = max(spots, key=lambda s: min([math.hypot(s[0] - o[0], s[1] - o[2]) for o in others] or [999]))
    s1(client, "cam", "release")
    s1(client, "tp", str(best[0]), str(y + 2), str(best[1]))
    time.sleep(4)


# Round 1: a car the host spawns while the client is in the world.
s1(host, "tp", "--yaw", "150", *OPEN_GROUND)
time.sleep(4)
run(host, "yoink drop")
known = {c["nid"] for c in cars(host, 80)}
run(host, "yoink test 8")
time.sleep(3)
everything = cars(host, 80)
fresh = [c for c in everything if c["nid"] not in known]
if check("host spawned exactly one new car", len(fresh) == 1, str(fresh[:1])):
    others = [c["pos"] for c in everything if c["nid"] != fresh[0]["nid"] and c["dist"] < 60]
    stand_client_near(fresh[0]["pos"], others)
    car, lines = client_pulls_nearest("fresh car")
    if car is not None:
        check("fresh car: the client hooked the spawned car", car["nid"] == fresh[0]["nid"], "nid %d" % car["nid"])
        check("fresh car: host resolved the pull target", any("host resolved pull target 'V:%d'" % car["nid"] in l for l in lines), "nid %d" % car["nid"])
        check("fresh car: no 'cannot resolve' on the host", not any("cannot resolve pull target" in l for l in lines))
        check("fresh car: the car moved on the host", car["moved"] > 1.0, "moved %.2f m" % car["moved"])

# Round 2: a car that was in the save: the first parked one the client lists that is not at the test spot.
saved = [c for c in cars(client, 60) if "parked" in c["flags"] and "hidden" not in c["flags"] and c["dist"] > 20]
if check("the save has a parked car to try", len(saved) >= 1) and saved:
    stand_client_near(saved[0]["pos"], [c["pos"] for c in cars(client, 60) if c["nid"] != saved[0]["nid"] and c["dist"] < 80])
    car, lines = client_pulls_nearest("saved car")
    if car is not None:
        check("saved car: host resolved the pull target", any("host resolved pull target 'V:%d'" % car["nid"] in l for l in lines), "nid %d" % car["nid"])
        check("saved car: no 'cannot resolve' on the host", not any("cannot resolve pull target" in l for l in lines))

finish()
