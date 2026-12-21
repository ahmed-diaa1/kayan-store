"""The catalogue: categories, products, reviews and the history the admin sees.

Everything the demo store shows comes from here. The photos are real photographs
from Pexels, fetched and chosen by scripts/pick_photos.py; CREDITS.md lists each
one with its source URL and the licence.
"""

CATEGORIES = [
    ("audio", "Audio", 1),
    ("workspace", "Workspace", 2),
    ("lighting", "Lighting", 3),
    ("home", "Home", 4),
    ("everyday", "Everyday", 5),
]

# slug, name, category, price_cents, stock, sold, photo query, summary, description, specs
PRODUCTS = [
    {
        "slug": "halo-over-ear-headphones",
        "name": "Halo Over-Ear Headphones",
        "category": "audio",
        "price": 24900,
        "stock": 14,
        "sold": 1284,
        "featured": 1,
        "query": "over-ear headphones studio",
        "summary": "Closed-back headphones with a warm, unhurried low end.",
        "description": "Forty millimetre drivers in a machined aluminium frame, tuned for long "
        "listening rather than a quick demo. The pads are replaceable and the cable detaches, so "
        "the part that wears out first is the part you can change.",
        "specs": [["Driver", "40 mm dynamic"], ["Impedance", "32 ohm"], ["Battery", "38 h"], ["Weight", "268 g"]],
    },
    {
        "slug": "pebble-wireless-earbuds",
        "name": "Pebble Wireless Earbuds",
        "category": "audio",
        "price": 12900,
        "stock": 32,
        "sold": 2410,
        "featured": 1,
        "query": "wireless earbuds",
        "summary": "Small buds that stay put, with a case the size of a matchbox.",
        "description": "Six hours on a charge and three more rounds in the case. Touch controls are "
        "deliberately simple: one tap to pause, hold to switch to transparency. Nothing buried three "
        "menus deep.",
        "specs": [["Driver", "10 mm"], ["Battery", "6 h + 18 h"], ["Water", "IPX4"], ["Case", "USB-C"]],
    },
    {
        "slug": "monolith-bookshelf-speaker",
        "name": "Monolith Bookshelf Speaker",
        "category": "audio",
        "price": 18900,
        "stock": 9,
        "sold": 318,
        "featured": 0,
        "query": "bookshelf speaker wood",
        "summary": "One speaker for a desk or a shelf, with a grille you can see through.",
        "description": "A four-inch woofer and a silk dome tweeter in a compact cabinet that sits on a "
        "shelf without taking it over. Bluetooth, a 3.5 mm cable or USB-C, and a battery that lasts a day "
        "if you unplug it. It is one speaker, not a pair, and that is the point.",
        "specs": [["Woofer", "4 inch"], ["Tweeter", "1 inch silk dome"], ["Inputs", "BT 5.3, 3.5 mm, USB-C"], ["Battery", "12 h"]],
    },
    {
        "slug": "riff-portable-speaker",
        "name": "Riff Portable Speaker",
        "category": "audio",
        "price": 7900,
        "stock": 41,
        "sold": 1902,
        "featured": 0,
        "query": "portable bluetooth speaker",
        "summary": "A rugged speaker for the kitchen, the balcony and the beach.",
        "description": "IP67, eighteen hours at half volume, and a strap that goes round a bike frame. "
        "Two of them pair into a stereo set, which is the only feature worth knowing about.",
        "specs": [["Battery", "18 h"], ["Water", "IP67"], ["Pairing", "Stereo, two units"], ["Weight", "540 g"]],
    },
    {
        "slug": "studio-turntable",
        "name": "Studio Belt-Drive Turntable",
        "category": "audio",
        "price": 32900,
        "stock": 6,
        "sold": 147,
        "featured": 0,
        "query": "turntable record player",
        "summary": "Belt drive, a carbon tonearm and a pre-fitted cartridge.",
        "description": "Set the platter on the spindle, hang the belt, balance the arm and it plays. "
        "The built-in phono stage means it plugs straight into a speaker without a separate box.",
        "specs": [["Drive", "Belt"], ["Speeds", "33 / 45"], ["Cartridge", "MM, pre-fitted"], ["Output", "Phono / line"]],
    },
    {
        "slug": "desk-condenser-microphone",
        "name": "Desk Condenser Microphone",
        "category": "audio",
        "price": 11900,
        "stock": 17,
        "sold": 604,
        "featured": 0,
        "query": "condenser microphone studio",
        "summary": "Cardioid condenser on a weighted desk stand.",
        "description": "For calls, voice notes and the podcast you keep meaning to start. USB-C, no "
        "driver, and a mute button on the front that lights up so you can see it from across the desk.",
        "specs": [["Pattern", "Cardioid"], ["Sample rate", "96 kHz"], ["Connection", "USB-C"], ["Mount", "5/8 inch thread"]],
    },
    {
        "slug": "slate-mechanical-keyboard",
        "name": "Slate Mechanical Keyboard",
        "category": "workspace",
        "price": 15900,
        "stock": 21,
        "sold": 1522,
        "featured": 1,
        "query": "mechanical keyboard",
        "summary": "A 65% board with a heavy steel plate and quiet tactile switches.",
        "description": "Aluminium case, gasket mount, and switches that bottom out softly enough for a "
        "shared room. Hot-swap sockets mean the switches are a choice, not a commitment. Wired USB-C only, "
        "because a keyboard should not need charging.",
        "specs": [["Layout", "65%"], ["Switches", "Tactile, hot-swap"], ["Case", "Aluminium"], ["Cable", "USB-C braided"]],
    },
    {
        "slug": "glide-ergonomic-mouse",
        "name": "Glide Ergonomic Mouse",
        "category": "workspace",
        "price": 7900,
        "stock": 40,
        "sold": 2260,
        "featured": 0,
        "query": "computer mouse",
        "summary": "An upright mouse that keeps the wrist off the desk.",
        "description": "A 55 degree tilt, six buttons and a silent scroll wheel. The shape takes a day to "
        "get used to and then the flat mouse feels wrong. Charges over USB-C and works while charging.",
        "specs": [["Sensor", "4000 DPI"], ["Buttons", "6"], ["Battery", "70 h"], ["Connection", "2.4 GHz + USB-C"]],
    },
    {
        "slug": "arc-monitor-stand",
        "name": "Arc Monitor Stand",
        "category": "workspace",
        "price": 11900,
        "stock": 12,
        "sold": 389,
        "featured": 0,
        "query": "monitor stand wood desk",
        "summary": "Solid oak riser with room underneath for a keyboard.",
        "description": "Holds up to 20 kg and lifts the screen to eye level. The gap underneath is sized "
        "for a full keyboard and a notebook, which is the whole reason it exists.",
        "specs": [["Material", "Solid oak"], ["Width", "60 cm"], ["Load", "20 kg"], ["Finish", "Hardwax oil"]],
    },
    {
        "slug": "ledger-desk-mat",
        "name": "Ledger Desk Mat",
        "category": "workspace",
        "price": 4900,
        "stock": 55,
        "sold": 3120,
        "featured": 0,
        "query": "desk mat leather",
        "summary": "Full-grain leather that takes the wear and looks better for it.",
        "description": "Ninety by forty centimetres, vegetable tanned, with a cork backing that stops it "
        "sliding. The first scratch is annoying and the fortieth is the point.",
        "specs": [["Size", "90 x 40 cm"], ["Material", "Full-grain leather"], ["Backing", "Cork"], ["Thickness", "2 mm"]],
    },
    {
        "slug": "column-laptop-riser",
        "name": "Column Laptop Riser",
        "category": "workspace",
        "price": 6900,
        "stock": 28,
        "sold": 861,
        "featured": 0,
        "query": "laptop stand aluminium",
        "summary": "Lifts a laptop to eye level without a second desk.",
        "description": "Folds flat enough for a bag, holds a 16-inch machine without wobble, and the "
        "silicone pads keep the anodised finish intact. Five positions, adjusted with one hand.",
        "specs": [["Material", "Anodised aluminium"], ["Fits", "11-17 inch"], ["Positions", "5"], ["Weight", "620 g"]],
    },
    {
        "slug": "wire-desk-organiser",
        "name": "Wire Desk Organiser",
        "category": "workspace",
        "price": 3900,
        "stock": 64,
        "sold": 1470,
        "featured": 0,
        "query": "desk organizer stationery",
        "summary": "Powder-coated steel that holds pens, cards and a phone.",
        "description": "Two compartments, a slot that takes a phone at a readable angle, and a felt base "
        "so it does not scrape the desk. Heavy enough to stay where you put it.",
        "specs": [["Material", "Powder-coated steel"], ["Size", "22 x 12 cm"], ["Base", "Felt"], ["Colours", "Ink, sand"]],
    },
    {
        "slug": "lumen-desk-lamp",
        "name": "Lumen Desk Lamp",
        "category": "lighting",
        "price": 9900,
        "stock": 26,
        "sold": 1985,
        "featured": 1,
        "query": "desk lamp",
        "summary": "Warm light on a weighted base, dimmable to a candle.",
        "description": "2700 K to 4000 K, stepless dimming, and a shade that cuts the glare where it matters. "
        "The arm stays where you put it because the joints are metal, not friction plastic.",
        "specs": [["Colour", "2700-4000 K"], ["Output", "520 lm"], ["Height", "46 cm"], ["Control", "Touch dial"]],
    },
    {
        "slug": "halo-pendant-light",
        "name": "Halo Pendant Light",
        "category": "lighting",
        "price": 13900,
        "stock": 7,
        "sold": 233,
        "featured": 0,
        "query": "pendant lamp ceiling",
        "summary": "A ring of even light for a dining table.",
        "description": "Powder-coated steel ring with a diffused underside, so you see the light and not the "
        "diodes. Comes with two metres of braided cable and a ceiling plate.",
        "specs": [["Diameter", "45 cm"], ["Colour", "2700 K"], ["Cable", "2 m"], ["Fitting", "Ceiling plate"]],
    },
    {
        "slug": "ember-table-lamp",
        "name": "Ember Table Lamp",
        "category": "lighting",
        "price": 8900,
        "stock": 0,
        "sold": 764,
        "featured": 0,
        "query": "table lamp bedside",
        "summary": "A small lamp for a bedside table, with a linen shade.",
        "description": "Warm, dimmable, and small enough not to take the whole table. The switch is on the "
        "cord where you can reach it from bed without opening your eyes.",
        "specs": [["Height", "32 cm"], ["Shade", "Linen"], ["Bulb", "E14, included"], ["Switch", "Inline dimmer"]],
    },
    {
        "slug": "beam-floor-lamp",
        "name": "Beam Floor Lamp",
        "category": "lighting",
        "price": 16900,
        "stock": 5,
        "sold": 192,
        "featured": 0,
        "query": "floor lamp living room",
        "summary": "Light aimed at the ceiling, which is where a room wants it.",
        "description": "An uplighter with a marble base and a foot dimmer. It does not light the page you are "
        "reading; it lights the wall behind it, which is the difference between a lamp and a room.",
        "specs": [["Height", "150 cm"], ["Base", "Marble"], ["Output", "1800 lm"], ["Dimmer", "Foot switch"]],
    },
    {
        "slug": "drift-lounge-chair",
        "name": "Drift Lounge Chair",
        "category": "home",
        "price": 44900,
        "stock": 4,
        "sold": 96,
        "featured": 1,
        "query": "lounge chair",
        "summary": "Low, wide and built to be sat in for an hour.",
        "description": "Solid ash frame with a canvas sling that gives a little. Flat-packs into two pieces "
        "and goes together with four bolts and one hex key, which is included and stays with the chair.",
        "specs": [["Frame", "Solid ash"], ["Cover", "Cotton canvas"], ["Seat height", "38 cm"], ["Assembly", "4 bolts"]],
    },
    {
        "slug": "terra-mug-set",
        "name": "Terra Mug Set",
        "category": "home",
        "price": 3900,
        "stock": 58,
        "sold": 4310,
        "featured": 0,
        "query": "ceramic coffee mug",
        "summary": "Two stoneware mugs, glazed inside and raw outside.",
        "description": "Thrown in small batches, so the two mugs are close but never identical. Thick walls "
        "hold heat, the handle fits two fingers and a thumb. Dishwasher safe.",
        "specs": [["Material", "Stoneware"], ["Volume", "320 ml"], ["Pieces", "2"], ["Care", "Dishwasher safe"]],
    },
    {
        "slug": "kiln-ceramic-vase",
        "name": "Kiln Ceramic Vase",
        "category": "home",
        "price": 5900,
        "stock": 23,
        "sold": 517,
        "featured": 0,
        "query": "ceramic vase",
        "summary": "Two heights of heavy stoneware, for one branch or none at all.",
        "description": "Wheel-thrown stoneware with a matte glaze and a narrow neck that holds a single stem "
        "upright. Comes as a pair, tall and short. Heavy enough that a cat cannot knock it over, which was "
        "the design brief.",
        "specs": [["Material", "Stoneware"], ["Heights", "24 cm and 16 cm"], ["Finish", "Matte glaze"], ["Watertight", "Yes"]],
    },
    {
        "slug": "fold-throw-blanket",
        "name": "Fold Throw Blanket",
        "category": "home",
        "price": 6900,
        "stock": 34,
        "sold": 892,
        "featured": 0,
        "query": "wool blanket folded",
        "summary": "Lambswool, woven in a mill that has been at it since 1868.",
        "description": "Warm without weight, and it gets softer every wash for the first year. The fringe is "
        "knotted by hand, so it does not unravel in the machine on a cold wash.",
        "specs": [["Material", "Lambswool"], ["Size", "130 x 180 cm"], ["Weight", "900 g"], ["Care", "Wool cycle, 30 C"]],
    },
    {
        "slug": "grid-wall-clock",
        "name": "Grid Wall Clock",
        "category": "home",
        "price": 7900,
        "stock": 19,
        "sold": 431,
        "featured": 0,
        "query": "wall clock",
        "summary": "A silent sweep movement in a steel case.",
        "description": "No tick. If you work in the room the clock is in, that is the only specification "
        "that matters. Runs a year on one AA cell.",
        "specs": [["Diameter", "30 cm"], ["Movement", "Silent sweep"], ["Case", "Powder-coated steel"], ["Battery", "1 x AA"]],
    },
    {
        "slug": "field-canvas-backpack",
        "name": "Field Canvas Backpack",
        "category": "everyday",
        "price": 12900,
        "stock": 18,
        "sold": 1731,
        "featured": 0,
        "query": "canvas backpack",
        "summary": "Waxed canvas, a padded sleeve and no logos.",
        "description": "Twenty litres, a laptop sleeve that fits a 16-inch machine, and two side pockets "
        "that actually take a bottle. The waxed canvas softens and darkens with use, which is either the "
        "point or a problem depending on your taste.",
        "specs": [["Volume", "20 L"], ["Laptop", "Up to 16 inch"], ["Material", "Waxed canvas"], ["Straps", "Padded, adjustable"]],
    },
    {
        "slug": "meridian-steel-watch",
        "name": "Meridian Steel Watch",
        "category": "everyday",
        "price": 21900,
        "stock": 11,
        "sold": 452,
        "featured": 0,
        "query": "wristwatch steel",
        "summary": "A quiet field watch with a sapphire crystal.",
        "description": "38 mm brushed steel case, a domed sapphire crystal and a movement you can see "
        "through the back. The strap is quick-release, so changing it takes five seconds and no tools.",
        "specs": [["Case", "38 mm steel"], ["Crystal", "Sapphire"], ["Movement", "Automatic"], ["Water", "100 m"]],
    },
    {
        "slug": "pocket-notebook-set",
        "name": "Pocket Notebook Set",
        "category": "everyday",
        "price": 2900,
        "stock": 96,
        "sold": 6210,
        "featured": 0,
        "query": "notebooks stacked",
        "summary": "Three stitched notebooks that fit a jacket pocket.",
        "description": "Ninety gram paper that takes fountain ink without bleeding, stitched rather than "
        "stapled so they open flat, and a cover board thick enough to write on standing up.",
        "specs": [["Size", "A6"], ["Pages", "48 each"], ["Paper", "90 gsm"], ["Pack", "3"]],
    },
    {
        "slug": "ridge-leather-wallet",
        "name": "Ridge Leather Wallet",
        "category": "everyday",
        "price": 5900,
        "stock": 47,
        "sold": 2044,
        "featured": 0,
        "query": "leather wallet",
        "summary": "Six cards, folded notes, no coin pocket.",
        "description": "Two panels of vegetable-tanned leather and an elastic band that keeps it shut when "
        "it is full. It starts stiff and ends up shaped like the pocket it lives in.",
        "specs": [["Cards", "6"], ["Material", "Vegetable-tanned leather"], ["Size", "10 x 7 cm"], ["Made", "Portugal"]],
    },
]

