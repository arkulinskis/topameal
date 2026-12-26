from anvil import *

from ._anvil_designer import SponsorRowTemplate


class SponsorRow(SponsorRowTemplate):
    """Admin: one sponsor. item = admin_sponsors' row + page (page.switch / page.edit / page.drop)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        s, n = self.item, self.dom_nodes
        n["name"].textContent = s["name"] + (" (showing now)" if s["active"] else " (off)")
        n["info"].textContent = "%s · %d recipe%s" % (s["product"], len(s["recipes"]), "" if len(s["recipes"]) == 1 else "s")
        self.on_button.text = "Switch off" if s["active"] else "Switch on"

    @handle("on_button", "click")
    def on_button_click(self, **event_args):
        self.item["page"].switch(self.item)

    @handle("edit_button", "click")
    def edit_button_click(self, **event_args):
        self.item["page"].edit(self.item)

    @handle("drop_button", "click")
    def drop_button_click(self, **event_args):
        self.item["page"].drop(self.item)
