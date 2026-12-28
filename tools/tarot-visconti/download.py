"""Download the 74 public domain scans by David Madore into scan/ (about 15 MB), one at a time.

The same folder also holds files that end in .RES: modern replacements of the four lost cards, with their own copyright. Only the names in SCANS are fetched."""
import os, time, urllib.request
from names import SCANS

BASE = "http://quatramaran.salle-s.org/~madore/visconti-tarots/large/"
if __name__ == "__main__":
    os.makedirs("scan", exist_ok=True)
    for name, card in SCANS.items():
        dst = f"scan/{card}.jpg"
        if os.path.exists(dst): continue
        b = urllib.request.urlopen(urllib.request.Request(BASE + name + ".jpg", headers={"User-Agent": "asset-fetch/1.0"}), timeout=60).read()
        if b[:2] != b"\xff\xd8": raise ValueError(f"{name}: not a picture")
        open(dst, "wb").write(b); print(card, len(b) // 1024, "KB", flush=True); time.sleep(.5)
