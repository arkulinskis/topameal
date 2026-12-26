from anvil import *
from anvil.js import window

from ._anvil_designer import SponsorRecipeTemplate
from ... import tm


class SponsorRecipe(SponsorRecipeTemplate):
    """One recipe of the sponsor's own set: item = {name, base, needs, steps}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        r, n = self.item, self.dom_nodes
        n["name"].textContent = r["name"]
        n["needs"].textContent = "Over %s. You need: %s." % (r["base"], tm.words(r["needs"]))
        for step in r["steps"]:
            li = getattr(window.document, "createElement")("li")
            li.textContent = step
            n["steps"].appendChild(li)
