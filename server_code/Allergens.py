"""The allergy lock: what every bought thing contains, and the ONE check every dinner goes through.

Pure data and functions (no Anvil imports). Two official lists are joined: Canada's priority allergens plus added
sulphites (Health Canada), and the 14 of EU Regulation 1169/2011, Annex II. Rules:
  - a grocery without an entry in CONTAINS is unsafe for every lock (unknown = unsafe), so is an unknown lock;
  - MAYBE = products of that kind often have it in their ingredients (Health Canada's "often contain" and "other possible
    sources" lists). A lock treats MAYBE exactly like CONTAINS;
  - the base counts too: a wheat lock swaps pasta for rice or potatoes when the topper is good over those;
  - three jars have a plain fresh version (FRESH): a lock uses that instead of losing the dinner;
  - "may contain traces" on a shop's label can't be known here. Every page says: read the label. Never promise safety.
safe(topper, lock) answers yes or no; adapt(topper, lock) gives the version this kitchen cooks, or None.
Sources, opened 2026-12-26:
  https://www.legislation.gov.uk/eur/2011/1169/annex/II
  https://www.canada.ca/en/health-canada/services/food-nutrition/reports-publications/food-safety/ + milk-, eggs-, mustard-,
  fish-, sesame-priority-food-allergen.html, priority-food-allergen.html (soy), sulphites-priority-allergens.html,
  seafood-fish-crustaceans-shellfish-priority-food-allergens.html
"""
import re

from . import Recipes as R

ALLERGENS = [
    ("peanuts", "Peanuts"), ("nuts", "Tree nuts"), ("milk", "Milk"), ("eggs", "Eggs"), ("gluten", "Wheat and gluten"),
    ("fish", "Fish"), ("crustaceans", "Shrimp, crab, lobster"), ("molluscs", "Mussels, squid, oysters"), ("soy", "Soy"),
    ("sesame", "Sesame"), ("mustard", "Mustard"), ("celery", "Celery"), ("sulphites", "Sulphites"), ("lupin", "Lupin"),
]
NAMES = dict(ALLERGENS)

