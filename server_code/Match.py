"""Words to groceries: "what's left in the fridge" and "what's on special". Pure functions; nothing leaves the server and no shop's
website is read. English words, and the French ones a Québec flyer uses."""
import re
import unicodedata

from . import Allergens as A
from . import Planner as P
from . import Recipes as R

# grocery key(s): the words that mean it. Longer phrases are matched first, and a matched phrase is taken out of the text.
WORDS = [
    ("chicken_thighs", "chicken thighs|boneless thighs|hauts de cuisse|haut de cuisse"),
    ("chicken_breast", "chicken breasts|chicken breast|poitrine de poulet|poitrines de poulet"),
    ("chicken_thighs chicken_breast", "chicken|poulet"),
    ("ground_beef", "ground beef|minced beef|beef mince|boeuf hache|hamburger meat|ground chuck"),
    ("ground_pork", "ground pork|pork mince|minced pork|porc hache"),
    ("beef_strips", "stir fry beef|beef strips|stir-fry beef|lanieres de boeuf"),
    ("steak", "sirloin|steak|bifteck|surlonge"),
    ("sausages", "italian sausages|italian sausage|sausages|sausage|saucisses|saucisse"),
    ("kielbasa", "kielbasa|smoked sausage|kolbassa|saucisse fumee"),
    ("chorizo", "chorizo"), ("bacon", "bacon"), ("salmon", "salmon|saumon"), ("shrimp", "shrimp|shrimps|prawns|prawn|crevettes|crevette"),
    ("peas", "peas|petits pois|pois verts"), ("onion", "onions|onion|oignons|oignon"),
    ("green_onion", "green onions|green onion|scallions|spring onions|oignons verts|echalotes"),
    ("mushrooms", "mushrooms|mushroom|champignons"), ("spinach", "baby spinach|spinach|epinards"),
    ("bell_pepper", "bell peppers|bell pepper|sweet peppers|peppers|poivrons|poivron"),
    ("zucchini", "zucchini|zucchinis|courgettes|courgette"), ("cherry_tomatoes", "cherry tomatoes|grape tomatoes|tomates cerises"),
    ("eggplant", "eggplants|eggplant|aubergines|aubergine"), ("broccoli", "broccoli|brocoli"), ("carrots", "carrots|carrot|carottes"),
    ("lemon", "lemons|lemon|citrons|citron"), ("lime", "limes|lime"), ("parsley", "parsley|persil"), ("cilantro", "cilantro|coriander|coriandre"),
    ("cream", "cooking cream|whipping cream|heavy cream|cream|creme"), ("sour_cream", "sour cream|creme sure"),
    ("parmesan", "parmesan|parmigiano"), ("cheddar", "cheddar"), ("feta", "feta"), ("halloumi", "halloumi"), ("eggs", "eggs|egg|oeufs"),
    ("tofu", "tofu"), ("pesto", "pesto"), ("crushed_tomatoes", "crushed tomatoes|canned tomatoes|tinned tomatoes|tomates broyees|tomates en conserve"),
    ("coconut_milk", "coconut milk|lait de coco"), ("chickpeas", "chickpeas|chick peas|pois chiches"), ("black_beans", "black beans|haricots noirs"),
    ("white_beans", "white beans|cannellini|haricots blancs"), ("red_lentils", "red lentils|lentils|lentilles"), ("tuna", "tuna|thon"),
    ("olives", "olives"), ("salsa", "salsa"), ("bbq_sauce", "bbq sauce|barbecue sauce|sauce bbq"),
]
_PHRASES = sorted(((w, keys.split()) for keys, ws in WORDS for w in ws.split("|")), key=lambda x: -len(x[0]))
# What a fridge really has left on a Thursday, in the order it goes off.
FRIDGE = ["chicken_thighs", "chicken_breast", "ground_beef", "ground_pork", "beef_strips", "steak", "sausages", "salmon", "bacon", "kielbasa",
          "spinach", "mushrooms", "cherry_tomatoes", "broccoli", "zucchini", "bell_pepper", "eggplant", "carrots", "green_onion",
          "cream", "sour_cream", "feta", "halloumi", "tofu", "eggs", "lemon"]
