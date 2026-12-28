"""Download the 15 sheets of the deck from Yale's open image service into sheets/ (about 90 MB), two at a time."""
import concurrent.futures as cf, os, urllib.request
from cut import SHEETS

def one(i):
    dst = f"sheets/{i}.jpg"
    if os.path.exists(dst): return f"{i} is already here"
    q = urllib.request.Request(f"https://collections.library.yale.edu/iiif/2/{i}/full/full/0/default.jpg", headers={"User-Agent": "asset-fetch/1.0"}); b = urllib.request.urlopen(q, timeout=110).read()
    if b[:2] != b"\xff\xd8" or b[-2:] != b"\xff\xd9": raise ValueError(f"{i}: incomplete picture, run this again")
    open(dst, "wb").write(b); return f"{i} {len(b) / 1e6:.1f} MB"

if __name__ == "__main__":
    os.makedirs("sheets", exist_ok=True)
    with cf.ThreadPoolExecutor(2) as pool:
        for line in pool.map(one, SHEETS): print(line, flush=True)
