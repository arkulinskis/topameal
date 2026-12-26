"""Server tests against the strict mock of Anvil (tools/testing/mock).

    python tools/testing/test_server.py          -> prints ALL OK, or the first failure

call(name, ...) runs a server function the way the browser does: by name, with require_user enforced,
and the reply must be JSON (a datetime or a row in a reply fails here, like it would break the page).
Add tests for every new server function: the happy path, bad input, and someone who isn't allowed.
"""
import datetime as dt
import importlib
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
_tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(PROJECT / "server_code", _tmp / "app")
(_tmp / "app" / "__init__.py").write_text("")
os.environ["ANVIL_APP_YAML"] = str(PROJECT / "anvil.yaml")  # the mock's tables follow the app's own schema
sys.path[:0] = [str(HERE / "mock"), str(_tmp)]
import anvil.server  # noqa: E402
import anvil.users  # noqa: E402
import anvil.secrets  # noqa: E402
anvil.secrets.SECRETS["admin_emails"] = "admin@example.com"  # the App Secret, faked
from anvil.tables import app_tables as T  # noqa: E402

M = {p.stem: importlib.import_module("app." + p.stem) for p in sorted((PROJECT / "server_code").glob("*.py"))}
now = dt.datetime.now(dt.timezone.utc)


def call(name, *args):
    r = anvil.server.call(name, *args)
    json.dumps(r)  # strict: must be JSON-able
    return r


def as_user(row):
    anvil.users.CURRENT[0] = row
    anvil.server.session.use(row.get_id() if row is not None else None)


def denied(name, *args):
    try:
        call(name, *args)
    except anvil.server.PermissionDenied:
        return True
    return False


def ok(r, msg=""):
    assert isinstance(r, dict) and r.get("ok"), (msg, r)
    return r


def bad(r, msg=""):
    assert isinstance(r, dict) and r.get("ok") is False and r.get("error"), (msg, r)
    return r


def person(email, name=None, **kw):
    return T.users.add_row(email=email, enabled=True, signed_up=now, display_name=name, **kw)


# ---------------------------------------------------------------------------------- accounts
admin = person("admin@example.com", "The Admin")
ana = person("ana@example.com", "Ana")
bob = person("bob@example.com")

as_user(None)
assert call("get_me") is None
assert denied("update_profile", "X")
as_user(admin)
assert call("get_me")["is_admin"] is True, "ADMIN_EMAILS become admins on first sign-in"
as_user(ana)
me = call("get_me")
assert me["name"] == "Ana" and me["is_admin"] is False
assert ana["last_seen"] is not None
as_user(bob)
assert call("get_me")["name"] == "Bob", "a name comes from the email when none is set"
bad(call("update_profile", " x "))
assert ok(call("update_profile", "  Bob   Stone "))["me"]["name"] == "Bob Stone"

# ---------------------------------------------------------------------------------- feedback
as_user(None)
bad(call("submit_feedback", "bug", "hi"))
ok(call("submit_feedback", "bug", "The button is broken", "guest@example.com", {"page": "#home", "evil": "x" * 9999}))
fb = T.feedback.search()[0]
assert fb["name"] == "Guest" and fb["email"] == "guest@example.com" and "evil" not in fb["context"] and fb["status"] == "new"
for i in range(4):
    ok(call("submit_feedback", "idea", "Idea number %d" % i))
bad(call("submit_feedback", "idea", "One too many this hour"), "rate limit")
as_user(ana)
ok(call("submit_feedback", "nonsense-kind", "Signed-in feedback"))
assert T.feedback.get(message="Signed-in feedback")["kind"] == "other"
assert denied("list_feedback")
as_user(admin)
lst = call("list_feedback")
assert lst["counts"]["new"] == 6 and len(lst["items"]) == 6
fid = lst["items"][0]["id"]
ok(call("set_feedback_status", fid, "done", "Fixed it"))
assert call("list_feedback", "done")["items"][0]["note"] == "Fixed it"
bad(call("set_feedback_status", fid, "weird"))
bad(call("set_feedback_status", "nope", "done"))
ok(call("delete_feedback", fid))
assert len(call("list_feedback")["items"]) == 5

# ---------------------------------------------------------------------------------- admin
as_user(ana)
for fn, args in [("admin_overview", ()), ("list_users", ()), ("set_admin", (bob.get_id(), True)), ("demo_load", ()), ("demo_remove", ())]:
    assert denied(fn, *args), fn
as_user(admin)
ov = call("admin_overview")
assert ov["users"] == 3 and ov["admins"] == 1 and ov["feedback_new"] == 5 and ov["kitchens"] == 0
assert len(call("list_users")["users"]) == 3 and len(call("list_users", "bob")["users"]) == 1
ok(call("set_admin", bob.get_id(), True))
assert bob["is_admin"] is True
bad(call("set_admin", admin.get_id(), False), "can't remove your own admin")
ok(call("set_enabled", bob.get_id(), False))
assert bob["enabled"] is False
bad(call("set_enabled", admin.get_id(), False))
ok(call("set_enabled", bob.get_id(), True))
ok(call("set_admin", bob.get_id(), False))
assert bob["is_admin"] is False

# ---------------------------------------------------------------------------------- the catalogue
R, P = M["Recipes"], M["Planner"]
assert len(R.TOPPERS) >= 20 and len(R.BY_KEY) == len(R.TOPPERS), "unique topper keys"
for t in R.TOPPERS:
    assert t["base"] in R.BASES and all(b in R.BASES for b in t["also"]), t["key"]
    assert all(g in R.GROCERIES for g, _ in t["ing"]), t["key"]
    assert all(d in R.DISHES and d != "pot" for d in t["dishes"]) and "pan" in t["dishes"], t["key"]
    assert t["tier"] in (1, 2, 3) and 3 <= len(t["steps"]) <= 6 and t["tip"], t["key"]
    assert len([p for p in R.PROTEINS if p in t["tags"]]) == 1, "exactly one protein tag: " + t["key"]
    assert not any(h in [g for g, _ in t["ing"]] for h in R.AT_HOME), t["key"]
