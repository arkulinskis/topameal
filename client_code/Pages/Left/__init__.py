from anvil import *

from ._anvil_designer import LeftTemplate
from ... import router, state, tm

SAY = {"today": "%s, cook it today", "bin": "%s", "look": "%s, look at it first", "ok": "%s"}


class Left(LeftTemplate):
    """#left ("What's left in the fridge?"): tick it, get two dinners that use it up, done. Things bought on the last shop
    for a dinner nobody cooked come first, already ticked while they're still inside Health Canada's fridge days; meat and
    fish past those days can't be ticked and Mom says to bin them. "Cook these" puts them first on the plan.
    Server: left_start, left_ideas, left_cook (server_code/Extras.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.set_attr(self.dish_panel, "role", "list")
        self.have, self.refused, self.keys, self.frozen = [], [], [], []
        self.idea_part.visible = False
        self.rules_line.visible = False
        r = state.call("left_start", tm.today())
        items = r["items"] if r else []
        if r:
            self.dom_nodes["source"].setAttribute("href", r["source"])
        waiting = [i for i in items if i["bought"]]
        gone = [i for i in waiting if i["age"] == "bin"]
        waiting = [i for i in waiting if i["age"] != "bin"]
        self.have = [i["key"] for i in items if i["on"]]
        self.waiting_part.visible = bool(waiting or gone)
        self.waiting_panel.items = [self._chip(i, SAY.get(i["age"] or "ok", "%s") % i["name"]) for i in waiting]
        self.bin_line.visible = bool(gone)
        if gone:
            self.dom_nodes["bin_text"].textContent = "%s from %s: too long in the fridge. Bin it. Unless it was in the freezer: then tick it." % (
                tm.cap(tm.words([i["name"] for i in gone])), tm.day(gone[0]["bought"]))
        self.dom_nodes["more_title"].textContent = "Anything else?" if waiting or gone else "Tick what's in there"
        self.frozen = [i["key"] for i in gone]
        self.more_panel.items = [self._chip(i, i["name"] + (", from the freezer" if i in gone else "")) for i in gone + [x for x in items if not x["bought"]]]
        self._count()

    def _chip(self, i, text):
        return {"key": i["key"], "text": tm.cap(text), "on": i["on"], "page": self}

    def _count(self):
        self.go_button.enabled = bool(self.have)

    def tapped(self, key, on):
        self.have = [k for k in self.have if k != key] + ([key] if on else [])
        self._count()

    def _ideas(self):
        r = state.call("left_ideas", self.have, self.refused, tm.today(), self.frozen)
        if not r:
            return
        n, ds = self.dom_nodes, r["dinners"]
        if not ds and self.refused:
            state.toast("That's all I have for those, love. Tick something else, or take the last ones.")
            self.refused = []
            return
        self.keys = [d["key"] for d in ds]
        self.tick_part.visible, self.idea_part.visible = False, True
        self.note.say(["Two dinners, and it's gone." if len(ds) > 1 else "One dinner will do it." if ds else "I can't make a dinner out of only that, love.",
                       "" if ds else "Tick one more thing?"])
        self.dish_panel.items = [dict(d, uses="Uses up the %s" % tm.words(d["uses"]) if d["uses"] else "",
                                      need="To buy: " + tm.words(d["need"]) if d["need"] else "You have everything") for d in ds]
        self.over_line.visible = bool(ds and r["over"])
        n["over_text"].textContent = "Still over: %s. A snack, or another night." % tm.words(r["over"])
        self.rules_line.visible = bool(r["rules"])
        n["rules_text"].textContent = ", ".join(["%s %s" % (x["name"], x["days"]) for x in r["rules"]])
        self.cook_button.text = "Cook these" if len(ds) > 1 else "Cook this"
        self.cook_button.visible = self.no_button.visible = bool(ds)

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        self.refused = []
        self._ideas()

    @handle("no_button", "click")
    def no_button_click(self, **event_args):
        self.refused = self.refused + self.keys
        self._ideas()

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        self.tick_part.visible, self.idea_part.visible = True, False
        self.rules_line.visible = False

    @handle("cook_button", "click")
    def cook_button_click(self, **event_args):
        r = state.call("left_cook", self.keys, self.have, tm.today())
        if r:
            router.go("list" if r["missing"] else "home")
            state.toast(r["note"], "ok")
