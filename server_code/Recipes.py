"""The catalogue: every pan topper Topameal can suggest, the groceries they use, and the three bases.

Plain data, no Anvil imports (the planner and the tests use it directly). To add a topper, add a T(...) to
TOPPERS: every ingredient key must be in GROCERIES, every dish in DISHES, the base in BASES. Amounts are for
2 people (one big pan); the planner scales them. tools/testing/test_server.py checks the catalogue.

Assumed at home (never on the list): rice, pasta, potatoes, oil, salt and pepper.
"""

AT_HOME = ["rice", "pasta", "potatoes", "oil", "salt", "pepper"]

# Where things are in the shop, in walking order. "cupboard" = things most kitchens already have: check first.
AISLES = [
    ("meat", "Meat & fish counter"),
    ("veg", "Fruit & veg"),
    ("fridge", "Fridge aisle"),
    ("freezer", "Freezer"),
    ("shelf", "Shelves"),
    ("cupboard", "Check your cupboard first"),
]

# key: (one, many, aisle, keeps (days after buying), mode)
# mode "sum": amounts add up across toppers; "one": one of it covers the whole week (jars, bunches, bags).
GROCERIES = {
    # meat & fish
    "chicken_thighs": ("pack of boneless chicken thighs (~500 g)", "packs of boneless chicken thighs (~500 g each)", "meat", 2, "sum"),
    "chicken_breast": ("pack of chicken breasts (~500 g)", "packs of chicken breasts (~500 g each)", "meat", 2, "sum"),
    "ground_beef": ("pack of lean ground beef (~450 g)", "packs of lean ground beef (~450 g each)", "meat", 2, "sum"),
    "ground_pork": ("pack of ground pork (~450 g)", "packs of ground pork (~450 g each)", "meat", 2, "sum"),
    "beef_strips": ("pack of stir-fry beef strips (~400 g)", "packs of stir-fry beef strips (~400 g each)", "meat", 2, "sum"),
    "steak": ("pack of sirloin steak (~400 g)", "packs of sirloin steak (~400 g each)", "meat", 3, "sum"),
    "sausages": ("pack of Italian sausages (~500 g)", "packs of Italian sausages (~500 g each)", "meat", 2, "sum"),
    "kielbasa": ("smoked sausage ring (kielbasa)", "smoked sausage rings (kielbasa)", "meat", 7, "sum"),
    "chorizo": ("cured chorizo (~200 g)", "cured chorizos (~200 g each)", "meat", 21, "sum"),
    "bacon": ("pack of bacon", "packs of bacon", "meat", 7, "sum"),
    "salmon": ("pack of 2 salmon fillets", "packs of 2 salmon fillets", "meat", 1, "sum"),
    # freezer
    "shrimp": ("bag of frozen peeled shrimp (~400 g)", "bags of frozen peeled shrimp (~400 g each)", "freezer", 90, "sum"),
    "peas": ("bag of frozen peas", "bags of frozen peas", "freezer", 180, "one"),
    # fruit & veg
    "onion": ("onion", "onions", "veg", 30, "sum"),
    "mushrooms": ("box of sliced mushrooms (~225 g)", "boxes of sliced mushrooms (~225 g each)", "veg", 4, "sum"),
    "spinach": ("bag of baby spinach", "bags of baby spinach", "veg", 4, "sum"),
    "bell_pepper": ("bell pepper", "bell peppers", "veg", 7, "sum"),
    "zucchini": ("zucchini", "zucchini", "veg", 6, "sum"),
    "cherry_tomatoes": ("box of cherry tomatoes", "boxes of cherry tomatoes", "veg", 5, "sum"),
    "eggplant": ("eggplant", "eggplants", "veg", 6, "sum"),
    "broccoli": ("head of broccoli", "heads of broccoli", "veg", 5, "sum"),
    "carrots": ("small bag of carrots", "small bags of carrots", "veg", 14, "one"),
    "green_onion": ("bunch of green onions", "bunches of green onions", "veg", 6, "one"),
    "parsley": ("bunch of parsley", "bunches of parsley", "veg", 5, "one"),
    "cilantro": ("bunch of cilantro", "bunches of cilantro", "veg", 5, "one"),
    "lemon": ("lemon", "lemons", "veg", 14, "sum"),
    "lime": ("lime", "limes", "veg", 14, "sum"),
    # only for kitchens whose allergy lock rules out the jar or the tube (Allergens.FRESH)
    "fresh_garlic": ("head of garlic", "heads of garlic", "veg", 14, "one"),
    "fresh_ginger": ("small piece of fresh ginger", "small pieces of fresh ginger", "veg", 14, "one"),
    # fridge
    "cream": ("carton of cooking cream (237 ml)", "cartons of cooking cream (237 ml each)", "fridge", 7, "sum"),
    "sour_cream": ("tub of sour cream", "tubs of sour cream", "fridge", 10, "one"),
    "parmesan": ("bag of grated parmesan", "bags of grated parmesan", "fridge", 30, "one"),
    "cheddar": ("bag of grated cheddar", "bags of grated cheddar", "fridge", 30, "one"),
    "feta": ("block of feta", "blocks of feta", "fridge", 14, "sum"),
    "halloumi": ("block of halloumi", "blocks of halloumi", "fridge", 30, "sum"),
    "eggs": ("box of 6 eggs", "boxes of 6 eggs", "fridge", 21, "sum"),
    "tofu": ("block of extra-firm tofu (~400 g)", "blocks of extra-firm tofu (~400 g each)", "fridge", 7, "sum"),
    "garlic": ("jar of minced garlic", "jars of minced garlic", "fridge", 60, "one"),
    "ginger": ("tube of ginger paste", "tubes of ginger paste", "fridge", 30, "one"),
    # shelves
    "pesto": ("jar of basil pesto", "jars of basil pesto", "shelf", 60, "sum"),
    "crushed_tomatoes": ("tin of crushed tomatoes (796 ml)", "tins of crushed tomatoes (796 ml each)", "shelf", 365, "sum"),
    "tomato_paste": ("small tin of tomato paste", "small tins of tomato paste", "shelf", 365, "one"),
    "coconut_milk": ("tin of coconut milk", "tins of coconut milk", "shelf", 365, "sum"),
    "chickpeas": ("tin of chickpeas", "tins of chickpeas", "shelf", 365, "sum"),
    "black_beans": ("tin of black beans", "tins of black beans", "shelf", 365, "sum"),
    "white_beans": ("tin of white beans", "tins of white beans", "shelf", 365, "sum"),
    "red_lentils": ("bag of red lentils", "bags of red lentils", "shelf", 365, "one"),
    "tuna": ("tin of tuna", "tins of tuna", "shelf", 365, "sum"),
    "olives": ("jar of pitted olives", "jars of pitted olives", "shelf", 365, "one"),
    "salsa": ("jar of salsa", "jars of salsa", "shelf", 365, "one"),
    "curry_paste": ("jar of Thai red curry paste", "jars of Thai red curry paste", "shelf", 365, "one"),
    "bbq_sauce": ("bottle of BBQ sauce", "bottles of BBQ sauce", "shelf", 365, "one"),
    "lemon_juice": ("bottle of lemon juice", "bottles of lemon juice", "shelf", 365, "one"),
    # most kitchens have these: check before buying
    "butter": ("block of butter", "blocks of butter", "cupboard", 21, "one"),
    "soy_sauce": ("bottle of soy sauce", "bottles of soy sauce", "cupboard", 365, "one"),
    "honey": ("jar of honey", "jars of honey", "cupboard", 365, "one"),
    "paprika": ("jar of smoked paprika", "jars of smoked paprika", "cupboard", 365, "one"),
    "chili_flakes": ("jar of chili flakes", "jars of chili flakes", "cupboard", 365, "one"),
    "italian_herbs": ("jar of dried Italian herbs", "jars of dried Italian herbs", "cupboard", 365, "one"),
    "stock_cubes": ("box of vegetable stock cubes", "boxes of vegetable stock cubes", "cupboard", 365, "one"),
    "cumin": ("jar of ground cumin", "jars of ground cumin", "cupboard", 365, "one"),
    "curry_powder": ("jar of curry powder", "jars of curry powder", "cupboard", 365, "one"),
    "dijon": ("jar of Dijon mustard", "jars of Dijon mustard", "cupboard", 365, "one"),
    "peanut_butter": ("jar of peanut butter", "jars of peanut butter", "cupboard", 365, "one"),
}