assert all(g[2] in dict(R.AISLES) and g[4] in ("sum", "one") for g in R.GROCERIES.values())
used = {g for t in R.TOPPERS for g, _ in t["ing"]}
assert used | set(M["Allergens"].FRESH.values()) == set(R.GROCERIES), "unused groceries: %s" % (set(R.GROCERIES) - used)
for avoid in [[a] for a, _ in R.AVOID]:
    assert len(P.candidates({"avoid": avoid, "budget": 3}, set())) >= 4, "enough toppers without %s" % avoid

# ---------------------------------------------------------------------------------- the planner (pure)
import random  # noqa: E402
kit = {"people": 2, "nights": 4, "budget": 2, "avoid": [], "never": []}
for seed in range(40):
    keys = P.pick(4, kit, rng=random.Random(seed))
    assert len(keys) == 4 and len(set(keys)) == 4
    assert all(R.BY_KEY[k]["tier"] <= 2 for k in keys), "budget respected"
    prots = [P.protein(R.BY_KEY[k]) for k in keys]
    assert len(set(prots)) >= 3, "Mom mixes up the proteins: %s" % prots
veg = P.pick(5, dict(kit, avoid=["vegetarian"]))
assert veg and all("veg" in R.BY_KEY[k]["tags"] for k in veg)
assert "tuscan_chicken" not in P.pick(7, dict(kit, never=["tuscan_chicken"], budget=3))
ordered = P.order([{"key": "tuna_tomato", "cooked": None}, {"key": "lemon_salmon", "cooked": None}, {"key": "sausage_peppers", "cooked": "2026-01-01"}])
assert [s["key"] for s in ordered] == ["sausage_peppers", "lemon_salmon", "tuna_tomato"], "cooked first, then most perishable"
lst = P.shopping(["tuscan_chicken", "sausage_mushroom_cream"], 2)
flat = {i["key"]: i for a in lst["aisles"] for i in a["items"]}
assert flat["cream"]["text"].startswith("2 cartons") and flat["garlic"]["text"].startswith("1 jar"), "sum vs one"
assert flat["spinach"]["for"] == ["Creamy Tuscan chicken", "Creamy sausage & mushroom"]
assert [a["key"] for a in lst["aisles"]] == [k for k, _ in R.AISLES if k in {a["key"] for a in lst["aisles"]}], "walking order"
assert P.shopping(["tuscan_chicken"], 4)["aisles"][0]["items"][0]["text"].startswith("2 packs"), "scales with people"
assert P.shopping(["tuscan_chicken"], 1)["aisles"][0]["items"][0]["text"].startswith("1 pack")
assert "baby spinach" in P.shared(["tuscan_chicken", "sausage_mushroom_cream"])
d0 = dt.date(2026, 3, 2)
sch = P.schedule([{"key": "tuna_tomato", "cooked": None}, {"key": "sausage_peppers", "cooked": None}, {"key": "x", "cooked": None},
                  {"key": "honey_garlic_chicken", "cooked": None}], d0)
assert len(sch) == 3 and sch[0]["cook_by"] is None, "unknown keys are skipped; no cook-by before shopping"
sch = P.schedule([{"key": "tuna_tomato", "cooked": None}, {"key": "sausage_peppers", "cooked": None}, {"key": "honey_garlic_chicken", "cooked": None}], d0, d0)
assert sch[2]["freeze"] and sch[2]["perishable"] == "boneless chicken thighs", "chicken planned for day 3 of 2: freeze tip"
assert sch[1]["cook_by"] == "2026-03-03" and sch[0]["cook_by"] is None, "cook-by from the shopping day; tins keep"
assert P.schedule([{"key": "lemon_salmon", "cooked": None}], d0 + dt.timedelta(days=2), d0)[0]["past_best"]

# ---------------------------------------------------------------------------------- demo data + the kitchen
today = now.date().isoformat()
as_user(None)
assert denied("get_week", today) and denied("say_no", "x") and denied("get_kitchen") and denied("save_kitchen", {})
sample = call("sample_week")
assert len(sample["slots"]) == 4 and sample["list"]["total"] > 4, "visitors can peek at a sample week"
assert not T.weeks.search(), "the sample saves nothing"

as_user(ana)
r = ok(call("get_week", today))
assert M["DemoData"].state() == "loaded" and T.weeks.search(is_demo=True), "demo loads on first visit"
w, k = r["week"], r["kitchen"]
assert k["people"] == 2 and k["nights"] == 4 and k["confirmed"] is False, "Mom assumes, the member corrects"
assert len(w["slots"]) == 4 and w["next"] == w["slots"][0]["key"] and not w["shopped"]
assert w["list"]["total"] > 5 and w["at_home"][:3] == ["rice", "pasta", "potatoes"]
keeps = [s["keeps"] for s in w["slots"]]
assert keeps == sorted(keeps), "most perishable first"
assert ok(call("get_week", "garbage"))["week"]["id"] == w["id"], "a bad date falls back to the server's"
assert ok(call("get_week", "1999-01-01"))["week"]["id"] == w["id"], "a far-off date is ignored"
ok(call("confirm_kitchen"))
assert call("get_kitchen")["kitchen"]["confirmed"] is True