# author, rating, days ago, title, body
REVIEWS = {
    "halo-over-ear-headphones": [
        ("Nour El Sayed", 2, 4, "Great sound, painful after two hours", "The sound is genuinely good but the clamp is too tight for me. Two hours in I had a headache and had to take them off. Support was quick when I asked to return them, but I wanted them to work."),
        ("Mostafa Adel", 5, 6, "Wore them for a whole flight", "Four hours in and I forgot they were on. The clamp is gentle, which is the thing every other pair gets wrong."),
        ("Hannah Reid", 4, 19, "Good, slightly heavy", "Sound is exactly what the description promises. They are heavier than my old pair after a long day, but I would buy them again."),
        ("Youssef Kamal", 5, 41, "Pads actually replaceable", "Ordered a spare set of pads with them and swapped them in a minute. That alone is worth the price."),
    ],
    "pebble-wireless-earbuds": [
        ("Dina Samir", 5, 3, "They stay in when I run", "Small ears, and these are the first buds that do not fall out at the traffic light."),
        ("Karim Nabil", 4, 12, "Case is tiny, sound is fine", "Not audiophile buds, but the case disappears in a pocket and the controls make sense."),
        ("Alina Petrova", 3, 28, "Fine for calls, average for music", "Calls are clear. Music is a bit flat compared to the Halos, which is expected at this price."),
    ],
    "monolith-bookshelf-speaker": [
        ("Omar Farouk", 5, 9, "Looks like furniture", "Walnut veneer is real and it sounds bigger than it is. One speaker was the right call for my desk."),
        ("Peter Lindqvist", 4, 33, "Needs a bit of space behind it", "Great once I moved it 15 cm off the wall. Before that the low end was muddy."),
    ],
    "riff-portable-speaker": [
        ("Sara Hegazy", 5, 4, "Took it to the beach", "Sand, salt water, dropped once. Still fine. Battery lasted the whole day."),
        ("Mahmoud Tarek", 4, 22, "Loud enough for a small room", "Pairs with a second one properly, not the fake stereo some of these do."),
        ("Nourhan Ali", 5, 51, "Bought a second one", "Two of them on a balcony is a genuinely good setup for the money."),
    ],
    "studio-turntable": [
        ("Ehab Mansour", 5, 15, "Set up in ten minutes", "Belt on, platter on, arm balanced. The built-in phono stage saved me buying another box."),
        ("Clara Nunes", 4, 37, "Good, lid feels light", "Plays well and looks good. The dust lid is thinner than I expected but it does the job."),
    ],
    "desk-condenser-microphone": [
        ("Rania Fouad", 5, 8, "Mute button is the feature", "I teach online all day and being able to see whether I am muted from across the room is worth it."),
        ("Tomas Berg", 4, 26, "Clean, slightly sensitive", "Picks up the keyboard if it is close. Put it on a boom and it is perfect."),
    ],
    "slate-mechanical-keyboard": [
        ("Ahmed Sherif", 5, 2, "Quiet enough for an office", "Tactile but not clicky. My colleague two desks away cannot hear it."),
        ("Mariam Youssef", 4, 17, "Heavy, in a good way", "It does not slide around. Took a day to get used to the 65% layout."),
        ("Daniel Osei", 5, 44, "Swapped the switches in an evening", "Hot-swap sockets are real, not a marketing line. Went from tactile to linear in twenty minutes."),
    ],
    "glide-ergonomic-mouse": [
        ("Hala Mostafa", 5, 5, "Wrist pain gone in a week", "I was sceptical about the upright shape. A week in, the ache at the end of the day is gone."),
        ("Ivan Petrov", 4, 21, "Takes getting used to", "Awkward for the first two days, then it clicks. Side buttons are well placed."),
        ("Salma Adel", 5, 60, "Bought a second for the office", "One at home, one at work. The silent scroll is a small thing that I now notice on other mice."),
    ],
    "arc-monitor-stand": [
        ("Tarek Zaki", 5, 11, "Oak is solid", "No wobble with a 27 inch monitor on it, and there is room for the keyboard underneath."),
        ("Grace Whitfield", 4, 30, "Slightly taller than expected", "Perfect for a monitor, a bit high for a laptop. Measure before you order."),
    ],
    "ledger-desk-mat": [
        ("Basma Ibrahim", 5, 7, "Smells like a leather shop", "In a good way. Two months in it has a nice patina and no edge lift."),
        ("Marc Dubois", 4, 25, "Big enough for keyboard and mouse", "Exactly the size advertised. The cork backing keeps it planted."),
        ("Yara Hesham", 5, 48, "Bought three", "One for home, two for the team. Everyone likes them."),
    ],
    "column-laptop-riser": [
        ("Fady Naguib", 4, 13, "Solid, folds flat", "Fits in the laptop sleeve of my backpack. Slight flex with a heavy 16 inch machine."),
        ("Lena Fischer", 5, 29, "Neck pain gone", "Cheapest ergonomic fix I have made. Five positions is more than enough."),
    ],
    "wire-desk-organiser": [
        ("Hassan Alaa", 4, 16, "Does what it says", "Holds pens, cards and my phone at an angle I can read. Felt base is a nice detail."),
        ("Rita Mansour", 5, 34, "Heavy enough to stay put", "Steel, not plastic. Looks like it costs more than it does."),
    ],
    "lumen-desk-lamp": [
        ("Nada Ashraf", 5, 1, "The dimming is smooth", "From full brightness to almost nothing without steps. Warm at the low end, which is what I wanted."),
        ("Omar Hassan", 4, 18, "Good light, short cable", "The cable is 1.5 m which was tight for my desk. Light quality is excellent."),
        ("Sofia Almeida", 5, 39, "Bought a second", "One for the desk, one for the bedside. The touch dial is better than a button."),
    ],
    "halo-pendant-light": [
        ("Mona Wagih", 5, 10, "Dining table finally lit properly", "Even light, no glare when you look up. The diffuser does what it promises."),
        ("Alex Turner", 4, 27, "Needs a dimmer switch", "Bright for a small room at full power. Put it on a dimmer and it is perfect."),
    ],
    "ember-table-lamp": [
        ("Heba Ramadan", 5, 20, "Small and warm", "Fits on a narrow bedside table and the inline dimmer is reachable from bed."),
        ("James Okoro", 4, 45, "Nice shade, plastic base", "Looks good, but the base is lighter than it looks in the photos."),
    ],
    "beam-floor-lamp": [
        ("Sherif Amin", 5, 14, "Lights the room, not the page", "Exactly what the description says. The marble base is genuinely heavy."),
        ("Ines Costa", 4, 36, "Great, needs a big room", "In a small flat it is a lot of light bouncing off the ceiling. Still keeping it."),
    ],
    "drift-lounge-chair": [
        ("Amr Selim", 5, 24, "Assembled in ten minutes", "Four bolts, one hex key, done. The canvas has a bit of give which makes it comfortable for long reads."),
        ("Emma Larsen", 5, 52, "Worth the delivery wait", "Took two weeks to arrive and I would wait again. The ash frame is properly finished."),
    ],
    "terra-mug-set": [
        ("Aya Khalil", 5, 2, "Thick walls hold heat", "Coffee stays warm for twenty minutes longer than my old mugs. Slightly different shapes, which I like."),
        ("Colin Marsh", 4, 23, "Heavy, in a good way", "Not for a delicate cup of tea, but perfect for coffee. Dishwasher has not dulled them."),
        ("Rana Sultan", 5, 40, "Bought four sets as gifts", "Everyone asked where they were from."),
    ],
    "kiln-ceramic-vase": [
        ("Mariam Habib", 5, 12, "Cat proof", "Knocked twice, still standing. The matte glaze is nicer in person than on screen."),
        ("Lucas Meyer", 4, 31, "Narrow neck", "Holds one branch beautifully, a whole bunch not so much. Fine by me."),
    ],
    "fold-throw-blanket": [
        ("Yasmin Fouad", 5, 9, "Soft after two washes", "Wool, not itchy. Sheds a little at first, then settles."),
        ("Robert Hale", 4, 42, "Warm, light", "Warmer than it looks for the weight. Fringe is holding up well."),
    ],
    "grid-wall-clock": [
        ("Dalia Fahmy", 5, 6, "Actually silent", "I work under it and hear nothing. That is the whole review."),
        ("Niels Andersen", 4, 32, "Simple and readable", "Good size, clear numbers. The steel case is a bit plain but that is the design."),
    ],
    "field-canvas-backpack": [
        ("Kareem Sobhy", 5, 3, "Wax wears in nicely", "Three months of daily use and it has darkened where it rubs. Looks better than new."),
        ("Fatima Zahra", 4, 19, "Laptop sleeve is right", "16 inch machine fits with room. The side pockets take a 750 ml bottle."),
        ("Tom Whitaker", 5, 47, "No logo, finally", "Bought it because there is nothing written on it. Held up through a wet week in December."),
    ],
    "meridian-steel-watch": [
        ("Ziad Rashed", 5, 8, "Wears smaller than 38 mm", "Perfect on a 17 cm wrist. The strap change takes seconds, as advertised."),
        ("Anna Kowalski", 4, 25, "Accurate, quiet", "Two months in and it is within a few seconds a day. The crystal has no scratches yet."),
    ],
    "pocket-notebook-set": [
        ("Hussein Adel", 5, 4, "Paper takes fountain ink", "No feathering, no bleed through. Stitched binding opens flat, which is rare at this price."),
        ("Layla Mansour", 5, 21, "Third order", "I go through one every six weeks. The cover survives a jacket pocket."),
        ("Ben Carter", 4, 35, "Small, which is the point", "If you want A5 these are not it. For a jacket pocket they are exactly right."),
    ],
    "ridge-leather-wallet": [
        ("Mohamed Ayman", 5, 11, "Six cards, no bulk", "Replaced a bifold that was twice the thickness. Leather has started to darken."),
        ("Sarah Klein", 4, 38, "Stiff at first", "Took a fortnight to give. The elastic is doing its job so far."),
    ],
}

