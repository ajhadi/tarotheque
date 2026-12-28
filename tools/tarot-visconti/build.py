"""Rebuild the deck from the scans: python build.py [card ...]. Without names it makes all 78 cards and the back. The first run also prepares the scans."""
import os, subprocess, sys
from names import FIG, PIP

run = lambda *a: subprocess.run([sys.executable, *a], check=True)
for d in ("big", "fine", "mask", "field", "lab", "out"): os.makedirs(d, exist_ok=True)
if not os.path.exists("corners.json"): run("panel.py")
for script, made, cards in (("rect.py", "fine/{}.png", FIG), ("seg.py", "mask/{}.png", FIG), ("field.py", "field/{}.png", PIP), ("plants.py", "lab/{}_1.npz", PIP)):
    todo = [n for n in cards if not os.path.exists(made.format(n))]
    if todo: run(script, *todo)
wanted = sys.argv[1:]; numbers = [n for n in wanted if n in PIP or n == "three-of-swords"]; figures = [n for n in wanted if n not in numbers]
if numbers or not wanted: run("number_cards.py", *numbers)
if figures or not wanted: run("figure_cards.py", "final", *figures)