# say no, then change your mind
first = w["slots"][0]["key"]
r = ok(call("say_no", first, today))
w2, repl = r["week"], r["replaced_by"]
assert first not in [s["key"] for s in w2["slots"]] and len(w2["slots"]) == 4 and r["replaced_by"] and r["note"]
assert [n["key"] for n in w2["nos"]] == [first]
bad(call("say_no", first, today), "can't refuse what isn't planned")
bad(call("say_no", "nonsense", today))
r = ok(call("say_yes", first, today))
w3 = r["week"]
assert first in [s["key"] for s in w3["slots"]] and len(w3["slots"]) == 4, "it comes back in its replacement's place"
assert [(n["key"], n["auto"]) for n in w3["nos"]] == [(repl, True)], "the replacement is set aside, not lost"
bad(call("say_yes", "nonsense", today))
# three noes and it's off the list for good
target = w3["slots"][-1]["key"]
T.kitchens.get(owner=ana)["no_counts"] = {target: 2}   # two noes on earlier weeks (a no then a yes cancels out)
r = ok(call("say_no", target, today))
assert target in [n["key"] for n in r["kitchen"]["never"]] and "three times" in r["note"]
assert target not in [s["key"] for s in r["week"]["slots"]]

# cooking and shopping
wk = call("get_week", today)["week"]
key0 = wk["slots"][0]["key"]
cook = ok(call("get_cook", key0, today))
assert cook["in_plan"] and cook["topper"]["steps"] and cook["topper"]["ingredients"] and cook["base"]["how"] and cook["people"] == 2
bad(call("get_cook", "nope", today))
assert ok(call("get_cook", "red_lentil_dal" if key0 != "red_lentil_dal" else "shakshuka", today))["in_plan"] in (True, False)
item = wk["list"]["aisles"][0]["items"][0]["key"]
assert ok(call("set_checked", item, True, today))["checked"] == 1
assert ok(call("set_checked", item, True, today))["checked"] == 1, "ticking twice doesn't double up"
bad(call("set_checked", "not-a-thing", True, today))
r = ok(call("set_shopped", True, today))
assert r["week"]["shopped"] == today and r["week"]["list"]["done"] == r["week"]["list"]["total"], "shopping done ticks everything"
assert all(s["cook_by"] or s["keeps"] >= 30 for s in r["week"]["slots"]), "every dinner gets a cook-by day"
r = ok(call("set_cooked", key0, True, today))
assert r["week"]["slots"][0]["cooked"] == today and r["week"]["next"] != key0
bad(call("say_no", key0, today), "cooked dinners can't be refused")
r = ok(call("set_cooked", key0, False, today))
assert not any(s["cooked"] for s in r["week"]["slots"])
bad(call("set_cooked", "nope", True, today))
for s in call("get_week", today)["week"]["slots"]:
    r = ok(call("set_cooked", s["key"], True, today))
assert r["week"]["all_done"] and r["week"]["story"]["cooked"] == len(r["week"]["slots"])

# a new week avoids last week's dinners
old_keys = {s["key"] for s in r["week"]["slots"]}
r = ok(call("new_plan", today))
assert r["week"]["id"] != wk["id"] and not (old_keys & {s["key"] for s in r["week"]["slots"]})
assert r["week"]["story"]["weeks"] == 2

# kitchen settings refit the plan
bad(call("save_kitchen", "nope"))
bad(call("save_kitchen", {"people": 0}))
bad(call("save_kitchen", {"nights": "lots"}))
r = ok(call("save_kitchen", {"people": 3, "nights": 3, "budget": 1, "avoid": ["vegetarian", "made-up"], "never": []}, today))
k, w = r["kitchen"], r["week"]
assert k["people"] == 3 and k["avoid"] == ["vegetarian"] and k["never"] == [], "unknown avoid options are dropped; never list cleared"
assert len(w["slots"]) == 3 and all("veg" in R.BY_KEY[s["key"]]["tags"] and s["tier"] == 1 for s in w["slots"]), "plan refitted"
assert w["people"] == 3
r = ok(call("save_kitchen", {"nights": 6, "avoid": [], "budget": 3}, today))
assert len(r["week"]["slots"]) == 6

# someone else's data stays theirs
as_user(bob)
bw = ok(call("get_week", today))["week"]
assert bw["id"] != r["week"]["id"] and bw["story"]["weeks"] == 1
as_user(ana)
assert ok(call("get_week", today))["week"]["id"] == r["week"]["id"]

# admin
assert denied("admin_kitchen_stats")
as_user(admin)
st = call("admin_kitchen_stats")
assert st["weeks"] >= 4 and st["kitchens"] >= 5 and st["cooked"] >= 1 and len(st["toppers"]) == len(R.TOPPERS)
assert call("admin_overview")["kitchens"] >= 2

# demo data on and off
ok(call("demo_remove"))
assert M["DemoData"].state() == "removed" and not T.weeks.search(is_demo=True) and not T.kitchens.search(is_demo=True)
assert not T.users.search(is_demo=True) and T.weeks.search(owner=ana), "removing demo data keeps real data"
as_user(ana)
call("get_week", today)
assert M["DemoData"].state() == "removed", "removed demo data doesn't come back by itself"
as_user(admin)
ok(call("demo_load"))
n = len(T.weeks.search(is_demo=True))
ok(call("demo_load"))
assert len(T.weeks.search(is_demo=True)) == n, "reloading replaces the demo instead of doubling it"

