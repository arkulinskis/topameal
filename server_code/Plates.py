"""One base, two plates: for every topper, where in the pan to take a plain portion out for a fussy eater, and what to add for
someone who likes it hot. Written dinner by dinner, by hand. Pure data.

P(after, little, hot, needs): take the little plate out after step number `after` (1 = the first step on the page after the base;
0 = before you start). `needs` = groceries the hot plate uses on top of the recipe: the allergy lock checks those too, and the page
says "if you have some" because they're not on the list.
"""


def P(after, little, hot, needs=()):
    return {"after": after, "little": little, "hot": hot, "needs": list(needs)}


PLATES = {
    "tuscan_chicken": P(3, "Lift out some chicken and a few tomatoes now, before the cream. Cut the tomatoes in quarters. Plain pasta beside it, nothing touching.",
                        "Stir a pinch of chili flakes into your own bowl and grind pepper over it.", ["chili_flakes"]),
    "honey_garlic_chicken": P(3, "Take out plain chicken and broccoli before the sauce goes in. A little sauce in a cup, for dipping.",
                              "Chili flakes over your plate. Sweet, sticky and hot.", ["chili_flakes"]),
    "butter_chicken": P(3, "Before the curry powder goes in, fry their chicken five minutes longer in a corner of the pan, until there's no pink, and lift it out. A spoon of the cream through it.",
                        "Half a teaspoon more curry powder and some chili flakes, fried in a little butter, over your own plate.", ["chili_flakes"]),
    "chicken_paprikash": P(2, "Chicken and soft peppers come out before the tomatoes. Mash their potatoes with a spoon of sour cream.",
                           "More smoked paprika and a pinch of chili flakes on your plate.", ["chili_flakes"]),
    "pesto_chicken": P(2, "Take out plain chicken before anything green goes in. Parmesan on their pasta and nobody argues.",
                       "Pepper, chili flakes and an extra spoon of pesto for you.", ["chili_flakes"]),
    "bbq_chicken": P(2, "Keep some chicken plain. Sauce in a cup, cheddar on the potatoes, and pick out the onion if you must.",
                     "Stir chili flakes and a drop of Dijon into your share of the sauce.", ["chili_flakes", "dijon"]),
    "lemon_chicken_peas": P(2, "Take out golden chicken before the garlic and lemon, once it's cooked through. Peas on the side, a lemon wedge for the brave.",
                            "Lemon, pepper and a pinch of chili flakes over yours.", ["chili_flakes"]),
    "quick_bolognese": P(5, "Same sauce for everyone. For the fussy one, squash it smooth with a fork and put it beside the pasta, not on it.",
                         "Fry a pinch of chili flakes in a little oil and pour it over your bowl.", ["chili_flakes"]),
    "taco_beef": P(2, "Take out plain beef before the cumin and salsa. Beans in one pile, cheddar in another.",
                   "All the salsa you like, and chili flakes.", ["chili_flakes"]),
    "beef_broccoli": P(3, "Keep back some plain beef when you take it out of the pan, sliced small. Broccoli as little trees, sauce in a cup.",
                       "Chili flakes in your share of the sauce before you pour.", ["chili_flakes"]),
    "weeknight_stroganoff": P(1, "Before the mushrooms go in, cook their beef two minutes longer on one side of the pan, until brown right through, and lift it out. Potatoes, sour cream on the side.",
                              "An extra spoon of Dijon and lots of pepper in yours.", ["dijon"]),
    "steak_bites": P(3, "Take out some steak and cook it a little longer for them, then cut it small. Buttery potatoes, no mushrooms.",
                     "Chili flakes and pepper in the last of the garlic butter.", ["chili_flakes"]),
    "sausage_peppers": P(2, "Take out plain sausage pieces, cooked through, before the peppers. A spoon of the red sauce over the pasta, no bits.",
                         "Chili flakes in the last minute, on your side of the pan.", ["chili_flakes"]),
    "sausage_mushroom_cream": P(1, "Lift out some sausage pieces once they're brown right through. Pasta with parmesan, mushrooms kept secret.",
                                "Dijon and chili flakes stirred into your bowl.", ["dijon", "chili_flakes"]),
    "chorizo_chickpeas": P(1, "Chorizo is hot already. Warm some of the chickpeas and tomatoes apart in a corner of the pan, without the red oil.",
                           "You've got the chorizo. More smoked paprika if you're showing off.", ["paprika"]),
    "kielbasa_skillet": P(1, "Take out sausage coins before the vegetables. Cut them in quarters for little ones. Raw pepper sticks on the side.",
                          "A big spoon of Dijon and some chili flakes with yours.", ["dijon", "chili_flakes"]),
    "bacon_peas_pasta": P(3, "Plain pasta, crispy bacon and peas in three piles, before the egg. Parmesan on top.",
                          "Pepper, more pepper, and chili flakes.", ["chili_flakes"]),
    "peanut_pork": P(3, "Take out crispy pork before the garlic and ginger. Carrot coins beside it, peanut sauce in a cup.",
                     "Chili flakes and a squeeze of lime over yours.", ["chili_flakes", "lime"]),
    "garlic_shrimp": P(2, "Take out some buttery shrimp and tomatoes before the garlic and chili. Cut both small. Buttered pasta.",
                       "The rest of the pinch of chili flakes goes on your plate.", ["chili_flakes"]),
    "coconut_shrimp": P(0, "Red curry is hot. Before you start, cook a handful of their shrimp in a little oil until pink all through. Rice, raw pepper strips and a spoon of plain coconut milk.",
                        "Another half spoon of curry paste, fried first, stirred into your bowl.", ["curry_paste"]),
    "lemon_salmon": P(1, "Keep a piece of plain salmon back when it comes out of the pan. Flake it and check for bones with your fingers.",
                      "Pepper and an extra half spoon of Dijon in yours.", ["dijon"]),
    "tuna_tomato": P(0, "Keep some tuna back. Plain tuna on pasta with a spoon of the sauce beside it, before the olives if you can.",
                     "More chili flakes and the last of the olives.", ["chili_flakes"]),
    "teriyaki_salmon": P(3, "Take out some salmon and broccoli before the sauce, once the fish flakes. Check for bones. Sauce in a cup.",
                         "Chili flakes in the glaze on your plate.", ["chili_flakes"]),
    "halloumi_veg": P(2, "Halloumi straight from the pan, cut into fingers. Raw pepper and rice, all in separate places.",
                      "Chili flakes and more lemon over yours.", ["chili_flakes"]),
    "red_lentil_dal": P(4, "Take their portion out before the spinach. A spoon of rice in it makes it thick and mild.",
                        "Fry cumin and chili flakes in a little oil for half a minute and pour it over your bowl.", ["cumin", "chili_flakes"]),
    "shakshuka": P(1, "Before the spices go in, take out some plain pepper. Cook their egg right through, with potatoes and feta.",
                   "Chili flakes over your eggs. That's how I like it.", ["chili_flakes"]),
    "mushroom_stroganoff": P(2, "Take out brown mushrooms and onion before the mustard. If mushrooms are the problem, pasta with sour cream is dinner too.",
                             "Dijon, paprika and lots of pepper in yours.", ["dijon", "paprika"]),
    "black_bean_chili": P(1, "Before the cumin and chili, put a few plain beans, some pepper and cheddar on their rice.",
                          "Another pinch of chili flakes and some salsa on yours.", ["chili_flakes", "salsa"]),
    "lentil_bolognese": P(5, "Same sauce for everyone. Mash theirs smooth with a fork and don't mention lentils.",
                          "Chili flakes fried in a little oil, over your bowl.", ["chili_flakes"]),
    "egg_fried_rice": P(4, "Take out egg, peas and plain rice before the last of the soy. Three piles, one happy child.",
                        "Chili flakes in the pan for the last half minute, after their plate is out.", ["chili_flakes"]),
    "sticky_tofu": P(4, "Take out plain crispy tofu and broccoli before the sauce. Sauce in a cup for dipping.",
                     "Chili flakes in your share of the glaze.", ["chili_flakes"]),
    "lemony_white_beans": P(3, "Take out some creamy beans before the spinach and lemon. Mash them into the potatoes and nobody will know.",
                            "Chili flakes and extra lemon on yours.", ["chili_flakes"]),
    "chickpea_ratatouille": P(3, "Take out soft zucchini and pepper before the tomatoes. Some chickpeas straight from the tin, rinsed.",
                              "Chili flakes and a spoon of chopped olives over yours.", ["chili_flakes", "olives"]),
    "coconut_chickpea_curry": P(3, "This one is mild for everyone. Take theirs out before the lime if they don't like sour, and squash the chickpeas.",
                                "A pinch of chili flakes on your own plate. The pan stays gentle.", ["chili_flakes"]),
}
CARE = "For little ones: cut round things like tomatoes and sausage small, cook meat and egg right through, and no honey before their first birthday."
