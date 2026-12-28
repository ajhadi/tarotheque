# Plan: Visconti-Sforza Cards

**Started:** 28 December 2026
**Status:** Done

## Goal

A complete Visconti-Sforza Tarot, 78 cards and a card back, as SVG files. It has to follow the real 15th-century deck, and we have to be allowed to use it.

## What we learned

### The deck

- **What it is:** the most complete of the tarot decks painted for the dukes of Milan, made around 1450 to 1480 for Francesco Sforza and Bianca Maria Visconti. It is one of the oldest tarot decks in the world.
- **Who painted it:** Bonifacio Bembo and his workshop. Six trumps are by a later, second painter: Strength, Temperance, The Star, The Moon, The Sun and The World. Sources disagree on how many of these are replacements and who made them; Antonio Cicognara is named most often.
- **Where it is:** 35 cards in the [Morgan Library, New York](https://www.themorgan.org/manuscript/158525), 26 in the [Accademia Carrara, Bergamo](https://lacarrara.it/en/mostra/tarot-2026/) and 13 with the Colleoni family.
- **74 of 78 cards survive.** The Devil, The Tower, Three of Swords and Knight of Coins are lost. Every deck in the shops has modern replacements for them.
- **The cards have no names and no numbers.** They are about 175 × 87 mm, tall and narrow.

### The art

There are three kinds of cards:

| Kind | Cards | What it looks like |
|---|---|---|
| Figures by Bembo | 14 trumps, 15 court cards | Flat, elegant figures with calm faces. Gold leaf behind them, pressed with a lozenge lattice, small suns and a border of rosettes. Blue frame |
| Figures by the second painter | 6 trumps | Softer bodies with fine shading. Dark hills with gold light, green meadow, a red cliff edge at the bottom |
| Number cards | 39 | Cream ground with ivy and blue and red flowers. Gold suit signs. Red frame with a thin green line. No scenes |

- **Gold on gold:** many clothes, crowns, cups and coins are gold leaf with pressed lines. In photos they almost disappear, but the lines are still there.
- **Each suit has its own clothes:** suns for Cups, blue ribbons in a ring pattern for Coins, dark blue pleats for Staves, armour for Swords.
- **Family signs:** three linked rings, a crown with palm and laurel branches, and the motto "a bon droyt" (with good right) on the ribbons. The Two of Cups says "amor myo" instead.
- **Two number cards are by another hand:** Three of Coins and Three of Staves have different leaves and an orange inner line.

### The licence

| Source | May we use it? | Why |
|---|---|---|
| **The artwork itself** | **Yes** | More than 500 years old, so it is in the public domain |
| **David Madore's scans of the 74 cards** | **Yes, chosen** | He [states](http://www.madore.org/~david/weblog/d.2003-09-17.0234.html) that they are in the public domain and free to copy "for any purpose". [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Pierpont_Morgan-Bergamo_Visconti-Sforza_Tarot) marks them the same way |
| Photos on the Morgan Library's site | No | Its [terms](https://themorgan.org/node/7) allow personal and non-commercial use only |
| Photos of the Accademia Carrara | No | Publishing or selling them needs the museum's [permission](https://lacarrara.it/en/collections/request-for-photographic-documentation/) |
| Modern replacements of the four lost cards | No | New artwork with its own copyright, also those in shop editions and the 2026 ones by Alessandro Pessoli. We never opened them as a reference |

**One caution:** Italy can ask for permission and a fee when pictures of works in its museums are used commercially, even when the works are old. Before selling anything made with this deck, ask the Accademia Carrara about its 26 cards.

This is a working check, not legal advice.

## Requirements

| Part | Decision |
|---|---|
| Artwork | Follows the original cards: same figures, clothes, objects and places |
| The four lost cards | Our own design in the style of the deck, built from its own figures and patterns |
| Condition | Shown as new: no pin holes, scratches, worn grass or lost paint |
| Gold | One clear gold, with the pressed pattern visible |
| Names and numbers | None, like the originals |
| Format, names, canvas | As in the [file specification](../README.md#file-specification): the same 79 names as every deck |
| Folder | `assets/visconti-sforza/` |
| Suits | Staves are `wands`, coins are `pentacles`; knave is `page` |

## Approach

The original cards are narrower than ours (about 1:2, ours are 7:12), so the scene is widened, never the people.

1. **Figures:** the painted parts are converted from the scans. The paint grain is smoothed along the direction of the brush, then reduced to clean colour steps.
2. **Gold clothes and objects:** drawn again from enlarged, enhanced views, with the original patterns.
3. **Gold ground, frames, meadows and platforms:** drawn new as clean vectors.
4. **Number cards:** drawn new, following the place and colour of every object, flower and ribbon on the original.
5. **Lost cards and card back:** designed last, when all parts of the style exist.
6. **Compare every card with its scan.**

## Steps

- [x] Study the deck, its history and its licence
- [x] Get the 74 scans we may use and look at every card
- [x] Test the conversion on a few cards
- [x] Draw the gold ground and the frames
- [x] Convert the 35 figure cards
- [x] Draw the 39 number cards
- [x] Design the four lost cards and the card back
- [x] Compare the cards with the scans and correct them
- [x] Check all files against the specification and in the browser
- [x] Switch the deck on in the library page
- [x] Save the scripts in `tools/`

## Decisions made while drawing

- **Armour:** the silver has turned black. It is drawn as steel, with the plates and rivets that can still be seen.
- **Hats of the Knave and Knight of Swords:** the dark shapes are green feathers, now almost black.
- **Shields:** the one of the King of Swords shows a lion with a halo and a book. The signs on the horse of the Knight of Swords cannot be read any more, so its shields are plain wine red.
- **Nothing is covered or left out:** Cupid on The Lovers and the children on The Sun and The World are naked, as on the originals. The first version gave them a cloth; it was taken off again, because the deck should show the original art.
- **Worn faces:** the green underpaint shows through on many cards. Skin is brought back to a warm colour, the drawing of the faces is not changed.

### The lost cards and the back

No old picture of them exists. They are our own designs, and none of the modern replacements was opened or copied.

| Card | Made from |
|---|---|
| The Devil | A horned figure on a pedestal of the deck, with two small chained people from other cards |
| The Tower | A tower in the brick and stone of The World, struck by fire from the sun, with two falling figures from other cards |
| Three of Swords | The swords, ribbon and plants of the other Swords cards |
| Knight of Coins | The rider of the Knight of Cups turned round, with the ribbon cloth and the coin of his own suit |
| Card back | Blue with gold suns, three linked rings, and a crown with palm and laurel, the signs of the family. It looks the same both ways |

## Result

296 KB on average, 605 KB at most, 23.9 MB in total (about 8.3 MB gzipped).

| Check | Result |
|---|---|
| 79 files with the standard names, pure vectors, correct canvas and titles, transparent corners | Pass |
| All 74 surviving cards next to their scans: figures, objects, number of signs, flowers, ribbons | Pass |
| All 79 cards look the same before and after compression | Pass, after two repairs: SVGO had dropped a line width of 1 and dots of length 0 |
