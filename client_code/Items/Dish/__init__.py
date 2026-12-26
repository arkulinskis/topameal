from anvil import *

from ._anvil_designer import DishTemplate
from ... import tm


class Dish(DishTemplate):
    """A dinner Mom suggests. item = a topper card + uses ("Uses up ...") + need ("To buy: ..."), both ready-made text."""

    def __init__(self, **properties):
        super().__init__(**properties)
        d, n = self.item, self.dom_nodes
        tm.set_base(n["base"], d["base"])
        n["title"].textContent = d["name"]
        self.meta.topper = d
        self.uses_line.visible = bool(d.get("uses"))
        n["uses"].textContent = d.get("uses") or ""
        self.need_line.visible = bool(d.get("need"))
        n["need"].textContent = d.get("need") or ""
