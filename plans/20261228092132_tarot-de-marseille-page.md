# Plan: Tarot de Marseille page

**Date:** 28 December 2026
**Status:** Done

## Goal

Give the Tarot de Marseille its own page inside `index.html`: every feature of the Rider-Waite-Smith page, in a design that belongs to this deck. Each deck has its own look from now on.

## Idea

Rider-Waite-Smith is night: a black sky with yellow drops. The Marseille cards are the opposite, black woodcut lines and flat stencil colours on pale paper. So the page is **built like one of its own cards**: a paper edge, a black frame, strips for the lettering, and one flat field of colour where the picture would be.

```
 ┌──────────────┬──────────────────────────────────────────────┐
 │ TAROTHEQVE·  │ Hover to turn the cards ...    (card) (wheel)│   paper strip
 ├~~~~~~~~~~~~~~┼~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~┤   uneven cut line
 │ [▓] Rider..  │▒[▓]▒[▓]▒[▓]▒[☼]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒▒│
 │ [▓] Marseille│▒▒▒▒▒,▒▒▒▒▒▒▒▒▒▒▒,▒▒▒▒▒▒▒▒▒▒,▒▒▒▒▒▒▒▒▒▒▒,▒▒▒▒▒▒│   green field
 │ [ ] Visconti │▒[▓]▒[▓]▒[☼]▒[☼]▒[☼]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒[▓]▒▒│
 └──────────────┴──────────────────────────────────────────────┘
```

On phones the strips are stacked: title and buttons, hint, deck list, then the green field.

## Where everything comes from

| Part of the page | Taken from |
|---|---|
| Title "TAROTHEQVE·" | Letters from the name strips, see below |
| Lines between the strips | The cut line above the name of Temperance, stretched to fit |
| Green field | The bank of The Moon |
| Drops between the rows | Two drops from The Sun, in red, yellow and light blue |
| Name under an enlarged card | A framed strip, like the one on the cards |
| Open all / Close all | Drawn for the page: a card with diamonds after the deck's back, and a card with a sun |
| Pause / Play | Drawn for the page after Wheel of Fortune. It turns while the rows move. When paused it stops and loses its colours, like a print before it is painted |

### Title letters

| Letters | Card | Letters | Card |
|---|---|---|---|
| T | Page of Cups | HE | Knight of Swords, cut as one piece |
| A | Page of Swords | Q | The O of The Fool with a tail added |
| R | Temperance | V | Page of Swords |
| O | Page of Cups | E | Page of Cups |
| T | Page of Swords | · | Page of Cups |

The cards write V for U, as in LA·LVNE and ROY·DE·COVPES, so the title does too. The deck has no Q. Screen readers still hear "Tarotheque".

### Colours

| Used for | Colour | On the cards |
|---|---|---|
| Page and strips | `#f1e3c0` | Paper |
| Text and lines | `#1f1a1c` | Printing ink |
| Behind the cards | `#4f7f78` | Green |
| Current deck, hover | `#a92c27` | The red, darkened so that text stays readable |
| Decks still to come | `#6f6553` | Ink mixed with paper |

The text font stays IM Fell English. It is cut after 17th-century type, which suits a deck of 1713.

## Decisions

- **All text sits on paper, never on the green,** where it would be hard to read.
- **Cards have a thin black outline** instead of a shadow. The back runs to the edge of the card, and a shadow left that edge looking ragged.
- **The frame lines grow with the page,** so they stay in proportion on phones and on wide screens.
- The first version only changed three colours: dark blue, with the title and drops of the Rider-Waite-Smith page. It did not look like this deck.

## How a deck gets its own look

- `<html data-deck="tarot-de-marseille">` says which deck is shown. One block of styles with the same name changes the look.
- Rider-Waite-Smith is the starting point. A deck without a block borrows that look.
- Lettering and icons that belong to one deck have a class with its short name: `rider`, `marseille`.
- The cards, their motion and the buttons use the same code for every deck, so all features stay the same.
- **Every deck has its own address,** such as `index.html#tarot-de-marseille`. It can be shared or bookmarked, and the Back button returns to the deck before.
- When the deck changes, one look fades into the other. This is skipped when animations are turned off.

## Licence

No new material from outside. Letters, line and drops are cut out of our own Marseille cards, which follow Yale's free photos of a deck from 1713. The icons are our own drawings.

## Test results

Checked in Chrome on 28 December 2026, for both decks.

| Check | Result |
|---|---|
| All 78 cards and backs load, no errors, no missing files | Pass |
| Opens at its own address, Back returns, an unknown address opens Rider-Waite-Smith | Pass |
| Hover opens the card under the cursor, also after scrolling | Pass |
| Click, Enter, Esc and X enlarge a card and put it back | Pass |
| Dragging a row moves it exactly as far as the mouse, without opening a card | Pass |
| Tab brings a card to the middle, opens it and shows a clear outline | Pass |
| Open all and Close all, Pause and Play | Pass |
| Starts paused when animations are turned off, and the wheel stands still | Pass |
| No sideways scrolling from 320 to 2560 px wide | Pass |
