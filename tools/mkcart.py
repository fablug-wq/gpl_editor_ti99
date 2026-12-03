#!/usr/bin/env python3
"""A program written in the GPL editor as a cartridge of its own: a GROM
image (GROM 3, >6000) for the FinalGROM 99 or an emulator, which needs
neither GRAM nor the editor.

    python3 tools/mkcart.py PROG.txt "MY GAME" [-o MYGAMEG.BIN]

PROG.txt is a numbered listing: SAVE DSK1.PROG,TEXT on the TI, then
`xdm99.py disk.dsk -e PROG` on the PC (or a file of examples/).

The cartridge sets up the screen as the editor does before RUN (TI
BASIC's characters and lower case, colours, VDP registers, sprites off,
keyboard mode 5), calls the program from its first line, and when the
program returns (RTN) goes back to the title screen (EXIT).
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import listing  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XDT99 = os.environ.get("XDT99", os.path.join(ROOT, "tools", "ext", "xdt99"))

PROLOGUE = """\
       grom >6000
       aorg 0
       byte >aa,>01,>00,>00          ; header: one program in the menu
       data 0,cartmenu,0,0,0,0
cartmenu data 0,cartinit
       stri '{name}'
* the screen as the GPL editor leaves it before RUN
cartinit move 8,g@cartvreg,#0
       st   >10,v@>0380              ; colours: black on transparent
       move 31,v@>0380,v@>0381
       dst  >0900,@>834a             ; TI BASIC's characters
       call g@>0018
       dst  >0b00,@>834a             ; lower case
       call g@>004a
       st   >d0,v@>0300              ; no sprites
       clr  @>837a
       st   5,@>8374                 ; keyboard mode 5
       all  32
       call cartprog                 ; the program; its RTN ends here
       exit                          ; back to the title screen
cartvreg byte >00,>e0,>00,>0e,>01,>06,>00,>07
* ---- the program (from the editor) ----
cartprog"""

# addresses that only make sense in the editor's GRAM
SUSPECT = re.compile(r"(G@|\b(?:B|CALL)\s+)>([CDEF][0-9A-F]{3})\b", re.I)


def read_listing(path):
    lines = []
    for line in open(path, encoding="latin-1"):
        num, _, text = line.rstrip("\r\n").partition(" ")
        if num.isdigit():
            lines.append(f"{num} {text}")
    return lines


def mkcart(listing_path, name, out=None):
    name = name.upper()[:20]
    src_lines = listing.unnumber(read_listing(listing_path))
    warnings = [l.strip() for l in src_lines if SUSPECT.search(l)]
    source = PROLOGUE.format(name=name.replace("'", "''")) + "\n" + "\n".join(src_lines) + "\n"
    if out is None:
        base = re.sub(r"[^A-Z0-9]", "", name)[:7] or "PROG"
        out = base + "G.BIN"
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "cart.gpl")
        binf = os.path.join(d, "cart.bin")
        open(src, "w").write(source)
        r = subprocess.run([sys.executable, os.path.join(XDT99, "xga99.py"), src, "-q", "-o", binf],
                           capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("xga99:\n" + r.stdout + r.stderr)
        code = open(binf, "rb").read()
    if len(code) > 0x2000:
        raise SystemExit(f"{len(code)} bytes: more than one GROM (8 KB)")
    with open(out, "wb") as f:
        f.write(code)
    return out, len(code), warnings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("listing")
    ap.add_argument("name", help="the name in the TI menu")
    ap.add_argument("-o", "--output", help="the image (default: NAME + G.BIN)")
    a = ap.parse_args()
    out, size, warnings = mkcart(a.listing, a.name, a.output)
    print(f"{out}: {size} bytes")
    for w in warnings:
        print("check this address (the cartridge is at >6000, not >E000):", w)


if __name__ == "__main__":
    main()
