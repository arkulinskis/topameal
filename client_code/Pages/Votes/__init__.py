import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import VotesTemplate
from ... import router, state, tm


class Votes(VotesTemplate):
    """#votes ("Everyone picks two"): open a vote on eight dinners that suit this kitchen, pass the phone round or send the
    link (Pages/Vote, no account), and let the week fill itself. Counts only, never who. The page looks for new votes
    every 8 s while it is open. Server: my_ballot, open_ballot, use_votes (server_code/Extras.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.set_attr(self.lead_panel, "role", "list")
        self.b, self.timer = {}, None
        self._draw(state.call("my_ballot", tm.today()) or {"open": False})

    @handle("", "show")
    def form_show(self, **event_args):
        if self.timer is None:
            self.timer = window.setInterval(self._poll, 8000)

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self.timer is not None:
            window.clearInterval(self.timer)
            self.timer = None

    def _poll(self):
        if window.document.hidden or not self.b.get("open"):
            return
        try:
            r = anvil.server.call_s("my_ballot", tm.today())
        except Exception:
            return
        if r.get("ok") and (r.get("count") != self.b.get("count") or r["open"] != self.b["open"]):
            self._draw(r)

    def _draw(self, r):
        self.b, n = r, self.dom_nodes
        on = r["open"]
        self.start_part.visible, self.open_part.visible = not on, on
        if not on:
            self.note.say(["Let them choose, for once.", "I put eight dinners on a page. Two taps each, even the little ones."])
            return
        c = r["count"]
        self.note.say(["Pass the phone round, love.", "When everyone's done, I'll make the week."])
        n["count"].textContent = "Nobody has voted yet." if not c else tm.plural(c, "person has voted.", "people have voted.")
        n["here"].setAttribute("href", router.href("vote", r["code"]))
        self.lead_part.visible = bool(c)
        got = sorted([d for d in r["dinners"] if d["votes"]], key=lambda d: -d["votes"])
        self.lead_panel.items = [{"title": d["name"], "side": tm.plural(d["votes"], "vote")} for d in got]

    @handle("start_button", "click")
    def start_button_click(self, **event_args):
        r = state.call("open_ballot", tm.today())
        if r:
            self._draw(r)

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        if not self.b.get("count") or confirm("The votes so far are thrown away and the old link stops.", title="Start over?",
                                              buttons=[("Cancel", False), ("Start over", True)], role="app-dialog"):
            self.start_button_click()

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        tm.send("The dinner vote", "What do you want for dinner this week? Tap two.", tm.link("vote", self.b["code"]), "Link copied. Send it to everyone who eats.")

    @handle("use_button", "click")
    def use_button_click(self, **event_args):
        if confirm("The winners become this week's plan, with a new shopping list. The plan you have now goes into the history.",
                   title="Make it our week?", buttons=[("Not yet", False), ("Yes, that's our week", True)], role="app-dialog"):
            r = state.call("use_votes", tm.today())
            if r:
                router.go("home")
                state.toast(r["note"], "ok")
