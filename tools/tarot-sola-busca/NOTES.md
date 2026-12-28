# Notes: Sola Busca scripts

The [card plan](../../plans/20261228162043_sola-busca-cards.md) says what the cards must look like, and the [page plan](../../plans/20261228203853_sola-busca-page.md) describes their page. These notes say what each script does. The commands to build the whole deck are in the [README](../../README.md#how-the-sola-busca-deck-was-made).

| Script | What it does |
|---|---|
| `download.py` | Gets the 78 public domain scans into `scan/` |
| `flat.py` | Straightens a scan on its dark frame line and enlarges it |
| `lines.py` | Finds the printed lines and smooths them along their own direction |
| `paint.py` | Turns the paint into flat colours, tells sky, skin and dirt apart, and fills small gaps between the lines (`gaps`) |
| `clouds.py` | Reads the clouds from the scan, blue-grey brush strokes in the open sky, and draws them in three depths |
| `shading.py` | Draws the shadows as fine parallel strokes, like the engraving |
| `letters.py` | The alphabet, and where every name stands |
| `repair.py` | Applies what is set right by hand, and draws the silver shields |
| `repairs.py` | The list of those places, by card: other colours (`SPOTS`), not dirt (`KEEP`), lines to remove (`RUB`), lines to add (`PEN`, one point is a dot), areas without shading strokes (`BARE`), stains that are not clouds (`CLEAR`) and red cords (`CORDS`) |
| `gold.py` | The fine gold patterns on some of the clothes |
| `build.py` | Draws cards into `work/out/`: `python build.py the-fool queen-of-cups`. Without names it draws all 78 |
| `card_back.py` | Draws the painted porphyry of the card back |
| `svgo.config.mjs` | Settings for the compression. SVGO's own settings make these files larger |
| `page_art.py` | Cuts the landscape, column, tree, clouds and title of the library page out of the cards. `index.html` holds a copy of each picture |
| `look.py` | Puts cards next to their scans in one picture. With `--green` the sky is bright green |
| `../check_cards.py` | Tests a finished deck |

## Good to know

- **The slow steps are kept:** the cleaned scans in `work/clean/` and the analysis of every card in `work/parts/`. After a change in `lines.py`, `shading.py` or in `areas`, `shades` or `without_lines` of `paint.py`, delete the analysis of the cards that must be done again. After a change in `flat.py`, delete their cleaned scans too, or the change has no effect. Any other change only needs a new run: about 7 minutes for all cards.
- **The tracer** comes from `tools/tarot-svg`. If its packages are installed somewhere else, set `TRACER_HOME` to the folder that holds `npm/tracer.mjs` and `npm/node_modules`.
- **How to set a place right:** find it in card units (700 × 1200) with a ruler over the scan, then add it to the lists in `repairs.py`. The comments there explain what a place, a colour and a line can be. Later entries win over earlier ones. A number instead of a colour splits the area into that many steps, measured on the scan: good for folds that came out flat. The word `"folds"` does the same for cloth whose paint has flaked off: the upright folds run on through the worn band. `"closed"` is for things as pale as the sky, such as the light side of a cup: one point in each area that lines close off is enough.
- **Paint the sky green to find what is missing.** `python look.py sheet.png four-of-pentacles --green` shows every part of a figure that has the colour of the sky by mistake. A pale leg or sleeve is easy to miss otherwise. This check found such places on 48 cards after all others had been done.
- **Look first, then measure.** Most mistakes showed up with card and scan enlarged side by side. Comparing the mean colour of every painted area with the same area on the scan then found about 25 more, such as a calf in the colour of the sky. Most of what such a comparison lists is meant: the blues and greens are fresher than on the scans.
- **Never start two builds at once.** The tracer breaks when the computer is overloaded.
- **The result is always the same.** Five cards and the card back were built again from the scans in an empty folder, and the files were identical to the finished ones.
