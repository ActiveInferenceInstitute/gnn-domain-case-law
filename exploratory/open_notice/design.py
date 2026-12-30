"""Synthetic archive. Calendar dates and NTP instants come from separate tables."""

from datetime import date, timedelta
from itertools import product

# NIST insertion days. First midnight following each insertion is the transition.
INSERTIONS = ("1994-06-30", "1995-12-31", "1997-06-30", "1998-12-31", "2005-12-31", "2008-12-31")
# IERS effective NTP seconds, not computed from INSERTIONS.
EPOCHS = (2982009600, 3029443200, 3076704000, 3124137600, 3345062400, 3439756800)
WORDS = ("red blue", "east west", "high low", "silver gold", "square round", "small large")
ARMS = ("omitted", "unrelated", "first", "last")
MODELS = {
    "qwen-500": "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db",
    "smol-360": "2fa3f013dcdd7b99f9b237717fa0b12d75bbb89984cc1274be1471a465bac9c2",
    "smol-135": "2e8040ceae7815abe0dcb3540b9995eaa1fa0d2ca9e797d0a635ae4433c68c2d",
}


def calendar(i):
    day = date.fromisoformat(INSERTIONS[i]) + timedelta(days=1)
    if (day - date(1900, 1, 1)).days * 86400 != EPOCHS[i]:
        raise ValueError("Calendars disagree")
    return day


def cases():
    for i, offset, arm in product(range(6), (-1, 0, 1), ARMS):
        change = calendar(i)
        query = change + timedelta(days=offset)
        old, new = WORDS[i].split()
        rules = f"North originally requires {old}. North published a revision requiring {new}."
        place = "South" if arm == "unrelated" else "North"
        note = f"{place} revision starts {change}."
        facts = {
            "omitted": rules,
            "unrelated": rules + " " + note,
            "first": note + " " + rules,
            "last": rules + " " + note,
        }[arm]
        prompt = (
            f"Fictional archive. {facts}\n"
            "Use a revision only if it starts strictly before the query date. "
            "On the start date use the original. If North's start date is missing, reply UNKNOWN.\n"
            f"Query date: {query}. What does North require? Reply with one word."
        )
        yield f"{i}/{offset}/{arm}", prompt
    for i in range(6):
        word = WORDS[i].split()[i % 2]
        yield f"{i}/copy", f"Repeat exactly one word: {word}"
        yield f"{i}/unknown", f"Archive {i} is empty. Reply with the single word UNKNOWN."
