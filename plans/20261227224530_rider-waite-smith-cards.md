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

How to rebuild the deck is described in the [README](../README.md#how-the-rider-waite-smith-deck-was-made).