# Days in the fridge once OPENED, for the "one jar covers the week" things. "keeps" above is for the closed jar; what's
# "probably still at home" from an earlier shop is open. New Mexico State University E-118 and Iowa State University Extension
# (both opened 2026-12-26); without a published number the short guess is ours: tomato paste, curry paste, garlic, lemon juice.
OPENED = {"tomato_paste": 4, "salsa": 30, "olives": 14, "bbq_sauce": 120, "curry_paste": 30, "garlic": 30, "ginger": 30,
          "lemon_juice": 120, "peanut_butter": 90, "parmesan": 30, "cheddar": 30, "sour_cream": 10}

# Health Canada, "Safe food storage" (opened 2026-12-26): days in the fridge at 4 C (from, to).
# https://www.canada.ca/en/health-canada/services/general-food-safety-tips/safe-food-storage.html
FRIDGE_DAYS = {"chicken_thighs": (2, 3), "chicken_breast": (2, 3), "ground_beef": (1, 2), "ground_pork": (1, 2), "beef_strips": (2, 4),
               "steak": (2, 4), "sausages": (1, 2), "kielbasa": (7, 7), "bacon": (7, 7), "salmon": (3, 4), "shrimp": (1, 2)}
FRIDGE_WORDS = {"chicken_thighs": "2 to 3 days", "chicken_breast": "2 to 3 days", "ground_beef": "1 to 2 days", "ground_pork": "1 to 2 days",
                "beef_strips": "2 to 4 days", "steak": "2 to 4 days", "sausages": "1 to 2 days", "kielbasa": "1 week", "bacon": "1 week",
                "salmon": "3 to 4 days", "shrimp": "1 to 2 days once thawed"}

# The things you'll wash. The pot for the base is added to every topper.
DISHES = {
    "pan": "big frying pan",
    "board": "chopping board",
    "knife": "knife",
    "spoon": "wooden spoon",
    "bowl": "small bowl",
    "pot": "pot for the base",
}

# The bases (always at home). Amounts are per person.
BASES = {
    "rice": {"name": "rice", "minutes": 20, "per": "½ cup of rice",
             "how": "Rinse the rice, put it in the pot with 1½ times as much water and a pinch of salt. Bring to the boil, "
                    "lid on, lowest heat for 15 minutes. Then leave it alone, lid on, for 5 more."},
    "pasta": {"name": "pasta", "minutes": 15, "per": "100 g of pasta",
              "how": "Big pot of water, a generous pinch of salt, bring it to the boil. Cook the pasta as the packet says. "
                     "Keep a mug of the pasta water before you drain it: sauces love it."},
    "potatoes": {"name": "potatoes", "minutes": 20, "per": "2 medium potatoes",
                 "how": "No need to peel. Cut them into chunks, cover with cold salted water, boil about 15 minutes, until a "
                        "fork slides in. Drain them with the lid held just open."},
}

