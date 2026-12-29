"""Check the cards of a deck against the file specification in the README.

python tools/check_cards.py sola-busca
"""
import gzip
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
TRUMPS = """the-fool the-magician the-high-priestess the-empress the-emperor the-hierophant the-lovers the-chariot
strength the-hermit wheel-of-fortune justice the-hanged-man death temperance the-devil the-tower the-star the-moon
the-sun judgement the-world""".split()
RANKS = "ace two three four five six seven eight nine ten page knight queen king".split()
CARDS = TRUMPS + [f"{rank}-of-{suit}" for suit in ("wands", "cups", "swords", "pentacles") for rank in RANKS] + ["card-back"]
NOT_PURE_VECTOR = {"image", "filter", "script", "style", "foreignObject", "text", "a"}
SVG = "{http://www.w3.org/2000/svg}"
CORNERS = {("700", "1200", "28"), ("1400", "2400", "56")}   # the second one stands in a group at half size
MAX_CARD, MAX_DECK = 700 * 1024, 25_000_000


def title(card):
    return " ".join(word if word == "of" else word.capitalize() for word in card.split("-"))


def problems(card, data):
    """Everything that is wrong with one card, as short texts."""
    text = data.decode("utf-8")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as error:
        return [f"cannot be read: {error}"]
    found = []
    if root.get("viewBox") != "0 0 700 1200" or root.get("width") or root.get("height"):
        found.append("canvas")
    if not len(root) or not root[0].tag.endswith("title") or root[0].text != title(card):
        found.append("title")
    if not CORNERS & {(rect.get("width"), rect.get("height"), rect.get("rx")) for rect in root.iter(SVG + "rect")}:
        found.append("rounded corners")
    if "\r" in text:
        found.append("line ends")
    if len(data) > MAX_CARD:
        found.append(f"{len(data) / 1024:.0f} KB")
    for element in root.iter():
        name = element.tag.split("}")[-1]
        if name in NOT_PURE_VECTOR:
            found.append(f"<{name}>")
        for key, value in element.attrib.items():
            outside = "href" in key and not value.startswith("#") or "url(" in value and "url(#" not in value
            if outside or key.startswith("on"):
                found.append(f"{key}={value[:40]}")
    return sorted(set(found))


def small_size(path):
    """Width and height of an AVIF or WebP picture, from its first bytes."""
    data = path.read_bytes() if path.exists() else b""
    if b"ispe" in data:
        return struct.unpack(">II", data[data.index(b"ispe") + 8:][:8])
    if data[12:16] == b"VP8X":
        return tuple(1 + int.from_bytes(data[at:at + 3], "little") for at in (24, 27))


def check(folder):
    """The problems of a whole deck, and a line about its size."""
    files = {path.stem: path.read_bytes() for path in sorted(folder.glob("*.svg"))}
    found = [f"missing: {card}" for card in CARDS if card not in files]
    found += [f"not a card: {card}" for card in files if card not in CARDS]
    found += [f"{card}: {text}" for card, data in files.items() for text in problems(card, data)]
    found += [f"{card}.{kind}: missing or not 280 x 480, run tools/small_cards.py" for card in files for kind in ("avif", "webp")
              if small_size(folder / f"{card}.{kind}") != (280, 480)]
    sizes = [len(data) for data in files.values()] or [0]
    if sum(sizes) > MAX_DECK:
        found.append(f"deck: {sum(sizes) / 1e6:.1f} MB")
    packed = sum(len(gzip.compress(data, 6)) for data in files.values())
    return found, (f"{len(files)} files, {sum(sizes) / len(sizes) / 1024:.0f} KB on average, {max(sizes) / 1024:.0f} KB at most, "
                   f"{sum(sizes) / 1e6:.1f} MB in total, {packed / 1e6:.1f} MB gzipped")


if __name__ == "__main__":
    found, size = check(ASSETS / sys.argv[1])
    print(f"{sys.argv[1]}: {size}")
    print("\n".join(found[:12] + ([f"and {len(found) - 12} more"] if len(found) > 12 else [])) or "no problems")
    sys.exit(1 if found else 0)
