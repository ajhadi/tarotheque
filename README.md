# Tarotheque

A tarot card project. The current focus is the **card artwork**; the app comes later.

<p>
  <img src="assets/rider-waite-smith/the-moon.svg" alt="The Moon" width="150">
  <img src="assets/rider-waite-smith/the-empress.svg" alt="The Empress" width="150">
  <img src="assets/rider-waite-smith/ace-of-cups.svg" alt="Ace of Cups" width="150">
  <img src="assets/rider-waite-smith/card-back.svg" alt="Card back" width="150">
</p>

## Project rules

- **Everything in this project is written in English:** page text, documentation, plans, code comments and file names.
- **Every page is responsive.** It must work well on both desktop and mobile, with mouse, touch and keyboard.
- **One art style, one folder** inside `assets/`.
- **Check the licence before adding any art,** illustration, font or icon. See [Before adding new art](#before-adding-new-art). If it is not clear that we may use it, it does not go in.
- **Plans** live in `plans/` and are named `yyyyMMddHHmmss_plan-name.md`, using the time the plan was made.

## Library page

Open [index.html](index.html) in a browser to see the whole deck. The background is kept plain and takes its colours and lettering from the cards. It needs no server and no internet connection.

- The list on the left switches between decks. On phones and tablets it is a strip above the cards. Decks without cards yet are disabled and marked "Coming soon".
- The 78 cards lie face down in 6 rows of 13. The rows drift slowly in alternating directions and loop.
- Hovering flips 5 cards: the one under the cursor and its neighbours above, below, left and right.
- A few random cards also flip open and closed on their own, taking turns.
- Any row can be slid left or right by hand: drag it with the mouse, swipe it, or scroll sideways on a trackpad.
- **Open all** turns every card face up and keeps it that way, until **Close all**. The page always starts with the cards face down.
- Clicking a card makes it fly to the front, turning on the way. Closing it sends it back to its place.
- **Pause** stops the rows, **Play** starts them again.
- On a touch screen, tap to turn the cards and tap again to enlarge one.

Keep `index.html` next to the `assets` folder, because it loads the card images from there. Speed, flip range and the number of random cards are constants at the top of its script.

Earlier versions of the page are kept in `backups/`. The design is described in [plans/20261228015904_library-tarot.md](plans/20261228015904_library-tarot.md).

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

### Classic styles planned

The library page lists all five. Only Rider-Waite-Smith can be opened for now. Each style will get a background that matches its cards.

To switch a style on, put its cards in its folder under `assets/`, then add an `about` text to its line in `DECKS` at the top of the script in `index.html`.

| Style | What defines it | Folder | Status |
|---|---|---|---|
| **Rider-Waite-Smith** (1909) | Clear ink lines, with a narrative scene on every Minor Arcana card. The most common standard for beginners and the usual reference for readings. | `rider-waite-smith` | Done |
| **Tarot de Marseille** | Woodcut with bold black lines and classic primary or pastel colours. The number (pip) cards have no story scenes, so reading them relies on numerology and intuition. | `tarot-de-marseille` | Planned |
| **Visconti-Sforza** (mid-15th century) | Hand-painted in an early Renaissance style on gold and silver grounds. Aristocratic in mood, with compositions that are rather flat yet expressive. | `visconti-sforza` | Planned |
| **Sola Busca** (1491) | An early example of copper engraving across a complete deck, with historical and legendary figures. Its symbolism influenced the compositions of later decks. | `sola-busca` | Planned |
| **Thoth Tarot** | Esoteric, full of astrological, alchemical and Kabbalistic symbols, with sharper and more abstract colour work. | `thoth` | Planned, check rights first |

Before starting each one:

- **Tarot de Marseille:** Justice is VIII and Strength is XI, the reverse of Rider-Waite-Smith. File names stay the same; only the numbering differs.
- **Visconti-Sforza:** no complete deck survives. The best-known one is missing The Devil, The Tower, Three of Swords and Knight of Coins, so those four need a new design.
- **Sola Busca:** most of its trumps are named figures rather than the usual Major Arcana, so decide how they map to our file names.
- **Thoth Tarot:** the paintings are by Lady Frieda Harris, who died in 1962, so they are probably still under copyright in many countries. Do not trace them. Get permission, or draw original art in a similar spirit.

## File names

A file is named after its card: lower case, with hyphens instead of spaces. Every deck uses the same names, so an app can switch decks by switching folders.

| Group | Pattern | Examples |
|---|---|---|
| 22 Major Arcana | `<card-name>.svg` | `the-fool.svg`, `wheel-of-fortune.svg` |
| 56 Minor Arcana | `<rank>-of-<suit>.svg` | `ace-of-cups.svg`, `queen-of-swords.svg` |
| Card back | `card-back.svg` | |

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

## File specification

| Rule | Value |
|---|---|
| Format | Pure vector SVG, with no embedded PNG/JPG and no filters (blur, glow, noise) |
| Canvas | `viewBox="0 0 700 1200"` (7:12), without `width` and `height` attributes |
| Corners | Already rounded, transparent outside |
| Card name and number | Part of the artwork |
| Size (Rider-Waite-Smith) | 197 KB on average, 419 KB at most, 15.2 MB in total (about 5.8 MB gzipped) |

## Using the cards

```html
<img src="assets/rider-waite-smith/the-moon.svg" alt="The Moon" width="350" loading="lazy">
```

- **Reversed cards:** rotate with CSS, `transform: rotate(180deg)`. No second file needed.
- **Keep the card back upright.** Its pattern is not symmetrical, so a rotated back would give away a reversed card.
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

## Copyright

- The Rider-Waite-Smith artwork was published in 1909, and Commons marks every scan used here as public domain.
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

Then add a line to the [register](#licence-register) in the same change as the art.

### Planned decks

| Deck | May we make it? | What to watch |
|---|---|---|
| Tarot de Marseille | Yes, from an 18th-century original | Many decks on sale are modern restorations with their own copyright |
| Visconti-Sforza | Probably, check each photo | The cards are free, but the museums that hold them have rules for their photos. The four missing cards need our own design, not a copy of a modern replacement |
| Sola Busca | Probably, check each photo | The complete deck belongs to the Italian state, so see point 4 |
| Thoth Tarot | **No, not without permission** | Lady Frieda Harris died in 1962, so in countries with the 70-year rule it is protected until the end of 2032 |

### Licence register

Everything in the project that came from somewhere else, or was made from it.

| Item | Source | Licence | Checked |
|---|---|---|---|
| Rider-Waite-Smith, 78 cards | [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(Geldard)), Pamela Colman Smith (died 1951), published 1909 | Public domain, stated on all 78 files | 28 December 2026 |
| Rider-Waite-Smith, card back | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Waite%E2%80%93Smith_Tarot_Roses_and_Lilies_cropped.jpg) | Public domain | 28 December 2026 |
| Title lettering, logo, icons, share picture | Made from the Rider-Waite-Smith cards above | Public domain source | 28 December 2026 |
| IM Fell English | Igino Marini | SIL Open Font License 1.1 | 28 December 2026 |
| Pixelify Sans, only in `backups/` | The Pixelify Sans Project Authors | SIL Open Font License 1.1 | 28 December 2026 |
