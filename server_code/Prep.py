"""Sunday 40 minutes: a prep plan for THIS week's next dinners, worked out from the recipes. Pure functions.

What can be done ahead was decided dinner by dinner:
  AHEAD  whole pans that are as good or better reheated, and what waits until the night itself
  SAUCE  sauces that are only stirred together
  CUT    vegetables that stay good cut for a few days (eggplant browns, mushrooms and spinach weep: not those)
Everything made ahead is eaten within KEEP days: Health Canada gives cooked meat, poultry and vegetable dishes 3 to 4 days in the
fridge (we take the shorter). It gives no number for cut vegetables, so the same 3 days there is our own cautious limit.
Order of work: vegetables first (clean board), the pan on, sauces and the rest while it simmers, raw meat into the freezer last.
"""
import datetime as dt

from . import Planner as P
from . import Recipes as R

KEEP = 3
LIMIT = 40
WRAP = 4          # boxes, labels, wiping up
AHEAD = {
    "butter_chicken": "The whole thing. Reheat it and cook the rice.",
    "chicken_paprikash": "The whole thing except the sour cream. That goes in on the night, heat off.",
    "quick_bolognese": "The whole thing. Parmesan on the night.",
    "taco_beef": "The whole thing except the cheddar and the last of the salsa.",
    "sausage_peppers": "The whole thing. It gets better.",
    "chorizo_chickpeas": "The whole thing except the spinach. Stir that in while it heats.",
    "red_lentil_dal": "The whole thing except the spinach. Add a splash of water when you reheat it.",
    "black_bean_chili": "The whole thing. Cheddar on the night.",
    "lentil_bolognese": "The whole thing. A splash of water when you reheat it.",
    "chickpea_ratatouille": "The whole thing. It likes a day to think.",
    "coconut_chickpea_curry": "The whole thing except the spinach and the lime.",
}
SAUCE = {
    "honey_garlic_chicken": ("Stir 3 spoons of honey, 3 of soy sauce and a spoon of garlic in a jar", 3),
    "beef_broccoli": ("Stir 3 spoons of soy, 1 of honey, a little garlic and ginger and 3 spoons of water in a jar", 3),
    "peanut_pork": ("Stir 2 spoons of peanut butter, 2 of soy, 1 teaspoon of honey and a splash of hot water in a jar", 3),
    "teriyaki_salmon": ("Stir 3 spoons of soy, 2 of honey, a spoon of garlic, a little ginger and 2 spoons of water in a jar", 3),
    "sticky_tofu": ("Stir 3 spoons of soy, 2 of honey, a spoon of garlic, a little ginger and 3 spoons of water in a jar", 3),
}
CUT = {"onion": ("chop", "onion", "onions", 2), "bell_pepper": ("slice", "pepper", "peppers", 2), "broccoli": ("cut into florets:", "head of broccoli", "heads of broccoli", 3),
       "carrots": ("slice", "carrot", "carrots", 2), "zucchini": ("chop", "zucchini", "zucchini", 2)}
RAW = {"chicken_thighs": "chicken", "chicken_breast": "chicken", "ground_beef": "ground beef", "ground_pork": "ground pork", "beef_strips": "beef strips",
       "steak": "steak", "sausages": "sausages", "salmon": "salmon"}


def _cuts(t, people):
    out = []
    for g, amount in t["ing"]:
        if g in CUT:
            n = P.scaled(amount, people, "sum")
            out.append((g, n, CUT[g][3] * n))
    return out


