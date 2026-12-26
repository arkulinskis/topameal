from anvil import *

from ._anvil_designer import FlyerTemplate
from ... import router, state, tm


class Flyer(FlyerTemplate):
    """#flyer ("Something on special?"): tap, type or paste what's on special and Mom swaps one dinner to use it. No flyers
    are fetched and nothing is kept. Already shopped: she offers to plan the next week around it.
    Server: flyer_ideas, flyer_take, flyer_week (server_code/Extras.py), Match.py reads the words."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.set_attr(self.dish_panel, "role", "list")
        self.picks, self.refused, self.r = [], [], {}
        self.answer_part.visible = False
        r = state.call("flyer_ideas", [], "", [], tm.today())
        if r:
            self.chip_panel.items = [{"key": c["key"], "text": tm.cap(c["name"]), "on": False, "page": self} for c in r["chips"]]

    def tapped(self, key, on):
        self.picks = [k for k in self.picks if k != key] + ([key] if on else [])

    def _ask(self):
        text = self.text_box.text or ""
        if not self.picks and not text.strip():
            state.toast("Tap one or type one first, love.", "error")
            return
        r = state.call("flyer_ideas", self.picks, text, self.refused, tm.today())
        if not r:
            return
        self.r, s, sale = r, r["swap"], [x["name"] for x in r["sale"]]
        if not s and self.refused and not r["done"]:
            state.toast("That was the last one I'd change, love. Keep the week as it is.")
            self.refused = []
            return
        self.tell_part.visible, self.answer_part.visible = False, True
        if not sale:
            lines = ["I don't cook with any of that, love."]
        elif r["done"]:
            lines = ["You've already done this week's shop.", "I could plan the next week around the %s." % tm.words(sale[:4])]
        elif s:
            lines = ["Take %s off. Put this on." % tm.lower([s["off_name"]]), "One change, that's all."]
        else:
            lines = ["Your week already suits those specials.", "Leave it as it is, love."]
        self.note.say(lines)
        self.dish_panel.items = [dict(s["dinner"], uses="Uses the %s on special" % tm.words(s["uses"]))] if s else []
        extra = []
        if r["already"]:
            extra.append("Already in your week: %s." % tm.words(r["already"]))
        if r["locked"]:
            extra.append("Left out because of the allergy lock: %s." % tm.words(r["locked"]))
        if r["missed"]:
            extra.append("I didn't recognise: %s." % tm.words(r["missed"][:6]))
        self.dom_nodes["more_text"].textContent = " ".join(extra)
        self.more_line.visible = bool(extra)
        self.yes_button.visible = self.no_button.visible = bool(s)
        self.week_button.visible = bool(sale and r["done"])

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        self.refused = []
        self._ask()

    @handle("no_button", "click")
    def no_button_click(self, **event_args):
        self.refused = self.refused + [self.r["swap"]["dinner"]["key"]]
        self._ask()

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        self.tell_part.visible, self.answer_part.visible = True, False

    @handle("yes_button", "click")
    def yes_button_click(self, **event_args):
        s = self.r["swap"]
        r = state.call("flyer_take", s["off"], s["dinner"]["key"], tm.today())
        if r:
            router.go("home")
            state.toast(r["note"], "ok")

    @handle("week_button", "click")
    def week_button_click(self, **event_args):
        if confirm("New dinners and a new list. This week's plan goes into the history.", title="Plan next week now?",
                   buttons=[("Not yet", False), ("Yes, plan it", True)], role="app-dialog"):
            r = state.call("flyer_week", [x["key"] for x in self.r["sale"]], tm.today())
            if r:
                router.go("home")
                state.toast(r["note"], "ok")
