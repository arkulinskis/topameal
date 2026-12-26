"""Ask Mom: everything beyond the plain week. Each one is a single suggestion and a way to say no.

  allergy lock        get_locks, add_lock, remove_lock           (Allergens.py; the checks live in Planner.fits and Kitchen._enforce)
  what's left         left_start, left_ideas, left_cook          (Match.finish)
  on special          flyer_ideas, flyer_take, flyer_week        (Match.special_swap)
  family votes        open_ballot, my_ballot, get_ballot*, cast_vote*, use_votes      (* = no account needed; table ballots)
  Sunday 40 minutes   sunday                                     (Prep.plan)
  good weeks          good_weeks, keep_week, repeat_week         (weeks.saved = {"at", "name", "prep"})
  my shop             store_change                               (Stores.py; the order is learned in Kitchen.set_shopped)
  sponsored recipes   get_sponsored, admin_sponsors, admin_save_sponsor, admin_sponsor_active, admin_delete_sponsor
Once a Stripe key is set, the one-time unlock covers the whole kitchen: more than FREE_GOOD kept weeks, more than FREE_SUNDAYS
Sunday plans, more than one shop. The lock, votes, leftovers, specials, swaps, the list and sharing are always free.
"""
import datetime as dt
import re
import secrets

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import Allergens as A
from . import Kitchen as K
from . import Lifetime
from . import Match
from . import Planner as P
from . import Prep
from . import Recipes as R
from . import Stores
from . import common as C

FREE_GOOD = 2
FREE_SUNDAYS = 2
BALLOT_DAYS = 7
BALLOT_SIZE = 8
MAX_VOTES = 24
STORAGE = "https://www.canada.ca/en/health-canada/services/general-food-safety-tips/safe-food-storage.html"


def unlocked(k):
    """The one-time unlock belongs to the kitchen: one person paid, everyone cooking there has it."""
    return any(Lifetime.unlocked(u) for u in K.members(k)) if Lifetime.gate_on() else True


def paid(feature, message):
    out = C.fail(message)
    out["paid"] = feature
    return out


def _here(today):
    user = C.require_user()
    return user, K.kitchen_row(user), K.today_of(today)


def _groceries(values):
    return [g for g in dict.fromkeys(values if isinstance(values, (list, tuple)) else []) if isinstance(g, str) and g in R.GROCERIES][:40]


def _toppers(values):
    return [t for t in dict.fromkeys(values if isinstance(values, (list, tuple)) else []) if isinstance(t, str) and t in R.BY_KEY][:60]


def _card(key, lock, **more):
    return dict(P.topper_card(P.topper(key, lock)), **more)


def _names(gs):
    return [Match.nice(g) for g in gs]


@anvil.server.callable(require_user=True)
def get_ask(today=None):
    """The Ask Mom page: what to say on each line, nothing more."""
    user, k, today = _here(today)
    w = K.current_week(user, k, today)
    b = _ballot(k)
    kp = K.kitchen_plain(k)
    sp = _sponsored(kp)
    return C.ok(shopped=bool(w["shopped"]), left=len([s for s in (w["slots"] or []) if not s.get("cooked")]),
                votes=len(b["picks"] or []) if b else None, sponsor=sp["name"] if sp else None, lock=[A.name(x) for x in kp["lock"]])


# ------------------------------------------------------------------------------------------- allergy lock
def _locks(user, k):
    own = K.own_kitchen(user, create=False)
    entries = []
    for e in K.lock_entries(k):
        mine = e["by"] is None or e["by"] == user
        entries.append({"id": e.get("id"), "who": (e.get("who") or "") if mine or e.get("who") else "", "what": [A.name(x) for x in e.get("what") or []],
                        "keys": list(e.get("what") or []), "can": mine, "from": None if e["by"] is None else K.first_name(e["by"])})
    lock = K.lock_of(k)
    kp = K.kitchen_plain(k)
    return {"entries": entries, "options": A.options(), "lock": [A.name(x) for x in lock], "choice": len(P.candidates(kp, ())),
            "nights": kp["nights"], "shared": len(K.members(k)) > 1, "own": own == k}


@anvil.server.callable(require_user=True)
def get_locks():
    user = C.require_user()
    return C.ok(**_locks(user, K.kitchen_row(user)))


