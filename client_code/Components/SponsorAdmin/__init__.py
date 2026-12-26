import anvil.server
from anvil import *

from ._anvil_designer import SponsorAdminTemplate
from ... import state


class SponsorAdmin(SponsorAdminTemplate):
    """#admin/sponsor: the sponsored slot (server: admin_sponsors, admin_save_sponsor, admin_sponsor_active,
    admin_delete_sponsor in Extras.py). Call load() when the tab opens. Recipes are typed as plain text (_parse)."""

    def __init__(self, **properties):
        self.d: dict = {}
        self.id, self.picks = None, []
        super().__init__(**properties)
        state.set_attr(self.panel, "role", "list")

    def load(self, d=None):
        self.d = d or state.call("admin_sponsors") or {"sponsors": [], "kitchens": 0, "allergens": [], "groceries": []}
        self.dom_nodes["kitchens"].textContent = state.plural(self.d["kitchens"], "kitchen used Topameal", "kitchens used Topameal") + " in the last 7 days."
        self.empty.visible = not self.d["sponsors"]
        self.panel.items = [dict(s, page=self) for s in self.d["sponsors"]]
        self.edit(None)

    def edit(self, s):
        """Called by Items/SponsorRow; None = an empty form."""
        self.id = s["id"] if s else None
        self.dom_nodes["form_title"].textContent = "Change " + s["name"] if s else "Add a sponsor"
        s = s or {}
        self.name_box.text, self.product_box.text = s.get("name") or "", s.get("product") or ""
        self.line_box.text, self.url_box.text = s.get("line") or "", s.get("url") or ""
        self.picks = list(s.get("allergens") or [])
        self.none_box.checked = bool(s) and not self.picks
        self.allergen_panel.items = [{"key": a["key"], "text": a["label"], "on": a["key"] in self.picks, "page": self} for a in self.d["allergens"]]
        label = {g["key"]: g["label"] for g in self.d["groceries"]}
        self.recipes_box.text = "\n\n".join(["\n".join([r["name"], "over " + r["base"], "with " + ", ".join([label.get(g, g) for g in r["groceries"]])] + r["steps"])
                                             for r in s.get("recipes") or []])
        self.message.visible = False
        self.save_button.text = "Save" if self.id else "Save (stays off)"

    def tapped(self, key, on):
        self.picks = [k for k in self.picks if k != key] + ([key] if on else [])

    def _parse(self):
        """(recipes, error)"""
        known = {}
        for g in self.d["groceries"]:
            known[g["label"].lower()] = known[g["key"]] = known[g["key"].replace("_", " ")] = g["key"]
        out = []
        for block in (self.recipes_box.text or "").replace("\r", "").split("\n\n"):
            rows = [x.strip() for x in block.split("\n") if x.strip()]
            if not rows:
                continue
            if len(rows) < 4 or not rows[1].lower().startswith("over ") or not rows[2].lower().startswith("with"):
                return [], "\"%s\" needs four parts: a name, \"over rice\", \"with ...\", and steps." % rows[0]
            keys = []
            for word in rows[2][4:].split(","):
                word = word.strip().lower()
                if word and word not in known:
                    return [], "I don't know \"%s\" (in \"%s\")." % (word, rows[0])
                if word:
                    keys.append(known[word])
            out.append({"name": rows[0], "base": rows[1][5:].strip().lower(), "groceries": keys, "steps": rows[3:]})
        return out, None

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        recipes, error = self._parse()
        r: dict = {"ok": False, "error": error} if error else anvil.server.call("admin_save_sponsor", {
            "name": self.name_box.text, "product": self.product_box.text, "line": self.line_box.text, "url": self.url_box.text,
            "allergens": self.picks, "none_declared": bool(self.none_box.checked), "recipes": recipes}, self.id)
        if r.get("ok"):
            state.toast("Saved", "ok")
            self.load(r)
        else:
            self.message.text, self.message.visible = r["error"], True

    @handle("clear_button", "click")
    def clear_button_click(self, **event_args):
        self.edit(None)

    def switch(self, s):
        if s["active"] or confirm("Every kitchen whose allergy lock allows it will see a line that says \"Sponsored\" on Ask Mom.", title="Show %s now?" % s["name"],
                                  buttons=[("Cancel", False), ("Switch on", True)], role="app-dialog"):
            r = state.call("admin_sponsor_active", s["id"], not s["active"])
            if r:
                self.load(r)

    def drop(self, s):
        if confirm("The sponsor and its recipes are deleted.", title="Delete %s?" % s["name"], buttons=[("Cancel", False), ("Delete", True)], role="app-dialog"):
            r = state.call("admin_delete_sponsor", s["id"])
            if r:
                self.load(r)
