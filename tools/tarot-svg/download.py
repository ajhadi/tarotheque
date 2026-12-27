"""Download the scans from Wikimedia Commons into src/, one at a time and spaced out as their rules ask."""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "asset-fetch/1.0"}
API = "https://commons.wikimedia.org/w/api.php?"
BACK = "Waite–Smith Tarot Roses and Lilies cropped.jpg"


def get(url):
    for attempt in range(1, 7):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503):
                raise
            wait = max(int(e.headers.get("Retry-After") or 0), 30 * attempt)
            print("server asked to wait", wait, "seconds", flush=True)
            time.sleep(wait)
    sys.exit("Stopped: the server keeps refusing. Try again later.")


def image_urls(titles, **extra):
    q = dict(action="query", format="json", prop="imageinfo", iiprop="url", titles="|".join("File:" + t for t in titles), **extra)
    pages = json.loads(get(API + urllib.parse.urlencode(q)))["query"]["pages"].values()
    return {p["title"][5:]: p["imageinfo"][0] for p in pages}


cards = json.load(open("list.json", encoding="utf-8"))
os.makedirs("src", exist_ok=True)
todo = [c for c in cards if not os.path.exists(f"src/{c['slug']}.png")]
for i in range(0, len(todo), 40):
    part = todo[i:i + 40]
    urls = image_urls([c["title"] for c in part], iiurlwidth=1920)
    for c in part:
        data = get(urls[c["title"]]["thumburl"])
        assert data[:8] == b"\x89PNG\r\n\x1a\n" and data[-8:-4] == b"IEND", "Incomplete PNG: " + c["slug"]
        with open(f"src/{c['slug']}.png", "wb") as f:
            f.write(data)
        print("ok", c["slug"], len(data) // 1024, "KB", flush=True)
        time.sleep(1.5)
if not os.path.exists("src/card-back.jpg"):
    with open("src/card-back.jpg", "wb") as f:
        f.write(get(next(iter(image_urls([BACK]).values()))["url"]))
    print("ok card-back")
