from anvil import *

from ._anvil_designer import LineTemplate


class Line(LineTemplate):
    """A plain ruled line: item = {title, text, side}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        for name in ("title", "text", "side"):
            node = self.dom_nodes[name]
            node.textContent = self.item.get(name) or ""
            node.hidden = not self.item.get(name)
