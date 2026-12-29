"""Check the card texts in info/ against plans/20261229033849_card-info.md.

python tools/check_info.py
python tools/check_info.py path/to/another/info
"""
import json
import re
import sys
from pathlib import Path

from check_cards import CARDS, title

DECKS = ("rider-waite-smith", "tarot-de-marseille", "visconti-sforza", "sola-busca")
NAMES = [title(card) for card in CARDS if card != "card-back"]
TRUMPS = set(NAMES[:22])
SUITS = {"Wands", "Cups", "Swords", "Pentacles"}
RANKS = {"Page", "Knight", "Queen", "King"}
READING = {"Person", "Love", "Work"}
SIGNS = set("""Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces Sun Moon Mercury Venus Mars
Jupiter Saturn Fire Water Air Earth""".split())
WORDS = {"history": (15, 95), "meaning": (45, 75), "turned": (30, 55), "here": (10, 45), "advice": (3, 12)}

PAGE = (Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf-8")


def load(path):
    """The JSON that is given to INFO in a file."""
    return json.loads(re.split(r"^INFO\S* = ", path.read_text(encoding="utf-8"), maxsplit=1, flags=re.M)[1].strip().rstrip(";"))


def texts(value):
    """Every text inside a value, except links and names of sources."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            if key != "sources":
                yield from texts(item)


def repeated(alias, name, *keywords):
    """Aliases that are empty, stand there twice, or find nothing that the name and the keywords do not find already."""
    seen = {name.lower(), *(word.strip().lower() for text in keywords for word in text.split(","))}
    for word in alias.split(","):
        word = word.strip().lower()
        if not word or word in seen:
            yield f"'{word}' is empty or repeated"
        seen.add(word)


def check(folder):
    """All problems, and for each file the names of the cards that have a text."""
    bad, have = [], {}
    files = {}
    for name in ("meanings", *DECKS):
        try:
            files[name] = load(folder / f"{name}.js")
        except (OSError, IndexError, ValueError) as error:
            bad.append(f"{name}.js: cannot be read: {error}")
    shared = files.get("meanings", {})
    listed = shared.get("sources", {})
    used = set()

    for key, source in listed.items():
        if not (isinstance(source, list) and len(source) == 2 and source[1].startswith("https://")):
            bad.append(f"meanings.js: source {key} needs a short name and an https link")
    if set(shared.get("suits", {})) != SUITS:
        bad.append(f"meanings.js: suits needs {', '.join(sorted(SUITS))}")
    for suit, text in shared.get("suits", {}).items():
        if not 30 <= len(text.split()) <= 60:
            bad.append(f"meanings.js: the text about {suit} has {len(text.split())} words, not 30 to 60")
    if set(shared.get("ranks", {})) != RANKS:
        bad.append(f"meanings.js: ranks needs {', '.join(sorted(RANKS))}")

    if set(shared.get("alias", {})) != SUITS | RANKS:
        bad.append("meanings.js: alias needs the four suits and the four ranks")
    for name, words in shared.get("alias", {}).items():
        bad += [f"meanings.js: alias of {name}: {word}" for word in repeated(words, name)]

    if set(shared.get("numbers", {})) != {str(n) for n in range(11)}:
        bad.append("meanings.js: numbers needs 0 to 10")

    for name, data in files.items():
        need = {"upright", "reversed", "alias", "signs", "advice", "history", "meaning", "reading", "turned"} if name == "meanings" else set()
        known = need | {"sources"} if need else {"here", "history", "picture", "sources"}
        if name != "meanings" and not data.get("back"):
            bad.append(f"{name}.js: the line about the back is missing")
        have[name] = set(data.get("cards", {}))
        missing = [card for card in NAMES if card not in have[name]]
        if missing:
            bad.append(f"{name}.js: {len(missing)} cards have no text, the first is {missing[0]}")
        for card, info in data.get("cards", {}).items():
            if name != "meanings":
                need = {"picture", "history" if name == "sola-busca" and card in TRUMPS else "here"}
            where = f"{name}.js, {card}"
            if card not in NAMES:
                bad.append(f"{where}: no such card")
            for part in sorted(need - set(info)):
                bad.append(f"{where}: {part} is missing")
            for part in sorted(set(info) - known):
                bad.append(f"{where}: unknown part {part}")
            if name != "meanings" and "history" in info and (name != "sola-busca" or card not in TRUMPS):
                bad.append(f"{where}: only the Sola Busca trumps have a history of their own")
            for part, (low, high) in WORDS.items():
                if part in info and not low <= len(info[part].split()) <= high:
                    bad.append(f"{where}: {part} has {len(info[part].split())} words, not {low} to {high}")
            for part in ("upright", "reversed"):
                if part in info and not 3 <= len(info[part].split(",")) <= 5:
                    bad.append(f"{where}: {part} needs 3 to 5 keywords")
            if "alias" in info:
                bad += [f"{where}: alias {word}" for word in repeated(info["alias"], card, info.get("upright", ""), info.get("reversed", ""))]
                if not 3 <= len(info["alias"].split(",")) <= 9:
                    bad.append(f"{where}: alias needs 3 to 9 words")
            if "reading" in info and set(info["reading"]) != READING:
                bad.append(f"{where}: reading needs {', '.join(sorted(READING))}")
            for part, text in (info.get("reading", {}) | info.get("picture", {})).items():
                if len(text.split()) > 15:
                    bad.append(f"{where}: {part} has more than 15 words")
            if "picture" in info and not 2 <= len(info["picture"]) <= 5:
                bad.append(f"{where}: picture needs 2 to 5 things")
            for sign in info.get("signs", []):
                if sign not in SIGNS:
                    bad.append(f"{where}: unknown sign {sign}")
                elif not re.search(rf"^  {sign}: '", PAGE, re.M):
                    bad.append(f"{where}: {sign} is not drawn in index.html yet")
            if not info.get("sources"):
                bad.append(f"{where}: no source")
            for source in info.get("sources", []):
                used.add(source)
                if source not in listed:
                    bad.append(f"{where}: source {source} is not listed in meanings.js")
        # The font inside index.html has only plain letters. Straight quotes look wrong in it, except as an apostrophe.
        for text in texts(data):
            odd = set(re.findall(r'[^ -~]|"|(?<!\w)\'', text))
            if odd:
                bad.append(f"{name}.js: {' '.join(sorted(odd))} does not work in the page font: {text[:50]}")
            if re.search(r"  |^ | $|<|>", text):
                bad.append(f"{name}.js: extra space or a tag: {text[:50]}")
    bad += [f"meanings.js: source {key} is not used" for key in sorted(set(listed) - used)]
    return bad, have


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "info"
    bad, have = check(folder)
    for line in bad:
        print("PROBLEM ", line)
    for name, cards in have.items():
        print(f"{name}.js: {len(cards & set(NAMES))} of 78 cards")
    print(f"{len(bad)} problems" if bad else "no problems")
    sys.exit(bool(bad))
