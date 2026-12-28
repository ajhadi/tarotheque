"""Draws the 40 number cards into out/: python number_cards.py [card ...]"""
from pips import *
import cups, coins, aces, staves, swords
if __name__ == "__main__": main(sys.argv[1:] or list(PIPS))
