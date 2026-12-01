#!/usr/bin/env python3
"""Generate index.html from canvas.json: the front door cannot drift from the artboards.

    python3 build-index.py
"""
import hashlib, io, json, os, html
from brand import fill

HERE = os.path.dirname(os.path.abspath(__file__))
c = json.load(io.open(os.path.join(HERE, "canvas.json"), encoding="utf-8"))
def li(b):
    return '<li><a href="%s?v=%s&w=%d">%s</a><span class="m">%d px wide</span></li>' % (b["file"], hashlib.sha256(io.open(os.path.join(HERE, b["file"]), "rb").read()).hexdigest()[:8], b["w"], html.escape(b["title"]), b["w"])


# one list per surface, in the canvas's page order, each sorted as it sits on the wall
boards = c["artboards"]
rows = "".join('<h2>%s</h2><ul>%s</ul>' % (html.escape(p["name"]), "".join(li(b) for b in sorted([b for b in boards if b.get("page") == p["id"]], key=lambda b: (b["y"], b["x"]))))
               for p in c["pages"])
page = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="googlebot" content="noindex,nofollow">
<meta name="bingbot" content="noindex,nofollow">
<meta name="slurp" content="noindex,nofollow">
<meta name="yandex" content="noindex,nofollow">
<script src="./analytics.js"></script>
<title>demo.siliconwat.dev: drawings</title>
<meta property="og:type" content="website">
<meta property="og:url" content="https://demo.siliconwat.dev/">
<meta property="og:site_name" content="demo.siliconwat.dev: drawings">
<meta property="og:title" content="demo.siliconwat.dev: drawings">
<meta property="og:description" content="A free page that reads the Khmer Tipiṭaka in your own browser, drawn in English and Khmer. These are drawings: they read and charge nothing.">
<meta property="og:image" content="https://demo.siliconwat.dev/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="ocr.siliconwat.dev on a dark ground, with a line of Pāli in Khmer script.">
<link rel="manifest" href="site.webmanifest">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="icon" type="image/png" sizes="96x96" href="favicon-96x96.png">
<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
<meta name="description" content="Drawings of two Silicon Wat pages: the siliconwat.dev landing, a wat of glass drawn after Angkor Wat, and ocr.siliconwat.dev, a free page that reads Pāli and Khmer printed in Khmer script. English and Khmer.">
<meta name="twitter:title" content="demo.siliconwat.dev: drawings">
<meta name="twitter:description" content="A free page that reads the Khmer Tipiṭaka in your own browser, drawn in English and Khmer. These are drawings: they read and charge nothing.">
<meta name="twitter:image" content="https://demo.siliconwat.dev/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="@ACCENT@">
<style>[hidden]{display:none!important}
:root{--bg:@L_BG@;--fg:@L_INK@;--dim:@L_INK_DIM@;--line:@L_LINE@;--acc:@ACCENT@}
@media (prefers-color-scheme:dark){:root{--bg:@D_BG@;--fg:@D_INK@;--dim:@D_INK_DIM@;--line:@D_LINE@;--acc:@ACCENT_DARK@}}
body{margin:0;padding:2.5rem 16px 4rem;background:var(--bg);color:var(--fg);font:1rem/1.6 system-ui,sans-serif}
main{max-width:36rem;margin:0 auto}
h1{font-size:1.9rem;line-height:1.2;margin:0 0 .5rem}
.top{display:flex;justify-content:flex-end;margin:-1.5rem 0 1rem}
.share{display:inline-flex;align-items:center;gap:.4rem;border:1px solid var(--line);border-radius:999px;background:none;color:var(--fg);font:inherit;font-size:.9rem;padding:.4rem .9rem;cursor:pointer}
.share svg{width:18px;height:18px}
#toast{position:fixed;left:50%%;bottom:24px;transform:translateX(-50%%);background:var(--fg);color:var(--bg);border-radius:999px;padding:.5rem 1rem;font-size:.9rem}
p{color:var(--dim)}
.start{display:block;border:1px solid var(--acc);border-radius:1rem;padding:1rem 1.2rem;margin:1.5rem 0;color:var(--fg);text-decoration:none}
.start b{color:var(--acc)}
ul{list-style:none;margin:0;padding:0}
li{display:flex;justify-content:space-between;gap:1rem;padding:.8rem 0;border-top:1px solid var(--line)}
h2{font-size:1.05rem;margin:2rem 0 .4rem}
li a{color:var(--fg)} .m{color:var(--dim);font-size:.85rem;white-space:nowrap}
small{display:block;margin-top:2rem;color:var(--dim)}</style>
</head>
<body>
<main>
<div class="top"><button type="button" class="share" id="share" aria-label="Share this page"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M7 8l5-5 5 5M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg>Share</button></div>
<h1>demo.siliconwat.dev: drawings</h1>
<p><b>siliconwat.dev, the landing.</b> Silicon Wat<span style="font-size:.6em;vertical-align:.55em;line-height:0">&#8480;</span> drawn after Angkor Wat, in glass: a design, and none of it is built. The plan drawn in lines of light, the temple in glass, the work that exists today inside it, and the temple at first light. Drawn flat here; the page itself will be 3D. Each step on a phone in English and Khmer, one on a computer, and a dark pass.</p>
<p><b>ocr.siliconwat.dev.</b> It will be a free page from Silicon Wat<span style="font-size:.6em;vertical-align:.55em;line-height:0">&#8480;</span> that reads Pāli and Khmer printed in Khmer script, from a photo, a scan or a PDF of the Buddhist Institute edition of the Tipiṭaka (1927–69), entirely in the reader's own browser. Every screen is drawn on a phone in English and Khmer, with the empty and result screens on a computer and in dark mode.</p>
<p>The icon is a placeholder: Silicon Wat's own mark is not settled.</p>
<a class="start" href="landing.html"><b>Start here: the siliconwat.dev landing, working</b><br>Scroll through Silicon Wat in 3D, in English or Khmer. A prototype: it charges nobody, and nothing here is built.</a>
<a class="start" href="wall.html"><b>Every screen</b><br>Every drawing on one wall. Drag to pan, pinch to zoom, tap a screen to open it.</a>
%s
<small>These are drawings. They read nothing and charge nothing, and nothing here is live. The Khmer is our own draft until a native reader approves it. Hidden from search by named crawler; shareable by link. Visits to this site are counted without cookies.</small>
</main>
<div id="toast" hidden>Link copied</div>
<script>
document.getElementById("share").addEventListener("click", async () => {
  const url = location.href.split("?")[0], text = document.querySelector('meta[name="description"]').content;
  try { if (navigator.share) { await navigator.share({ title: document.title, text, url }); return; } }
  catch (e) { if (e && e.name === "AbortError") return; }
  try { await navigator.clipboard.writeText(url); const t = document.getElementById("toast"); t.hidden = false; setTimeout(() => { t.hidden = true; }, 2200); }
  catch { window.prompt("", url); }
});
</script>
</body>
</html>
""" % rows
page = fill(page)
io.open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
print("index.html written: %d artboards" % len(boards))

# Re-stamp the tracker reference from the file's own hash so a change is never served stale.
import subprocess as _sp
_sp.run(["python3", os.path.join(HERE, "stamp-analytics.py")], check=True)
