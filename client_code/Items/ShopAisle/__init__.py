from anvil import *

from ._anvil_designer import ShopAisleTemplate
from ... import state


class ShopAisle(ShopAisleTemplate):
    """One part of the shop, with up and down. item = {key, label, first, last, page}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        a = self.item
        self.dom_nodes["label"].textContent = a["label"]
        self.up_button.enabled, self.down_button.enabled = not a["first"], not a["last"]
        state.set_control_attr(self.up_button, "aria-label", a["label"] + " earlier")
        state.set_control_attr(self.down_button, "aria-label", a["label"] + " later")
        for b, d in ((self.up_button, "up"), (self.down_button, "down")):
            state.set_control_attr(b, "data-key", a["key"] + d)

    @handle("up_button", "click")
    def up_button_click(self, **event_args):
        self.item["page"].move(self.item["key"], -1)

    @handle("down_button", "click")
    def down_button_click(self, **event_args):
        self.item["page"].move(self.item["key"], 1)