# name, email, days since joining
CUSTOMERS = [
    ("Layla Hassan", "layla.hassan@example.com", 63),
    ("Omar Farouk", "omar.farouk@example.com", 58),
    ("Mariam Youssef", "mariam.youssef@example.com", 54),
    ("Daniel Osei", "daniel.osei@example.com", 49),
    ("Hannah Reid", "hannah.reid@example.com", 44),
    ("Karim Nabil", "karim.nabil@example.com", 40),
    ("Sofia Almeida", "sofia.almeida@example.com", 36),
    ("Tarek Zaki", "tarek.zaki@example.com", 31),
    ("Emma Larsen", "emma.larsen@example.com", 27),
    ("Mostafa Adel", "mostafa.adel@example.com", 23),
    ("Clara Nunes", "clara.nunes@example.com", 18),
    ("Ahmed Sherif", "ahmed.sherif@example.com", 14),
    ("Lena Fischer", "lena.fischer@example.com", 9),
    ("Yara Hesham", "yara.hesham@example.com", 5),
]

# customer email, days ago, status, city, country, [(slug, quantity)]
ORDERS = [
    ("hannah.reid@example.com", 41, "shipped", "Manchester", "United Kingdom", [("halo-over-ear-headphones", 1), ("ledger-desk-mat", 1)]),
    ("omar.farouk@example.com", 38, "shipped", "Alexandria", "Egypt", [("monolith-bookshelf-speaker", 1)]),
    ("layla.hassan@example.com", 35, "shipped", "Cairo", "Egypt", [("terra-mug-set", 2), ("pocket-notebook-set", 1)]),
    ("daniel.osei@example.com", 33, "cancelled", "Accra", "Ghana", [("studio-turntable", 1)]),
    ("mariam.youssef@example.com", 30, "shipped", "Giza", "Egypt", [("slate-mechanical-keyboard", 1)]),
    ("karim.nabil@example.com", 27, "shipped", "Cairo", "Egypt", [("pebble-wireless-earbuds", 1)]),
    ("sofia.almeida@example.com", 25, "shipped", "Lisbon", "Portugal", [("lumen-desk-lamp", 1), ("wire-desk-organiser", 1)]),
    ("tarek.zaki@example.com", 21, "shipped", "Dubai", "United Arab Emirates", [("arc-monitor-stand", 1), ("column-laptop-riser", 1)]),
    ("emma.larsen@example.com", 18, "shipped", "Copenhagen", "Denmark", [("drift-lounge-chair", 1)]),
    ("mostafa.adel@example.com", 15, "shipped", "Mansoura", "Egypt", [("halo-over-ear-headphones", 1)]),
    ("clara.nunes@example.com", 12, "paid", "Porto", "Portugal", [("fold-throw-blanket", 1), ("kiln-ceramic-vase", 1)]),
    ("ahmed.sherif@example.com", 9, "paid", "Cairo", "Egypt", [("slate-mechanical-keyboard", 1), ("glide-ergonomic-mouse", 1)]),
    ("lena.fischer@example.com", 6, "shipped", "Berlin", "Germany", [("field-canvas-backpack", 1)]),
    ("yara.hesham@example.com", 4, "paid", "Cairo", "Egypt", [("terra-mug-set", 1), ("grid-wall-clock", 1)]),
    ("layla.hassan@example.com", 2, "cancelled", "Cairo", "Egypt", [("meridian-steel-watch", 1)]),
    ("karim.nabil@example.com", 1, "paid", "Cairo", "Egypt", [("riff-portable-speaker", 1), ("pocket-notebook-set", 2)]),
]


# name, email, days ago, subject, message
MESSAGES = [
    ("Yara Hesham", "yara.hesham@example.com", 6, "Delivery to Alexandria",
     "I ordered the Terra mug set on Sunday. Can you deliver to Alexandria instead of the Cairo address on the order?"),
    ("Clara Nunes", "clara.nunes@example.com", 3, "Blanket care",
     "The label says wool cycle at 30. Do you recommend air drying flat? I do not want to ruin it on the first wash."),
    ("Ahmed Sherif", "ahmed.sherif@example.com", 1, "Keyboard switch question",
     "Are the switches on the Slate hot-swappable with any 3-pin switch, or only the ones you sell?"),
]
