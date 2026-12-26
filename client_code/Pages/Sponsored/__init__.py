import anvil.server
from anvil import *

from ._anvil_designer import SponsoredTemplate
from ... import tm


class Sponsored(SponsoredTemplate):
    """#sponsored: one sponsor's own recipe set, always labelled, only while an admin has it switched on and only when it
    passes this kitchen's allergy lock. No tracking. Server: get_sponsored (server_code/Extras.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = anvil.server.call("get_sponsored")
        self.none_part.visible, self.body.visible = not r["ok"], bool(r["ok"])
        if not r["ok"]:
            return
        s, n = r["sponsor"], self.dom_nodes
        n["title"].textContent = "Recipes from " + s["name"]
        n["line"].textContent = s["line"] or ""
        n["allergens"].textContent = "%s: %s Read the packet too." % (s["product"], (
            "the label lists %s." % tm.lower(s["allergens"])) if s["allergens"] else "the label lists none of the 14 allergens.")
        self.recipe_panel.items = s["recipes"]
        self.link_line.visible = bool(s["url"])
        n["link"].textContent = "About %s (their site)" % s["product"]
        if s["url"]:
            n["link"].setAttribute("href", s["url"])
