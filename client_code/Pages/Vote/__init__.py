import anvil.js
import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import VoteTemplate
from ... import state, tm


class Vote(VoteTemplate):
    """#vote/<code> (anyone, no account): eight dinners, tap two, send. A third tap drops the first one. Afterwards the
    phone can be passed on. Nothing is asked and nobody is named. Server: get_ballot, cast_vote (server_code/Extras.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.set_attr(self.dish_panel, "role", "list")
        self.code = args[0] if args else ""
        self.mine: list = []
        self.rows: dict = {}   # topper key -> its Items/VoteDish
        self.done_part.visible = False
        r = anvil.server.call("get_ballot", self.code)
        self.gone.visible = not r["ok"]
        self.pick_part.visible = r["ok"]
        self.back_link.visible = bool(state.me())
        if not r["ok"]:
            self.dom_nodes["gone_text"].textContent = r["error"]
            if state.me():
                self.dom_nodes["gone_link"].setAttribute("href", "#ask")
                self.dom_nodes["gone_link"].textContent = "Back to Mom"
            return
        self.dinners = r["dinners"]
        self._fresh()

    def _fresh(self):
        self.mine, self.rows = [], {}
        self.dish_panel.items = [dict(d, page=self) for d in self.dinners]
        self._button()

    def _button(self):
        n = len(self.mine)
        self.send_button.enabled = n > 0
        self.send_button.text = ("Tap two", "Just this one", "These two")[n]

    def picked(self, key):
        """Called by Items/VoteDish: on or off? A third choice drops the oldest."""
        if key in self.mine:
            self.mine.remove(key)
        else:
            self.mine.append(key)
            if len(self.mine) > 2:
                self.mine.pop(0)
                for k, row in self.rows.items():
                    row.show(k in self.mine)
        self._button()
        return key in self.mine

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        r = state.call("cast_vote", self.code, self.mine)
        if not r:
            return
        self.pick_part.visible, self.done_part.visible = False, True
        self.dom_nodes["done_text"].textContent = "That's %s. Now pass the phone on." % tm.plural(r["count"], "vote", "votes")
        window.scrollTo(0, 0)
        anvil.js.get_dom_node(self.thanks).focus()

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        self._fresh()
        self.pick_part.visible, self.done_part.visible = True, False
        window.scrollTo(0, 0)