@tables.in_transaction
def _write_locks(row, fn):
    row["locks"] = fn(list(row["locks"] or []))


@anvil.server.callable(require_user=True)
def add_lock(what, who="", today=None):
    """Lock these allergens for this kitchen. The plan is checked at once; the reply says what came off it."""
    user, k, today = _here(today)
    keys = A.clean(what)
    if not keys:
        return C.fail("Tap what it is first, love. If it isn't there, I don't know it well enough to lock it.")
    who = C.text(who, 30)
    w = K.current_week(user, k, today)
    before = [s["key"] for s in (w["slots"] or []) if not s.get("cooked")]
    entry = {"id": secrets.token_hex(4), "who": who, "what": keys}

    def put(rows):
        if len(rows) >= 12:
            return rows
        for e in rows:
            if (e.get("who") or "").lower() == who.lower():
                e["what"] = A.clean(list(e.get("what") or []) + keys) or e.get("what")
                return rows
        return rows + [entry]
    _write_locks(k, put)
    if not set(keys) <= set(K.lock_of(k)):
        return C.fail("That's more people than I can keep locks for. Put the allergies together in one.")
    w = K.current_week(user, k, today)
    after = [s["key"] for s in (w["slots"] or []) if not s.get("cooked")]
    gone, new = [x for x in before if x not in after], [x for x in after if x not in before]
    note = "Locked. "
    if gone:
        note += "I took %s off this week%s." % (_and([R.name_of(x) for x in gone]), " and put %s on" % _and([R.name_of(x) for x in new]) if new else "")
        if w["shopped"]:
            note += " Check the list again: there are new things on it."
    else:
        note += "This week's dinners already leave it out."
    return C.ok(note=note, **_locks(user, k))


@anvil.server.callable(require_user=True)
def remove_lock(entry_id):
    """Take one person's lock off. Only from this kitchen, or your own one that you brought along."""
    user = C.require_user()
    k = K.kitchen_row(user)
    done = False
    for row in {id(x): x for x in (k, K.own_kitchen(user, create=False)) if x is not None}.values():
        if any(e.get("id") == entry_id for e in (row["locks"] or [])):
            _write_locks(row, lambda rows: [e for e in rows if e.get("id") != entry_id])
            done = True
    if not done:
        return C.fail("Only the person who brought that lock can take it off.")
    return C.ok(note="That lock is off.", **_locks(user, k))


def _and(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1] if names else ""


# ------------------------------------------------------------------------------------------- what's left in the fridge
def _bought(k, today):
    """{grocery: (day bought, still waiting?)} from the shops of the last two weeks. waiting = its dinner was never cooked."""
    out = {}
    for w in list(K._weeks(k))[:4]:
        if w["shopped"] is None or not 0 <= (today - w["shopped"]).days <= 14:
            continue
        cooked = {g for s in (w["slots"] or []) if s.get("cooked") and s["key"] in R.BY_KEY for g in P.ingredient_keys(R.BY_KEY[s["key"]])}
        for g in P.ticks(w["checked"]):
            if g in R.GROCERIES and g not in out:
                out[g] = (w["shopped"], g not in cooked)
    return out


def _age(g, day, today):
    """"ok" | "today" | "bin" | "look" for something bought that day. Meat and fish by Health Canada's days; the rest is for the eyes."""
    if g not in R.FRIDGE_DAYS:
        return "ok" if (today - day).days < R.GROCERIES[g][3] else "look"
    lo, hi = R.FRIDGE_DAYS[g]
    n = (today - day).days
    return "ok" if n < lo else "today" if n <= hi else "bin"


@anvil.server.callable(require_user=True)
def left_start(today=None):
    """What to tick: the usual fridge things, the ones still waiting from the last shop first and already ticked."""
    user, k, today = _here(today)
    lock, bought = K.lock_of(k), _bought(k, today)
    items = []
    for g in Match.FRIDGE:
        if A.breaks(g, lock):
            continue
        day, waiting = bought.get(g, (None, False))
        age = _age(g, day, today) if day else None
        items.append({"key": g, "name": Match.nice(g), "bought": C.iso(day) if day and waiting else None, "age": age if waiting else None,
                      "on": bool(waiting and age in ("ok", "today")), "days": R.FRIDGE_WORDS.get(g)})
    items.sort(key=lambda i: 0 if i["bought"] else 1)
    return C.ok(items=items, source=STORAGE)


