"""Put the original cards of a deck into one picture: an archive of what its SVG cards were made from.

    python tools/originals.py                                    every deck
    python tools/originals.py tarot-de-marseille                 one deck
    python tools/originals.py rider-waite-smith path/to/scans    one deck, with its scans in another folder

Needs Python, Pillow and the scans: run the download.py of the deck first, for the Marseille deck also its cut.py.
Writes assets/<deck>/originals.jpg.
The cards are only made smaller, to the full height of the Visconti-Sforza scans. The Sola Busca scans are smaller than that
and keep their own size. Nothing is corrected, cleaned or redrawn.
Every deck gets the same places: the trumps in the first two rows, then one row for each suit.
"""
import os
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageCms, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEIGHT, GAP, MARGIN, COLUMNS = 1024, 36, 72, 14             # 1024 px is the full height of the Visconti-Sforza scans
GROUND, TEXT, QUIET, LINE = (43, 46, 52), (232, 229, 221), (170, 173, 179), (92, 96, 104)

RANKS = "ace two three four five six seven eight nine ten page knight queen king".split()
TRUMPS = ("the-fool the-magician the-high-priestess the-empress the-emperor the-hierophant the-lovers the-chariot strength "
          "the-hermit wheel-of-fortune justice the-hanged-man death temperance the-devil the-tower the-star the-moon the-sun "
          "judgement the-world").split()
ROWS = [TRUMPS[:11], TRUMPS[11:]] + [[f"{rank}-of-{suit}" for rank in RANKS] for suit in ("wands", "cups", "swords", "pentacles")]
ORDER = ("Two rows of trumps, from The Fool to The World. Then wands, cups, swords and pentacles, each from ace to ten, "
         "page, knight, queen and king. The order is the same for every deck.")

DECKS = {
    "rider-waite-smith": dict(
        scans="tools/tarot-svg/src", back="card-back",
        title="Rider-Waite-Smith Tarot", made="London, 1909",
        about="The original cards, drawn by Pamela Colman Smith for Arthur Edward Waite.",
        source="Scans: Wikimedia Commons, category Rider-Waite-Smith tarot deck (Geldard).",
        licence="Public domain."),
    "tarot-de-marseille": dict(
        scans="tools/tarot-marseille/cards", back="back-a",
        title="Tarot de Marseille", made="Avignon, 1713",
        about="The original cards, printed by Jean-Pierre Payen from woodblocks and coloured through stencils.",
        source="Photos: Yale University Library, Beinecke, Cary Collection of Playing Cards, FRA166.",
        licence="Artwork in the public domain. Photos free for any purpose (Yale open access)."),
    "visconti-sforza": dict(
        scans="tools/tarot-visconti/scan", back=None,
        title="Visconti-Sforza Tarot", made="Milan, about 1450 to 1480",
        about="The 74 original cards that survive, painted by Bonifacio Bembo and his workshop, six of them by a later painter.",
        source="Scans: David Madore.",
        licence="Public domain.",
        lost={"the-devil": "The Devil", "the-tower": "The Tower", "three-of-swords": "Three of Swords", "knight-of-pentacles": "Knight of Coins"}),
    "sola-busca": dict(
        scans="tools/tarot-sola-busca/scan", back=None, height=877,
        title="Sola Busca Tarot", made="Venice, 1491",
        about="The original cards, engraved by Nicola di maestro Antonio and coloured by hand.",
        source="Scans: Wikimedia Commons, category Sola-Busca tarot deck.",
        licence="Public domain."),
}


def load(folder, name, height):
    """One scan at the common height, with its colours and edges as they are."""
    for ending in (".png", ".jpg"):
        path = os.path.join(folder, name + ending)
        if os.path.exists(path):
            with Image.open(path) as scan:
                card = scan.convert("RGBA")
            width = round(card.width * height / card.height)
            return card if abs(card.height - height) <= 1 else card.resize((width, height), Image.LANCZOS)
    sys.exit(f"Missing: {name} in {folder}. Get the scans first, see the top of this file.")


def write(draw, x, y, width, text, size, colour):
    """Text broken into lines; returns where the next paragraph starts."""
    font, line = ImageFont.load_default(size), ""
    for word in text.split() + [None]:
        if word and font.getlength(f"{line} {word}".strip()) <= width:
            line = f"{line} {word}".strip()
            continue
        draw.text((x, y), line, colour, font)
        y, line = y + round(size * 1.36), word
    return y + round(size * 0.62)


def build(deck, folder=None):
    d = DECKS[deck]
    folder, lost, height = folder or os.path.join(ROOT, d["scans"]), d.get("lost", {}), d.get("height", HEIGHT)
    names = [name for row in ROWS for name in row if name not in lost] + ([d["back"]] if d["back"] else [])
    with ThreadPoolExecutor(4) as pool:
        cards = dict(zip(names, pool.map(lambda name: load(folder, name, height), names)))
    cell = max(card.width for card in cards.values())
    left = lambda column: MARGIN + column * (cell + GAP)
    top = lambda row: MARGIN + row * (height + GAP)
    sheet = Image.new("RGB", (left(COLUMNS) - GAP + MARGIN, top(len(ROWS)) - GAP + MARGIN), GROUND)
    draw = ImageDraw.Draw(sheet)

    places = {name: (row, column) for row, line in enumerate(ROWS) for column, name in enumerate(line)}
    if d["back"]:
        places[d["back"]] = (1, COLUMNS - 1)
    for name, (row, column) in places.items():
        x, y = left(column), top(row)
        if name in lost:
            draw.rounded_rectangle((x, y, x + cell - 1, y + height - 1), 26, outline=LINE, width=4)
            draw.multiline_text((x + cell / 2, y + height / 2), f"{lost[name]}\nlost", QUIET, ImageFont.load_default(54), "mm", 22, "center")
        else:
            card = cards[name]
            sheet.paste(card, (x + (cell - card.width) // 2, y), card)

    x, width = left(11) + GAP, 3 * cell + GAP
    y = write(draw, x, top(0) + 8, width, d["title"], 128, TEXT)
    y = write(draw, x, y - 40, width, d["made"], 76, TEXT)
    for text in (d["about"], d["source"], d["licence"]):
        y = write(draw, x, y, width, text, 58, QUIET)
    write(draw, x, top(1) + 8, 2 * cell - GAP, ORDER, 58, QUIET)

    exif = Image.Exif()
    exif[0x010E] = f"{d['title']}, {d['made']}. {d['about']} {d['source']}"      # description
    exif[0x8298] = d["licence"]                                                   # copyright
    out = os.path.join(ROOT, "assets", deck, "originals.jpg")
    srgb = bytearray(ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
    srgb[24:36] = struct.pack(">6H", 2026, 12, 28, 0, 0, 0)                       # a fixed date, so a rebuild gives the same file
    sheet.save(out, quality=90, subsampling=0, optimize=True, progressive=True, exif=exif, icc_profile=bytes(srgb))
    print(f"{deck}: {len(ROWS[0] + ROWS[1]) + 56 - len(lost)} cards, {sheet.width} x {sheet.height} px, {os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        build(*sys.argv[1:3])
    else:
        for name in DECKS:
            build(name)
