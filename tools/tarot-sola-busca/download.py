"""Download the 78 scans of the Sola Busca deck from Wikimedia Commons into scan/ (about 11 MB), slowly and one at a time.

Commons numbers them from 0 to 77. ORDER gives each number the name of our card file: trumps by their number, clubs are
wands, amphorae are cups, discs are pentacles, the knave is the page. Every file has to be marked as public domain."""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "asset-fetch/1.0"}
API = "https://commons.wikimedia.org/w/api.php?"
TRUMPS = ("the-fool the-magician the-high-priestess the-empress the-emperor the-hierophant the-lovers the-chariot justice "
          "the-hermit wheel-of-fortune strength the-hanged-man death temperance the-devil the-tower the-star the-moon the-sun "
          "judgement the-world").split()                                # Justice is 8 and Strength 11, as in every deck before 1909
RANKS = "ace two three four five six seven eight nine ten page knight queen king".split()
ORDER = TRUMPS + [f"{rank}-of-{suit}" for suit in ("cups", "pentacles", "wands", "swords") for rank in RANKS]


def get(url):
    for attempt in range(1, 7):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503):
                raise
            wait = max(int(e.headers.get("Retry-After") or 0), 30 * attempt)
            print("server asked to wait", wait, "seconds", flush=True)
            time.sleep(wait)
    sys.exit("Stopped: the server keeps refusing. Try again later.")


if __name__ == "__main__":
    os.makedirs("scan", exist_ok=True)
    todo = [(n, card) for n, card in enumerate(ORDER) if not os.path.exists(f"scan/{card}.jpg")]
    for i in range(0, len(todo), 40):
        part = {f"File:Sola Busca tarot card {n:02d}.jpg": card for n, card in todo[i:i + 40]}
        q = dict(action="query", format="json", prop="imageinfo", iiprop="url|size|extmetadata", iiextmetadatafilter="LicenseShortName", titles="|".join(part))
        for page in json.loads(get(API + urllib.parse.urlencode(q)))["query"]["pages"].values():
            card, info = part[page["title"]], page["imageinfo"][0]
            if info["extmetadata"]["LicenseShortName"]["value"] != "Public domain":
                sys.exit(f"{page['title']} is not marked as public domain any more. Check it before using it.")
            data = get(info["url"])
            if len(data) != info["size"] or data[:2] != b"\xff\xd8":
                sys.exit(f"{card}: incomplete file")
            with open(f"scan/{card}.jpg", "wb") as f:
                f.write(data)
            print("ok", card, len(data) // 1024, "KB", flush=True)
            time.sleep(2.5)
    print(len(os.listdir("scan")), "scans")