@anvil.server.callable(require_user=True)
def left_ideas(have, refused=(), today=None, frozen=()):
    """Two dinners that finish what's there. frozen = things past their fridge days that were in the freezer: the person says so."""
    user, k, today = _here(today)
    kp, have = K.kitchen_plain(k), _groceries(have)
    if not have:
        return C.fail("Tick what's in there first, love.")
    bought = _bought(k, today)
    old = [g for g in have if g not in _groceries(frozen) and g in bought and bought[g][1] and _age(g, bought[g][0], today) == "bin"]
    have = [g for g in have if g not in old]
    keys, used = Match.finish(have, kp, exclude=_toppers(refused))
    out = []
    for key in keys:
        t = P.topper(key, kp["lock"])
        mine = P.ingredient_keys(t)
        out.append(_card(key, kp["lock"], uses=_names([g for g in have if g in mine]),
                         need=_names([g for g, _ in t["ing"] if g not in have and R.GROCERIES[g][2] != "cupboard"])))
    return C.ok(dinners=out, over=_names([g for g in have if g not in used]), old=_names(old),
                rules=[{"name": Match.nice(g), "days": R.FRIDGE_WORDS[g]} for g in have if g in R.FRIDGE_WORDS])


@anvil.server.callable(require_user=True)
def left_cook(keys, have=(), today=None):
    """"Cook these two": they go first on the plan, what's in the fridge counts as bought, the rest lands on the list."""
    user, k, today = _here(today)
    kp, keys = K.kitchen_plain(k), _toppers(keys)[:2]
    if not keys or any(not P.fits(R.BY_KEY[key], kp) for key in keys):
        return C.fail("One of those doesn't suit your kitchen any more. Ask me again.")
    w = K.current_week(user, k, today)
    slots = [dict(s) for s in (w["slots"] or [])]
    if slots and all(s.get("cooked") for s in slots):
        w = K._new_week(user, k, today, keys=[])
        slots = []
    slots = [{x: y for x, y in s.items() if x != "pin"} for s in slots if s.get("cooked") or s["key"] not in keys]
    slots += [{"key": key, "cooked": None, "pin": today.isoformat()} for key in keys]
    while len(slots) > P.MAX_NIGHTS:
        spare = [i for i, s in enumerate(slots) if not s.get("cooked") and s["key"] not in keys]
        if not spare:
            slots = [s for i, s in enumerate(slots) if i != 0]   # a full week of cooked dinners: the oldest makes room
            continue
        slots.pop(spare[-1])
    need = {g for key in keys for g in P.ingredient_keys(P.topper(key, kp["lock"]))}
    checked = P.ticks(w["checked"])
    for g in _groceries(have):
        if g in need:
            checked.setdefault(g, K.first_name(user))
    K._save(w, slots=P.order(slots), checked=checked)
    missing = [g for g in need if g not in checked and R.GROCERIES[g][2] != "cupboard"]
    note = "They're first on the plan. " + ("You still need %s: it's on the list." % _and(_names(sorted(missing))) if missing else "And you have everything.")
    return C.ok(note=note, missing=len(missing))


# ------------------------------------------------------------------------------------------- on special this week
@anvil.server.callable(require_user=True)
def flyer_ideas(picks=(), text="", refused=(), today=None):
    """Words from the person's own flyer (tapped, typed or pasted) -> one change to the plan."""
    user, k, today = _here(today)
    if C.rate_limited("flyer", 120, 3600):
        return C.fail("That's a lot of flyers for one hour, love.")
    found, missed = Match.read(text)
    sale = list(dict.fromkeys(_groceries(picks) + found))
    chips = [{"key": g, "name": Match.nice(g)} for g in Match.SPECIALS]
    kp = K.kitchen_plain(k)
    locked = [g for g in sale if A.breaks(g, kp["lock"])]
    sale = [g for g in sale if g not in locked]
    w = K.current_week(user, k, today)
    slots = list(w["slots"] or [])
    done = bool(w["shopped"]) or not [s for s in slots if not s.get("cooked")]
    swap = None
    if sale and not done:
        got = Match.special_swap(sale, slots, kp, _toppers(refused))
        if got:
            swap = {"off": got[0], "off_name": R.name_of(got[0]), "dinner": _card(got[1], kp["lock"]), "uses": _names(got[2])}
    on = {g for s in slots if s["key"] in R.BY_KEY for g in P.ingredient_keys(R.BY_KEY[s["key"]])}
    return C.ok(chips=chips, sale=[{"key": g, "name": Match.nice(g)} for g in sale], missed=missed, locked=_names(locked), done=done, swap=swap,
                already=_names([g for g in sale if g in on]))