# ---------------------------------------------------------------------------------- households
as_user(ana)
inv = ok(call("get_invite"))
code = inv["code"]
assert inv["kitchen"]["is_owner"] and not inv["kitchen"]["shared"] and len(code) >= 8
assert ok(call("get_invite"))["code"] == code, "the same link until a new one is made"
as_user(None)
pk = ok(call("peek_invite", code))
assert pk["owner"] == "Ana" and pk["names"] == ["Ana"] and pk["member"] is False
assert "example.com" not in json.dumps(pk), "the join page never shows emails"
bad(call("peek_invite", "not-a-real-code"))
bad(call("peek_invite", None))
assert denied("join_household", code) and denied("get_invite") and denied("too_tired")
as_user(bob)
bob_week = call("get_week", today)["week"]["id"]
assert ok(call("peek_invite", code))["member"] is False
ok(call("join_household", code))
assert ok(call("peek_invite", code))["member"] is True
bw = call("get_week", today)["week"]
as_user(ana)
aw = call("get_week", today)["week"]
assert bw["id"] == aw["id"] and bw["id"] != bob_week, "a household shares one plan"
as_user(bob)
hk = call("get_kitchen")["kitchen"]
assert hk["shared"] and [m["name"] for m in hk["household"]] == ["Ana", "Bob Stone"] and not hk["is_owner"]
assert "email" not in json.dumps(hk["household"])
item = bw["list"]["aisles"][0]["items"][0]["key"]
ok(call("set_checked", item, True, today))
as_user(ana)
assert call("get_ticks", today)["checked"][item] == "Bob", "ticks remember who ticked them"
flat = {i["key"]: i for a in call("get_week", today)["week"]["list"]["aisles"] for i in a["items"]}
assert flat[item]["by"] == "Bob" and flat[item]["checked"]
ok(call("save_kitchen", {"people": 4}, today))
as_user(bob)
assert call("get_kitchen")["kitchen"]["people"] == 4, "settings are shared too"
bad(call("get_invite", True), "only the owner makes a new link")
bad(call("remove_member", ana.get_id()), "only the owner removes people")
assert ok(call("get_invite"))["code"] == code, "anyone in the household can share the link"
as_user(ana)
bad(call("leave_household"), "you can't leave your own kitchen")
bad(call("remove_member", admin.get_id()), "not in the kitchen")
bad(call("remove_member", "nope"))
assert not ok(call("remove_member", bob.get_id()))["kitchen"]["shared"]
as_user(bob)
assert call("get_week", today)["week"]["id"] == bob_week, "removed: back to their own plan"
ok(call("join_household", code))
r = ok(call("leave_household"))
assert not r["kitchen"]["shared"] and call("get_week", today)["week"]["id"] == bob_week
bad(call("leave_household"))
as_user(ana)
new = ok(call("get_invite", True))["code"]
assert new != code
assert "already" in ok(call("join_household", new))["note"]
as_user(bob)
bad(call("join_household", code), "the old link stops working")
# the demo household, and removing demo data frees real people from demo kitchens
maya, sam = T.users.get(email="maya.demo@example.com"), T.users.get(email="sam.demo@example.com")
assert sam["kitchen"] == T.kitchens.get(owner=maya), "demo: Sam shares Maya's kitchen"
bob["kitchen"] = sam["kitchen"]
as_user(admin)
ok(call("demo_remove"))
assert bob["kitchen"] is None
as_user(bob)
assert call("get_week", today)["week"]["id"] == bob_week
as_user(admin)
ok(call("demo_load"))

# ---------------------------------------------------------------------------------- too tired tonight
as_user(ana)
w = call("get_week", today)["week"]
todo = [s for s in w["slots"] if not s["cooked"]]
expect = min(todo, key=lambda s: (s["dish_count"], s["minutes"], todo.index(s)))["key"]
r = ok(call("too_tired", today))
if expect == w["next"]:
    assert "already" in r["note"]
else:
    assert r["tonight"] == expect and r["week"]["next"] == expect and "wash" in r["note"]
wrow = T.weeks.get_by_id(w["id"])
wrow["slots"] = [{"key": "lemon_salmon", "cooked": None}, {"key": "tuna_tomato", "cooked": None}]
wrow["shopped"] = now.date()
r = ok(call("too_tired", today))
assert r["week"]["next"] == "tuna_tomato" and "freezer" in r["note"], "tired: the tin one tonight, freeze the salmon"
r = ok(call("say_no", "lemon_salmon", today))
assert r["week"]["next"] == "tuna_tomato", "tonight's pick stays first"
ok(call("set_cooked", "tuna_tomato", True, today))
r = ok(call("too_tired", today))
assert "last one" in r["note"]

# ---------------------------------------------------------------------------------- the allergy lock: every way to a dinner, every allergen
A, X, K, Stores, Prep, Match, Plates = (M[n] for n in ("Allergens", "Extras", "Kitchen", "Stores", "Prep", "Match", "Plates"))
assert set(R.GROCERIES) | set(R.BASES) <= set(A.CONTAINS), "every grocery and base has its allergens written down"
assert set(A.MAYBE) <= set(A.CONTAINS) and A.MIXES <= set(R.GROCERIES)
assert all(x in A.NAMES for v in list(A.CONTAINS.values()) + list(A.MAYBE.values()) for x in v.split()), "only names from the official lists"
assert all(g in R.GROCERIES for _, _, gs in A.FOODS for g in gs)
assert A.in_grocery("mystery_sauce", "milk") and A.in_grocery("onion", "made-up"), "unknown is unsafe"
assert not A.safe({"key": "x", "base": "rice", "also": [], "ing": [("mystery_sauce", 1)]}, ["milk"]) and not A.safe(None, [])
assert A.clean(["milk", "made-up"]) is None and A.clean(["milk", "peanuts"]) == ["peanuts", "milk"]
EVERY = [x for x, _ in A.ALLERGENS] + ["f:" + x for x, _, _ in A.FOODS]
# the tags people already use and the lock agree on the plain cases
for t in R.TOPPERS:
    tags, has = set(t["tags"]), {x for g, _ in t["ing"] for x in A.CONTAINS[g].split()}
    assert not (has & {"nuts", "peanuts"}) or "nuts" in tags, t["key"]
    assert not ("milk" in has) or "dairy" in tags, t["key"]
    assert not ("fish" in has) or "fish" in tags, t["key"]
    assert not ("crustaceans" in has) or "shellfish" in tags, t["key"]


def text_of(t):
    return " ".join([t["blurb"], t["tip"]] + t["steps"]).lower()


