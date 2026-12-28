# Plan: Rider-Waite-Smith Cards

**Started:** 27 December 2026, 22:45
**Status:** Done on 28 December 2026. This plan was written down afterwards, from the work as it was done.

## Goal

All 78 Rider-Waite-Smith cards and their back as SVG files: detailed and sharp at any size, but small enough not to waste storage.

## Requirements

| Part | Decision |
|---|---|
| Artwork | The original 1909 style by Pamela Colman Smith: ink lines with flat colours |
| Format | Pure vector SVG, no embedded images and no filters |
| File name | The card's name, for example `the-moon.svg` and `ace-of-cups.svg` |
| Folder | `assets/rider-waite-smith/`, one folder per art style so other decks can be added later |
| Card back | The original 1909 "Roses & Lilies" design, `card-back.svg` |
| Canvas | 700 × 1200 (7:12) for every file |

## Approach

The cards are converted from scans of a 1909 deck, not redrawn, so the lines stay true to the original.

1. **Find the sources.** Public domain scans of the 78 cards and the back on Wikimedia Commons.
2. **Separate each scan into two layers:** black ink lines on top, colours below.
3. **Clean the colours.** Printing dots and fine hatching become solid areas; paper stains and dust are removed.
4. **Trace both layers** into vector paths.
5. **Compress** with SVGO.
6. **Compare every card with its scan** and correct the ones that differ.

## Steps

- [x] Compare the available scans and choose one complete deck
- [x] Test the conversion on The Moon, Death, Nine of Pentacles and The Sun
- [x] Convert all 78 cards
- [x] Convert the card back and remove the yellowing of the paper
- [x] Check the cards against the scans and fix what was wrong
- [x] Convert everything again with the corrected script, so the deck is consistent
- [x] Save the scripts in `tools/tarot-svg/` so the deck can be rebuilt
- [x] Put all original cards into one archive picture
- [x] Collect the references on meaning, history, form, art and licence

## Problems found and fixed

| Problem | Example |
|---|---|
| White edges leaking into the picture | Five of Cups, King of Wands, The Lovers |
| Colours lost or shifted | The yellow building in Four of Pentacles, one leg in Page of Wands |
| Wrong colours in small gaps | The Empress's lips and the pomegranates on her dress |
| Dark red patterns read as black | The flowers on the dress in Nine of Pentacles |
| Paper stains and dust | 23 cards, for example a green spot on the cheek of the Queen of Cups |

## Result

| Check | Result |
|---|---|
| Files | 79: 78 cards and the back |
| Size | 197 KB on average, 419 KB at most, 15.2 MB in total (about 5.8 MB gzipped) |
| Compared with WebP at 1400 px | Smaller on every card measured in the first test: The Moon was 161 KB against 535 KB |
| Rebuilding from the scripts | Three files tested (The Moon, Three of Swords, card back), all identical to the saved ones |
| Archive picture | [originals.jpg](../assets/rider-waite-smith/originals.jpg): the 78 original cards and the back, 8970 × 6468 px, 24.4 MB |

How to rebuild the deck is described in the [README](../README.md#how-the-rider-waite-smith-deck-was-made).

## References

Checked on 28 December 2026. Sacred Texts, World of Playing Cards and the Morgan Library do not allow automated reading, so what is said about their pages comes from search results.

### Meaning

- **A. E. Waite, *The Pictorial Key to the Tarot* (1910).** The official book, by the man who planned the deck. [Part 2](https://en.wikisource.org/wiki/The_Pictorial_Key_to_the_Tarot/Part_2) explains the pictures of the 22 trumps, and [Part 3](https://en.wikisource.org/wiki/The_Pictorial_Key_to_the_Tarot/Part_3) gives the upright and reversed meanings of all 78 cards. [Sacred Texts](https://sacred-texts.com/tarot/pkt/) has a second copy with the pictures.
- **The app may use this text.** It is in the public domain in the United States, and in every country where copyright ends 70 years after the author's death: Waite died in 1942.

### History

- **Victoria and Albert Museum, [A history of tarot cards](https://www.vam.ac.uk/articles/tarot-cards):** a card game in 15th-century Italy, used for fortune-telling from the late 18th century, up to this deck.
- **Wikipedia, [Rider–Waite Tarot](https://en.wikipedia.org/wiki/Rider%E2%80%93Waite_Tarot):** published in London in 1909 by William Rider & Son, drawn by Pamela Colman Smith on Waite's instructions.
- **Books:** K. Frank Jensen, [*The Story of the Waite-Smith Tarot*](https://www.aeclectic.net/tarot/books/story-waite-smith/), about the deck and its four early editions. Stuart R. Kaplan and others, *Pamela Colman Smith: The Untold Story* (U.S. Games Systems, 2018), about the artist.

### Form

- **World of Playing Cards, [early editions](https://wopc.co.uk/tarot/rider-waite/rider-waite-early-editions):** the first edition, December 1909 to April 1910, had the "Roses & Lilies" back that we use. Later printings have a crackle pattern.
- **World of Playing Cards, [details compared](https://wopc.co.uk/tarot/rider-waite/details-compared):** how the same card differs between printings.
- **Numbers:** Strength is 8 and Justice is 11. Waite exchanged the two; older decks have them the other way round.

### Art

- **Whitney Museum of American Art, [Pamela Colman Smith](https://whitney.org/artists/1238):** British artist, 1878 to 1951, best known for this deck.
- **Public Domain Review, [The Sola Busca Tarot Deck](https://publicdomainreview.org/collection/sola-busca/):** photographs of this Italian deck of 1491 were shown at the British Museum in 1908, and nearly a dozen of Smith's cards follow its pictures. The [Morgan Library](https://www.themorgan.org/exhibitions/online/tarot/12) also thinks that she studied them there.

### Licence

- **The scans** are on Wikimedia Commons: [the 78 cards](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(Geldard)) and [the back](https://commons.wikimedia.org/wiki/File:Waite%E2%80%93Smith_Tarot_Roses_and_Lilies_cropped.jpg). Every file is marked as public domain.
- **The artwork** was published in 1909, so it is free in the United States. Smith died in 1951, so it has also been free since 2022 where copyright lasts [70 years after the artist's death](https://www.gov.uk/copyright/how-long-copyright-lasts).
- **Scans of free artwork** are free as well in the European Union: [Directive 2019/790, Article 14](https://www.legislation.gov.uk/eudr/2019/790/article/14).
- **The dispute:** U.S. Games Systems claims rights in its own edition of 1971. How far they go is [debated](https://wildhunt.org/2021/01/rider-waite-smith-tarot-deck-may-enter-public-domain.html). We use only the scans above, never that edition.
- **The name "Rider-Waite"** is a trademark, see [Copyright](../README.md#copyright).

This is a working check, not legal advice.