def plan(slots, today, people, lock=None, shopped=None):
    """The plan for the next three uncooked dinners, or None when fewer than two are left.
    {"minutes", "steps": [{"title", "text", "minutes"}], "nights": [{"key", "name", "day", "saves", "ready", "todo"}], "one_pan": key}"""
    todo = [P.topper(s["key"], lock) for s in P.order(slots) if not s.get("cooked")]
    todo = [t for t in todo if t]
    if len(todo) < 2:
        return None
    three = todo[:3]

    def fits(t):    # chopping for eight can eat the whole forty minutes: then no big pan
        return t["key"] in AHEAD and sum(c[2] for c in _cuts(t, people)) + max(10, t["minutes"] - 5) + WRAP <= LIMIT
    big = next((t for t in reversed(three) if fits(t)), None)
    if big is None:      # a pan that cooks itself further down the week is worth pulling forward
        big = next((t for t in todo[3:] if fits(t)), None)
        if big:
            three = three[:2] + [big]
    if big:
        three = [t for t in three if t is not big] + [big]     # it keeps, so it goes last of the three
    days = [today + dt.timedelta(days=i + 1) for i in range(len(three))]
    use_by = today + dt.timedelta(days=KEEP)

    first = _cuts(big, people) if big else []
    rest = [(t, c) for t in three if t is not big for c in _cuts(t, people)]
    sauces = [t for t in three if t is not big and t["key"] in SAUCE]
    pan = max(10, big["minutes"] - 5) if big else 0
    spent = sum(c[2] for c in first)
    work = [("sauce", t, SAUCE[t["key"]][1]) for t in sauces] + [("cut", tc, tc[1][2]) for tc in rest]
    chosen, used = [], 0
    for w in work:
        if spent + max(pan, used + w[2]) + WRAP <= LIMIT:
            chosen.append(w)
            used += w[2]

    def cut_text(items):
        """[(topper, (g, n, m))] -> 'Chop 3 onions, slice 1 pepper' with who gets what."""
        parts = []
        for g in CUT:
            mine = [(t, c) for t, c in items if c[0] == g]
            if mine:
                n = sum(c[1] for _, c in mine)
                verb, one, many, _m = CUT[g]
                who = "; ".join("%d for %s" % (c[1], t["name"]) for t, c in mine)
                parts.append("%s %d %s%s" % (verb, n, one if n == 1 else many, " (%s)" % who if len(mine) > 1 else ""))
        text = ", ".join(parts)
        return text[:1].upper() + text[1:] + "."

    steps, saves, ready = [], {t["key"]: 0 for t in three}, {t["key"]: [] for t in three}
    if first:
        steps.append({"title": "Chop for the big pan", "text": cut_text([(big, c) for c in first]), "minutes": sum(c[2] for c in first)})
    if big:
        steps.append({"title": "Put the big pan on", "key": big["key"], "minutes": pan,
                      "text": "Make %s now. %s" % (big["name"], AHEAD[big["key"]])})
        saves[big["key"]] = max(0, big["minutes"] - 10)
        ready[big["key"]].append("the whole pan")
    cuts = [w[1] for w in chosen if w[0] == "cut"]
    if cuts:
        steps.append({"title": "While it simmers: vegetables" if big else "Vegetables first", "text": cut_text(cuts) + " One lidded box per dinner.",
                      "minutes": sum(c[2] for _, c in cuts), "while": bool(big)})
        for t, c in cuts:
            saves[t["key"]] += c[2]
            ready[t["key"]].append(CUT[c[0]][1 if c[1] == 1 else 2].replace("head of ", "").replace("heads of ", ""))
    for t in [w[1] for w in chosen if w[0] == "sauce"]:
        text, m = SAUCE[t["key"]]
        steps.append({"title": "The sauce for " + t["name"], "text": text + ". Lid on, fridge.", "minutes": m, "while": bool(big)})
        saves[t["key"]] += m
        ready[t["key"]].append("the sauce")
    freeze = []
    base_day = shopped or today
    for t, day in zip(three, days):
        raw = [RAW[g] for g, _ in t["ing"] if g in RAW]
        limit = min([R.FRIDGE_DAYS[g][0] for g, _ in t["ing"] if g in RAW] or [99])
        if t is not big and raw and (day - base_day).days > limit:
            freeze.append((raw[0], t, day))
    cool = "Big pan into shallow boxes so it cools fast, in the fridge within two hours. " if big else ""
    text = cool + "Write \"eat by %s\" on every box: %d days, no longer." % (use_by.strftime("%A"), KEEP)
    if freeze:
        text += " Freeze " + " and ".join("the %s for %s" % (m, t["name"]) for m, t, _ in freeze) + " today, and move it to the fridge the night before."
    steps.append({"title": "Box, label, sit down", "text": text, "minutes": WRAP})
    nights = []
    for t, day in zip(three, days):
        got = ready[t["key"]]
        if t is big:
            left = "Reheat it until it steams all the way through (74 \u00b0C), once. Cook the %s." % t["base"]
        elif got:
            left = "Start at the pan. Done already: %s." % " and ".join(got)
        else:
            left = "Nothing to do ahead for this one. It's quick anyway: %d minutes." % t["minutes"]
        nights.append({"key": t["key"], "name": t["name"], "day": day.isoformat(), "saves": saves[t["key"]], "todo": left,
                       "frozen": any(x[1] is t for x in freeze)})
    minutes = sum(c[2] for c in first) + max(pan, used) + WRAP
    return {"minutes": minutes, "steps": steps, "nights": nights, "big": big["key"] if big else None, "use_by": use_by.isoformat()}