SPECIALS = ["chicken_thighs", "ground_beef", "ground_pork", "sausages", "salmon", "steak", "shrimp", "bacon", "broccoli", "bell_pepper",
            "mushrooms", "spinach", "zucchini", "eggplant", "cherry_tomatoes", "eggs", "halloumi", "tofu"]
NICE = {"chicken_thighs": "chicken thighs", "chicken_breast": "chicken breast", "ground_beef": "ground beef", "ground_pork": "ground pork",
        "beef_strips": "beef strips", "steak": "steak", "sausages": "sausages", "kielbasa": "smoked sausage", "salmon": "salmon", "bacon": "bacon",
        "shrimp": "shrimp", "bell_pepper": "peppers", "carrots": "carrots", "green_onion": "green onions", "eggs": "eggs", "onion": "onions",
        "cream": "cream", "sour_cream": "sour cream", "tofu": "tofu", "cherry_tomatoes": "cherry tomatoes", "spinach": "spinach",
        "broccoli": "broccoli", "eggplant": "eggplant", "chorizo": "chorizo"}


def nice(g):
    return NICE.get(g) or P.short_name(g)


def _plain(text):
    text = unicodedata.normalize("NFKD", text.replace("\u0153", "oe")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", text)


def read(text):
    """(grocery keys found, up to 4 lines I couldn't use) in typed or pasted text."""
    found, missed = [], []
    for line in re.split(r"[\n,;]+", str(text or "")[:6000]):
        rest, hit = " " + _plain(line) + " ", False
        for phrase, keys in _PHRASES:
            pat = r"(?<![a-z])%s(?![a-z])" % re.escape(phrase)
            if re.search(pat, rest):
                hit = True
                rest = re.sub(pat, " ", rest)
                found += [k for k in keys if k not in found]
        if not hit and re.search(r"[a-z]{3}", rest) and len(missed) < 4:
            missed.append(line.strip()[:40])
    return found, missed


def finish(have, kp, exclude=(), rng=None):
    """The pair of dinners that uses up most of what's there: ([keys], [groceries used]) or ([], []).
    Counted by things used, then by how little else must be bought fresh."""
    have = set(have)
    pool = []
    for t in P.candidates(kp, set(exclude)):
        t = A.adapt(t, kp.get("lock"))
        used = P.ingredient_keys(t) & have
        if used:
            buy = len([g for g in P.ingredient_keys(t) - have if R.GROCERIES[g][2] != "cupboard"])
            pool.append((t, used, buy))
    best, score = None, None
    for i, (a, ua, ba) in enumerate(pool):
        for b, ub, bb in pool[i + 1:]:
            s = (len(ua | ub), -(ba + bb), -abs(len(ua) - len(ub)), a["base"] != b["base"])
            if score is None or s > score:
                best, score = ([a["key"], b["key"]], ua | ub), s
    if best is None:
        if pool:
            t, used, _ = max(pool, key=lambda x: (len(x[1]), -x[2]))
            return [t["key"]], sorted(used)
        return [], []
    keys, used = best
    keys.sort(key=lambda k: R.keeps(R.BY_KEY[k]))
    return keys, sorted(used)


def special_swap(sale, slots, kp, refused=()):
    """One change that puts a special on the plan: (dinner off, dinner on, [specials it uses]) or None. The dinner that goes is
    one without anything on special; the one that comes uses most of what the plan doesn't have yet."""
    sale = set(sale)
    keys = [s["key"] for s in slots]
    on_plan = {g for k in keys if k in R.BY_KEY for g in P.ingredient_keys(R.BY_KEY[k])}
    out = [s["key"] for s in slots if not s.get("cooked") and s["key"] in R.BY_KEY and not P.ingredient_keys(R.BY_KEY[s["key"]]) & sale]
    if not out:
        return None
    best = None
    for t in P.candidates(kp, set(keys) | set(refused)):
        a = A.adapt(t, kp.get("lock"))
        used = P.ingredient_keys(a) & sale
        if used:
            kept = [R.BY_KEY[k] for k in keys if k != out[-1] and k in R.BY_KEY]
            s = (3 * len(used - on_plan) + len(used)) * 2 - 2 * [P.protein(c) for c in kept].count(P.protein(t)) - 0.5 * t["tier"]
            if best is None or s > best[0]:
                best = (s, t["key"], sorted(used))
    return (out[-1], best[1], best[2]) if best else None
