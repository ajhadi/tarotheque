# Plan: Visconti-Sforza page

**Date:** 28 December 2026
**Status:** Done

## Goal

Give the Visconti-Sforza deck its own page inside `index.html`, with every feature of the other two and a look made from its own cards.

## Idea

Rider-Waite-Smith is night, the Tarot de Marseille is a printed sheet. This deck was painted for a court, on gold leaf. So the page is **the frame and the ground of its figure cards**: a deep blue frame, a thin light line, and inside it dim gold, pressed with woven bands and small suns.

```
 ┌───────────────────────────────────────────────────────────────┐
 │ tarotheque     Hover to turn the cards ...    (card) (glass)  │   blue frame
 │               ┌───────────────────────────────────────────────┤   light line
 │ [▓] Rider..   │▒[▓]▒[▓]▒[☼]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒▒▒│
 │ [▓] Marseille │▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒│   pressed gold,
 │ [▓] Visconti  │▒[▓]▒[▓]▒[☼]▒[☼]▒[☼]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒▒▒│   darker at the edges
 └───────────────┴───────────────────────────────────────────────┘
```

On phones the title and buttons, the hint and the deck list are stacked above the gold.

## Where everything comes from

| Part of the page | Taken from |
|---|---|
| Blue frame and light line | The frame of the figure cards |
| Gold with woven bands, beads and suns | The ground behind the figures, larger and quieter |
| Title "tarotheque" | The letters on the ribbons, see below |
| Open all / Close all | The three linked rings of the family, and a gold card with the crown |
| Pause / Play | The hourglass of The Hermit. The sand runs while the rows move. When paused it lies on its side |

### Title letters

The ribbons say "a bon droyt" and "amor myo". That gives t, a, r and o. The other four letters are built from the same pen strokes: h from b and n, e from o, q from o and the stem of b, u from n.

### Colours

| Used for | Colour | On the cards |
|---|---|---|
| Frame, behind the text | `#1f3063` | Blue of the frame, a little darker |
| Text | `#efe6cc` | The light line |
| Title, buttons, current deck | `#e8c877` | Light side of the pressed gold |
| Behind the cards | `#ad8036`, darker towards the edges | Gold leaf |
| Decks still to come | `#a3abc6` | Blue mixed with the light line |

The text font stays IM Fell English, like on the other pages.

## Decisions

- **No drops between the rows.** The pressed gold is pattern enough, and more would make the page busy.
- **The gold is dimmer than on the cards,** so the cards stand out and the page keeps a dark, quiet mood.
- **All text sits on blue, never on the gold.**
- **Order of the trumps:** the cards have no numbers and the original order is not known. The page uses the order of the Tarot de Marseille, with Justice as 8 and Strength as 11.
- **A card enlarged:** its name stands below it, because the cards themselves have no names.
- **Replacements are marked.** The Devil, The Tower, Three of Swords and Knight of Pentacles are our own designs, because the originals are lost. When one of them is enlarged, a small line below its name says: "Modern replacement. The original card is lost." The rule comes from the restoration of monuments: a replaced part should fit the whole, but people must be able to tell it from the original ([Venice Charter, Article 12](https://www.icomos.org/images/DOCUMENTS/Charters/venice_e.pdf), 1964).

## Licence

No new material from outside. Frame, gold pattern, letters and signs follow our own Visconti-Sforza cards, which are made from public domain scans of a deck of about 1450. The buttons are our own drawings.

## Test results

Checked in Chrome on 28 December 2026. The two other decks were tested again as well.

| Check | Result |
|---|---|
| All 78 cards and backs load, no errors, no missing files | Pass |
| Opens at its own address, Back returns, an unknown address opens Rider-Waite-Smith | Pass |
| Hover opens the card under the cursor, also after scrolling | Pass |
| Click, Enter, Esc and X enlarge a card and put it back | Pass |
| Dragging a row moves it without opening a card | Pass |
| Tab brings a card to the middle, opens it and shows a clear outline | Pass |
| Open all and Close all, Pause and Play | Pass |
| Starts paused when animations are turned off, and the hourglass lies on its side | Pass |
| No sideways scrolling from 320 to 2560 px wide | Pass |
| The note appears on the four replacements and on none of the other 230 cards of the three decks | Pass |
| The note is easy to read and nothing is cut off, on 13 screen sizes from phones to 2560 × 1440 | Pass |
| Screen readers get the note together with the name (read from Chrome's accessibility data) | Pass |