@anvil.server.callable(require_user=True)
def flyer_take(off, on, today=None):
    """"Yes, change it": one dinner off, one on. (The one that goes is set aside, so it can come back.)"""
    user, k, today = _here(today)
    w = K.current_week(user, k, today)
    slots = [dict(s) for s in (w["slots"] or [])]
    i = K._find(slots, off, cooked=False)
    if i is None or on in [s["key"] for s in slots] or not P.fits(R.BY_KEY.get(on), K.kitchen_plain(k)):
        return C.fail("The plan has changed since then. Ask me again.")
    slots[i] = {"key": on, "cooked": None}
    nos = [dict(n) for n in (w["nos"] or []) if n["key"] not in (off, on)] + [{"key": off, "by": on, "auto": True}]
    K._save(w, slots=P.order(slots), nos=nos)
    return C.ok(note="%s is on, %s is set aside." % (R.name_of(on), R.name_of(off)))


@anvil.server.callable(require_user=True)
def flyer_week(sale, today=None):
    """Shopping already done: the next week, planned around what's on special."""
    user, k, today = _here(today)
    if C.rate_limited("new_plan", 20, 3600):
        return C.fail("That's a lot of new plans in one hour. Let's stick with this one for now, love.")
    kp, sale = K.kitchen_plain(k), _groceries(sale)
    old = K._latest(k)
    keys = P.pick(kp["nights"], kp, soft_exclude=[s["key"] for s in (old["slots"] if old else [])], have=sale, loved=K._loved(k))
    w = K._new_week(user, k, today, keys=keys)
    used = {g for key in keys for g in P.ingredient_keys(R.BY_KEY[key])} & set(sale)
    note = "Here's a week with %s in it." % _and(_names(sorted(used))) if used else "None of the specials fitted your kitchen, so it's an ordinary good week."
    return K._reply(user, w, k, today, note)


# ------------------------------------------------------------------------------------------- family votes
def _ballot(k):
    """The kitchen's open ballot, or None (they close by themselves after BALLOT_DAYS)."""
    rows = [b for b in app_tables.ballots.search(tables.order_by("created", ascending=False), kitchen=k) if not b["closed"]]
    return rows[0] if rows and (C.now() - rows[0]["created"]).days < BALLOT_DAYS else None


def _by_code(code):
    if not isinstance(code, str) or not re.match(r"^[A-Za-z0-9]{8,24}$", code):
        return None
    b = app_tables.ballots.get(code=code)
    return b if b is not None and b["kitchen"] is not None and not b["closed"] and (C.now() - b["created"]).days < BALLOT_DAYS else None


def _dinners(b):
    """The ballot's dinners that this kitchen may still have (a lock set after it opened counts too)."""
    kp = K.kitchen_plain(b["kitchen"])
    return [_card(key, kp["lock"]) for key in (b["keys"] or []) if P.fits(R.BY_KEY.get(key), kp)]


def _tally(b):
    out = {}
    for pick in b["picks"] or []:
        for key in pick:
            out[key] = out.get(key, 0) + 1
    return out


@anvil.server.callable(require_user=True)
def my_ballot(today=None):
    user, k, today = _here(today)
    b = _ballot(k)
    if b is None:
        return C.ok(open=False)
    t = _tally(b)
    cards = [dict(c, votes=t.get(c["key"], 0)) for c in _dinners(b)]
    return C.ok(open=True, code=b["code"], count=len(b["picks"] or []), dinners=cards)