for lock in EVERY:
    for t in R.TOPPERS:
        a = A.adapt(t, [lock])
        assert (a is None) == (not A.safe(t, [lock]))
        if a:
            assert not any(A.in_grocery(g, lock) for g, _ in a["ing"]) and not A.in_grocery(a["base"], lock), (lock, t["key"])
            assert not any(A.in_grocery(b, lock) for b in a["also"])
            if a["base"] != t["base"]:
                assert t["base"] not in text_of(a), "a swapped base isn't mentioned any more: %s" % t["key"]
assert A.adapt(R.BY_KEY["sausage_peppers"], ["fish"])["ing"] == R.BY_KEY["sausage_peppers"]["ing"]
g = A.adapt(R.BY_KEY["quick_bolognese"], ["gluten"])
assert g["base"] == "potatoes" and "potatoes" in " ".join(g["steps"]) and "bacon_peas_pasta" not in [t["key"] for t in P.candidates(dict(kit, lock=["gluten"]), ())]
s = [x for a in P.shopping(["chickpea_ratatouille"], 2, lock=["milk"])["aisles"] for x in a["items"]]
assert "fresh_garlic" not in [x["key"] for x in s], "garlic from the jar is fine without milk"
assert A.adapt(R.BY_KEY["sticky_tofu"], ["milk"])["ing"][3][0] == "fresh_ginger", "a tube that can hold milk becomes fresh ginger"

cook1, cook2 = person("lock1@example.com", "Lena"), person("lock2@example.com", "Noor")


def dinners(r):
    return [s["key"] for s in r["week"]["slots"] if not s["cooked"]]


def clear(keys, lock, where):
    for key in keys:
        assert A.safe(R.BY_KEY[key], [lock]), "%s got past the %s lock through: %s" % (key, lock, where)


def unsafe_list(lock):
    return [t["key"] for t in R.TOPPERS if not A.safe(t, [lock])]


EVERYTHING = ".".join(t["key"] for t in R.TOPPERS)
for lock in EVERY:
    for u in (cook1, cook2):     # a clean slate for every allergen
        u["kitchen"] = None
        for kr in T.kitchens.search(owner=u):
            for tb in (T.weeks, T.ballots):
                for x in tb.search(kitchen=kr):
                    x.delete()
            kr.delete()
        as_user(u)
        anvil.server.session._d.clear()
    as_user(cook1)
    kr = K.own_kitchen(cook1)
    kr.update(budget=3, nights=7)
    nope = unsafe_list(lock)
    w0 = ok(call("get_week", today))["week"]
    row = T.weeks.get_by_id(w0["id"])
    row["slots"] = [{"key": x, "cooked": None} for x in nope[:4]]
    r = ok(call("add_lock", [lock], "Leo", today))
    assert r["lock"] == [A.name(lock)] and r["note"].startswith("Locked")
    clear(dinners(call("get_week", today)), lock, "setting the lock")
    if not dinners(call("get_week", today)):
        assert not P.candidates(K.kitchen_plain(kr), ()), "nothing left: says so instead of loosening"
        assert call("get_week", today)["week"]["choice"] == 0
    for _ in range(3):
        clear(dinners(ok(call("new_plan", today))), lock, "a new week")
    ds = dinners(call("get_week", today))
    for key in ds[:3]:
        r = ok(call("say_no", key, today))
        clear(dinners(r), lock, "a swap")
        clear([n["key"] for n in r["week"]["nos"]], lock, "the tray")
    row = T.weeks.get_by_id(call("get_week", today)["week"]["id"])
    if nope:
        row["nos"] = [{"key": nope[0], "by": None}]
        bad(call("say_yes", nope[0], today), "bringing back a locked dinner")
        c = ok(call("get_cook", nope[0], today))
        assert c.get("locked") and "topper" not in c, "the recipe page won't cook it either"
        for i in range(0, len(nope), 6):
            r = call("adopt_week", ".".join(nope[i:i + 6]), today)
            if r["ok"]:
                clear(dinners(r), lock, "a sent week")
            pk = ok(call("peek_week", ".".join(nope[i:i + 6])))
            assert all(c["swap"] for c in pk["slots"]), "a sent week marks what will be swapped"
        # favourites and a good week again
        old = T.weeks.add_row(kitchen=kr, owner=cook1, started=now.date() - dt.timedelta(days=20), slots=[{"key": x, "cooked": today, "verdict": "loved"} for x in nope[:5]],
                              nos=[], checked={}, shopped=None, created=now - dt.timedelta(days=20), updated=now, is_demo=False)
        clear(dinners(ok(call("new_plan", today))), lock, "favourites")
        anvil.server.session._d.clear()
        r = call("repeat_week", old.get_id(), today)
        if r["ok"]:
            clear(dinners(r), lock, "a good week again")
        # hand-made calls
        have = [g for g, _ in R.BY_KEY[nope[0]]["ing"]]
        bad(call("left_cook", [nope[0]], have, today))
        plan = dinners(call("get_week", today))
        if plan:
            bad(call("flyer_take", plan[0], nope[0], today))
    r = ok(call("left_ideas", [g for g in R.GROCERIES], [], today))
    clear([d["key"] for d in r["dinners"]], lock, "what's left")
    if r["dinners"]:
        ok(call("left_cook", [d["key"] for d in r["dinners"]], [], today))
        clear(dinners(call("get_week", today)), lock, "cooking what's left")
    r = ok(call("flyer_ideas", list(Match.SPECIALS), "", [], today))
    if r["swap"]:
        clear([r["swap"]["dinner"]["key"]], lock, "a flyer")
        ok(call("flyer_take", r["swap"]["off"], r["swap"]["dinner"]["key"], today))
    clear(dinners(ok(call("flyer_week", list(R.GROCERIES), today))), lock, "a week from the flyer")
    # votes: opened before the lock, so the ballot holds locked dinners
    anvil.server.session._d.clear()
    T.ballots.add_row(kitchen=kr, code="vote" + "a" * 12, keys=nope[:4] + ["honey_garlic_chicken"], picks=[[x] for x in nope[:4]], created=now, closed=False)
    clear([d["key"] for d in ok(call("get_ballot", "vote" + "a" * 12))["dinners"]], lock, "a vote page")
    if nope:
        bad(call("cast_vote", "vote" + "a" * 12, [nope[0]]))
        clear(dinners(ok(call("use_votes", today))), lock, "votes")
    r = call("open_ballot", today)
    if r["ok"]:
        clear([d["key"] for d in r["dinners"]], lock, "a new vote")
    clear(dinners(ok(call("save_kitchen", {"nights": 7, "budget": 3, "avoid": [], "never": []}, today))), lock, "kitchen settings")
    ok(call("too_tired", today))
    clear(dinners(call("get_week", today)), lock, "too tired tonight")
    ok(call("set_shopped", True, today))
    pl = ok(call("sunday", today))["plan"]
    clear([x["key"] for x in (pl or {"nights": []})["nights"]], lock, "Sunday")
    for d in call("get_week", today)["week"]["list"]["aisles"]:
        assert not any(A.in_grocery(i["key"], lock) for i in d["items"]), (lock, d)
    # shared kitchens: Noor has no lock; Leo's lock comes along when Lena moves in, and stays with Lena when she leaves
    as_user(cook2)
    anvil.server.session._d.clear()
    ok(call("get_week", today))
    kr2 = K.own_kitchen(cook2)
    T.weeks.search(kitchen=kr2)[0]["slots"] = [{"key": x, "cooked": None} for x in nope[:4]]
    code2 = ok(call("get_invite"))["code"]
    as_user(cook1)
    assert ok(call("peek_invite", code2))["brings"] == [A.name(lock)]
    assert "lock came with you" in ok(call("join_household", code2, today))["note"]
    clear([s["key"] for s in T.weeks.search(kitchen=kr2)[0]["slots"]], lock, "someone moving in")
    as_user(cook2)
    clear(dinners(call("get_week", today)), lock, "a shared kitchen")
    e = ok(call("get_locks"))["entries"]
    assert len(e) == 1 and e[0]["can"] is False and e[0]["from"] == "Lena"
    bad(call("remove_lock", e[0]["id"]), "only who brought it takes it off")
    other = "sesame" if lock == "lupin" else "lupin"
    ok(call("add_lock", [other], "", today))
    as_user(cook1)
    r = ok(call("leave_household"))
    assert "kept the allergy lock" in r["note"] and set(K.lock_of(kr)) == {lock, other}, "leaving never loses a lock"

