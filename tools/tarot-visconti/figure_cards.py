"""Draws the 38 figure cards and the back: python figure_cards.py preview|final [card ...]. preview: a quick picture in pre/, final: the SVG in out/"""
import sys, time, functools, multiprocessing as mp, importlib, os, cv2
from common import CARDS, title
for n in ("trumps", "second", "courts", "lost", "lucifer"):
    if os.path.exists(n + ".py"): importlib.import_module(n)
def run(n, final=False):
    t = time.time(); c, o = CARDS[n]()
    if not final: cv2.imwrite(f"pre/{n}.png", c.preview(**o)); return n, "preview", round(time.time() - t, 1)
    s = c.svg(title(n), **o); open(f"out/{n}.svg", "w", encoding="utf-8", newline="\n").write(s); return n, f"{len(s) // 1024} KB", round(time.time() - t, 1)
if __name__ == "__main__":
    os.makedirs("pre", exist_ok=True); os.makedirs("out", exist_ok=True); cv2.setNumThreads(1); final = sys.argv[1] == "final"; todo = sys.argv[2:] or list(CARDS)
    with mp.Pool(min(3 if final else 6, len(todo))) as p:
        for r in p.imap_unordered(functools.partial(run, final=final), todo): print(*r, flush=True)