@anvil.server.callable(require_user=True)
def open_ballot(today=None):
    """Eight dinners that suit this kitchen, and a link. Opening a new one closes the old one."""
    user, k, today = _here(today)
    if C.rate_limited("ballot", 10, 3600):
        return C.fail("One vote at a time, love. Try again in a bit.")
    kp = K.kitchen_plain(k)
    last = K._latest(k)
    keys = P.pick(BALLOT_SIZE, kp, soft_exclude=[s["key"] for s in (last["slots"] if last else [])], loved=K._loved(k), most=BALLOT_SIZE)
    if len(keys) < 3:
        return C.fail("Only %d of my dinners suit your kitchen, so there's nothing to vote about. I'll just cook them." % len(keys))
    for b in app_tables.ballots.search(kitchen=k, closed=False):
        b["closed"] = True
    app_tables.ballots.add_row(kitchen=k, code=re.sub(r"[^A-Za-z0-9]", "x", secrets.token_urlsafe(9)), keys=keys, picks=[], created=C.now(),
                               closed=False, is_demo=False)
    return my_ballot(today.isoformat())


@anvil.server.callable
def get_ballot(code):
    """#vote/<code>, no account: the dinners and how many people have voted. Never who, and nothing about the kitchen."""
    if C.rate_limited("ballot_look", 120, 3600):
        return C.fail("Too many tries. Wait a little and open the link again.")
    b = _by_code(code)
    if b is None:
        return C.fail("This vote is over. Ask whoever sent it for a new link.")
    return C.ok(dinners=_dinners(b), count=len(b["picks"] or []))


@anvil.server.callable
@tables.in_transaction
def cast_vote(code, keys):
    """One person's two. Nameless on purpose: only the count is kept."""
    if C.rate_limited("cast_vote", 30, 3600):
        return C.fail("That's a lot of voting. Give it a rest, love.")
    b = _by_code(code)
    if b is None:
        return C.fail("This vote is over. Ask whoever sent it for a new link.")
    may = {c["key"] for c in _dinners(b)}
    keys = [x for x in _toppers(keys) if x in may]
    if not 1 <= len(keys) <= 2:
        return C.fail("Tap one or two, no more. I only have so many pans.")
    picks = list(b["picks"] or [])
    if len(picks) >= MAX_VOTES:
        return C.fail("Everyone and their cousin has voted already. That's enough.")
    b["picks"] = picks + [keys]
    return C.ok(count=len(picks) + 1)


@anvil.server.callable(require_user=True)
def use_votes(today=None):
    """The week fills itself: most votes first, Mom fills the gaps."""
    user, k, today = _here(today)
    b = _ballot(k)
    if b is None or not b["picks"]:
        return C.fail("Nobody has voted yet.")
    if C.rate_limited("new_plan", 20, 3600):
        return C.fail("That's a lot of new plans in one hour. Let's stick with this one for now, love.")
    kp, t = K.kitchen_plain(k), _tally(b)
    order = [key for key in (b["keys"] or []) if t.get(key) and P.fits(R.BY_KEY.get(key), kp)]
    order.sort(key=lambda key: -t[key])     # equal votes: the order Mom put them in
    won = order[:kp["nights"]]
    last = K._latest(k)
    keys = P.pick(kp["nights"], kp, keep=won, soft_exclude=[s["key"] for s in (last["slots"] if last else [])], loved=K._loved(k))
    w = K._new_week(user, k, today, keys=keys)
    b["closed"] = True
    n = len(b["picks"])
    extra = len(keys) - len(won)
    note = "%d %s voted. %s" % (n, "person" if n == 1 else "people", "I filled in the other %d." % extra if extra > 0 else "The week is all yours.")
    return K._reply(user, w, k, today, note)


# ------------------------------------------------------------------------------------------- Sunday 40 minutes
@anvil.server.callable(require_user=True)
def sunday(today=None):
    user, k, today = _here(today)
    w = K.current_week(user, k, today)
    history = list(K._weeks(k))
    flags = dict(w["saved"] or {})
    used = len([x for x in history if (x["saved"] or {}).get("prep") and x != w])
    if not flags.get("prep") and used >= FREE_SUNDAYS and not unlocked(k):
        return paid("Sunday 40 minutes", "You've had your %d free Sundays." % FREE_SUNDAYS)
    kp = K.kitchen_plain(k)
    d = Prep.plan(list(w["slots"] or []), today, kp["people"], kp["lock"], w["shopped"])
    if d is None:
        return C.ok(plan=None, shopped=bool(w["shopped"]))
    if not flags.get("prep"):
        K._save(w, saved=dict(flags, prep=today.isoformat()))
    return C.ok(plan=d, shopped=bool(w["shopped"]), source=STORAGE)


# ------------------------------------------------------------------------------------------- good weeks again
def _kept(w):
    return (w["saved"] or {}).get("at")


