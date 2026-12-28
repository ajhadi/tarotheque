"""Rebuild the deck from the downloaded sheets: python build.py [card ...]. Without names it makes all 78 cards and the back."""
import subprocess, sys

for step in ("cut.py", "base.py", "layers.py", "draw.py"): subprocess.run([sys.executable, step, *sys.argv[1:]], check=True)
if not sys.argv[1:]: subprocess.run([sys.executable, "card_back.py"], check=True)
