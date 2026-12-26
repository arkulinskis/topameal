from anvil import *

from ._anvil_designer import AskTemplate
from ... import router, state, tm


class Ask(AskTemplate):
    """#ask ("Ask Mom"): everything beyond the plain week, one line each, so This week can stay calm. Each line opens a page
    with one suggestion and a way to say no. "Send this week" and "Start a whole new week" happen right here.
    The sponsored line only exists while an admin has a sponsor switched on (get_ask; server_code/Extras.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = state.call("get_ask", tm.today()) or {"votes": None, "lock": [], "sponsor": None, "left": 0}
        n = self.dom_nodes
        self.note.say(["What do you need, love?", "Or nothing. The plan is already made."])
        v = r["votes"]
        n["votes_text"].textContent = "Two taps each. The week fills itself." if v is None else (
            "The vote is open. %s so far." % tm.plural(v, "person has voted", "people have voted"))
        n["lock_text"].textContent = "On: %s." % tm.lower(r["lock"]) if r["lock"] else "Set it once. I leave it out of everything."
        self.sponsor_line.visible = bool(r["sponsor"])
        n["sponsor_text"].textContent = "Recipes from %s" % (r["sponsor"] or "")

    def send_click(self, event):
        """A link to this week (#week/<key>.<key>...): the phone's share sheet, or the clipboard on a computer."""
        r = state.call("get_week", tm.today())
        slots = r["week"]["slots"] if r else []
        if not slots:
            if r:
                state.toast("There are no dinners on this week's plan yet.", "error")
            return
        text = "My dinners this week, sorted by Topameal: %s. It writes the shopping list too." % tm.words([s["name"] for s in slots])
        tm.send("Your week's link", text, tm.link("week", ".".join([s["key"] for s in slots])), "Link copied. Send it to whoever needs a week of dinners.")

    def fresh_click(self, event):
        if confirm("I'll plan fresh dinners and a new list. This week's plan goes into the history.",
                   title="Start a whole new week?", buttons=[("Cancel", False), ("Yes, start fresh", True)], role="app-dialog"):
            r = state.call("new_plan", tm.today())
            if r:
                router.go("home")
                if r.get("note"):
                    state.toast(r["note"])
