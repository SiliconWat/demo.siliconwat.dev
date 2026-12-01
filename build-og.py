#!/usr/bin/env python3
"""Render the Open Graph link-preview cards to PNG.

    python3 build-og.py     ->  og.png

Both are 1200x630, the size every platform crops from. They are rendered by
headless Chrome from the same tokens, fonts and emblem path the site uses, so a
preview card cannot drift from the pages it advertises — the alternative is a
hand-made image that silently goes stale.

Chrome needs the network on the first run (Google Fonts). If it is offline the
cards still render, in the fallback stack, and look wrong: check before shipping.
"""
import io, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

import re
from brand import fill  # the vendored brand layer and this surface's one override block, never typed here

def brand_fill(css):
    return fill(css)


SHELL = """<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&family=IBM+Plex+Sans:wght@400;500&family=IBM+Plex+Mono:wght@400;500&family=Noto+Sans+Khmer:wght@400;600&family=Noto+Serif+Khmer:wght@400;500&display=swap">
<style>
  *{box-sizing:border-box;margin:0}
  html,body{width:1200px;height:630px;overflow:hidden}
  body{background:@D_BG@;color:@D_INK@;
       font-family:"IBM Plex Sans",system-ui,sans-serif;
       display:flex;flex-direction:column;justify-content:center;
       padding:0 92px;position:relative;-webkit-font-smoothing:antialiased}
  /* one soft accent bloom, bottom-left, so the card is not a flat rectangle */
  body::before{content:"";position:absolute;left:-160px;bottom:-260px;width:760px;height:760px;
       border-radius:50%;background:radial-gradient(circle,color-mix(in oklab,@ACCENT_DARK@ 22%,transparent),transparent 62%)}
  .inner{position:relative}
  h1{font-family:"Newsreader",Georgia,serif;font-weight:600;letter-spacing:-.022em;
     line-height:1.03;margin-bottom:26px}
  .pali{font-family:"Noto Serif Khmer",serif;font-size:40px;line-height:1.6;color:@ACCENT_DARK@;margin-bottom:18px}
  p{font-size:30px;line-height:1.5;color:@D_INK_DIM@;max-width:23ch}
  .km{font-family:"Noto Sans Khmer","IBM Plex Sans",sans-serif}
  .foot{position:absolute;left:92px;bottom:56px;display:flex;align-items:center;gap:14px;
        font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:22px;color:@ACCENT_DARK@}
  .rule{width:52px;height:2px;background:@ACCENT_DARK@;opacity:.5}
</style></head><body>{BODY}
<div class="foot"><span class="rule"></span>demo.siliconwat.dev</div>
</body></html>"""


import importlib.util as _ilu
_sp = _ilu.spec_from_file_location("landing", os.path.join(HERE, "build-landing.py")); _L = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_L)
_ELEV = _L.fill(_L.elevation_svg(label="A temple of glass drawn after Angkor Wat")).replace('class="scene"', 'style="position:absolute;right:70px;top:35px;height:560px;width:auto"')

CARDS = {
    "og-landing.png": '<div class="inner" style="max-width:600px"><h1 style="font-size:76px">siliconwat.dev</h1>'
                      '<p style="max-width:20ch">Silicon Wat, drawn after Angkor Wat, in glass. A design: none of it is built.</p></div>' + _ELEV,
    "og.png": '<div class="inner"><div class="pali">ឯវំ មេ សុតំ ។</div><h1 style="font-size:84px">ocr.siliconwat.dev</h1>'
              '<p style="max-width:26ch">Read a page of the Tipiṭaka, in your own browser. Drawings, in English and Khmer.</p></div>',
}


def main():
    if not os.path.exists(CHROME):
        sys.exit("Chrome not found at %s — render the cards elsewhere." % CHROME)
    only = set(sys.argv[1:])
    for name, body in CARDS.items():
        if only and name not in only:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "card.html")
            io.open(src, "w", encoding="utf-8").write(brand_fill(SHELL).replace("{BODY}", body))
            out = os.path.join(HERE, name)
            subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                            "--force-device-scale-factor=1", "--window-size=1200,630",
                            "--virtual-time-budget=4000",
                            "--screenshot=" + out, "file://" + src],
                           check=True, capture_output=True)
            print("%-22s %6d bytes" % (name, os.path.getsize(out)))


if __name__ == "__main__":
    main()
