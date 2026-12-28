# Notes: Visconti-Sforza scripts

`build.py` makes the whole deck from the scans in `scan/`. The first run also straightens the scans and finds the painted parts, later runs only draw. `python build.py the-fool two-of-cups` makes single cards. How the deck came about and what may be used is in the [plan](../../plans/20261228075827_visconti-sforza-cards.md).

## What each script does

| Step | Scripts |
|---|---|
| Scans | `names.py` (names of scans and cards), `download.py` |
| Prepare the figure cards | `panel.py` finds the corners of the picture, `rect.py` straightens and smooths it, `seg.py` makes a first mask of the painted parts. `smooth.py` smooths along the brush strokes |
| Prepare the number cards | `field.py` straightens the card, `plants.py` finds leaves and stems, `spots.py` and `blooms.py` hold and find the flowers |
| Figure cards | `figure_cards.py` runs them. `trumps.py` and `second.py` hold the trumps by the two painters, `courts.py` the court cards, `heads.py` the heads of the Page and the King of Coins, `lost.py` The Tower, the Knight of Coins and the back, `lucifer.py` The Devil |
| Parts for the figure cards | `fig.py` puts a card together and traces it. `ground.py` draws the pressed gold and the frame, `scene.py` the landscape, `things.py` crowns, cups and patterns, `armour.py` the armour, `common.py` shared helpers. For the own designs, `paint.py` paints new parts in the manner of the deck, `beast.py` holds the parts of The Devil and `fall.py` the falling men of The Tower |
| Number cards | `number_cards.py` runs them. `cups.py`, `coins.py`, `staves.py`, `swords.py` (with the lost Three of Swords) and `aces.py` hold the cards; `pips.py`, `signs.py`, `ribbons.py` and `pen.py` the parts |
| Looking at the work | `grid.py` shows a straightened scan with positions, `relief.py` the pressed lines of the gold, `closeup.py` a detail of a finished card |
| Library page | `page_art.py` makes the title lettering and the gold pattern |

## Positions

- **Figure cards** use the straightened scan, 446 wide and 946 high, as `u v u v ...`. Read them off with `grid.py`. `c.uv("...")` turns card positions into these.
- **Number cards, ground and frame** use the card itself, 700 × 1200.

## Good to know

- **Preview first:** `python figure_cards.py preview the-fool` writes a quick picture to `pre/`. The final version takes about 30 seconds a card.
- **At most three final cards at a time.** The tracer needs much memory; with more it can stop with "unpack requires a buffer of 4 bytes".
- **Gold on gold is easy to miss.** The hats of the Page and the King of Coins cannot be seen in the scans at normal contrast. Look at the gold around a figure with `relief.py` before drawing it.
- **Grey faces:** `c.face(...)` brings skin back to a warm colour. Call it before the figure is shown with `c.show(...)`.
- **SVGO leaves out what it thinks is empty:** a line width of exactly 1 and lines of length 0. Inside a group that is used twice this changes the picture, so `ground.py` uses 1.05 and .01.
- **Small faces** lose their eyes when they are traced small. `head(...)` in `fall.py` traces a head at the size of its own card and sets it in place with `<use>`. Without `<use>`, SVGO makes the file half as big again.
- **After a change in `fig.py`,** build a few finished cards again and compare them. Even small changes in the colour maths change other cards.
- **After compressing, compare** some cards with the files in `out/`.
