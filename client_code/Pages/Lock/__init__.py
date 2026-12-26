from anvil import *

from ._anvil_designer import LockTemplate
from ... import state, tm


class Lock(LockTemplate):
    """#lock ("Allergy lock"): what's locked, for whom, and adding one: tap the allergens (or pick from the fixed "something
    else" list), Lock it. The plan is checked at once and the note says what came off. If few dinners are left Mom says
    how many; the lock is never loosened for her. Server: get_locks, add_lock, remove_lock (server_code/Extras.py)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.set_attr(self.lock_panel, "role", "list")
        self.picks: list = []
        state.set_control_attr(self.who_box, "autocomplete", "off")
        r = state.call("get_locks")
        if r:
            self._draw(r)

    def _draw(self, r, said=None):
        n = self.dom_nodes
        self.picks = []
        on = bool(r["entries"])
        self.note.say(said or (["Locked, love. I leave it out of everything I plan.", "You still read the labels. I can't."] if on else
                               ["Tell me once, and I'll never forget.", "I leave it out of everything I plan. You still read the labels."]))
        self.on_part.visible = on
        self.lock_panel.items = [dict(e, page=self) for e in r["entries"]]
        c = r["choice"]
        self.few_line.visible = on and c < r["nights"] * 2
        n["few_text"].textContent = ("None of my dinners is safe with this lock, so I won't plan any." if not c else
                                     "That leaves %s I know to be free of it%s. I won't stretch it." % (
                                         tm.plural(c, "dinner"), ", for the %d a week you asked for" % r["nights"] if c < r["nights"] else ""))
        n["add_title"].textContent = "Add another" if on else "What must never be in it?"
        locked = [k for e in r["entries"] for k in e["keys"]]
        self.main_panel.items = [{"key": o["key"], "text": o["label"], "on": False, "page": self} for o in r["options"]["main"] if o["key"] not in locked]
        self.more_box.items = [("Pick one", None)] + [(o["label"], o["key"]) for o in r["options"]["more"] if o["key"] not in locked]
        self.more_box.selected_value = None
        self.who_box.text = ""

    def tapped(self, key, on):
        self.picks = [k for k in self.picks if k != key] + ([key] if on else [])

    @handle("add_button", "click")
    def add_button_click(self, **event_args):
        more = self.more_box.selected_value
        r = state.call("add_lock", self.picks + ([more] if more else []), self.who_box.text or "", tm.today())
        if r:
            self._draw(r, [r["note"], "Read the labels too, every time."])
            state.toast("Locked", "ok")
            tm.window.scrollTo(0, 0)

    def take_off(self, e):
        """Called by Items/LockRow."""
        if confirm("Dinners with %s can come back on the plan." % tm.lower(e["what"]), title="Take this lock off?",
                   buttons=[("Leave it on", False), ("Take it off", True)], role="app-dialog"):
            r = state.call("remove_lock", e["id"])
            if r:
                self._draw(r)
                state.toast(r["note"], "ok")