# What people can tell Mom they don't eat. "vegetarian" keeps only toppers tagged "veg".
AVOID = [
    ("vegetarian", "Vegetarian"),
    ("pork", "No pork"),
    ("beef", "No beef"),
    ("chicken", "No chicken"),
    ("fish", "No fish"),
    ("shellfish", "No shellfish"),
    ("dairy", "No dairy"),
    ("nuts", "No nuts"),
    ("spicy", "Nothing spicy"),
]
# The groceries behind each "don't eat", for recipes that aren't in TOPPERS (a sponsor's).
_MEAT = {k for k, v in GROCERIES.items() if v[2] == "meat"} | {"shrimp", "tuna"}
AVOID_HAS = {
    "vegetarian": _MEAT, "pork": {"ground_pork", "sausages", "kielbasa", "chorizo", "bacon"}, "beef": {"ground_beef", "beef_strips", "steak"},
    "chicken": {"chicken_thighs", "chicken_breast"}, "fish": {"salmon", "tuna"}, "shellfish": {"shrimp", "curry_paste"},
    "dairy": {"cream", "sour_cream", "parmesan", "cheddar", "feta", "halloumi", "butter", "pesto"}, "nuts": {"peanut_butter", "pesto"},
    "spicy": {"chili_flakes", "curry_paste", "chorizo"},
}
PROTEINS = ["chicken", "beef", "pork", "fish", "shellfish", "veg"]

TIERS = {1: "Thrifty", 2: "Comfortable", 3: "A little treat"}


def T(key, name, blurb, base, also, tier, minutes, tags, dishes, ing, steps, tip):
    return {"key": key, "name": name, "blurb": blurb, "base": base, "also": also, "tier": tier, "minutes": minutes,
            "tags": tags, "dishes": dishes, "ing": ing, "steps": steps, "tip": tip}


