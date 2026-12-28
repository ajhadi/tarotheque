# Plan: Visconti-Sforza Cards

**Started:** 28 December 2026
**Status:** Done, with [open points](#open-points)

## Goal

A complete Visconti-Sforza Tarot, 78 cards and a card back, as SVG files. It has to follow the real 15th-century deck, and we have to be allowed to use it.

## Open points

Noted on 29 December 2026.

- [x] **The heads of two court cards.** In the paintings both wear a wide gold hat with pressed flowers. Gold on gold hardly shows in the scans, so our versions missed it, and the heads looked flat and cut off. Hat, hair, face and collar are now drawn again after the paintings. The rest of the cards is as before.
  - [Page of Coins](../assets/visconti-sforza/page-of-pentacles.svg): had no hat. The brim slants down behind the head and carries a row of whirl flowers. The collar is dark cloth, not gold.
  - [King of Coins](../assets/visconti-sforza/king-of-pentacles.svg): wore a crown. The hat has a turned-up brim with a flower and a feathery trim. The staff lost its gold knob, which is not in the painting and stood where the hat is.
- [ ] **The same mistake elsewhere?** Look for gold objects on the gold ground of the 20 trumps that survive. `tools/tarot-visconti/relief.py` brings out the pressed lines.

## What we learned

### The deck

- **What it is:** the most complete of the tarot decks painted for the dukes of Milan, made around 1450 to 1480 for Francesco Sforza and Bianca Maria Visconti. It is one of the oldest tarot decks in the world.
- **Who painted it:** Bonifacio Bembo and his workshop. Six trumps are by a later, second painter: Strength, Temperance, The Star, The Moon, The Sun and The World. Sources disagree on how many of these are replacements and who made them; Antonio Cicognara is named most often.
- **Where it is:** 35 cards in the [Morgan Library, New York](https://www.themorgan.org/manuscript/158525), 26 in the [Accademia Carrara, Bergamo](https://lacarrara.it/en/mostra/tarot-2026/) and 13 with the Colleoni family.
- **74 of 78 cards survive.** The Devil, The Tower, Three of Swords and Knight of Coins are lost. Every deck in the shops has modern replacements for them.
- **The cards have no names and no numbers.** They are 173 × 87 mm, tall and narrow.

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
| Modern replacements of the four lost cards | No | New artwork with its own copyright, also those in shop editions and the 2026 ones by Alessandro Pessoli. A few were looked at for ideas: four Devils (big horns, bat wings, a direct stare) and one Tower (falling men with their heads seen from the side). Nothing was traced or copied |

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
- [x] Draw The Devil again after a fresco of the period, and the two falling men of The Tower
- [x] Compare the cards with the scans and correct them
- [x] Check all files against the specification and in the browser
- [x] Switch the deck on in the library page
- [x] Save the scripts in `tools/`
- [x] Put all surviving original cards into one archive picture
- [x] Collect the references on meaning, history, form, art and licence

## Decisions made while drawing

- **Armour:** the silver has turned black. It is drawn as steel, with the plates and rivets that can still be seen.
- **Hats of the Knave and Knight of Swords:** the dark shapes are green feathers, now almost black.
- **Shields:** the one of the King of Swords shows a lion with a halo and a book. The signs on the horse of the Knight of Swords cannot be read any more, so its shields are plain wine red.
- **Nothing is covered or left out:** Cupid on The Lovers and the children on The Sun and The World are naked, as on the originals. The first version gave them a cloth; it was taken off again, because the deck should show the original art.
- **Worn faces:** the green underpaint shows through on many cards. Skin is brought back to a warm colour, the drawing of the faces is not changed.

### The lost cards and the back

No old picture of them exists, so they are our own designs. Nothing was copied from the modern replacements.

| Card | Made from |
|---|---|
| The Devil | A seated giant with blue-black hair, yellow eyes and horny plates on his belly, after the [Lucifer of Giovanni da Modena](https://commons.wikimedia.org/wiki/File:Giovanni_da_Modena_-_The_Inferno,_cropped.jpg) in Bologna. The trident follows the [Rosenwald sheet](https://commons.wikimedia.org/wiki/File:Italian_15th_Century,_Playing_Cards,_15th_century,_NGA_41321.jpg). The two chained souls in the fire are people from Judgement |
| The Tower | A tower in the brick and stone of The World, struck by fire from the sun. The two men fall head first, away from the wall. One wears the shirt of The Hanged Man, the other is the man from Strength. Their heads are the Knight of Cups and the Page of Wands, whose faces are painted from the side and stay clear at this small size |
| Three of Swords | The swords, ribbon and plants of the other Swords cards |
| Knight of Coins | The rider of the Knight of Cups turned round, with the ribbon cloth and the coin of his own suit |
| Card back | Blue with gold suns, three linked rings, and a crown with palm and laurel, the signs of the family. It looks the same both ways |

## Result

302 KB on average, 661 KB at most, 24.5 MB in total (about 8.5 MB gzipped).

| Check | Result |
|---|---|
| 79 files with the standard names, pure vectors, correct canvas and titles, transparent corners | Pass |
| All 74 surviving cards next to their scans: figures, objects, number of signs, flowers, ribbons | Pass. The heads of the Page and the King of Coins were corrected on 29 December 2026. Gold objects on the gold ground of the trumps are still to be checked, see [Open points](#open-points) |
| All 79 cards look the same before and after compression | Pass, after two repairs: SVGO had dropped a line width of 1 and dots of length 0 |

**Archive picture:** [originals.jpg](../assets/visconti-sforza/originals.jpg) shows the 74 original cards, 7780 × 6468 px, 19.4 MB. The places of the four lost cards are empty.

## References

Checked on 28 December 2026. The pages of the Morgan Library, the Metropolitan Museum, the National Gallery of Art, World of Playing Cards, the Lombardy record and *Artibus et Historiae* could not be opened automatically, so what is said about them comes from search results.

### Meaning

- **Made for a game, not for fortune-telling:** Metropolitan Museum of Art, [Before Fortune-Telling: The History and Structure of Tarot Cards](https://www.metmuseum.org/perspectives/tarot-2). The link with the occult came centuries later.
- **The oldest list of the trumps** is in a sermon against gambling, written between about 1450 and 1500: [Vanderbilt-Steele manuscript](https://collections.library.vanderbilt.edu/repositories/2/archival_objects/261035). Robert Steele published it in 1900 in [A Notice of the Ludus Triumphorum](https://zenodo.org/records/1573246).
- **The trumps as a triumphal procession,** after Petrarch's poem *Trionfi*: Gertrude Moakley, *The Tarot Cards Painted by Bonifacio Bembo for the Visconti-Sforza Family* (New York Public Library, 1966). Her general idea found support, her explanations of single cards less so: [summary](https://en.wikipedia.org/wiki/Gertrude_Moakley). Paolo Plebani, who led the 2026 exhibition in Bergamo, also [points to Petrarch](https://www.nga.gov/about/annual-reports/center-46/paolo-plebani).
- **The family signs:** three linked diamond rings for the Sforza, the crown of Milan with palm and laurel for the Visconti: [Morgan Library, record of the deck](https://www.themorgan.org/manuscript/158525).

### History

- **Morgan Library & Museum, New York:** the [record of its 35 cards](https://www.themorgan.org/manuscript/158525), MS M.630, bought in 1911. Its 2026 exhibition, [Tarot! Renaissance Symbols, Modern Visions](https://www.themorgan.org/exhibitions/online/tarot), dates the deck to about 1456 to 1458.
- **Accademia Carrara, Bergamo:** its 2026 exhibition, [Tarocchi. Le origini, le carte, la fortuna](https://lacarrara.it/en/mostra/tarot-2026/), about seven centuries of tarot.
- **Michael Dummett, *The Visconti-Sforza Tarot Cards*** (George Braziller, New York, 1986): the main book about this deck.
- **Wikipedia:** [Visconti-Sforza Tarot](https://en.wikipedia.org/wiki/Visconti-Sforza_Tarot) and [Bonifacio Bembo](https://en.wikipedia.org/wiki/Bonifacio_Bembo).

### Form

- **Size and material:** heavy cardboard, 173 × 87 mm, in the Morgan Library's record above.
- **The other two decks of the group:** Yale University Library, [In the cards](https://library.yale.edu/news/cards-library-partners-work-together-solve-mysteries-rare-tarot-deck), about its own older Visconti deck and how the three compare.

### Art

- **Who painted the deck:** the [Lombardy heritage record](https://lombardiabeniculturali.it/opere-arte/schede-complete/C0120-00044) sums up the debate. Most follow Roberto Longhi and name Bonifacio Bembo; since 1981 Francesco Zavattari has been proposed too.
- **Who painted the six later trumps:** Michael Dummett, ["Six XV-Century Tarot Cards: Who Painted Them?"](https://artibusethistoriae.org/chapter586.html) (*Artibus et Historiae* 56, 2007). The usual name is Antonio Cicognara. According to [World of Playing Cards](https://www.wopc.co.uk/italy/visconti), Dummett names Benedetto Bembo, Bonifacio's younger brother.
- **The hat of the King of Coins:** Morgan Library, [photo of the card, MS M.630.20](https://ica.themorgan.org/manuscript/page/20/158525). It shows the shape better than our scan. The catalogue text calls it a crown.
- **How the cards were made:** University of Delaware, [Solving the mysteries of tarot cards](https://www.udel.edu/udaily/2026/september/tarot-cards-roxanne-radpour-art-conservation/), and Morgan Library, [How Scientists Read the Cards](https://www.themorgan.org/blog/how-scientists-read-cards-analysis-visconti-sforza-tarot-decks), both 2026. They found mosaic gold, lead-tin yellow, and a purple plant dye in the stockings of the King of Staves. The Morgan also has a film, [How a Renaissance Tarot Card Was Made](https://www.themorgan.org/videos/how-renaissance-tarot-card-was-made).

- **Model for The Devil:** [The Inferno](https://commons.wikimedia.org/wiki/File:Giovanni_da_Modena_-_The_Inferno,_cropped.jpg) by Giovanni da Modena, a fresco in the Bolognini Chapel of San Petronio, Bologna, about 1410. Bolognini's will of 1408 asked for a hell "as horrible as possible": [life of the painter](https://legaantidiffamazionecristiana.blogspot.com/2007/07/biografia-di-giovanni-da-modena.html) (in Italian). More on the chapel: [San Petronio](https://en.wikipedia.org/wiki/San_Petronio,_Bologna).
- **Early printed Devils on tarot cards,** both about 1500: the [Rosenwald sheet](https://commons.wikimedia.org/wiki/File:Italian_15th_Century,_Playing_Cards,_15th_century,_NGA_41321.jpg) in the National Gallery of Art, Washington, and the [Cary Sheet](https://collections.library.yale.edu/catalog/11032228) at Yale.
- **What happened to the missing Devil:** Mary K. Greer, [What Happened to the Visconti Devil Cards?](https://marykgreer.com/2018/01/27/what-happened-to-the-visconti-devil-cards/)
- **How shop editions replace the lost cards:** Tarot Heritage, [Comparing Visconti-Sforza replacement cards](https://tarot-heritage.com/2017/08/27/comparing-visconti-sforza-replacement-cards-the-devils-in-the-details/) and [Gold foil deck by Lo Scarabeo](https://tarot-heritage.com/2022/04/07/gold-foil-visconti-sforza-deck-by-lo-scarabeo/). Only the text was used.

### Licence

- **What we may use and why** is in [The licence](#the-licence) above.
- **Italy:** [Article 108 of the cultural heritage code](https://www.brocardi.it/codice-dei-beni-culturali-e-del-paesaggio/parte-seconda/titolo-ii/capo-i/sezione-ii/art108.html) (in Italian). The museum sets the fee for commercial use. Sharing pictures without profit, for study, creative work or to spread knowledge, is free.
- **Scans of free artwork** are not protected by copyright in the European Union: [Directive 2019/790, Article 14](https://www.legislation.gov.uk/eudr/2019/790/article/14).
