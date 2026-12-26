"""Shop by aisle: the order of the list, learned from the order things are ticked in the shop. Pure functions, no location.

kitchens.stores = {"current": "s1", "list": [{"id", "name", "trips", "rank": {grocery: [sum, count]}, "manual": [aisle keys] or None}]}
weeks.trail = [[grocery, epoch seconds, user id]], the ticks of this shop in order; it is emptied once learned from.

One trip = the ticks of whoever ticked most (two people in two aisles would mix the order), without the cupboard and "at home"
lines, which are ticked in the kitchen. A trip counts with MIN_ITEMS things over at least MIN_SECONDS (ticking everything at the
till says nothing). From NEEDED trips on, the list follows the learned order; "manual" (moved by hand) always wins.
"""
from . import Recipes as R

NEEDED = 2
MIN_ITEMS = 5
MIN_SECONDS = 120
MAX_STORES = 6
HOME = ("cupboard", "home")
FIRST: dict = {"id": "s1", "name": "My usual shop", "trips": 0, "rank": {}, "manual": None}
LABELS = dict(R.AISLES)
WALK = [a for a, _ in R.AISLES if a not in HOME]


def load(stores) -> dict:
    d: dict = stores if isinstance(stores, dict) and stores.get("list") else {"current": "s1", "list": [FIRST]}
    return {"current": d["current"], "list": [dict(s, rank=dict(s.get("rank") or {})) for s in d["list"]]}


def current(d):
    return next((s for s in d["list"] if s["id"] == d["current"]), d["list"][0])


def trips(stores):
    return current(load(stores))["trips"]


def one_trip(trail):
    """The groceries of one shop in the order they went in the basket, or None when it teaches nothing."""
    ticks = [e for e in (trail or []) if e[0] in R.GROCERIES and R.GROCERIES[e[0]][2] not in HOME]
    if not ticks:
        return None
    who = [e[2] for e in ticks]
    most = max(sorted(set(who)), key=who.count)
    mine = sorted((e for e in ticks if e[2] == most), key=lambda e: e[1])
    if len(mine) < MIN_ITEMS or mine[-1][1] - mine[0][1] < MIN_SECONDS:
        return None
    return [e[0] for e in mine]


def learn(stores, trail):
    """The stores value with this trip added to the current shop, or None when there's nothing to learn."""
    seq = one_trip(trail)
    if not seq:
        return None
    d = load(stores)
    s = current(d)
    for i, g in enumerate(seq):
        total, n = s["rank"].get(g, [0, 0])
        s["rank"][g] = [round(total + i / float(len(seq) - 1), 4), n + 1]
    s["trips"] += 1
    return d


def order_of(store):
    """(aisle keys in order, {grocery: place}) for one shop; the standard walk until enough trips."""
    place = {g: t / float(n) for g, (t, n) in store["rank"].items() if g in R.GROCERIES} if store["trips"] >= NEEDED else {}
    by = {}
    for g, v in place.items():
        by.setdefault(R.GROCERIES[g][2], []).append(v)
    mean = {a: sum(v) / len(v) for a, v in by.items()}
    aisles = list(WALK)
    if store.get("manual"):
        aisles = [a for a in store["manual"] if a in WALK] + [a for a in WALK if a not in store["manual"]]
    elif mean:
        known = sorted((a for a in WALK if a in mean), key=lambda a: mean[a])
        spots = [i for i, a in enumerate(WALK) if a in mean]     # aisles never shopped keep their usual place
        for i, a in zip(spots, known):
            aisles[i] = a
    return aisles, place


def arrange(lst, stores):
    """A shopping list (Planner.shopping) in the current shop's order: aisles first, then things inside an aisle."""
    s = current(load(stores))
    aisles, place = order_of(s)
    rank = {a: i for i, a in enumerate(aisles)}
    lst["aisles"].sort(key=lambda a: rank.get(a["key"], 90 + (a["key"] == "home")))
    if place:
        for a in lst["aisles"]:
            if a["key"] in rank:
                n = len(a["items"])
                usual = {i["key"]: j / float(n) for j, i in enumerate(a["items"])}
                mean = [place[i["key"]] for i in a["items"] if i["key"] in place]
                mid = sum(mean) / len(mean) if mean else 0
                a["items"].sort(key=lambda i: (place.get(i["key"], mid), usual[i["key"]]))
    return lst


def summary(stores):
    d = load(stores)
    s = current(d)
    return {"id": s["id"], "name": s["name"], "trips": s["trips"], "needed": NEEDED, "learned": s["trips"] >= NEEDED or bool(s.get("manual")),
            "moved": bool(s.get("manual")), "aisles": [{"key": a, "label": LABELS[a]} for a in order_of(s)[0]],
            "stores": [{"id": x["id"], "name": x["name"]} for x in d["list"]]}


def change(stores, action, value=None):
    """pick <id> · name <text> · move [aisle, -1|1] · forget · add <name> · drop <id>. (new value, error text)"""
    d = load(stores)
    s = current(d)
    if action == "pick" and any(x["id"] == value for x in d["list"]):
        d["current"] = value
    elif action == "name" and value:
        s["name"] = value
    elif action == "move" and isinstance(value, (list, tuple)) and len(value) == 2 and value[0] in WALK and value[1] in (-1, 1):
        aisles = order_of(s)[0]
        i = aisles.index(value[0])
        j = min(max(i + value[1], 0), len(aisles) - 1)
        aisles[i], aisles[j] = aisles[j], aisles[i]
        s["manual"] = aisles
    elif action == "forget":
        s.update(trips=0, rank={}, manual=None)
    elif action == "add" and value:
        if len(d["list"]) >= MAX_STORES:
            return None, "That's plenty of shops, love. Drop one first."
        new = "s%d" % (1 + max(int(x["id"][1:]) for x in d["list"]))
        d["list"].append(dict(FIRST, id=new, name=value, rank={}))
        d["current"] = new
    elif action == "drop" and len(d["list"]) > 1 and any(x["id"] == value for x in d["list"]):
        d["list"] = [x for x in d["list"] if x["id"] != value]
        if d["current"] == value:
            d["current"] = d["list"][0]["id"]
    else:
        return None, "That didn't work, love. Try again?"
    return d, None
