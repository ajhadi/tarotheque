# Tarotheque

A tarot card project. The current focus is the **card artwork**; the app comes later.

<p>
  <img src="assets/rider-waite-smith/the-moon.svg" alt="The Moon" width="98">
  <img src="assets/rider-waite-smith/the-empress.svg" alt="The Empress" width="98">
  <img src="assets/tarot-de-marseille/the-sun.svg" alt="The Sun, Tarot de Marseille" width="98">
  <img src="assets/tarot-de-marseille/king-of-cups.svg" alt="King of Cups, Tarot de Marseille" width="98">
  <img src="assets/visconti-sforza/the-chariot.svg" alt="The Chariot, Visconti-Sforza" width="98">
  <img src="assets/visconti-sforza/queen-of-swords.svg" alt="Queen of Swords, Visconti-Sforza" width="98">
  <img src="assets/sola-busca/the-magician.svg" alt="Panfilio, Sola Busca" width="98">
  <img src="assets/sola-busca/three-of-swords.svg" alt="Three of Swords, Sola Busca" width="98">
</p>

## Project rules

- **Everything in this project is written in English:** page text, documentation, plans, code comments and file names.
- **Every page is responsive.** It must work well on both desktop and mobile, with mouse, touch and keyboard.
- **One art style, one folder** inside `assets/`.
- **Check the licence before adding any art,** illustration, font or icon. See [Before adding new art](#before-adding-new-art). If it is not clear that we may use it, it does not go in.
- **Plans** live in `plans/` and are named `yyyyMMddHHmmss_plan-name.md`, using the time the plan was made.

## Library page

Open [index.html](index.html) in a browser to see the decks. It needs no server and no internet connection. Every deck has its own page with the same features, in a look made from its own cards:

| Deck | Look | Address | Design |
|---|---|---|---|
| Rider-Waite-Smith | Night: the black sky of The Tower, with the yellow drops of The Moon | `index.html` | [Plan](plans/20261228015904_library-tarot.md) |
| Tarot de Marseille | A printed sheet: built like one of its cards, with paper strips, black cut lines and the green of The Moon | `index.html#tarot-de-marseille` | [Plan](plans/20261228092132_tarot-de-marseille-page.md) |
| Visconti-Sforza | Gold and blue: the blue frame of its figure cards, around the pressed gold leaf that lies behind the figures | `index.html#visconti-sforza` | [Plan](plans/20261228123521_visconti-sforza-page.md) |
| Sola Busca | The open air behind its figures: blue sky, ochre ground, and the marble column of trump XV | `index.html#sola-busca` | [Plan](plans/20261228203853_sola-busca-page.md) |

- The list on the left switches between decks. On phones and tablets all decks stand above the cards. When another deck is chosen, everything on the background leaves first: the cards to the side their row moves to, the list to the left (on phones upwards) and the bar upwards. The new background runs down over the old one like wet paint. Then the bar, the list and the cards come back, the cards face down ([plan](plans/20261230002334_deck-change.md)). Visitors who prefer less motion get the new deck at once. A card whose picture is still on its way shows a turning ring. Every deck keeps to the same frame, so nothing else moves: a new look may change colours and drawings, but not where the title, the list and the cards lie. Decks without cards yet are marked "Coming soon".
- The 78 cards lie face down in 6 rows of 13. The rows drift slowly in alternating directions and loop.
- Hovering flips 5 cards: the one under the cursor and its neighbours above, below, left and right. The one under the cursor also comes forward: it grows a little and its shadow gets longer. The cards on the search page do the same.
- A few random cards also flip open and closed on their own, taking turns.
- Any row can be slid left or right by hand: drag it with the mouse, swipe it, or scroll sideways on a trackpad.
- **Open all** turns every card face up and keeps it that way, until **Close all**. The page always starts with the cards face down.
- Clicking a card makes it fly to the front, turning on the way. Closing it sends it back to its place.
- Four cards of the Visconti-Sforza deck are modern replacements, because the originals are lost. When one is enlarged, a note below its name says so.
- The trumps, knights, queens and kings of the Sola Busca have names of their own. When one is enlarged, the page shows the name written on the card, with "Trump 1" or "Queen of Wands" below it.
- **Pause** stops the rows, **Play** starts them again.
- On a touch screen, tap to turn the cards and tap again to enlarge one.
- Beside an enlarged card stand its keywords, history, meaning, the things in its picture and the same card in the other decks. All 78 cards have their texts in all four decks. Swipe, drag or click the enlarged card, or swipe beside it, to see its back. The X or the Esc key closes it.
- Pointing at one of the small cards of the other decks enlarges it and turns it over once. A click opens it. On a touch screen the first tap enlarges it and the second opens it.
- **Search** opens a page for all decks. It finds cards by name, by another name such as Coins or Pope, and by keyword such as love, and always sorts them by name. The four decks stand side by side under each name. New results rise from below the screen, one name after the other ([plan](plans/20261230005400_search-entrance.md)). The address keeps the search, for example `index.html#search=love`. How it works is in [plans/20261229140136_search.md](plans/20261229140136_search.md).
- The texts are in [info/](info/): `meanings.js` for all decks and one file for each deck. The other names and extra words for the search stand under `alias` in `meanings.js`. `python tools/check_info.py` tests them all. How they are written is in [plans/20261229033849_card-info.md](plans/20261229033849_card-info.md).

Keep `index.html` next to the `assets` folder, because it loads the card images from there. Speed, flip range and the number of random cards are constants at the top of its script.

Earlier versions of the page are kept in `backups/`.

## Publishing on GitHub Pages

The site is plain files with relative paths, so GitHub Pages can serve it without a build step. `index.html` has to stay in the root, because that is the file GitHub Pages opens first.

1. Create a **public** repository named `tarotheque` and push this folder to its `main` branch. Free accounts can only use Pages with public repositories.
2. In the repository, open **Settings > Pages**. Under **Source** choose **Deploy from a branch**, then `main` and `/ (root)`.
3. After a minute or so the site is at `https://<username>.github.io/tarotheque/`.

GitHub Pages treats upper and lower case as different, so keep file names in lower case, exactly as the page asks for them.

## Logo, icons and share preview

| File | Used for |
|---|---|
| `brand/logo.svg`, `brand/logo-dark.svg` | The title lettering, for dark and for light backgrounds |
| `brand/icon.svg`, `favicon.ico` | Browser tab |
| `brand/apple-touch-icon.png` | Home screen on iPhone and iPad |
| `brand/icon-192.png`, `brand/icon-512.png`, `brand/icon-maskable-512.png` | Home screen on Android, through `site.webmanifest` |
| `brand/share.jpg` | The picture shown when the link is shared, 1200 × 630 |

- **Rebuild them** with `python tools/brand/build.py`. It needs Python and Chrome, and takes the lettering and font from `index.html`.
- **Title and description** of the shared link are in the `<head>` of `index.html`.
- **If the site moves to another address,** replace `https://ajhadi.github.io/tarotheque/` everywhere in that `<head>`. Shared links need complete addresses.
- **Apps remember a preview.** After a change, Facebook's [Sharing Debugger](https://developers.facebook.com/tools/debug/) can fetch the page again.

## Decks

### Available

| Deck | Folder | Contents |
|---|---|---|
| Rider-Waite-Smith (1909) | [assets/rider-waite-smith/](assets/rider-waite-smith/) | 78 cards + card back |
| Tarot de Marseille (Jean-Pierre Payen, Avignon 1713) | [assets/tarot-de-marseille/](assets/tarot-de-marseille/) | 78 cards + card back |
| Visconti-Sforza (Milan, about 1450) | [assets/visconti-sforza/](assets/visconti-sforza/) | 78 cards + card back |
| Sola Busca (1491) | [assets/sola-busca/](assets/sola-busca/) | 78 cards + card back |

### Archive of the original cards

Every card also lies there as a small picture with the same name, `<card-name>.avif` and `<card-name>.webp`. The rows, the search and all other small cards of the page show these, because hundreds of SVG files at once make it slow. Browsers that cannot show AVIF, such as the one of an iPhone 7, get the WebP. Only the enlarged card is the SVG.

**After changing or adding an SVG, make its small pictures again:** `python tools/small_cards.py <folder> <card-name>`. Without names it does all cards, in about 75 seconds. It needs Google Chrome and Pillow. The tests and the reasons for the formats are in [plans/20261229150732_small-pictures.md](plans/20261229150732_small-pictures.md).

Each deck folder also holds `originals.jpg`: the original cards that the SVG files were made from, all in one picture.

| Deck | Contents | Size |
|---|---|---|
| [Rider-Waite-Smith](assets/rider-waite-smith/originals.jpg) | 78 cards + card back | 8970 × 6468 px, 24.4 MB |
| [Tarot de Marseille](assets/tarot-de-marseille/originals.jpg) | 78 cards + card back | 8144 × 6468 px, 18.1 MB |
| [Visconti-Sforza](assets/visconti-sforza/originals.jpg) | The 74 surviving cards | 7780 × 6468 px, 19.4 MB |
| [Sola Busca](assets/sola-busca/originals.jpg) | 78 cards | 7248 × 5586 px, 15.0 MB |

- **The order is the same in every picture:** two rows of trumps from The Fool to The World, then wands, cups, swords and pentacles, each from ace to ten, page, knight, queen and king. All four use the Rider-Waite-Smith numbers, so Strength comes before Justice in the older decks too.
- **Nothing is corrected.** The scans are only made smaller, to a height of 1024 px, which is the full size of the Visconti-Sforza scans. The Sola Busca scans are smaller than that and keep their own height of 877 px.
- **Four places are empty:** The Devil, The Tower, Three of Swords and Knight of Coins of the Visconti-Sforza deck are lost. Our own designs for them exist only as SVG.
- **The library page does not load these pictures,** so they do not slow it down.

To build one again, get the scans of the deck as described under "How the … deck was made", then run `python tools/originals.py <folder>`. It needs Python and Pillow.

### References

Each card plan ends with the sources on meaning, history, form, art and licence:

| Deck | Main official source | All references |
|---|---|---|
| Rider-Waite-Smith | [*The Pictorial Key to the Tarot*](https://en.wikisource.org/wiki/The_Pictorial_Key_to_the_Tarot) (1910) by A. E. Waite, who planned the deck. It gives the meanings of all 78 cards and is in the public domain | [Plan](plans/20261227224530_rider-waite-smith-cards.md#references) |
| Tarot de Marseille | [Yale University Library](https://collections.library.yale.edu/catalog/32296393), which owns the deck | [Plan](plans/20261228074042_tarot-de-marseille-cards.md#references) |
| Visconti-Sforza | [Morgan Library](https://www.themorgan.org/manuscript/158525) and [Accademia Carrara](https://lacarrara.it/en/mostra/tarot-2026/), which own most of the surviving cards | [Plan](plans/20261228075827_visconti-sforza-cards.md#references) |
| Sola Busca | [Pinacoteca di Brera](https://pinacotecabrera.org/wp-content/uploads/2024/11/Il-Segreto-dei-tarocchi-ita.pdf) in Milan, which keeps the deck. The link is its exhibition booklet, in Italian | [Plan](plans/20261228162043_sola-busca-cards.md#references) |

### Classic styles

All four styles of the first list are done and can be opened on the library page.

To add another deck:

1. Put its cards in its folder under `assets/`.
2. In `index.html`, add a line for it to `DECKS` at the top of the script: `name`, `folder` and `about`, the small text under its name. Add `older: true` if Justice is 8 and Strength is 11 in that deck. If some originals are lost, name our replacements in `lost`: the page then shows a note when one of them is enlarged. If cards have names of their own, list them in `names`. A deck without `about` is shown as "Coming soon".
3. Give it a look of its own: a block of styles that starts with `[data-deck="<folder>"]`, and lettering and icons drawn for it. The blocks of the three older decks are the examples to follow. Until then the deck borrows the Rider-Waite-Smith look. For the search page, add `.of-<folder>` with the colour of its card edges.
4. Add `info/<folder>.js` with a line about the card back and the texts of the cards, and the deck to `DECKS` in `tools/check_info.py`. The page works without the texts too, but the check reports each one that is missing.
5. Add the deck to `DECKS` in `tools/originals.py` and run it, so that the deck has its archive picture too.

| Style | What defines it | Folder | Status |
|---|---|---|---|
| **Rider-Waite-Smith** (1909) | Clear ink lines, with a narrative scene on every Minor Arcana card. The most common standard for beginners and the usual reference for readings. | `rider-waite-smith` | Done |
| **Tarot de Marseille** | Woodcut with bold black lines and classic primary or pastel colours. The number (pip) cards have no story scenes, so reading them relies on numerology and intuition. | `tarot-de-marseille` | Done |
| **Visconti-Sforza** (mid-15th century) | Hand-painted in an early Renaissance style on gold and silver grounds. Aristocratic in mood, with compositions that are rather flat yet expressive. | `visconti-sforza` | Done |
| **Sola Busca** (1491) | An early example of copper engraving across a complete deck, with historical and legendary figures. Its symbolism influenced the compositions of later decks. | `sola-busca` | Done |

The trumps of the **Sola Busca** are named warriors and heroes rather than the usual Major Arcana. They get our file names by their number: Mato (0) is `the-fool`, Panfilio (I) is `the-magician`, and so on. The [plan](plans/20261228162043_sola-busca-cards.md#the-cards) has the full list.

### Not included: Thoth Tarot

The Thoth Tarot was on the first list of styles. It was taken off on 28 December 2026, because its art is still protected by copyright.

**History.** Aleister Crowley designed the deck and Lady Frieda Harris [painted it](https://en.wikipedia.org/wiki/Thoth_Tarot), between about 1938 and 1943. Crowley published the ideas behind it in 1944 in [*The Book of Thoth*](https://en.wikipedia.org/wiki/The_Book_of_Thoth_(Crowley)), an edition of 200 copies. The cards themselves were only printed around 1970, after both had died. The original paintings are kept at the Warburg Institute in London.

**Why the licence rules it out.**

- **Most countries:** Harris [died in 1962](https://en.wikipedia.org/wiki/Lady_Frieda_Harris). Where copyright lasts until 70 years after the artist's death, as in the [United Kingdom](https://www.gov.uk/copyright/how-long-copyright-lasts) and [Indonesia](https://en.wikipedia.org/wiki/Copyright_law_of_Indonesia), her paintings are protected until the end of 2032.
- **United States:** works from that time are usually protected for [95 years after publication](https://www.copyright.gov/circs/circ38b.pdf). Counted from the 1944 book that is the end of 2039, and counted from the printed cards about 2065.
- **Owner:** Ordo Templi Orientis is [named as the holder of the rights](https://richard-kaczynski.com/index.php/home/academia/thoth-sightings/), and the deck is still sold.

**What this means here.** We do not trace, convert or redraw these cards, by hand or with AI. The deck can only come back with written permission from the owner, or after the protection has ended.

## File names

A file is named after its card: lower case, with hyphens instead of spaces. Every deck uses the same names, so an app can switch decks by switching folders.

| Group | Pattern | Examples |
|---|---|---|
| 22 Major Arcana | `<card-name>.svg` | `the-fool.svg`, `wheel-of-fortune.svg` |
| 56 Minor Arcana | `<rank>-of-<suit>.svg` | `ace-of-cups.svg`, `queen-of-swords.svg` |
| Card back | `card-back.svg` | |
| Archive picture | `originals.jpg` | All [original cards](#archive-of-the-original-cards) in one picture |

- **Ranks:** `ace`, `two`, `three`, `four`, `five`, `six`, `seven`, `eight`, `nine`, `ten`, `page`, `knight`, `queen`, `king`
- **Suits:** `wands`, `cups`, `swords`, `pentacles`

Major Arcana numbers are not part of the file name. In Rider-Waite-Smith the order is:

| No. | File | No. | File |
|---|---|---|---|
| 0 | `the-fool` | 11 | `justice` |
| 1 | `the-magician` | 12 | `the-hanged-man` |
| 2 | `the-high-priestess` | 13 | `death` |
| 3 | `the-empress` | 14 | `temperance` |
| 4 | `the-emperor` | 15 | `the-devil` |
| 5 | `the-hierophant` | 16 | `the-tower` |
| 6 | `the-lovers` | 17 | `the-star` |
| 7 | `the-chariot` | 18 | `the-moon` |
| 8 | `strength` | 19 | `the-sun` |
| 9 | `the-hermit` | 20 | `judgement` |
| 10 | `wheel-of-fortune` | 21 | `the-world` |

In older decks, such as Tarot de Marseille, Justice is 8 and Strength is 11. The file names stay the same. The Visconti-Sforza cards have no numbers; the page shows them in the Marseille order.

## File specification

| Rule | Value |
|---|---|
| Format | Pure vector SVG, with no embedded PNG/JPG and no filters (blur, glow, noise) |
| Canvas | `viewBox="0 0 700 1200"` (7:12), without `width` and `height` attributes |
| Corners | Already rounded, transparent outside |
| Card name and number | Part of the artwork. The Visconti-Sforza cards have none, like the originals |
| Size (Rider-Waite-Smith) | 197 KB on average, 419 KB at most, 15.9 MB in total (about 6.2 MB gzipped) |
| Size (Tarot de Marseille) | 79 KB on average, 126 KB at most, 6.4 MB in total (about 2.6 MB gzipped) |
| Size (Visconti-Sforza) | 302 KB on average, 661 KB at most, 24.5 MB in total (about 8.5 MB gzipped) |
| Size (Sola Busca) | 303 KB on average, 429 KB at most, 24.5 MB in total (about 9.8 MB gzipped) |

`python tools/check_cards.py <folder>` tests a deck against these rules. It also finds missing and extra files, and cards without their small pictures.

## Using the cards

```html
<img src="assets/rider-waite-smith/the-moon.svg" alt="The Moon" width="350" loading="lazy">
```

- **Reversed cards:** rotate with CSS, `transform: rotate(180deg)`. No second file needed.
- **Keep the Rider-Waite-Smith back upright.** Its pattern is not symmetrical, so a rotated back would give away a reversed card. The backs of the other decks look the same both ways.
- **Turn on gzip or brotli on the server.** Downloads shrink to less than half.

## How the Rider-Waite-Smith deck was made

The artwork follows Pamela Colman Smith's original lines from scans of a 1909 deck. It is converted, not redrawn:

1. The black lines are separated from the colours.
2. Halftone dots and fine hatching from the old print are evened out into solid colours, and paper stains are removed.
3. Everything is converted to vectors and compressed with SVGO.

The sources are on Wikimedia Commons: [scans of the 78 cards](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(Geldard)) and the ["Roses & Lilies" card back](https://commons.wikimedia.org/wiki/File:Waite%E2%80%93Smith_Tarot_Roses_and_Lilies_cropped.jpg).

The full steps are in [plans/20261227224530_rider-waite-smith-cards.md](plans/20261227224530_rider-waite-smith-cards.md). The scripts are in [tools/tarot-svg/](tools/tarot-svg/), in case the colours or level of detail need to change. They need Python and Node.js, and download about 800 MB of scans:

```
cd tools/tarot-svg
pip install -r requirements.txt
cd npm
npm install
cd ..
python download.py
python build.py
node npm/node_modules/svgo/bin/svgo.js --multipass -f out -o ../../assets/rider-waite-smith
```

## How the Tarot de Marseille deck was made

The cards follow a real woodcut deck by Jean-Pierre Payen of Avignon, dated 1713 on the Two of Coins. It belongs to the older of the two Marseille families, called Type I, so about ten of its trumps differ from the version sold in most shops: The Fool is LE FOL, Cupid is blindfolded, and the Moon has a full face.

1. The cards are cut out of [Yale's photos](https://collections.library.yale.edu/catalog/32296393) and straightened on their printed frames.
2. The printed black is separated from the paint, and worn lines are smoothed along their own direction.
3. Every enclosed area gets one of seven flat colours.
4. Damaged spots and colours that ran out are corrected card by card, with letters and shapes from the same deck.
5. Everything is converted to vectors and compressed with SVGO.

The original spelling is kept, including two misprinted numbers: Justice has "IIIV" and the number of The Hanged Man reads backwards.

What was learned about the art and the licence, and the list of repairs, are in [plans/20261228074042_tarot-de-marseille-cards.md](plans/20261228074042_tarot-de-marseille-cards.md). The scripts are in [tools/tarot-marseille/](tools/tarot-marseille/), and all corrections are in its `touch.py`. They use the converter in `tools/tarot-svg/` and download about 90 MB of photos:

```
cd tools/tarot-svg/npm
npm install
cd ../../tarot-marseille
pip install -r requirements.txt
python download.py
python build.py
node ../tarot-svg/npm/node_modules/svgo/bin/svgo.js --multipass -f out -o ../../assets/tarot-de-marseille
```

## How the Visconti-Sforza deck was made

The cards follow the most complete of the tarot decks painted for the dukes of Milan, about 1450 to 1480. 74 of its 78 cards survive, divided between the Morgan Library in New York, the Accademia Carrara in Bergamo and the Colleoni family.

1. **Figures:** the painted parts are converted from [David Madore's scans](http://www.madore.org/~david/weblog/d.2003-09-17.0234.html). The grain of the paint is smoothed along the brush strokes and reduced to clean colours.
2. **Gold:** gold leaf looks almost black in the scans. The ground, crowns, hats, cups and gold clothes are drawn again with their pressed patterns.
3. **Number cards:** signs, ribbons and letters are drawn new. Leaves and flowers follow the scan.
4. **Grass, hedges, platforms and frames** are drawn new. The scene is a little wider than on the original, the people are not.
5. Everything is converted to vectors and compressed with SVGO.

**Our own designs.** The Devil, The Tower, Three of Swords and Knight of Coins are lost. These four and the card back are built from the figures and patterns of the surviving cards. The Devil also follows a fresco of the same period, the [Lucifer of Giovanni da Modena](https://commons.wikimedia.org/wiki/File:Giovanni_da_Modena_-_The_Inferno,_cropped.jpg) in Bologna, about 1410. Modern replacements are protected by copyright. Four modern Devils and one modern Tower were looked at for ideas, such as heads seen from the side; nothing was traced or copied from them.

**Shown as new.** The figures are those of the originals, with nothing covered. Only the ageing is undone: worn paint is closed, and silver armour that has turned black is steel again.

What was learned about the art and the licence is in [plans/20261228075827_visconti-sforza-cards.md](plans/20261228075827_visconti-sforza-cards.md). The scripts are in [tools/tarot-visconti/](tools/tarot-visconti/), with [notes](tools/tarot-visconti/NOTES.md) on what each one does. They use the converter in `tools/tarot-svg/` and download about 15 MB of scans:

```
cd tools/tarot-svg/npm
npm install
cd ../../tarot-visconti
pip install -r requirements.txt
python download.py
python build.py
node ../tarot-svg/npm/node_modules/svgo/bin/svgo.js --multipass -f out -o ../../assets/visconti-sforza
```

## How the Sola Busca deck was made

The cards follow the oldest tarot deck that is still complete: 78 copper engravings, coloured by hand in Venice in 1491 and kept at the Pinacoteca di Brera in Milan.

1. **Scans:** the [78 scans on Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Sola-Busca_tarot_deck) are straightened on their dark frame line and enlarged.
2. **Lines:** the printed lines are separated from the paint and smoothed along their own direction. Shadows become fine parallel strokes, as in the engraving.
3. **Paint:** every colour is reduced to a few clean steps, a little stronger than in the pale scans. Folds of cloth and rounded limbs get up to six steps, measured on the scan. Small gaps between the lines take the colour that the scan shows there.
4. **Drawn new:** the striped border, the frame line, the silver shields, and all names and numbers, in one alphabet made after the letters on the cards.
5. **Set right by hand:** worn paint, stains, cloth that has yellowed to grey, gold patterns, small details that got lost on the way, and the eyes on about 45 faces where the scan shows them too weakly. Every card was compared with its scan, enlarged and place by place.
6. Everything is converted to vectors and compressed with SVGO.

**Shown as new, with nothing covered or left out.** The coats of arms on the eight silver shields were scratched off long ago. On five of them traces can still be read, and only those are drawn.

**The card back is our own drawing.** The museum describes the original as painted to look like porphyry, a dark red stone with pale specks. We found no photo of it that we may use.

What was learned about the art and the licence is in [plans/20261228162043_sola-busca-cards.md](plans/20261228162043_sola-busca-cards.md). The scripts are in [tools/tarot-sola-busca/](tools/tarot-sola-busca/), with [notes](tools/tarot-sola-busca/NOTES.md) on what each one does. They use the converter in `tools/tarot-svg/` and download about 11 MB of scans:

```
cd tools/tarot-svg/npm
npm install
cd ../../tarot-sola-busca
pip install -r requirements.txt
python download.py
python build.py
python card_back.py
node ../tarot-svg/npm/node_modules/svgo/bin/svgo.js --config svgo.config.mjs -f work/out -o ../../assets/sola-busca
```

`python page_art.py` then cuts the pictures of the library page out of the cards.

## Copyright

- The Rider-Waite-Smith artwork was published in 1909, and Commons marks every scan used here as public domain.
- The Marseille artwork dates from 1713, and Yale lets anyone use its photos of the deck for any purpose.
- The Visconti-Sforza artwork is more than 500 years old, and David Madore has put his scans in the public domain. **Before selling anything made with this deck,** ask the Accademia Carrara about its 26 cards, because Italy can ask for permission and a fee when works in its museums are used commercially.
- The Sola Busca artwork is more than 500 years old, and Commons marks every scan used here as public domain. The whole deck belongs to the Italian state, so **before selling anything made with it,** ask the Pinacoteca di Brera.
- The page fonts, IM Fell English and Pixelify Sans, are free to use under the SIL Open Font License. Keep [licenses/OFL.txt](licenses/OFL.txt) with the project.
- **Do not use "Rider-Waite" as the name of an app or product.** It is a registered trademark of U.S. Games Systems.
- For the next decks, use scans of the historical originals. Modern editions and recoloured versions can carry their own copyright.

### Before adding new art

Answer these before downloading, tracing or drawing anything. This is a working checklist, not legal advice.

1. **Is the original artwork free?** In many countries copyright ends 70 years after the artist's death. In the United States, works published more than 95 years ago are free. Check both, because the site can be opened anywhere.
2. **Is the scan or photo free too?** Look at the licence on the page of that exact file, not only at the age of the artwork.
3. **Is it the original?** A restored, recoloured or redrawn modern edition can have its own copyright, even when the old deck is free.
4. **Does the owner have rules of its own?** Some museums limit the use of their photos. Italy can ask for permission and a fee for commercial use of pictures of state-owned works.
5. **Is a name protected?** A deck can be free to show while its name is a trademark. Never use such a name for the app or a product.
6. **Is it new art?** Drawing in an old style is fine; copying a protected picture is not, even when redrawn by hand or made with AI. For commissioned art, get written permission to publish and change it. For AI images, check the terms of the tool.

| Licence on the file | May we use it? |
|---|---|
| Public domain, CC0 | Yes |
| CC BY | Yes, with the maker's name and a link to the licence |
| CC BY-SA | Yes, with the same credit, and our version has to carry the same licence |
| Anything with NC (non-commercial) | No, it would block ever earning money with the app |
| Anything with ND (no derivatives) | No, converting to SVG changes the work |
| "All rights reserved", or no licence stated | No, unless the owner gives written permission |

Then add a line to the [register](#licence-register) in the same change as the art, and list the sources under References in the plan of the deck.

### Planned decks

None at the moment. When a new deck is planned, answer the questions above first and write the result here, before any card is made.

The Thoth Tarot is [not included](#not-included-thoth-tarot), because its paintings are still protected.

### Licence register

Everything in the project that came from somewhere else, or was made from it.

| Item | Source | Licence | Checked |
|---|---|---|---|
| Rider-Waite-Smith, 78 cards | [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(Geldard)), Pamela Colman Smith (died 1951), published 1909 | Public domain, stated on all 78 files | 28 December 2026 |
| Rider-Waite-Smith, card back | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Waite%E2%80%93Smith_Tarot_Roses_and_Lilies_cropped.jpg) | Public domain | 28 December 2026 |
| Tarot de Marseille, 78 cards and card back | [Yale University Library](https://collections.library.yale.edu/catalog/32296393), Beinecke, Cary Collection FRA166, Jean-Pierre Payen, Avignon 1713 | Artwork about 300 years old; photos free "for any purpose" under Yale's [open access policy](https://guides.library.yale.edu/openaccess) | 28 December 2026 |
| Visconti-Sforza, the 74 surviving cards | [David Madore's scans](http://www.madore.org/~david/weblog/d.2003-09-17.0234.html), Bonifacio Bembo and workshop, Milan, about 1450 to 1480 | Artwork more than 500 years old; scans stated to be in the public domain, free "for any purpose" | 28 December 2026 |
| Visconti-Sforza, the four lost cards and the card back | Our own designs, made from forms and figures of the surviving cards | Our own, on a public domain source | 28 December 2026 |
| Visconti-Sforza, models for The Devil | [The Inferno](https://commons.wikimedia.org/wiki/File:Giovanni_da_Modena_-_The_Inferno,_cropped.jpg), Giovanni da Modena (died about 1455), San Petronio, Bologna, about 1410. Trident after the [Rosenwald sheet](https://commons.wikimedia.org/wiki/File:Italian_15th_Century,_Playing_Cards,_15th_century,_NGA_41321.jpg), Italy, about 1500 | Public domain, both. Drawn new after them, no photo is used | 28 December 2026 |
| Sola Busca, 78 cards | [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Sola-Busca_tarot_deck), Nicola di maestro Antonio, coloured in Venice in 1491 | Public domain, stated on all 78 files | 28 December 2026 |
| Sola Busca, card back | Our own drawing, after the museum's words "dipinto a finto porfido" (painted to look like porphyry) | Our own | 28 December 2026 |
| Archive pictures, `originals.jpg` in the four deck folders | The scans and photos of the four decks above, most of them made smaller | Same as those scans and photos. The caution about [selling](#copyright) Visconti-Sforza and Sola Busca pictures applies here too | 28 December 2026 |
| Title lettering, logo, icons, share picture | Made from the Rider-Waite-Smith cards above | Public domain source | 28 December 2026 |
| Marseille page: title lettering, lines and drops | Made from the Tarot de Marseille cards above | Same as those cards | 28 December 2026 |
| Visconti-Sforza page: title lettering and gold pattern | Drawn after the Visconti-Sforza cards above | Same as those cards | 28 December 2026 |
| Sola Busca page: title lettering, landscape, column, tree and clouds | Cut out of the Sola Busca cards above, or drawn after them | Same as those cards | 28 December 2026 |
| Buttons on all pages, signs beside the cards | Drawn for this project | Our own | 29 December 2026 |
| Card texts in `info/` | Written for this project. The facts come from the pages listed under each text | Our own words | 29 December 2026 |
| IM Fell English | Igino Marini | SIL Open Font License 1.1 | 28 December 2026 |
| Aileron, the lettering beside the cards on the archive pictures | [Dot Colon](https://dotcolon.net/fonts/aileron), built into Pillow | CC0 | 28 December 2026 |
| Pixelify Sans, only in `backups/` | The Pixelify Sans Project Authors | SIL Open Font License 1.1 | 28 December 2026 |
