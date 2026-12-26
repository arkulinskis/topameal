import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import SundayTemplate
from ... import lifetime, router, state, tm


class Sunday(SundayTemplate):
    """#sunday ("Sunday, 40 minutes"): a cook-ahead plan for this week's own dinners: one big pan where one suits, the
    chopping, the sauces, what goes in the freezer, in a sensible order, and what is left for each night.
    Server: sunday (server_code/Extras.py), Prep.plan. Two Sundays are free; then the one-time unlock."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.set_attr(self.night_panel, "role", "list")
        self.plan_part.visible = self.none_part.visible = False
        r = anvil.server.call("sunday", tm.today())
        if r.get("ok") is False:
            self.none_part.visible = True
            if r.get("paid"):
                self.note.say(["You've had your free Sundays, love.", "The rest come with the one-time unlock. Everything else stays as it is."])
                window.setTimeout(lambda: lifetime.offer(r["paid"]), 60)   # once this page is up: a dialog opened here would hold it back
            else:
                self.note.say([r.get("error") or "That didn't work."])
            return
        p, n = r["plan"], self.dom_nodes
        if not p:
            self.note.say(["Nothing worth doing ahead this week.", "They're all quick. Have your Sunday."])
            self.none_part.visible = True
            return
        self.plan_part.visible = True
        state.set_attr(self.step_panel, "role", "list")
        self.shop_line.visible = not r["shopped"]
        saved = sum([x["saves"] for x in p["nights"]])
        self.note.say(["%d minutes now, love. About %d you won't need on the nights." % (p["minutes"], saved),
                       "Put some music on. Tap each one when it's done."])
        self.step_panel.items = [{"n": str(i + 1), "lead": s["title"] + ".", "text": "%s (%d min%s)" % (
            s["text"], s["minutes"], ", while the pan does its thing" if s.get("while") else "")} for i, s in enumerate(p["steps"])]
        self.night_panel.items = [{"title": tm.cap(tm.day(x["day"])) + ": " + x["name"], "text": x["todo"],
                                   "side": "%d min less" % x["saves"] if x["saves"] else ""} for x in p["nights"]]
        n["source"].setAttribute("href", r["source"])
