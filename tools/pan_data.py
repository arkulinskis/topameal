"""Refresh the dinners the frying pan knows (theme/assets/tn-nd.js, the line between DINNERS:start and DINNERS:end) from Recipes.py.

    python tools/pan_data.py          rewrite that line (then python tools/assets.py)
    python tools/pan_data.py check    exit 1 when it is out of date (tools/testing/test_server.py calls line())
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = ROOT / "theme" / "assets" / "tn-nd.js"
KIND = {"chicken_thighs": "chicken", "chicken_breast": "chicken", "ground_beef": "mince", "ground_pork": "mince", "sausages": "sausage", "kielbasa": "sausage",
        "chorizo": "sausage", "beef_strips": "steak", "steak": "steak", "salmon": "salmon", "shrimp": "shrimp", "tuna": "tuna", "tofu": "cubes", "halloumi": "cubes",
        "bacon": "bacon", "eggs": "egg", "bell_pepper": "peppers", "mushrooms": "mushrooms", "broccoli": "broccoli", "spinach": "spinach",
        "cherry_tomatoes": "tomatoes", "onion": "onion", "carrots": "carrots", "zucchini": "zucchini", "eggplant": "zucchini", "peas": "peas",
        "chickpeas": "beans", "black_beans": "beans", "white_beans": "beans", "red_lentils": "beans", "cream": "cream", "sour_cream": "cream",
        "coconut_milk": "cream", "crushed_tomatoes": "sauce", "salsa": "sauce", "soy_sauce": "glaze", "bbq_sauce": "glaze", "pesto": "pesto", "curry_powder": "curry",
        "curry_paste": "curry", "parsley": "herbs", "green_onion": "herbs", "cilantro": "herbs", "lemon": "lemon", "lime": "lemon", "olives": "olives"}


def line(R):
    out = [[t["name"], [t["base"]] + list(t["also"]), t["minutes"], list(dict.fromkeys(KIND[g] for g, _ in t["ing"] if g in KIND))] for t in R.BY_KEY.values()]
    return "var DINNERS = %s, KIND = %s;" % (json.dumps(out, separators=(",", ":")), json.dumps(KIND, separators=(",", ":")))


def main():
    sys.path.insert(0, str(ROOT))
    from server_code import Recipes as R
    js, new = JS.read_text(encoding="utf-8"), line(R)
    if new in js:
        return 0
    if "check" in sys.argv:
        print("tn-nd.js: run python tools/pan_data.py")
        return 1
    js = re.sub(r"(/\* DINNERS:start \*/\n).*?(\n\s*/\* DINNERS:end \*/)", lambda m: m.group(1) + "  " + new + m.group(2), js, flags=re.S)
    JS.write_bytes(js.encode("utf-8"))
    print("tn-nd.js: dinners refreshed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
