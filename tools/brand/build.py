"""Build the logo, icons and share image in brand/, plus favicon.ico. Needs Python and Chrome: python tools/brand/build.py"""
import base64
import http.server
import json
import os
import re
import shutil
import struct
import subprocess
import tempfile
import threading

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
INK, LABEL, YELLOW = "#1f161d", "#d3c4bc", "#e6d165"  # the page colours, see index.html
DROP = "M8 0C2 6 0 12 3 17C6 22 12 20 13 14C13.5 9 9 7 8 0z"  # the drop between the card rows
CHROME = next(filter(None, (
    os.environ.get("CHROME"), shutil.which("google-chrome"), shutil.which("chrome"), shutil.which("chromium"),
    *(p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome") if os.path.exists(p)))), None)


def save(name, data):
    with open(os.path.join(ROOT, name), "wb") as f:
        f.write(data)
    print(f"{name}: {len(data) / 1024:.1f} KB")


def lettering():
    """The title lettering from index.html: the whole word, and its first T."""
    page = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    word = re.search(r'<h1><svg viewBox="0 0 2231 258".*? d="([^"]+)"', page, re.S).group(1)
    left = lambda part: min(map(float, re.findall(r"-?\d+\.?\d*", part)[::2]))
    return word, min(re.findall(r"M[^M]+", word), key=left)


def svgs():
    word, t = lettering()
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="{}" role="img"><title>Tarotheque</title>{}</svg>\n'
    # The T is 215 x 194 units; the drops fall on either side of its stem.
    drop = lambda x, y, turn: f'<path transform="translate({x} {y}) rotate({turn}) scale(5.6) translate(-7.5 -10)" d="{DROP}"/>'
    mark = (f'<path fill="{LABEL}" transform="translate(256 256) scale(1.78) translate(-115.5 -106)" d="{t}"/>'
            f'<g fill="{YELLOW}">{drop(130, 326, 14)}{drop(374, 326, -14)}</g>')
    files = {
        "logo.svg": svg.format("0 0 2231 258", f'<path fill="{LABEL}" fill-rule="evenodd" d="{word}"/>'),
        "logo-dark.svg": svg.format("0 0 2231 258", f'<path fill="{INK}" fill-rule="evenodd" d="{word}"/>'),
        "icon.svg": svg.format("0 0 512 512", f'<rect width="512" height="512" rx="104" fill="{INK}"/>{mark}'),
    }
    for name, text in files.items():
        save("brand/" + name, text.encode())


def ico(pngs):
    """Pack PNG images of 16, 32 and 48 px into one .ico file."""
    head, body = struct.pack("<3H", 0, 1, len(pngs)), b""
    for size, data in pngs:
        head += struct.pack("<4B2H2I", size, size, 0, 0, 1, 32, len(data), 6 + 16 * len(pngs) + len(body))
        body += data
    return head + body


def render():
    """Let Chrome draw the pictures (build.html) and send them back."""
    result, done = {}, threading.Event()

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a):
            super().__init__(*a, directory=ROOT)

        def log_message(self, *a):
            pass

        def do_POST(self):
            result.update(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(204)
            self.end_headers()
            done.set()

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        chrome = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--user-data-dir=" + profile,
                                   f"http://127.0.0.1:{server.server_address[1]}/tools/brand/build.html"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ok = done.wait(60)
        chrome.terminate()
        chrome.wait()
    server.shutdown()
    if not ok or "error" in result:
        raise SystemExit("Drawing failed: " + result.get("error", "no answer from Chrome"))
    return {name: base64.b64decode(url.split(",")[1]) for name, url in result.items()}


if __name__ == "__main__":
    if not CHROME:
        raise SystemExit("Chrome not found. Set the CHROME environment variable to its path.")
    svgs()
    pictures = render()
    save("favicon.ico", ico([(size, pictures.pop(f"{size}")) for size in (16, 32, 48)]))
    for name, data in pictures.items():
        save("brand/" + name, data)
