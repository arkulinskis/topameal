from anvil import *

from ._anvil_designer import VoteDishTemplate
from ... import tm


class VoteDish(VoteDishTemplate):
    """One dinner on the vote page: a big button. item = a topper card + page (page.picked(key, item) says yes or no)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        d, n = self.item, self.dom_nodes
        tm.set_base(n["base"], d["base"])
        n["title"].textContent = d["name"]
        n["blurb"].textContent = d["blurb"]
        d["page"].rows[d["key"]] = self
        n["btn"].addEventListener("click", self._click)

    def show(self, on):
        b = self.dom_nodes["btn"]
        b.classList.toggle("on", bool(on))
        b.setAttribute("aria-pressed", "true" if on else "false")

    def _click(self, event):
        self.show(self.item["page"].picked(self.item["key"]))