# swapping a jar for the fresh thing, the "at home" line, the two plates
as_user(cook1)
kr["locks"] = [{"id": "a", "who": "", "what": ["gluten"]}]
wr = K._latest(kr)
wr["slots"], wr["shopped"], wr["checked"] = [{"key": "chickpea_ratatouille", "cooked": None}], None, {}
w = call("get_week", today)["week"]
assert "pasta" not in w["at_home"] and w["slots"][0]["base"] == "rice" and w["lock"] == ["Wheat and gluten"]
c = ok(call("get_cook", "chickpea_ratatouille", today))
assert c["base"]["key"] == "rice" and "pasta" not in json.dumps(c["topper"]["steps"]) and c["lock"] and c["labels"]
kr["locks"] = [{"id": "a", "who": "", "what": ["sulphites"]}]
assert call("get_week", today)["week"]["choice"] == 1, "one dinner left, and it says so"
kr["locks"] = [{"id": "a", "who": ""}]
assert not P.candidates(K.kitchen_plain(kr), ()), "a lock that can't be read makes everything unsafe"
kr["locks"] = None
bad(call("add_lock", ["made-up"], "", today))
bad(call("add_lock", [], "", today))
for t in R.TOPPERS:
    p = Plates.PLATES[t["key"]]
    assert 0 <= p["after"] <= len(t["steps"]) and p["little"] and p["hot"] and all(x in R.GROCERIES for x in p["needs"]), t["key"]
assert len({p["little"] for p in Plates.PLATES.values()}) == len(R.TOPPERS), "every little plate is written for its own dinner"
assert K._plates(R.BY_KEY["kielbasa_skillet"], ["mustard"]) and K._plates(R.BY_KEY["kielbasa_skillet"], ["mustard"])["hot"] is None

