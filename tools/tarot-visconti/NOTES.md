# Notes: Visconti-Sforza scripts

`build.py` makes the whole deck from the scans in `scan/`. The first run also straightens the scans and finds the painted parts, later runs only draw. `python build.py the-fool two-of-cups` makes single cards. How the deck came about and what may be used is in the [plan](../../plans/20261228075827_visconti-sforza-cards.md).

## What each script does

| Step | Scripts |
|---|---|
| Scans | `names.py` (names of scans and cards), `download.py` |
| Prepare the figure cards | `panel.py` finds the corners of the picture, `rect.py` straightens and smooths it, `seg.py` makes a first mask of the painted parts. `smooth.py` smooths along the brush strokes |
| Prepare the number cards | `field.py` straightens the card, `plants.py` finds leaves and stems, `spots.py` and `blooms.py` hold and find the flowers |
| Figure cards | `figure_cards.py` runs them. `trumps.py` and `second.py` hold the trumps by the two painters, `courts.py` the court cards, `lost.py` three lost cards and the back |
| Parts for the figure cards | `fig.py` puts a card together and traces it. `ground.py` draws the pressed gold and the frame, `scene.py` the landscape, `things.py` crowns, cups and patterns, `armour.py` the armour, `common.py` shared helpers |
| Number cards | `number_cards.py` runs them. `cups.py`, `coins.py`, `staves.py`, `swords.py` (with the lost Three of Swords) and `aces.py` hold the cards; `pips.py`, `signs.py`, `ribbons.py` and `pen.py` the parts |
| Looking at the work | `grid.py` shows a straightened scan with positions, `closeup.py` a detail of a finished card |
| Library page | `page_art.py` makes the title lettering and the gold pattern |

## Positions

- **Figure cards** use the straightened scan, 446 wide and 946 high, as `u v u v ...`. Read them off with `grid.py`. `c.uv("...")` turns card positions into these.
- **Number cards, ground and frame** use the card itself, 700 × 1200.

## Good to know

- **Preview first:** `python figure_cards.py preview the-fool` writes a quick picture to `pre/`. The final version takes about 30 seconds a card.
- **At most three final cards at a time.** The tracer needs much memory; with more it can stop with "unpack requires a buffer of 4 bytes".
- **Grey faces:** `c.face(...)` brings skin back to a warm colour. Call it before the figure is shown with `c.show(...)`.
- **SVGO leaves out what it thinks is empty:** a line width of exactly 1 and lines of length 0. Inside a group that is used twice this changes the picture, so `ground.py` uses 1.05 and .01.
- **After compressing, compare** some cards with the files in `out/`.
