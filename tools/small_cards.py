"""Turn the SVG cards into small pictures for the rows, the search and all other small cards of the library page.

    python tools/small_cards.py                              every deck, about a minute
    python tools/small_cards.py visconti-sforza              one deck
    python tools/small_cards.py visconti-sforza the-devil    one card, for example after it has been corrected

Needs Python, Pillow 11.3 or newer (for AVIF) and Chrome.
Writes assets/<deck>/<card>.avif, and <card>.webp for browsers that cannot show AVIF, such as Safari on an iPhone 7.
Chrome draws each card at twice the size, so that fine lines stay clear when Pillow makes it smaller.
"""
import io
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SIZE = 280, 480
FORMATS = {"avif": {"quality": 70, "speed": 6, "max_threads": 1}, "webp": {"quality": 82, "method": 4}}
CHROME = next((path for path in (shutil.which("chrome"), shutil.which("google-chrome"), shutil.which("chromium"),
    "C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome") if path and Path(path).exists()), None)
PAGE = """<script>(async () => {
  const cards = %s, one = async () => { for (let card; card = cards.pop();) {
    const img = new Image(), sheet = new OffscreenCanvas(%d, %d);
    img.src = card + '.svg';
    await img.decode();
    sheet.getContext('2d').drawImage(img, 0, 0, sheet.width, sheet.height);
    await fetch(card, { method: 'POST', body: await sheet.convertToBlob() });
  } };
  await Promise.all([one(), one(), one(), one()]);
  fetch('done', { method: 'POST' });
})()</script>"""


def main(deck=None, *names):
    cards = [path.relative_to(ASSETS).with_suffix("").as_posix() for path in sorted(ASSETS.glob(f"{deck or '*'}/*.svg"))
             if not names or path.stem in names]
    if not cards or not CHROME:
        sys.exit("No such card" if CHROME else "Chrome was not found")
    done, weight = threading.Event(), dict.fromkeys(FORMATS, 0)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, data=b"", kind="text/html"):
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            card = self.path[1:].removesuffix(".svg")
            if card in cards:
                self.reply((ASSETS / f"{card}.svg").read_bytes(), "image/svg+xml")
            else:
                self.reply((PAGE % (json.dumps(cards), SIZE[0] * 2, SIZE[1] * 2)).encode())

        def do_POST(self):
            data, card = self.rfile.read(int(self.headers.get("Content-Length", 0))), self.path[1:]
            if card in cards:
                picture = Image.open(io.BytesIO(data)).convert("RGBA").resize(SIZE, Image.LANCZOS)
                for kind, options in FORMATS.items():
                    path = ASSETS / f"{card}.{kind}"
                    picture.save(path, **options)
                    weight[kind] += path.stat().st_size
            self.reply()
            if card == "done":
                done.set()

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        chrome = subprocess.Popen([CHROME, "--headless=new", "--no-first-run", "--disable-background-networking",
            f"--user-data-dir={profile}", f"http://127.0.0.1:{server.server_port}/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        finished = done.wait(60 + len(cards))
        chrome.terminate()
        chrome.wait()
    print(f"{len(cards)} cards:", ", ".join(f"{total / 1e6:.2f} MB {kind}" for kind, total in weight.items()))
    if not finished:
        sys.exit("Stopped before all cards were done")


if __name__ == "__main__":
    main(*sys.argv[1:])
