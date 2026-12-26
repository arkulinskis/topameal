from anvil import *

from ._anvil_designer import MyShopTemplate
from ... import state, tm


class MyShop(MyShopTemplate):
    """"Your shop" (from the shopping list): which shop, what Mom has learned from the order things were ticked, moving a
    part of the shop up or down, rename, learn again, add or remove a shop (more than one needs the one-time unlock).
    The dialog closes with the newest get_week reply, so the page can redraw. Server: store_change (server_code/Extras.py)."""

    def __init__(self, store=None, **properties):
        super().__init__(**properties)
        state.set_attr(self.aisle_panel, "role", "list")
        self.last, self._busy = None, False
        state.set_control_attr(self.name_box, "aria-label", "This shop's name")
        state.set_control_attr(self.name_box, "maxlength", "30")
        self._draw(store)

    def _draw(self, s):
        self.s, n = s, self.dom_nodes
        if s["moved"]:
            text = "You put these in order yourself, so I leave them alone."
        elif s["learned"]:
            text = "I've walked it with you %s. This is the order you go." % tm.plural(s["trips"], "time")
        else:
            left = s["needed"] - s["trips"]
            text = "Tick things as they go in the basket. After %s I'll know the way round." % (
                "one more trip" if left == 1 else "%d trips" % left)
        n["state_text"].textContent = text
        n["order_title"].textContent = s["name"]
        self._busy = True
        self.pick_part.visible = len(s["stores"]) > 1
        self.shop_box.items = [(x["name"], x["id"]) for x in s["stores"]]
        self.shop_box.selected_value = s["id"]
        self._busy = False
        self.name_box.text = s["name"]
        a = s["aisles"]
        key = state.focus_key()
        self.aisle_panel.items = [dict(x, page=self, first=i == 0, last=i == len(a) - 1) for i, x in enumerate(a)]
        state.refocus(self.aisle_panel, key)
        self.add_button.text = "Another shop"
        self.forget_button.visible = bool(s["trips"] or s["moved"])
        self.drop_button.visible = len(s["stores"]) > 1

    def _do(self, action, value=None):
        r = tm.ask("store_change", action, value, tm.today())
        if r:
            self.last = r
            self._draw(r["week"]["store"])

    def move(self, key, by):
        """Called by Items/ShopAisle."""
        self._do("move", [key, by])

    @handle("shop_box", "change")
    def shop_box_change(self, **event_args):
        if not self._busy and self.shop_box.selected_value != self.s["id"]:
            self._do("pick", self.shop_box.selected_value)

    @handle("name_box", "pressed_enter")
    def name_box_pressed_enter(self, **event_args):
        self.name_button_click()

    @handle("name_button", "click")
    def name_button_click(self, **event_args):
        if (self.name_box.text or "").strip():
            self._do("name", self.name_box.text)

    @handle("add_button", "click")
    def add_button_click(self, **event_args):
        self._do("add", "Another shop")

    @handle("forget_button", "click")
    def forget_button_click(self, **event_args):
        self._do("forget")

    @handle("drop_button", "click")
    def drop_button_click(self, **event_args):
        self._do("drop", self.s["id"])

    @handle("close_button", "click")
    def close_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=self.last)