@anvil.server.callable(require_user=True)
def good_weeks(today=None):
    """Kept weeks first, then the ones the household liked (two or more dinners everyone ate), newest first."""
    user, k, today = _here(today)
    now, kp, out = K.current_week(user, k, today), K.kitchen_plain(k), []
    for w in list(K._weeks(k))[:60]:
        slots = [s for s in (w["slots"] or []) if s["key"] in R.BY_KEY]
        loved = len([s for s in slots if s.get("verdict") == "loved"])
        if not slots or w == now or not (_kept(w) or loved >= 2):
            continue
        out.append({"id": w.get_id(), "started": C.iso(w["started"]), "kept": bool(_kept(w)), "loved": loved, "cooked": len([s for s in slots if s.get("cooked")]),
                    "dinners": [{"key": s["key"], "name": R.name_of(s["key"]), "loved": s.get("verdict") == "loved",
                                 "fits": P.fits(R.BY_KEY[s["key"]], kp)} for s in slots]})
    seen, uniq = set(), []
    for x in sorted(out, key=lambda x: not x["kept"]):
        sig = tuple(sorted(d["key"] for d in x["dinners"]))
        if sig not in seen:
            seen.add(sig)
            uniq.append(x)
    return C.ok(weeks=uniq[:20], kept=len([x for x in uniq if x["kept"]]), current_kept=bool(_kept(now)))


@anvil.server.callable(require_user=True)
def keep_week(flag=True, week_id=None, today=None):
    """Keep this week (or an older one) to cook again, or let it go."""
    user, k, today = _here(today)
    w = K.current_week(user, k, today) if week_id is None else C.row_by_id(app_tables.weeks, week_id)
    if w is None or w["kitchen"] != k:
        return C.fail("I can't find that week.")
    if flag and not _kept(w) and len([x for x in K._weeks(k) if _kept(x)]) >= FREE_GOOD and not unlocked(k):
        return paid("Keep every good week", "Two kept weeks are free.")
    flags = {x: y for x, y in (w["saved"] or {}).items() if x != "at"}
    if flag:
        flags["at"] = today.isoformat()
    w["saved"] = flags or None
    return C.ok(kept=bool(flag), note="Kept. Ask me for it any time." if flag else "Alright, forgotten.")


@anvil.server.callable(require_user=True)
def repeat_week(week_id, today=None):
    """One tap: the same dinners again, each one checked first."""
    user, k, today = _here(today)
    w = C.row_by_id(app_tables.weeks, week_id)
    if w is None or w["kitchen"] != k:
        return C.fail("I can't find that week.")
    if C.rate_limited("new_plan", 20, 3600):
        return C.fail("That's a lot of new plans in one hour. Let's stick with this one for now, love.")
    keys = _toppers([s["key"] for s in (w["slots"] or [])])
    if not keys:
        return C.fail("There were no dinners in that week.")
    return K.adopt(user, k, keys[:K.MAX_SENT], today, "The good week, again.")


# ------------------------------------------------------------------------------------------- my shop
@anvil.server.callable(require_user=True)
def store_change(action, value=None, today=None):
    user, k, today = _here(today)
    d = Stores.load(k["stores"])
    if action in ("add", "name"):
        value = C.text(value, 30)
    if action == "add" and len(d["list"]) >= 1 and not unlocked(k):
        return paid("A second shop", "One shop is free.")
    new, error = Stores.change(k["stores"], action, value)
    if error:
        return C.fail(error)
    k["stores"] = new
    return K._reply(user, K.current_week(user, k, today), k, today)


# ------------------------------------------------------------------------------------------- sponsored recipes (off until an admin fills one in)
def _sponsor_ok(row, lock, avoid=()):
    """An active sponsor may be shown to this kitchen: its allergens are declared, known and clear of the lock, and so is each recipe."""
    if row is None or not row["active"] or row["allergens"] is None or A.clean(row["allergens"]) is None:
        return None
    if [x for x in lock if x in (row["allergens"] or []) or x not in A.NAMES]:
        return None
    recipes = [r for r in (row["recipes"] or []) if not any(A.breaks(g, lock) for g in r["groceries"] + [r["base"]])
               and not any(set(r["groceries"]) & R.AVOID_HAS[a] for a in avoid if a in R.AVOID_HAS)]
    return {"name": row["name"], "line": row["line"], "url": row["url"], "product": row["product"],
            "allergens": [A.name(x) for x in row["allergens"]],
            "recipes": [{"name": r["name"], "base": r["base"], "steps": r["steps"],
                         "needs": [row["product"]] + [P.grocery_text(g, 1) for g in r["groceries"]]} for r in recipes]} if recipes else None


