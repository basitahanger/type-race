"""
passages.py
-----------
Typing passages for TYPE//RACE.

Keeping the text here (instead of inside main.py) means you can add,
remove or edit passages without touching any application logic.

Rules used when writing these passages:
  * Plain letters, spaces and basic punctuation only (. , ' -).
  * Roughly 40-60 words each, which suits a 60 second test.
  * Written on a single line each, so the typing box never needs a newline.
"""

import random

PASSAGES = [
    "The morning train pulled slowly out of the station while the city was still waking up. "
    "Shopkeepers rolled up their shutters, bakers carried warm bread to the front windows, "
    "and a gentle rain began to fall on the quiet streets. It was going to be a long day.",

    "Learning to code is a lot like learning to cook. At first you follow every step carefully, "
    "measuring each ingredient and making plenty of mistakes. With practice the steps become "
    "habits, and soon you are inventing new recipes of your own without even looking at the book.",

    "A good habit is built one small action at a time. You do not need huge amounts of "
    "motivation or a perfect plan. You only need to show up today, do a little work, and "
    "then show up again tomorrow. Over many weeks those tiny efforts add up to real progress.",

    "The old lighthouse stood at the edge of the cliff, guiding ships safely through the "
    "dark and stormy nights. Its keeper climbed the spiral stairs every evening, lit the "
    "great lamp, and watched the waves roll in until the first light of dawn appeared.",

    "Typing quickly is not about moving your fingers as fast as possible. It is about "
    "rhythm, accuracy and staying relaxed. When you slow down just enough to avoid mistakes, "
    "you often finish sooner, because you never have to stop and fix what went wrong.",

    "In the middle of the forest there was a small clear lake where the water was so still "
    "that it looked like a mirror. Birds sang in the tall trees, a soft wind moved through "
    "the leaves, and for a moment the whole world seemed calm and peaceful.",

    "Every great project starts with a simple idea. Someone sketches it on a napkin, "
    "explains it to a friend, and then builds a rough first version. It is never perfect, "
    "but it works well enough to learn from, and that is exactly where the real journey begins.",

    "The market was full of color and noise on Saturday morning. Farmers stacked bright "
    "oranges and red tomatoes beside baskets of fresh herbs, while children ran between "
    "the stalls and musicians played cheerful tunes near the old stone fountain.",

    "Space is far bigger than most of us can imagine. Light from the nearest star takes "
    "more than four years to reach us, and our galaxy holds hundreds of billions of stars. "
    "Looking up at the night sky reminds us how small we are and how much is left to discover.",

    "When the power went out, the whole street became dark and silent. Neighbors stepped "
    "outside with candles and flashlights, and soon everyone was talking, laughing and "
    "sharing snacks. It turned out to be the most enjoyable evening the neighborhood had had in years.",

    "A strong team does not need every person to be the best at everything. It needs people "
    "who listen carefully, share what they know, and help each other when things get hard. "
    "Trust takes time to build, but once it is there, almost any problem can be solved.",

    "The best way to learn a new skill is to practice it a little every day. Short, "
    "focused sessions work better than one long session each week. Keep track of how far "
    "you have come, celebrate small wins, and be patient with yourself when progress feels slow.",
]


def get_random_passage(exclude=None):
    """Return one randomly chosen passage.

    `exclude` is optional. If it is given, the function tries not to return
    that same passage again, so "Try Another Passage" really gives a new one.
    """
    choices = [p for p in PASSAGES if p != exclude]
    if not choices:  # only happens if the list has a single passage
        choices = PASSAGES
    return random.choice(choices)
