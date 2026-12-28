"""Close-ups of finished cards in Chrome: python closeup.py out.png width card,x,y,w,h ... (card units, file out/<card>.svg)"""
import sys, subprocess, pathlib
here = pathlib.Path(__file__).resolve().parent; W = int(sys.argv[2]); b, tw, th = [], 0, 0
for a in sys.argv[3:]:
    n, x, y, w, h = a.split(","); x, y, w, h = map(float, (x, y, w, h)); k = W / w; f = pathlib.Path(n) if n.endswith(".svg") else here / "out" / f"{n}.svg"; b.append(f"<div style='float:left;overflow:hidden;position:relative;margin-right:4px;width:{W}px;height:{h * k:.0f}px'><img src='{f.resolve().as_uri()}' style='position:absolute;left:{-x * k:.1f}px;top:{-y * k:.1f}px;width:{700 * k:.1f}px;height:{1200 * k:.1f}px'></div>"); tw += W + 4; th = max(th, int(h * k))
p = here / (sys.argv[1] + ".html"); p.write_text("<body style='margin:0;background:#444'>" + "".join(b), encoding="utf-8")
subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", f"--user-data-dir={here / 'prof'}", f"--window-size={tw},{th}", f"--screenshot={here / sys.argv[1]}", p.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
