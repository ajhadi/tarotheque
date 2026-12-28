# Plan: Tarot de Marseille Cards

**Started:** 28 December 2026
**Status:** Done on 28 December 2026.

## Goal

A complete Tarot de Marseille, 78 cards and a card back, as SVG files. It has to follow a real historical deck, and we have to be allowed to use it.

## What we learned

### The art

- **Technique:** black lines printed from a woodblock, then flat colours brushed on through stencils. That is why colours often miss the lines a little.
- **Colours:** few and strong. This deck uses red, yellow, light blue, dark green, flesh and near black on bare paper.
- **Contents:** 21 numbered trumps and the Fool, plus four suits of 14: batons, cups, swords and coins. Each suit has ten number cards, Valet, Knight, Queen and King.
- **Number cards have no scenes,** only the suit signs with flowers and leaves between them.
- **Numbers and names:** Roman numerals written out (IIII, VIIII, XVIIII), old French names with V for U. Justice is VIII and Strength is XI. Card XIII has no name.
- **Two families.** The International Playing-Card Society describes [Type I](https://i-p-c-s.org/pattern/PS001.pdf) and [Type II](https://i-p-c-s.org/pattern/PS002.pdf):

| Card | Type I, our deck | Type II, most decks sold today |
|---|---|---|
| The Fool | LE FOL | LE MAT |
| The Emperor | Also has a small Arabic 4 | No Arabic number |
| The Lovers | Cupid is blindfolded and flies to the left | Cupid can see and flies to the right |
| Justice | Has wings | The wings became the back of the throne |
| The Devil | A face on the belly, large wings | Empty belly |
| The Tower | Flames go from the tower to the Sun | Flames come from the Sun |
| The Moon | Full face | Face in profile |
| The World | A standing figure with a cape | A dancing woman with a scarf |

### The licence

| Source | May we use it? | Why |
|---|---|---|
| **Jean-Pierre Payen, Avignon 1713, Yale University Library** | **Yes, chosen** | The artwork is about 300 years old. Yale's [open access policy](https://guides.library.yale.edu/openaccess) says: "Open access digital images may be used by anyone for any purpose." |
| Nicolas Conver, Marseille 1760, National Library of France | No | The library charges for [commercial use of its pictures](https://www.bnf.fr/fr/faire-une-utilisation-commerciale-dune-reproduction) |
| CBD Tarot de Marseille by Yoav Ben-Dov | No | A modern redrawing under a [non-commercial licence](https://cbdtarot.com/about/share-and-use/) |
| Grimaud (Paul Marteau, about 1930) and modern shop editions | No | Modern artwork with its own copyright. Never traced |

The chosen deck is number FRA166 in the Cary Collection of Playing Cards, [Beinecke Rare Book & Manuscript Library](https://collections.library.yale.edu/catalog/32296393). The Two of Coins carries the maker's name and the year 1713. Yale dates this copy to about 1760, with a question mark.

This is a working check, not legal advice.

## Requirements

| Part | Decision |
|---|---|
| Artwork | The lines of the Payen woodcut, all cards and the back from this one deck |
| Colours | The seven stencil colours of the deck, flat and clean, on one cream paper colour |
| Lettering | The original old French names and spelling, as printed |
| Format, names, canvas | As in the [file specification](../README.md#file-specification): the same 79 names as every deck |
| Folder | `assets/tarot-de-marseille/` |
| Suits | Batons are `wands`, coins are `pentacles`; Valet is `page` |

## Approach

The cards are converted from the photos, not redrawn, so the lines stay those of the original.

1. **Download** the 15 sheets in full size and cut the cards out.
2. **Straighten** every card on its printed frame and give the paper the same colour everywhere.
3. **Separate ink and paint.** Dark paint must not be read as black print.
4. **Smooth the lines along their own direction,** so that worn print becomes one clean line.
5. **Give every enclosed area one flat colour.**
6. **Correct each card by hand** where the print is damaged or a colour ran out. All corrections are written down in `touch.py`.
7. **Trace** to vector paths and compress with SVGO.
8. **Compare every card with its photo.**

## Steps

- [x] Study the pattern sheets and choose a deck we may use
- [x] Download the sheets, cut out and straighten all cards
- [x] Test the conversion on a few difficult cards
- [x] Convert all 78 cards
- [x] Draw the card back from the average of all its repeats
- [x] Compare the cards with the photos and correct them
- [x] Check all files against the specification and in the browser
- [x] Switch the deck on in the library page
- [x] Save the scripts in `tools/tarot-marseille/`

## Repairs

The cards are more than 250 years old. These parts were completed, always with letters or shapes from the same deck:

| Damage | Repair |
|---|---|
| Numbers cut off or worn on III, IIII, VI, XI and XX | Rebuilt with letters from The Star |
| Letters missing in LA LVNE, LE MONDE, L'ERMITE, FORCE, VALET DE BASTONS, and the Knight and Queen of Coins | Letters copied from the same or another card |
| Torn corner on The Chariot | Mirrored from the other half |
| Torn corners on the Queen of Coins, Six of Cups and Seven of Coins | Background and frame closed |
| Pencil notes, stains and later scribbles | Removed |

Two misprints were kept because they belong to the deck: Justice is numbered "IIIV", and the number of The Hanged Man reads backwards.

## Problems found and fixed

| Problem | Example |
|---|---|
| Dark green and navy paint read as black ink | The coats of the Hermit and the Pope |
| Print grain turned into speckles in black areas | The ground in Death and below the four Knights |
| Colours running into the background | Cups and coins on most number cards |
| Stripes of the staff bundles lost | Five to Ten of Wands: measured along the staves and drawn again |
| The bottom frame line matched to the feet of the letters | Knights of Wands and Swords |

## Result

| Check | Result |
|---|---|
| Files | 79: 78 cards and the back |
| Size | 79 KB on average, 126 KB at most, 6.1 MB in total (about 2.5 MB gzipped) |
| File specification | All 79 files pass: names, canvas, corners, no embedded images or filters |
| Library page | 78 of 78 cards load, no errors, Justice and Strength in the right places |
| Rebuilding from the scripts | Five files tested (The Fool, Two of Cups, Eight of Wands, Queen of Wands, card back), all identical |

How to rebuild the deck is described in the [README](../README.md#how-the-tarot-de-marseille-deck-was-made).