# Always in it.
CONTAINS = {
    "chicken_thighs": "", "chicken_breast": "", "ground_beef": "", "ground_pork": "", "beef_strips": "", "steak": "",
    "sausages": "", "kielbasa": "", "chorizo": "", "bacon": "", "salmon": "fish", "shrimp": "crustaceans", "peas": "",
    "onion": "", "mushrooms": "", "spinach": "", "bell_pepper": "", "zucchini": "", "cherry_tomatoes": "", "eggplant": "",
    "broccoli": "", "carrots": "", "green_onion": "", "parsley": "", "cilantro": "", "lemon": "", "lime": "",
    "fresh_garlic": "", "fresh_ginger": "",
    "cream": "milk", "sour_cream": "milk", "parmesan": "milk", "cheddar": "milk", "feta": "milk", "halloumi": "milk",
    "eggs": "eggs", "tofu": "soy", "garlic": "", "ginger": "",
    "pesto": "milk nuts", "crushed_tomatoes": "", "tomato_paste": "", "coconut_milk": "", "chickpeas": "", "black_beans": "",
    "white_beans": "", "red_lentils": "", "tuna": "fish", "olives": "", "salsa": "", "curry_paste": "", "bbq_sauce": "",
    "lemon_juice": "", "butter": "milk", "soy_sauce": "soy gluten", "honey": "", "paprika": "", "chili_flakes": "",
    "italian_herbs": "", "stock_cubes": "", "cumin": "", "curry_powder": "", "dijon": "mustard", "peanut_butter": "peanuts",
    # the bases and what every kitchen is assumed to have
    "rice": "", "potatoes": "", "pasta": "gluten", "salt": "", "pepper": "", "oil": "",
}
# Often in products of this kind. (Milk: sausages, broths, canned tuna, sauces. Soy: meat with fillers, canned tuna, sauces.
# Mustard: barbecue and curry sauces, pesto, sausages, seasonings, tomato sauces. Sulphites: tomato paste and puree, canned
# vegetables, bottled lemon juice, dried herbs and spices, mustard, sausages, shrimp, soy products. Egg: some pasta, broths,
# processed meats; lysozyme (from egg) in some hard cheeses.)
MAYBE = {
    "sausages": "gluten milk soy eggs mustard celery sulphites", "kielbasa": "gluten milk soy eggs mustard celery sulphites",
    "chorizo": "gluten milk soy eggs mustard celery sulphites", "bacon": "celery soy milk sulphites",
    "salmon": "sulphites", "shrimp": "molluscs sulphites fish", "peas": "sulphites",
    "parmesan": "eggs", "cheddar": "eggs", "halloumi": "eggs", "tofu": "sulphites",
    "garlic": "sulphites", "ginger": "sulphites milk",
    "pesto": "peanuts eggs mustard sulphites", "crushed_tomatoes": "sulphites", "tomato_paste": "sulphites",
    "coconut_milk": "sulphites milk", "chickpeas": "sulphites", "black_beans": "sulphites", "white_beans": "sulphites",
    "tuna": "soy milk celery", "olives": "sulphites", "salsa": "sulphites mustard celery",
    "curry_paste": "crustaceans molluscs fish soy peanuts mustard sulphites gluten", "lemon_juice": "sulphites",
    "bbq_sauce": "mustard soy gluten fish celery sulphites", "soy_sauce": "sulphites", "paprika": "sulphites mustard",
    "chili_flakes": "sulphites", "italian_herbs": "sulphites mustard", "cumin": "sulphites mustard",
    "stock_cubes": "celery gluten milk soy eggs mustard sulphites", "curry_powder": "mustard celery sulphites",
    "dijon": "sulphites", "peanut_butter": "nuts soy sesame", "pasta": "eggs soy lupin", "potatoes": "",
}
# Jars and mixes whose full ingredients only the label knows: out for every "something else" lock.
MIXES = {"sausages", "kielbasa", "chorizo", "bacon", "pesto", "salsa", "curry_paste", "bbq_sauce", "stock_cubes", "curry_powder",
         "italian_herbs", "dijon", "garlic", "ginger", "olives", "tuna", "crushed_tomatoes", "tomato_paste"}
# "Something else": foods Mom can really recognise in her own ingredients. Not a text box: a word she doesn't know would be a
# lock that locks nothing.
FOODS = [
    ("garlic", "Garlic", {"garlic", "fresh_garlic"}),
    ("onion", "Onion", {"onion", "green_onion"}),
    ("tomato", "Tomato", {"cherry_tomatoes", "crushed_tomatoes", "tomato_paste", "salsa"}),
    ("pepper", "Peppers and chili", {"bell_pepper", "chili_flakes", "paprika", "salsa", "curry_paste", "curry_powder", "chorizo", "sausages"}),
    ("mushroom", "Mushrooms", {"mushrooms"}),
    ("coconut", "Coconut", {"coconut_milk", "curry_paste"}),
    ("legumes", "Beans, peas and lentils", {"chickpeas", "black_beans", "white_beans", "red_lentils", "peas", "tofu", "soy_sauce", "peanut_butter"}),
    ("citrus", "Lemon and lime", {"lemon", "lime", "lemon_juice"}),
    ("eggplant", "Eggplant", {"eggplant"}),
    ("carrot", "Carrot", {"carrots"}),
    ("honey", "Honey", {"honey"}),
    ("herbs", "Parsley and cilantro", {"parsley", "cilantro"}),
    ("chicken", "Chicken", {"chicken_thighs", "chicken_breast"}),
    ("beef", "Beef", {"ground_beef", "beef_strips", "steak"}),
    ("pork", "Pork", {"ground_pork", "sausages", "kielbasa", "chorizo", "bacon"}),
]
FOOD = {"f:" + key: (name, keys) for key, name, keys in FOODS}
FRESH = {"garlic": "fresh_garlic", "ginger": "fresh_ginger", "lemon_juice": "lemon"}


