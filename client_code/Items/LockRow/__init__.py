from anvil import *

from ._anvil_designer import LockRowTemplate
from ... import state, tm


class LockRow(LockRowTemplate):
    """One allergy lock: item = {id, who, what: [names], can, from, page}. Only locks you may take off have the button."""

    def __init__(self, **properties):
        super().__init__(**properties)
        e, n = self.item, self.dom_nodes
        n["what"].textContent = tm.cap(tm.lower(e["what"]))
        n["who"].textContent = "For %s" % e["who"] if e["who"] else ("Came with %s" % e["from"] if e["from"] else "For the whole kitchen")
        self.off_button.visible = bool(e["can"])
        state.set_control_attr(self.off_button, "aria-label", "Take off the lock: " + tm.lower(e["what"]))

    @handle("off_button", "click")
    def off_button_click(self, **event_args):
        self.item["page"].take_off(self.item)
