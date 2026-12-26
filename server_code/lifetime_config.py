"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    APP_NAME   shown on the offer and on the Stripe receipt
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what the one-time price unlocks (shown on the offer); keep each line short
    PRICE      the one-time price in US dollars
    CAPS       fair-use limits for lifetime buyers per month, e.g. {"scans": 20} (check with Lifetime.within_cap)
    FREE_CAPS  the same limits for free users, e.g. {"scans": 3}
Written by tools/lifetime_rollout.py from APP_MAKER/money/lifetime/plan.json; edit freely afterwards.
"""
APP_NAME = "Topameal"
FREE = [
    "Every week's plan, the list, and saying no",
    "The allergy lock, for everyone",
    "Sharing the kitchen, family votes, leftovers, specials, hands-free cooking",
    "Two Sunday plans, two kept weeks, one shop that learns",
]
PAID = [
    "Sunday 40 minutes, every week",
    "Keep every good week and cook it again in one tap",
    "A list in the right order for each of your shops",
    "For the whole kitchen: one of you pays, everyone has it",
]
PRICE = 9
CAPS = {}
FREE_CAPS = {}