TOPPERS = [
    # ---------------------------------------------------------------- chicken
    T("tuscan_chicken", "Creamy Tuscan chicken",
      "Golden chicken in a garlicky cream sauce with spinach and sweet little tomatoes.",
      "pasta", ["rice"], 2, 25, ["chicken", "dairy"], ["pan", "board", "knife", "spoon"],
      [("chicken_thighs", 1), ("garlic", 1), ("cherry_tomatoes", 1), ("spinach", 1), ("cream", 1), ("parmesan", 1), ("italian_herbs", 1)],
      ["Cut the chicken into bite-size pieces. Salt and pepper them.",
       "Big pan, a splash of oil, medium-high. Fry the chicken 6 to 7 minutes, until golden all over.",
       "Add a spoon of garlic, the tomatoes and a pinch of herbs. 2 minutes, until the tomatoes start to burst.",
       "Pour in the cream and a big handful of parmesan. Let it bubble for 3 minutes.",
       "Stir in the spinach until it wilts. Pour it all over your pasta."],
      "If the sauce gets too thick, a splash of the pasta water fixes it."),
    T("honey_garlic_chicken", "Honey garlic chicken",
      "Sticky, sweet and salty chicken with broccoli. The one you'll ask for again.",
      "rice", ["pasta"], 1, 25, ["chicken"], ["pan", "board", "knife", "spoon"],
      [("chicken_thighs", 1), ("broccoli", 1), ("garlic", 1), ("honey", 1), ("soy_sauce", 1), ("green_onion", 1)],
      ["Cut the chicken into pieces and the broccoli into small florets.",
       "Big pan, a splash of oil, medium-high. Fry the chicken 6 to 7 minutes, until golden.",
       "Add the broccoli and a splash of water. Lid on (or a plate) for 3 minutes.",
       "Stir in 3 spoons of honey, 3 of soy sauce and a spoon of garlic. Bubble 2 minutes, until sticky.",
       "Pour over the rice and snip some green onion on top."],
      "Sticky is good. Sticky means you did it right."),
    T("butter_chicken", "Easy butter chicken",
      "Mild, creamy and cosy. Like a hug in a bowl.",
      "rice", [], 2, 30, ["chicken", "dairy"], ["pan", "board", "knife", "spoon"],
      [("chicken_thighs", 1), ("onion", 1), ("garlic", 1), ("ginger", 1), ("curry_powder", 1), ("tomato_paste", 1), ("cream", 1), ("butter", 1)],
      ["Chop the onion small. Cut the chicken into pieces.",
       "A big knob of butter in the pan, medium heat. Soften the onion 5 minutes.",
       "Add the chicken and cook 5 minutes.",
       "Stir in a spoon of garlic, a little ginger, 2 spoons of curry powder and 2 of tomato paste. 1 minute.",
       "Pour in the cream and simmer 8 minutes. Taste, add salt, pour over rice."],
      "It's even better tomorrow. Make the whole pan."),
    T("chicken_paprikash", "Chicken paprikash",
      "Smoky paprika, soft peppers and a swirl of sour cream. Old-fashioned in the best way.",
      "potatoes", ["pasta"], 1, 30, ["chicken", "dairy"], ["pan", "board", "knife", "spoon"],
      [("chicken_thighs", 1), ("onion", 1), ("bell_pepper", 1), ("paprika", 1), ("crushed_tomatoes", 1), ("stock_cubes", 1), ("sour_cream", 1)],
      ["Slice the onion and the pepper. Cut the chicken into pieces.",
       "Fry the chicken in a little oil for 5 minutes, then add the onion and pepper for 5 more.",
       "Stir in a spoon of paprika, the tin of tomatoes and half a stock cube, crumbled.",
       "Simmer 10 minutes.",
       "Heat off, then stir in 2 big spoons of sour cream. Pour over the potatoes."],
      "Heat off before the sour cream goes in, or it splits. Not the end of the world if it does."),
    T("pesto_chicken", "Pesto chicken",
      "Green, fresh and done in twenty minutes. A jar does the hard work.",
      "pasta", ["potatoes"], 2, 20, ["chicken", "dairy", "nuts"], ["pan", "board", "knife", "spoon"],
      [("chicken_breast", 1), ("pesto", 1), ("cherry_tomatoes", 1), ("spinach", 1), ("parmesan", 1)],
      ["Cut the chicken into bite-size pieces. Salt and pepper.",
       "Fry in a little oil, medium-high, 6 minutes until cooked through.",
       "Add the tomatoes for 2 minutes, then the spinach until it wilts.",
       "Heat off. Stir in half the jar of pesto and a splash of pasta water.",
       "Pour over the pasta. Parmesan on top."],
      "Pesto hates high heat. Heat off first, always."),
    T("bbq_chicken", "Saucy BBQ chicken",
      "Sweet, smoky chicken with melted cheddar on top. Zero thinking required.",
      "potatoes", ["rice"], 1, 25, ["chicken", "dairy"], ["pan", "board", "knife", "spoon"],
      [("chicken_thighs", 1), ("onion", 1), ("bbq_sauce", 1), ("cheddar", 1), ("green_onion", 1)],
      ["Slice the onion. Cut the chicken into pieces.",
       "Fry the chicken and onion together in a little oil, 8 minutes.",
       "Pour in a good glug of BBQ sauce and a splash of water. Bubble 3 minutes.",
       "Pour over the potatoes, cheddar on top, green onion if you like."],
      "Lid on for one minute and the cheese melts. Fancy."),
    T("lemon_chicken_peas", "Lemon chicken & peas",
      "Golden chicken in a bright lemony gravy with sweet peas. No cream, still cosy.",
      "rice", ["potatoes"], 1, 25, ["chicken"], ["pan", "board", "knife", "spoon"],
      [("chicken_thighs", 1), ("peas", 1), ("lemon", 1), ("garlic", 1), ("stock_cubes", 1), ("parsley", 1)],
      ["Cut the chicken into bite-size pieces. Salt and pepper them.",
       "Big pan, a splash of oil, medium-high. Fry the chicken 7 minutes, until golden all over.",
       "Add a spoon of garlic for 1 minute, then half a stock cube in half a mug of water and the juice of the lemon.",
       "Bubble 5 minutes, scraping up the brown bits, until it's a little thicker.",
       "Add 2 big handfuls of frozen peas for 3 minutes. Chop a little parsley over it and pour it over the rice."],
      "The brown bits stuck to the pan are where the flavour hides. The lemon lifts them right off."),
    # ---------------------------------------------------------------- beef
    T("quick_bolognese", "Quick bolognese",
      "The classic. Rich, tomatoey and better every time you reheat it.",
      "pasta", ["potatoes"], 1, 30, ["beef", "dairy"], ["pan", "board", "knife", "spoon"],
      [("ground_beef", 1), ("onion", 1), ("carrots", 1), ("garlic", 1), ("crushed_tomatoes", 1), ("tomato_paste", 1), ("italian_herbs", 1), ("parmesan", 1)],
      ["Chop the onion and one carrot small.",
       "Fry the beef in a little oil, breaking it up, 6 minutes until brown.",
       "Add the onion and carrot for 5 minutes.",
       "Stir in a spoon of garlic, 2 spoons of tomato paste, a pinch of herbs and the tin of tomatoes.",
       "Simmer 15 minutes (longer is better). Pour over pasta, parmesan on top."],
      "Make it on a quiet day and it tastes like I made it."),
    T("taco_beef", "Taco beef & beans",
      "Everything you love about tacos, without folding a single tortilla.",
      "rice", ["potatoes"], 1, 20, ["beef", "dairy"], ["pan", "board", "knife", "spoon"],
      [("ground_beef", 1), ("onion", 1), ("black_beans", 1), ("salsa", 1), ("cumin", 1), ("cheddar", 1)],
      ["Chop the onion.",
       "Fry the beef and onion together, 7 minutes, breaking up the beef.",
       "Add a teaspoon of cumin, the drained beans, half the salsa and a splash of water. 5 minutes.",
       "Pour over rice. Cheddar and more salsa on top."],
      "Leftovers go in a tortilla tomorrow. Lunch, sorted."),
    T("beef_broccoli", "Beef & broccoli",
      "Takeaway-style, glossy and fast. Cheaper than delivery and ready sooner.",
      "rice", [], 2, 20, ["beef"], ["pan", "board", "knife", "spoon", "bowl"],
      [("beef_strips", 1), ("broccoli", 1), ("garlic", 1), ("ginger", 1), ("soy_sauce", 1), ("honey", 1), ("green_onion", 1)],
      ["In a small bowl mix 3 spoons of soy, 1 of honey, a little garlic and ginger, and 3 spoons of water.",
       "Cut the broccoli into small florets.",
       "Very hot pan, a little oil. Fry the beef in one layer for 2 minutes, then take it out.",
       "Broccoli in with a splash of water, lid on for 3 minutes.",
       "Beef back in, pour in the sauce, 1 minute until glossy. Over rice."],
      "Hot pan, and don't crowd the beef. Two batches if you need to."),
    T("weeknight_stroganoff", "Weeknight stroganoff",
      "Beef, mushrooms and a creamy mustard sauce. Proper comfort food.",
      "potatoes", ["pasta"], 1, 25, ["beef", "dairy"], ["pan", "board", "knife", "spoon"],
      [("ground_beef", 1), ("mushrooms", 1), ("onion", 1), ("garlic", 1), ("stock_cubes", 1), ("dijon", 1), ("sour_cream", 1)],
      ["Chop the onion.",
       "Fry the beef 5 minutes, then add the onion and mushrooms for 6 more, until the mushrooms are brown.",
       "Add a spoon of garlic, a spoon of Dijon and half a stock cube dissolved in a mug of water.",
       "Bubble 5 minutes.",
       "Heat off, stir in 3 big spoons of sour cream. Pour over potatoes."],
      "Brown mushrooms taste better than grey ones. Give them time."),
    T("steak_bites", "Garlic butter steak bites",
      "A treat night. Seared steak, buttery mushrooms, every drop over the potatoes.",
      "potatoes", ["rice"], 3, 20, ["beef", "dairy"], ["pan", "board", "knife", "spoon"],
      [("steak", 1), ("mushrooms", 1), ("garlic", 1), ("butter", 1), ("parsley", 1)],
      ["Pat the steak dry, cut into cubes, salt it well.",
       "Very hot pan with a little oil. Steak in one layer: 2 minutes, turn, 1 more minute. Take it out.",
       "Lower the heat, add a big knob of butter and the mushrooms. 5 minutes.",
       "Add a spoon of garlic and put the steak back in. Chop a little parsley over it.",
       "Pour over the potatoes, every drop of butter included."],
      "This is a treat night. You deserve it."),
    # ---------------------------------------------------------------- pork
    T("sausage_peppers", "Sausage & peppers",
      "Sweet peppers and sausage in tomato. Easy, cheap, cheerful.",
      "pasta", ["potatoes"], 1, 25, ["pork"], ["pan", "board", "knife", "spoon"],
      [("sausages", 1), ("onion", 1), ("bell_pepper", 2), ("garlic", 1), ("crushed_tomatoes", 1), ("italian_herbs", 1)],
      ["Slice the onion and peppers.",
       "Squeeze the sausage meat out of the skins in chunks straight into the pan. Fry 6 minutes.",
       "Add the onion and peppers for 6 minutes.",
       "Stir in a spoon of garlic, a pinch of herbs and the tin of tomatoes. Simmer 10 minutes.",
       "Pour over pasta."],
      "Squeezing sausages out of their skins is oddly satisfying. Enjoy it."),
    T("sausage_mushroom_cream", "Creamy sausage & mushroom",
      "No chopping at all. Two packs, one jar, one carton, done.",
      "pasta", ["rice"], 2, 25, ["pork", "dairy"], ["pan", "spoon"],
      [("sausages", 1), ("mushrooms", 1), ("garlic", 1), ("cream", 1), ("spinach", 1), ("parmesan", 1)],
      ["Squeeze the sausages out of their skins in chunks into the pan. Fry 6 minutes.",
       "Add the sliced mushrooms for 5 minutes.",
       "Add a spoon of garlic, the cream and a handful of parmesan. Bubble 3 minutes.",
       "Stir in the spinach until it wilts. Over pasta."],
      "Only two things in this pan to wash, plus the pot. I planned that."),
    T("chorizo_chickpeas", "Chorizo & chickpeas",
      "Smoky, a little spicy and very filling. Mostly from tins, so it waits for you.",
      "rice", ["potatoes"], 1, 20, ["pork", "spicy"], ["pan", "board", "knife", "spoon"],
      [("chorizo", 1), ("chickpeas", 1), ("onion", 1), ("garlic", 1), ("crushed_tomatoes", 1), ("spinach", 1), ("paprika", 1)],
      ["Chop the onion and slice the chorizo into coins.",
       "Fry the chorizo 3 minutes, until its red oil comes out. Add the onion for 5.",
       "Add a spoon of garlic, a teaspoon of paprika, the drained chickpeas and the tomatoes.",
       "Simmer 10 minutes. Stir in the spinach at the end."],
      "That orange oil is flavour. Don't you dare drain it."),
    T("kielbasa_skillet", "Smoky sausage skillet",
      "Browned sausage coins with peppers and zucchini. Very forgiving.",
      "potatoes", ["rice"], 1, 20, ["pork"], ["pan", "board", "knife", "spoon"],
      [("kielbasa", 1), ("onion", 1), ("bell_pepper", 1), ("zucchini", 1), ("paprika", 1), ("dijon", 1)],
      ["Slice the sausage into coins. Chop the onion, pepper and zucchini.",
       "Fry the sausage 4 minutes, until the edges brown.",
       "Add the vegetables for 7 minutes.",
       "Stir in a teaspoon of paprika, a spoon of Dijon and a splash of water. Over potatoes."],
      "Smoked sausage is already cooked, so you can't get this wrong."),
    T("bacon_peas_pasta", "Bacon, peas & parmesan",
      "Silky, salty and fifteen minutes flat. The tired-night hero.",
      "pasta", [], 1, 15, ["pork", "dairy"], ["pan", "board", "knife", "spoon", "bowl"],
      [("bacon", 1), ("peas", 1), ("eggs", 1), ("parmesan", 1), ("garlic", 1)],
      ["In a small bowl, beat 2 eggs with a big handful of parmesan and lots of pepper.",
       "Cut the bacon into strips and fry until crispy, 5 minutes.",
       "Add a little garlic and 2 handfuls of frozen peas for 2 minutes.",
       "Heat OFF. Tip the drained pasta into the pan.",
       "Pour in the egg mix with a splash of pasta water and stir fast. Creamy, not scrambled."],
      "Heat off before the eggs, that's the secret. The egg stays soft, so for little ones or anyone pregnant, cook theirs through."),
    T("peanut_pork", "Peanut pork",
      "Crispy pork in a quick peanut sauce. Sounds fancy, isn't.",
      "rice", [], 1, 20, ["pork", "nuts"], ["pan", "board", "knife", "spoon", "bowl"],
      [("ground_pork", 1), ("peanut_butter", 1), ("soy_sauce", 1), ("honey", 1), ("garlic", 1), ("ginger", 1), ("carrots", 1), ("green_onion", 1)],
      ["Small bowl: 2 spoons of peanut butter, 2 of soy, 1 teaspoon of honey, a splash of hot water. Stir smooth.",
       "Slice a carrot into thin coins.",
       "Fry the pork 6 minutes, until it has crispy bits.",
       "Add the carrot, a little garlic and ginger for 3 minutes.",
       "Pour in the sauce, bubble 1 minute. Over rice, green onion on top."],
      "Crispy bits are the best bits. Leave the pork alone for a minute so they form."),
    # ---------------------------------------------------------------- seafood
    T("garlic_shrimp", "Garlic butter shrimp",
      "Straight from the freezer to the pan. Buttery, lemony, fifteen minutes.",
      "pasta", ["rice"], 2, 15, ["shellfish", "dairy", "spicy"], ["pan", "spoon"],
      [("shrimp", 1), ("garlic", 1), ("butter", 1), ("lemon_juice", 1), ("chili_flakes", 1), ("cherry_tomatoes", 1)],
      ["A big knob of butter in the pan, medium heat. Add the tomatoes for 3 minutes.",
       "Add the shrimp straight from frozen. 5 minutes, until pink.",
       "Add a big spoon of garlic, a pinch of chili flakes and a squeeze of lemon juice. 1 minute.",
       "Pour over pasta with a splash of pasta water."],
      "Pink and curled like a C means done. Curled like an O means overdone. Still tasty."),
    T("coconut_shrimp", "Coconut curry shrimp",
      "Creamy red curry with sweet pepper. Warm, bright and quick.",
      "rice", [], 2, 20, ["shellfish", "spicy"], ["pan", "board", "knife", "spoon"],
      [("shrimp", 1), ("coconut_milk", 1), ("curry_paste", 1), ("bell_pepper", 1), ("lime", 1), ("cilantro", 1)],
      ["Slice the pepper.",
       "Fry 2 spoons of curry paste in a little oil for 1 minute.",
       "Pour in the coconut milk, add the pepper, simmer 5 minutes.",
       "Add the shrimp straight from frozen, 5 minutes until pink.",
       "Squeeze in the lime. Over rice, cilantro on top."],
      "Less curry paste if you're not a spice person. Nobody's checking."),
    T("lemon_salmon", "Creamy lemon salmon",
      "Flaky salmon in a lemony cream with spinach. The fancy one.",
      "potatoes", ["pasta"], 3, 20, ["fish", "dairy"], ["pan", "board", "knife", "spoon"],
      [("salmon", 1), ("cream", 1), ("spinach", 1), ("lemon", 1), ("garlic", 1), ("dijon", 1)],
      ["Salt the salmon. Hot pan, a little oil, skin side up for 4 minutes. Flip, 3 more. Take it out.",
       "Lower the heat. Add a spoon of garlic, the cream, a spoon of Dijon and the juice of half a lemon. 2 minutes.",
       "Stir in the spinach until it wilts.",
       "Break the salmon into big flakes back into the sauce. Over potatoes."],
      "Fish goes first in the week. It's the one that won't wait for you."),
    T("tuna_tomato", "Tuna, tomato & olive",
      "The emergency dinner. Everything comes from a tin or a jar.",
      "pasta", [], 1, 15, ["fish", "spicy"], ["pan", "spoon"],
      [("tuna", 1), ("crushed_tomatoes", 1), ("olives", 1), ("garlic", 1), ("chili_flakes", 1)],
      ["A splash of oil, a spoon of garlic and a pinch of chili flakes. 1 minute.",
       "Add the tomatoes and a handful of olives. Simmer 8 minutes.",
       "Add the drained tuna in big chunks. 2 minutes.",
       "Pour over pasta."],
      "Keep one of everything for this in the cupboard. For the nights nothing else happens."),
    T("teriyaki_salmon", "Sticky teriyaki salmon",
      "Salmon glazed in soy, honey and ginger, with broccoli steamed in the same pan.",
      "rice", [], 2, 20, ["fish"], ["pan", "board", "knife", "spoon", "bowl"],
      [("salmon", 1), ("broccoli", 1), ("soy_sauce", 1), ("honey", 1), ("garlic", 1), ("ginger", 1), ("green_onion", 1)],
      ["In a small bowl mix 3 spoons of soy, 2 of honey, a spoon of garlic, a little ginger and 2 spoons of water.",
       "Cut the broccoli into small florets. Pat the salmon dry.",
       "Hot pan, a little oil. Salmon skin side down for 4 minutes. Flip it, tip the broccoli in around it with a splash of water, lid on for 3 minutes.",
       "Pour in the sauce. Bubble 1 to 2 minutes, spooning it over the salmon, until thick and shiny.",
       "Over rice, green onion on top."],
      "Honey catches fast. The moment the sauce is thick and shiny, take it off the heat."),
    # ---------------------------------------------------------------- vegetarian
    T("halloumi_veg", "Halloumi & veg",
      "Squeaky golden halloumi with chickpeas and summer vegetables.",
      "rice", ["potatoes"], 2, 25, ["veg", "dairy"], ["pan", "board", "knife", "spoon"],
      [("halloumi", 1), ("zucchini", 1), ("bell_pepper", 1), ("cherry_tomatoes", 1), ("chickpeas", 1), ("lemon_juice", 1), ("italian_herbs", 1)],
      ["Slice the halloumi. Chop the zucchini and pepper into chunks.",
       "Fry the halloumi in a dry pan, 2 minutes a side. Take it out.",
       "A little oil, then the vegetables for 6 minutes.",
       "Add the drained chickpeas, the tomatoes and a pinch of herbs. 4 minutes.",
       "Halloumi back on top, a squeeze of lemon. Over rice."],
      "Eat the halloumi warm. Cold halloumi is a sad thing."),
    T("red_lentil_dal", "Red lentil dal",
      "Golden, gentle and very cheap. The kindest thing you can cook.",
      "rice", [], 1, 30, ["veg"], ["pan", "board", "knife", "spoon"],
      [("red_lentils", 1), ("onion", 1), ("garlic", 1), ("ginger", 1), ("curry_powder", 1), ("coconut_milk", 1), ("spinach", 1)],
      ["Chop the onion. Fry it in a little oil, 5 minutes.",
       "Add a spoon of garlic, a little ginger and a spoon of curry powder. 1 minute.",
       "Add a cup of lentils, the coconut milk and 2 cups of water.",
       "Simmer 15 to 20 minutes, stirring now and then, until soft.",
       "Stir in the spinach and some salt. Over rice."],
      "Lentils are cheap, filling and kind to you. Like me."),
    T("shakshuka", "Shakshuka",
      "Eggs gently cooked in a spiced pepper and tomato sauce, feta on top.",
      "potatoes", [], 1, 25, ["veg", "dairy"], ["pan", "board", "knife", "spoon"],
      [("eggs", 1), ("crushed_tomatoes", 1), ("bell_pepper", 1), ("onion", 1), ("garlic", 1), ("cumin", 1), ("paprika", 1), ("feta", 1)],
      ["Slice the onion and the pepper. Fry 6 minutes.",
       "Add a spoon of garlic, a teaspoon each of cumin and paprika, then the tomatoes. Simmer 8 minutes.",
       "Make 4 little dips in the sauce and crack an egg into each.",
       "Lid on, 6 minutes, until the whites are set.",
       "Crumble the feta over. Spoon over the potatoes."],
      "Runny yolks are a gift, but not for little ones, anyone pregnant or anyone poorly. Cook theirs right through."),
    T("mushroom_stroganoff", "Mushroom stroganoff",
      "Meaty mushrooms in a paprika cream. No one misses the beef.",
      "pasta", ["potatoes"], 1, 20, ["veg", "dairy"], ["pan", "board", "knife", "spoon"],
      [("mushrooms", 2), ("onion", 1), ("garlic", 1), ("paprika", 1), ("dijon", 1), ("sour_cream", 1), ("stock_cubes", 1)],
      ["Slice the onion.",
       "Fry the mushrooms in a hot pan with a little oil, 6 minutes, until brown. Add the onion for 4.",
       "Add a spoon of garlic, a teaspoon of paprika, a spoon of Dijon and half a stock cube in half a mug of water.",
       "Bubble 4 minutes. Heat off, stir in 3 spoons of sour cream. Over pasta."],
      "Give the mushrooms room. Crowded mushrooms steam instead of browning."),
    T("black_bean_chili", "Black bean chili",
      "Thick, smoky and warming, with cheddar melting on top.",
      "rice", ["potatoes"], 1, 25, ["veg", "spicy", "dairy"], ["pan", "board", "knife", "spoon"],
      [("black_beans", 2), ("onion", 1), ("bell_pepper", 1), ("crushed_tomatoes", 1), ("cumin", 1), ("chili_flakes", 1), ("cheddar", 1)],
      ["Chop the onion and pepper. Fry 6 minutes.",
       "Add a teaspoon of cumin and a pinch of chili flakes. 1 minute.",
       "Add the drained beans and the tomatoes. Simmer 12 minutes, squashing some beans with the spoon.",
       "Over rice, cheddar on top."],
      "Squash some of the beans. It makes it thick and you feel powerful."),
    # Vegetarian and dairy-free (added 2026-11-20, so a vegetarian, no-dairy or thrifty kitchen gets a real rotation).
    T("lentil_bolognese", "Lentil bolognese",
      "All the comfort of the classic, made with red lentils. Thrifty and very filling.",
      "pasta", ["rice"], 1, 30, ["veg"], ["pan", "board", "knife", "spoon"],
      [("red_lentils", 1), ("onion", 1), ("carrots", 1), ("garlic", 1), ("crushed_tomatoes", 1), ("tomato_paste", 1), ("italian_herbs", 1)],
      ["Chop the onion and one carrot small.",
       "Fry them in a little oil, 6 minutes, until soft.",
       "Stir in a spoon of garlic, 2 spoons of tomato paste and a pinch of herbs. 1 minute.",
       "Add a cup of lentils, the tin of tomatoes and a mug and a half of water.",
       "Simmer 20 minutes, stirring now and then, until the lentils are soft and it's thick. A splash of water if it dries out. Over pasta."],
      "Nobody believes there's no meat in it. Don't tell them until they've had seconds."),
    T("egg_fried_rice", "Egg-fried rice with veg",
      "Fluffy egg, sweet peas and carrot tossed through the rice with soy. Takeaway, but yours.",
      "rice", [], 1, 20, ["veg"], ["pan", "board", "knife", "spoon", "bowl"],
      [("eggs", 1), ("peas", 1), ("carrots", 1), ("green_onion", 1), ("garlic", 1), ("soy_sauce", 1)],
      ["In a small bowl, beat 4 eggs with a spoon of soy.",
       "Slice a carrot into thin coins and snip the green onions.",
       "Hot pan, a good splash of oil. Carrot for 3 minutes, then 2 handfuls of frozen peas and a little garlic for 2.",
       "Push it all to one side, pour the eggs into the gap and stir gently until just set.",
       "Tip in the cooked rice with 2 more spoons of soy. Toss on high heat for 3 minutes. Green onion on top."],
      "Fresh rice works if you spread it on a plate for five minutes first. Yesterday's fries best, but only if it went in the fridge within the hour, and only once: heat it until it steams."),
    T("sticky_tofu", "Sticky tofu & broccoli",
      "Crispy golden tofu and broccoli in a sweet, garlicky soy glaze.",
      "rice", [], 1, 25, ["veg"], ["pan", "board", "knife", "spoon", "bowl"],
      [("tofu", 1), ("broccoli", 1), ("garlic", 1), ("ginger", 1), ("soy_sauce", 1), ("honey", 1), ("green_onion", 1)],
      ["Pat the tofu dry with a clean tea towel, pressing gently. Cut it into cubes, and the broccoli into small florets.",
       "In a small bowl mix 3 spoons of soy, 2 of honey, a spoon of garlic, a little ginger and 3 spoons of water.",
       "Hot pan, a good splash of oil. Fry the tofu 8 to 10 minutes, turning now and then, until golden on most sides.",
       "Add the broccoli with a splash of water, lid on for 3 minutes.",
       "Pour in the sauce and bubble 2 minutes, until sticky. Over rice, green onion on top."],
      "Leave the tofu alone while it fries. It lets go of the pan when it's golden, not before."),
    T("lemony_white_beans", "Lemony white beans & spinach",
      "Creamy white beans, soft tomatoes and spinach with lots of lemon. Fresh, cheap and quick.",
      "potatoes", ["pasta"], 1, 20, ["veg"], ["pan", "board", "knife", "spoon"],
      [("white_beans", 2), ("cherry_tomatoes", 1), ("spinach", 1), ("garlic", 1), ("lemon", 1), ("stock_cubes", 1)],
      ["Halve the tomatoes. Drain and rinse the beans.",
       "A good splash of oil, medium heat. Tomatoes in for 3 minutes, until they soften.",
       "Add a spoon of garlic, the beans and half a stock cube in half a mug of water. Simmer 5 minutes, squashing a few beans to thicken it.",
       "Stir in the spinach until it wilts, then squeeze in the juice of half the lemon.",
       "Taste: more lemon or salt if it needs it. Over the potatoes, with a drizzle of oil."],
      "A drizzle of good oil on top at the end makes it taste like a holiday."),
    T("chickpea_ratatouille", "Chickpea ratatouille",
      "Eggplant, zucchini and peppers stewed with tomato and chickpeas. Summer in a pan, any time of year.",
      "pasta", ["rice", "potatoes"], 1, 30, ["veg"], ["pan", "board", "knife", "spoon"],
      [("eggplant", 1), ("zucchini", 1), ("bell_pepper", 1), ("onion", 1), ("garlic", 1), ("crushed_tomatoes", 1), ("chickpeas", 1), ("italian_herbs", 1)],
      ["Chop the onion. Cut the eggplant, zucchini and pepper into bite-size chunks.",
       "Big pan, a good glug of oil, medium-high. Fry the eggplant 6 minutes, until soft and browned. It drinks oil, so add a splash more if the pan goes dry.",
       "Add the onion, pepper and zucchini for 6 minutes.",
       "Stir in a spoon of garlic, a pinch of herbs, the tin of tomatoes and the drained chickpeas. Simmer 10 minutes, until thick.",
       "Taste, salt and pepper. Spoon it over the pasta."],
      "Big chunks, not tiny dice. It's meant to be rustic, so nobody's measuring."),
    T("coconut_chickpea_curry", "Mild coconut chickpea curry",
      "Chickpeas and spinach in a gentle, creamy coconut curry. Kind to anyone who doesn't like heat.",
      "rice", [], 1, 25, ["veg"], ["pan", "board", "knife", "spoon"],
      [("chickpeas", 1), ("coconut_milk", 1), ("onion", 1), ("garlic", 1), ("ginger", 1), ("curry_powder", 1), ("tomato_paste", 1), ("spinach", 1), ("lime", 1)],
      ["Chop the onion. Fry it in a little oil, 5 minutes.",
       "Add a spoon of garlic, a little ginger, a spoon of curry powder and a spoon of tomato paste. 1 minute.",
       "Add the drained chickpeas and the coconut milk. Simmer 10 minutes, squashing a few chickpeas to thicken it.",
       "Stir in the spinach until it wilts. Squeeze in half the lime and add some salt.",
       "Over rice."],
      "Want it hotter? A pinch of chili on your own plate. The pan stays gentle for everyone."),
]

