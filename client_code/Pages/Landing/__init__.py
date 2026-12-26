from anvil import *

from ._anvil_designer import LandingTemplate
from anvil.js import window

from ... import lifetime, router, state

# The app's video on the Addanapp YouTube channel (APP_MAKER/youtube/manifest.json), shown in the Watch section.
YT_VIDEO = "dub_x4BWscM"
# The step-by-step how-to video (APP_MAKER/youtube/watch_both.py), the second frame in the Watch section.
YT_HOWTO = "2NWiwSbxR4Y"


class Landing(LandingTemplate):
    """#landing (Persuade): the first screen is a frying pan to play with (theme/assets/tn-nd.js: tap things in, tip it over
    rice, pasta or potatoes, Mom names a real dinner; the buttons work without the picture too), then the Watch section (the YouTube video), how it works, the rules, questions
    and the closing band. "Peek at a week" opens Dialogs/Peek (sample_week, nothing saved). Copy lives in the template."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.guest_cta.visible = not me
        self.member_cta.visible = bool(me)
        self.band_guest.visible = not me
        self.band_member.visible = bool(me)
        self.price_line.visible = lifetime.gate_on()
        if lifetime.gate_on():
            self.dom_nodes["price_text"].textContent = ("More than two Sunday plans, more than two kept weeks or more than one shop: that's $%g, once, "
                                                        "for the whole kitchen." % lifetime.status().get("price", 9))
        self.dom_nodes["yt_cover"].addEventListener("click", self._play)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)

    def _play(self, event):
        """Swap the video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_VIDEO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Topameal video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')

    def _play_howto(self, event):
        """Swap the how-to video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame_howto"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_HOWTO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Topameal how-to video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')
    @handle("peek_button", "click")
    def peek_button_click(self, **event_args):
        from ...Dialogs.Peek import Peek
        if alert(Peek(), buttons=[], role="app-dialog", dismissible=True) == "signup":
            router.go("auth", "signup")

    @handle("", "show")
    def form_show(self, **event_args):
        kit = getattr(window, "TNPan", None)
        if kit is not None:
            kit.landing(self.dom_nodes["cook"])
