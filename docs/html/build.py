#!/usr/bin/env python3
"""Builds the GPL beginner's manual, in Italian (src.html -> manuale-gpl.html) and in
English (src.en.html -> gpl-manual.html): fonts, screenshots and the example
programs are inlined, so each page is one self-contained file.

    python3 build.py [it] [en]
"""
import base64, html, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.join(HERE, "esempi")  # set per language by build()
FONTS = os.path.join(HERE, "fonts")


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


def fonts_css():
    faces = [
        ("Archivo", "archivo-latin-%s-%s.woff2", [(400, "normal"), (700, "normal"), (800, "normal"), (800, "italic")]),
        ("Source Serif 4", "source-serif-4-latin-%s-%s.woff2", [(400, "normal"), (400, "italic"), (600, "normal")]),
        ("IBM Plex Mono", "ibm-plex-mono-latin-%s-%s.woff2", [(400, "normal"), (500, "normal")]),
    ]
    out = []
    for fam, pat, variants in faces:
        for w, s in variants:
            data = b64(os.path.join(FONTS, pat % (w, s)))
            out.append("@font-face{font-family:'%s';font-weight:%d;font-style:%s;font-display:block;"
                       "src:url(data:font/woff2;base64,%s) format('woff2')}" % (fam, w, s, data))
    return "\n".join(out)


TIFONT = {int(k): bytes.fromhex(v) for k, v in json.load(open(os.path.join(HERE, "tifont.json"))).items()}


def pixtext(text, px, fill, cls=""):
    """text drawn with the real TI-99/4A character patterns, one rect per lit pixel run"""
    rects = []
    for i, ch in enumerate(text):
        pat = TIFONT.get(ord(ch), bytes(8))
        for y, row in enumerate(pat):
            x = 0
            while x < 8:
                if row & (0x80 >> x):
                    x0 = x
                    while x < 8 and row & (0x80 >> x):
                        x += 1
                    rects.append('<rect x="%d" y="%d" width="%d" height="1"/>' % (i * 8 + x0, y, x - x0))
                else:
                    x += 1
    w = len(text) * 8
    return ('<svg class="pix %s" viewBox="0 -0.5 %d 9" width="%d" height="%d" fill="%s" '
            'shape-rendering="crispEdges" aria-label="%s" role="img">%s</svg>'
            % (cls, w, w * px, 9 * px, fill, html.escape(text), "".join(rects)))


def shot(name, alt):
    path = os.path.join(EX, name + ".png")
    w, h = struct.unpack(">II", open(path, "rb").read()[16:24])     # the PNG's own size
    return '<figure class="tv"><img src="data:image/png;base64,%s" alt="%s" width="%d" height="%d"></figure>' % (
        b64(path), html.escape(alt), w, h)


def prog(name):
    return '<pre class="code">%s</pre>' % html.escape(open(os.path.join(EX, name + ".gpl")).read().rstrip("\n"))


def listing(name):
    """a program as typed into the GPL editor (numbered lines)"""
    return '<pre class="code">%s</pre>' % html.escape(open(os.path.join(EX, name + ".txt")).read().rstrip("\n"))


def grid():
    c, top, left = 18, 18, 26
    W, H = left + 32 * c + 4, top + 24 * c + 4
    s = ['<svg class="grid" viewBox="0 0 %d %d" role="img" aria-label="Griglia dello schermo, 32 colonne per 24 righe">' % (W, H)]
    s.append('<rect x="%d" y="%d" width="%d" height="%d" class="g-bg"/>' % (left, top, 32 * c, 24 * c))
    s.append('<rect x="%d" y="%d" width="%d" height="%d" class="g-row"/>' % (left, top + 11 * c, 32 * c, c))
    s.append('<rect x="%d" y="%d" width="%d" height="%d" class="g-col"/>' % (left + 15 * c, top, c, 24 * c))
    s.append('<rect x="%d" y="%d" width="%d" height="%d" class="g-hit"/>' % (left + 15 * c, top + 11 * c, c, c))
    for i in range(33):
        s.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (left + i * c, top, left + i * c, top + 24 * c))
    for j in range(25):
        s.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (left, top + j * c, left + 32 * c, top + j * c))
    for i in range(32):
        s.append('<text x="%d" y="%d" class="g-n">%d</text>' % (left + i * c + c / 2, top - 5, i))
    for j in range(24):
        s.append('<text x="%d" y="%d" class="g-n" text-anchor="end">%d</text>' % (left - 5, top + j * c + c - 5, j))
    s.append('</svg>')
    return "".join(s)


def build(src_name, ex_dir, out_name):
    global EX
    EX = os.path.join(HERE, ex_dir)
    src = open(os.path.join(HERE, src_name)).read()
    src = src.replace("{{FONTS}}", fonts_css())
    src = src.replace("{{GRID}}", grid())
    src = re.sub(r"\{\{SHOT:([\w]+):([^}]*)\}\}", lambda m: shot(m.group(1), m.group(2)), src)
    src = re.sub(r"\{\{PROG:([\w]+)\}\}", lambda m: prog(m.group(1)), src)
    src = re.sub(r"\{\{LIST:([\w]+)\}\}", lambda m: listing(m.group(1)), src)
    src = re.sub(r"\{\{PIX:([^:}]+):(\d+):([^:}]+):?([\w-]*)\}\}",
                 lambda m: pixtext(m.group(1), int(m.group(2)), m.group(3), m.group(4)), src)
    left = re.findall(r"\{\{[^}]*\}\}", src)
    if left:
        sys.exit("unresolved placeholders: %s" % left)
    open(os.path.join(HERE, out_name), "w").write(src)
    print(out_name, len(src) // 1024, "KB")


LANGS = {
    "it": ("src.html", "esempi", "manuale-gpl.html"),
    "en": ("src.en.html", "examples", "gpl-manual.html"),
}

if __name__ == "__main__":
    for lang in sys.argv[1:] or LANGS:
        build(*LANGS[lang])