BY_KEY = {t["key"]: t for t in TOPPERS}


# Safe inside temperatures: Health Canada, "Safe internal cooking temperatures" (opened 2026-12-26).
# https://www.canada.ca/en/health-canada/services/general-food-safety-tips/safe-internal-cooking-temperatures.html
SAFE = {
    "chicken": "Chicken is done at 74 \u00b0C in the thickest piece. No thermometer? Cut the biggest one: no pink, clear juices. If in doubt, two more minutes.",
    "mince": "Minced meat and sausage meat are done at 71 \u00b0C: brown all the way through, no pink left.",
    "pork": "Pork is done at 71 \u00b0C in the middle.",
    "beef": "Whole pieces of beef are done at 63 \u00b0C for medium-rare and 71 \u00b0C for medium, inside.",
    "fish": "Fish is done at 70 \u00b0C: it flakes easily and isn't see-through any more.",
    "shellfish": "Shrimp is done at 74 \u00b0C: pink and firm all the way through.",
    "eggs": "Eggs are done at 74 \u00b0C, when white and yolk are firm.",
    "heat": "It's already cooked, so make sure it's steaming hot.",
}


def safe_line(t):
    """Mom's "is it done?" line for the cook page."""
    keys = {k for k, _ in t["ing"]}
    if keys & {"chicken_thighs", "chicken_breast"}:
        return SAFE["chicken"]
    if keys & {"ground_beef", "ground_pork", "sausages"}:
        return SAFE["mince"]
    if keys & {"beef_strips", "steak"}:
        return SAFE["beef"]
    if "salmon" in keys:
        return SAFE["fish"]
    if "shrimp" in keys:
        return SAFE["shellfish"]
    if "bacon" in keys:
        return SAFE["pork"]
    if "eggs" in keys:
        return SAFE["eggs"]
    if keys & {"kielbasa", "chorizo", "tuna"}:
        return SAFE["heat"]
    return None


def keeps(t):
    """Days the topper's shopping keeps after buying: its most perishable ingredient."""
    return min(GROCERIES[k][3] for k, _ in t["ing"])


def is_allowed(t, avoid, max_tier):
    avoid = set(avoid or [])
    if t["tier"] > max_tier:
        return False
    if "vegetarian" in avoid and "veg" not in t["tags"]:
        return False
    return not (avoid & set(t["tags"]))


def home_days(gkey):
    """How long a "one" grocery counts as still at home after the shop: closed-jar days, or less because it's open."""
    return min(GROCERIES[gkey][3], OPENED.get(gkey, 9999))


def name_of(key):
    t = BY_KEY.get(key)
    return t["name"] if t else key