def known(lock):
    return lock in NAMES or lock in FOOD


def name(lock):
    return NAMES.get(lock) or (FOOD[lock][0] if lock in FOOD else str(lock))


def in_grocery(gkey, lock):
    """Does this grocery break this lock? Unknown grocery or unknown lock: yes."""
    if gkey not in CONTAINS or not known(lock):
        return True
    if lock in FOOD:
        return gkey in FOOD[lock][1] or gkey in MIXES
    return lock in CONTAINS[gkey].split() or lock in MAYBE.get(gkey, "").split()


def breaks(gkey, locks):
    return [x for x in (locks or ()) if in_grocery(gkey, x)]


def _swap(gkey, locks):
    """The grocery itself, its plain fresh version when that is what fits the lock, or None."""
    if not breaks(gkey, locks):
        return gkey
    fresh = FRESH.get(gkey)
    return fresh if fresh and not breaks(fresh, locks) else None


def why(t, locks):
    """[(lock, grocery key)] for everything in this topper that breaks a lock and has no way round it."""
    out = []
    for g, _ in t["ing"]:
        if _swap(g, locks) is None:
            out += [(x, g) for x in breaks(g, locks)]
    bases = [t["base"]] + list(t["also"])
    if all(breaks(b, locks) for b in bases):
        out += [(x, t["base"]) for x in breaks(t["base"], locks)]
    return out


def safe(t, locks):
    """THE check. True when nothing in the topper, its jars or its base breaks a lock."""
    return t is not None and not (locks and why(t, locks))


def _over(text, old, new):
    """Recipe text for another base ("Pour over the pasta" -> "Pour over the rice")."""
    text = re.sub(r"a splash of (?:the )?%s water" % old, "a splash of hot water", text)
    return re.sub(r"\b%s\b" % old, new, text)


def adapt(t, locks):
    """This topper as a locked kitchen cooks it (fresh garlic instead of the jar, rice instead of pasta), or None."""
    if not locks:
        return t
    if not safe(t, locks):
        return None
    t = dict(t)
    bases = [b for b in [t["base"]] + list(t["also"]) if not breaks(b, locks)]
    ing, seen = [], set()
    for g, a in t["ing"]:
        g = _swap(g, locks)
        if g not in seen:
            seen.add(g)
            ing.append((g, a))
    t["ing"] = ing
    if bases[0] != t["base"]:
        old, new = t["base"], bases[0]
        t["steps"] = [_over(s, old, new) for s in t["steps"]]
        t["tip"], t["blurb"] = _over(t["tip"], old, new), _over(t["blurb"], old, new)
        t["base"] = new
    t["also"] = [b for b in bases if b != t["base"]]
    return t


def clean(values):
    """Lock keys from the browser: known ones only, in list order. None when one of them is unknown (never drop it quietly)."""
    if not isinstance(values, (list, tuple)) or any(not isinstance(v, str) or not known(v) for v in values):
        return None
    order = [a for a, _ in ALLERGENS] + ["f:" + k for k, _, _ in FOODS]
    return [a for a in order if a in set(values)]


def options():
    return {"main": [{"key": k, "label": n} for k, n in ALLERGENS],
            "more": [{"key": "f:" + k, "label": n} for k, n, _ in FOODS]}


def label_note(t, locks):
    """Which bought things to read the label of, for this lock: jars, packets and anything processed."""
    raw = {"onion", "mushrooms", "spinach", "bell_pepper", "zucchini", "cherry_tomatoes", "eggplant", "broccoli", "carrots", "green_onion",
           "parsley", "cilantro", "lemon", "lime", "fresh_garlic", "fresh_ginger", "eggs"}
    return [g for g, _ in t["ing"] if g not in raw]
