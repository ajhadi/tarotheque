"""Convert every scan in src/ to an SVG in out/. Cards already in out/ are skipped; delete the file to rebuild it."""
import json
import multiprocessing as mp
import os
import sys

import cv2

import card2svg

WORKERS = max(1, (os.cpu_count() or 2) // 2)
tracer = None


def work(slug):
    global tracer
    if tracer is None:
        cv2.setNumThreads(1)
        tracer = card2svg.Tracer()
    dst = f"out/{slug}.svg"
    try:
        size = card2svg.convert(f"src/{slug}.png", dst + ".tmp", card2svg.card_name(slug), card2svg.args([]), tracer)[0]
        os.replace(dst + ".tmp", dst)
        return f"{slug}: {size / 1024:.0f} KB", True
    except Exception as e:
        return f"{slug}: FAILED {e!r}", False


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    slugs = [c["slug"] for c in json.load(open("list.json", encoding="utf-8"))]
    failed = 0
    with mp.Pool(WORKERS) as pool:
        for line, ok in pool.imap_unordered(work, [s for s in slugs if not os.path.exists(f"out/{s}.svg")]):
            failed += not ok
            print(line, flush=True)
    if not os.path.exists("out/card-back.svg"):
        import back2svg

        print(f"card-back: {back2svg.convert('src/card-back.jpg', 'out/card-back.svg') / 1024:.0f} KB")
    sys.exit(1 if failed else 0)
