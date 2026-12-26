from anvil import *

from ._anvil_designer import WeeksTemplate
from ... import router, state, tm


class Weeks(WeeksTemplate):
    """#weeks ("A week we liked"): one past week at a time (kept ones first, then weeks where people ate two or more dinners
    up), "Cook this week again" or "No thanks, another"; and a button to keep the current week. Every dinner is checked
    again before it goes on the plan. Server: good_weeks, keep_week, repeat_week (server_code/Extras.py). Two kept weeks
    are free; then the one-time unlock (tm.ask opens the offer)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.set_attr(self.dinner_panel, "role", "list")
        self.weeks, self.i, self.kept_now = [], 0, False
        r = state.call("good_weeks", tm.today())
        if r:
            self.weeks, self.kept_now = r["weeks"], r["current_kept"]
        self._draw()

    def _draw(self):
        has = bool(self.weeks)
        self.week_part.visible = has
        self.now_button.text = "Kept. Let it go?" if self.kept_now else "Keep this week"
        if not has:
            self.note.say(["No old favourites yet, love.", "Keep a week, or tell me when everyone ate it, and it turns up here."])
            return
        w = self.weeks[self.i]
        self.note.say(["Remember this one?", "Everyone ate %s of it." % ("all" if w["loved"] == len(w["dinners"]) else "%d dinners out" % w["loved"]) if w["loved"] else "You told me to keep it."])
        self.dom_nodes["title"].textContent = "The week of " + state.short_date(w["started"])
        self.dinner_panel.items = [{"title": d["name"], "text": "" if d["fits"] else "Doesn't suit your kitchen any more. I'll put another on.",
                                    "side": "♥" if d["loved"] else ""} for d in w["dinners"]]
        self.no_button.visible = len(self.weeks) > 1
        self.keep_button.text = "Forget this week" if w["kept"] else "Keep this one"

    @handle("no_button", "click")
    def no_button_click(self, **event_args):
        self.i = (self.i + 1) % len(self.weeks)
        if self.i == 0:
            state.toast("That's all of them, love. Back to the first.")
        self._draw()

    @handle("keep_button", "click")
    def keep_button_click(self, **event_args):
        w = self.weeks[self.i]
        r = tm.ask("keep_week", not w["kept"], w["id"], tm.today())
        if r:
            w["kept"] = r["kept"]
            if not w["kept"] and w["loved"] < 2:
                self.weeks.pop(self.i)
                self.i = 0
            state.toast(r["note"], "ok")
            self._draw()

    @handle("now_button", "click")
    def now_button_click(self, **event_args):
        r = tm.ask("keep_week", not self.kept_now, None, tm.today())
        if r:
            self.kept_now = r["kept"]
            state.toast(r["note"], "ok")
            self._draw()

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        if confirm("Same dinners, new list. The plan you have now goes into the history.", title="Cook that week again?",
                   buttons=[("Cancel", False), ("Yes, again", True)], role="app-dialog"):
            r = state.call("repeat_week", self.weeks[self.i]["id"], tm.today())
            if r:
                router.go("home")
                state.toast(r["note"], "ok")