# ---------------------------------------------------------------------------------- what's left, specials, votes
anvil.server.session._d.clear()
ok(call("save_kitchen", {"nights": 4, "budget": 3, "avoid": [], "never": []}, today))
bad(call("left_ideas", [], [], today))
r = ok(call("left_ideas", ["chicken_thighs", "broccoli", "spinach", "cream", "cherry_tomatoes"], [], today))
assert len(r["dinners"]) == 2 and not r["over"], "two dinners finish it: %s" % r
assert r["rules"] == [{"name": "chicken thighs", "days": "2 to 3 days"}]
r2 = ok(call("left_ideas", ["chicken_thighs", "broccoli", "spinach", "cream", "cherry_tomatoes"], [d["key"] for d in r["dinners"]], today))
assert not {d["key"] for d in r["dinners"]} & {d["key"] for d in r2["dinners"]}, "no thanks: two others"
ok(call("left_cook", [d["key"] for d in r["dinners"]], ["chicken_thighs", "broccoli"], today))
w = call("get_week", today)["week"]
assert {s["key"] for s in w["slots"][:2]} == {d["key"] for d in r["dinners"]} and len(w["slots"]) <= 7
assert [i["checked"] for a in w["list"]["aisles"] for i in a["items"] if i["key"] == "chicken_thighs"] == [True]
wr = K._latest(kr)
wr["shopped"], wr["checked"] = now.date() - dt.timedelta(days=5), {"chicken_thighs": "Lena", "spinach": "Lena"}
it = {i["key"]: i for i in ok(call("left_start", today))["items"]}
assert it["chicken_thighs"]["age"] == "bin" and not it["chicken_thighs"]["on"], "five-day-old raw chicken is never suggested"
assert ok(call("left_ideas", ["chicken_thighs", "spinach"], [], today))["old"] == ["chicken thighs"]
assert "chicken_thighs" not in str(ok(call("left_ideas", ["chicken_thighs", "spinach"], [], today))["dinners"])
found, missed = Match.read("Fresh boneless chicken thighs 4.99/lb\nPoivrons rouges 2,99\nGREEN ONIONS 2/$1\nToothpaste\nSaumon de l'Atlantique")
assert set(found) == {"chicken_thighs", "bell_pepper", "green_onion", "salmon"} and missed == ["Toothpaste"], (found, missed)
assert Match.read("sour cream")[0] == ["sour_cream"] and Match.read("coconut milk")[0] == ["coconut_milk"] and Match.read("")[0] == []
ok(call("new_plan", today))
r = ok(call("flyer_ideas", ["eggplant"], "", [], today))
if r["swap"]:
    assert "eggplant" in r["swap"]["uses"]
    r3 = ok(call("flyer_ideas", ["eggplant"], "", [r["swap"]["dinner"]["key"]], today))
    assert not r3["swap"] or r3["swap"]["dinner"]["key"] != r["swap"]["dinner"]["key"]
    ok(call("flyer_take", r["swap"]["off"], r["swap"]["dinner"]["key"], today))
    assert r["swap"]["dinner"]["key"] in dinners(call("get_week", today)) and r["swap"]["off"] in [n["key"] for n in call("get_week", today)["week"]["nos"]]
bad(call("flyer_take", "nope", "shakshuka", today))
b = ok(call("open_ballot", today))
assert b["open"] and len(b["dinners"]) == 8 and b["count"] == 0
picks = [d["key"] for d in b["dinners"]]
as_user(None)
v = ok(call("get_ballot", b["code"]))
assert set(v) == {"ok", "dinners", "count"} and "Lena" not in json.dumps(v), "the vote page says nothing about the people"
bad(call("get_ballot", "nope"))
bad(call("cast_vote", b["code"], picks[:3]))
bad(call("cast_vote", b["code"], ["not-a-dinner"]))
bad(call("cast_vote", b["code"], []))
ok(call("cast_vote", b["code"], [picks[5], picks[6]]))
assert ok(call("cast_vote", b["code"], [picks[6]]))["count"] == 2
assert denied("use_votes") and denied("open_ballot") and denied("my_ballot")
as_user(bob)
bad(call("use_votes", today), "someone else's kitchen has no votes")
as_user(cook1)
r = ok(call("use_votes", today))
assert {picks[5], picks[6]} <= set(dinners(r)) and "2 people voted" in r["note"]
bad(call("cast_vote", b["code"], [picks[0]]), "a closed vote is closed")

# ---------------------------------------------------------------------------------- the shop learns, Sunday, good weeks, sponsor
route = ["cream", "eggs", "onion", "spinach", "broccoli", "chicken_thighs", "tuna"]     # this shop starts at the fridge
trail = [[g, 1000 + 60 * i, "u1"] for i, g in enumerate(route)] + [["soy_sauce", 990, "u1"], ["salsa", 1100, "u2"]]
assert Stores.one_trip(trail) == route, "one person's order, without the cupboard"
assert Stores.one_trip([[g, 1000 + i, "u1"] for i, g in enumerate(route)]) is None, "all ticked at the till: nothing learned"
one = Stores.learn(None, trail)
lst = P.shopping(["tuscan_chicken", "egg_fried_rice", "tuna_tomato", "honey_garlic_chicken"], 2)
before = [a["key"] for a in lst["aisles"]]
assert [a["key"] for a in Stores.arrange(P.shopping(["tuscan_chicken", "egg_fried_rice"], 2), one)["aisles"]][0] == "meat", "one trip isn't enough"
two = Stores.learn(one, trail)
after = [a["key"] for a in Stores.arrange(lst, two)["aisles"]]
assert after[0] == "fridge" and after.index("veg") < after.index("meat") and after[-1] == "cupboard" and set(after) == set(before), after
moved, err = Stores.change(two, "move", ["meat", -1])
assert not err and Stores.summary(moved)["moved"] and Stores.summary(moved)["learned"]
assert Stores.change(two, "move", ["nope", 1])[1] and Stores.change(two, "drop", "s1")[1] and Stores.change(two, "add", "")[1]
assert Stores.summary(Stores.change(two, "forget")[0])["trips"] == 0
wr = K._latest(kr)
wr["shopped"] = None
wr["trail"] = trail
r = ok(call("set_shopped", True, today))
assert r["learned"] == 1 and wr["trail"] == [] and r["week"]["store"]["trips"] == 1
assert ok(call("store_change", "add", "Market"))["week"]["store"]["name"] == "Market", "free while payments are off"
wr["shopped"], wr["trail"] = None, None
ok(call("set_checked", "garlic", True, today))
assert wr["trail"][0][0] == "garlic" and len(wr["trail"]) == 1
for combo in (["quick_bolognese", "honey_garlic_chicken", "beef_broccoli", "red_lentil_dal"], ["tuscan_chicken", "sausage_peppers", "steak_bites"],
              ["garlic_shrimp", "tuna_tomato"], ["butter_chicken", "black_bean_chili", "teriyaki_salmon", "sticky_tofu"]):
    for people in (1, 2, 4, 8):
        pl = Prep.plan([{"key": x, "cooked": None} for x in combo], d0, people)
        assert pl["minutes"] <= 40 and 2 <= len(pl["nights"]) <= 3, (combo, people, pl["minutes"])
        assert all((dt.date.fromisoformat(n["day"]) - d0).days <= Prep.KEEP for n in pl["nights"]), "eaten in time"
        assert pl["use_by"] == "2026-03-05"