def _sponsored(kp):
    for row in app_tables.sponsors.search(active=True):
        got = _sponsor_ok(row, kp["lock"], kp["avoid"])
        if got:
            return got
    return None


@anvil.server.callable(require_user=True)
def get_sponsored():
    user = C.require_user()
    k = K.kitchen_row(user)
    got = _sponsored(K.kitchen_plain(k))
    return C.ok(sponsor=got) if got else C.fail("There's nothing here right now.")


def _sponsor_row(r):
    return {"id": r.get_id(), "name": r["name"], "line": r["line"], "url": r["url"], "product": r["product"], "allergens": r["allergens"] or [],
            "recipes": r["recipes"] or [], "active": bool(r["active"])}


@anvil.server.callable(require_user=True)
def admin_sponsors():
    C.require_admin()
    week = C.now() - dt.timedelta(days=7)
    active = {w["kitchen"].get_id() for w in app_tables.weeks.search() if w["kitchen"] is not None and not w["is_demo"] and w["updated"] and w["updated"] > week}
    return C.ok(sponsors=[_sponsor_row(r) for r in app_tables.sponsors.search()], kitchens=len(active),
                allergens=[{"key": k, "label": n} for k, n in A.ALLERGENS], groceries=[{"key": g, "label": P.short_name(g)} for g in sorted(R.GROCERIES)])


@anvil.server.callable(require_user=True)
def admin_save_sponsor(data, sponsor_id=None):
    """Create or change a sponsor (always saved switched off when it's new). recipes = [{name, base, groceries, steps}]."""
    C.require_admin()
    if not isinstance(data, dict):
        return C.fail("Something went wrong with that form.")
    name, product, line = C.text(data.get("name"), 60), C.text(data.get("product"), 80), C.text(data.get("line"), 160)
    url = C.text(data.get("url"), 200)
    if not name or not product:
        return C.fail("Fill in the sponsor's name and the product.")
    if url and not url.startswith("https://"):
        return C.fail("The link has to start with https://")
    allergens = A.clean(data.get("allergens"))
    if allergens is None or (not allergens and not data.get("none_declared")):
        return C.fail("Tick the allergens on the product's label, or tick \"The label lists none\".")
    recipes = []
    for r in (data.get("recipes") or [])[:6]:
        rn, steps = C.text(r.get("name"), 80), [C.text(x, 300) for x in (r.get("steps") or []) if C.text(x, 300)][:8]
        gs = r.get("groceries") or []
        if not rn or not steps or r.get("base") not in R.BASES or any(g not in R.GROCERIES for g in gs):
            return C.fail("Each recipe needs a name, a base, steps, and ingredients from my list.")
        recipes.append({"name": rn, "base": r["base"], "groceries": list(gs), "steps": steps})
    if not recipes:
        return C.fail("Add at least one recipe.")
    row = C.row_by_id(app_tables.sponsors, sponsor_id) if sponsor_id else None
    if row is None:
        app_tables.sponsors.add_row(active=False, name=name, product=product, line=line, url=url, allergens=allergens, recipes=recipes,
                                    updated=C.now())
    else:
        row.update(name=name, product=product, line=line, url=url, allergens=allergens, recipes=recipes, updated=C.now())
    return admin_sponsors()


@anvil.server.callable(require_user=True)
def admin_sponsor_active(sponsor_id, flag):
    """One sponsor at a time."""
    C.require_admin()
    row = C.row_by_id(app_tables.sponsors, sponsor_id)
    if row is None:
        return C.fail("That sponsor is gone.")
    for r in app_tables.sponsors.search(active=True):
        r["active"] = False
    row["active"] = bool(flag)
    return admin_sponsors()


@anvil.server.callable(require_user=True)
def admin_delete_sponsor(sponsor_id):
    C.require_admin()
    row = C.row_by_id(app_tables.sponsors, sponsor_id)
    if row is not None:
        row.delete()
    return admin_sponsors()
