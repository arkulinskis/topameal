from anvil import *

from ... import state
from ._anvil_designer import TapTemplate


class Tap(TapTemplate):
    """A chip you tap on or off. item = {key, text, on, page}; the page's tapped(key, on) is called."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.chip.text = self.item["text"]
        self._show(bool(self.item.get("on")))

    def _show(self, on):
        self.on = on
        self.chip.role = ["kc-chip", "on"] if on else ["kc-chip"]
        state.set_control_attr(self.chip, "aria-pressed", "true" if on else "false")

    @handle("chip", "click")
    def chip_click(self, **event_args):
        self._show(not self.on)
        self.item["page"].tapped(self.item["key"], self.on)