assert Prep.plan([{"key": "tuna_tomato", "cooked": None}], d0, 2) is None
assert set(Prep.AHEAD) | set(Prep.SAUCE) <= set(R.BY_KEY)
wr["saved"] = None
assert ok(call("keep_week", True, None, today))["kept"] and call("get_week", today)["week"]["saved"]
kept_id, kept_keys = wr.get_id(), [s["key"] for s in wr["slots"]]
ok(call("new_plan", today))
gw = ok(call("good_weeks", today))
assert kept_id in [x["id"] for x in gw["weeks"]] and gw["weeks"][0]["kept"]
assert sorted(dinners(ok(call("repeat_week", kept_id, today)))) == sorted(kept_keys), "the good week, again"
as_user(bob)
bad(call("repeat_week", kept_id, today), "someone else's week")
bad(call("keep_week", True, kept_id, today))
# with payments on: two kept weeks, two Sundays and one shop are free; one buyer unlocks the kitchen; the lock never costs anything
L, was = M["Lifetime"], M["Lifetime"].gate_on
L.gate_on = lambda s=None: True
try:
    as_user(cook2)
    anvil.server.session._d.clear()
    for i in range(3):
        ok(call("new_plan", today))
        r = call("keep_week", True, None, today)
        assert r["ok"] is (i < 2) and (i < 2 or r["paid"]), i
        r = call("sunday", today)
        assert r["ok"] is (i < 2) or r.get("plan") is None, i
    assert call("store_change", "add", "Market")["paid"]
    ok(call("add_lock", ["milk"], "", today))
    ok(call("left_ideas", ["eggs"], [], today))
    old_unlocked, L.unlocked = L.unlocked, lambda user=None, s=None, was_free=False: user == cook1
    cook1["kitchen"] = K.own_kitchen(cook2)
    ok(call("keep_week", True, None, today), "one person in the kitchen paid")
    L.unlocked = old_unlocked
    cook1["kitchen"] = None
finally:
    L.gate_on = was
as_user(bob)
assert denied("admin_sponsors") and denied("admin_save_sponsor", {}) and denied("admin_sponsor_active", "x", True) and denied("admin_delete_sponsor", "x")
assert ok(call("get_ask", today))["sponsor"] is None
bad(call("get_sponsored"))
as_user(admin)
recipe = {"name": "Test pan", "base": "rice", "groceries": ["onion", "tofu"], "steps": ["Fry it.", "Pour it."]}
base = {"name": "Example Sauces", "product": "Example sauce", "line": "", "url": "", "allergens": ["mustard"], "recipes": [recipe]}
bad(call("admin_save_sponsor", dict(base, allergens=[])), "allergens must be declared")
bad(call("admin_save_sponsor", dict(base, url="http://x")))
bad(call("admin_save_sponsor", dict(base, recipes=[dict(recipe, groceries=["mystery"])])))
sp = ok(call("admin_save_sponsor", base))["sponsors"][0]
as_user(bob)
bad(call("get_sponsored"), "off until it's switched on")
as_user(admin)
ok(call("admin_sponsor_active", sp["id"], True))
as_user(bob)
assert ok(call("get_sponsored"))["sponsor"]["name"] == "Example Sauces" and ok(call("get_ask", today))["sponsor"] == "Example Sauces"
for lock, seen in (("mustard", False), ("soy", False), ("f:onion", False), ("milk", True)):
    K.own_kitchen(bob)["locks"] = [{"id": "z", "who": "", "what": [lock]}]
    assert call("get_sponsored")["ok"] is seen, "the sponsor and the %s lock" % lock
    assert not any("Example" in json.dumps(s) for s in call("get_week", today)["week"]["slots"]), "never on Mom's plan"
K.own_kitchen(bob)["locks"] = None
as_user(admin)
ok(call("admin_delete_sponsor", sp["id"]))
nameless = person("private.address@example.com")
as_user(nameless)
code3 = ok(call("get_invite"))["code"]
as_user(None)
assert "rivate" not in json.dumps(call("peek_invite", code3)), "a name is never made from the email address"

# ---------------------------------------------------------------------------------- Privacy & Terms
if "legal_server" in M:
    as_user(ana)
    st = call("legal_state")
    assert st["signedIn"] and st["accepted_version"] is None
    ok(call("legal_accept", st["version"], "signup"))
    assert ana["legal_source"] == "signup" and call("legal_state")["accepted_version"] == st["version"]

# ---------------------------------------------------------------------------------- the frying pan's dinners (tn-nd.js) are the cookbook's
sys.path.insert(0, str(PROJECT / "tools"))
import pan_data  # noqa: E402
assert pan_data.line(M["Recipes"]) in pan_data.JS.read_text(encoding="utf-8"), "recipes changed: run python tools/pan_data.py, then python tools/assets.py"

# ---------------------------------------------------------------------------------- every callable is covered by a permission check
# A callable that changes data without require_user / a C.require_* check is a security hole. List the public ones here.
PUBLIC = {"log_client_error", "session_ping", "get_me", "submit_feedback", "sample_week", "peek_week", "peek_invite", "get_ballot", "cast_vote", "legal_state", "legal_accept", "lifetime_status", "lifetime_confirm"}
for name, (f, need) in sorted(anvil.server.CALLABLES.items()):
    if name in PUBLIC:
        continue
    assert need, "%s is callable by anyone: add require_user=True (or list it in PUBLIC in test_server.py)" % name

print("ALL OK (%d server functions)" % len(anvil.server.CALLABLES))
