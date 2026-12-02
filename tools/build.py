#!/usr/bin/env python3
"""Build the GPL editor: xga99 assembles src/editor.gpl, the result is a
FinalGROM 99 GROM image covering GROMs 3-7 (>6000->FFFF, 40 KB) with 'G'
in the header's reserved byte, so FinalGROM 99 makes it GRAM.

    python3 tools/build.py            -> build/GPLEDG.BIN (+ listing)
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XDT99 = os.environ.get("XDT99", os.path.join(ROOT, "tools", "ext", "xdt99"))
OUT = os.path.join(ROOT, "build")


def xga99(*args):
    cmd = [sys.executable, os.path.join(XDT99, "xga99.py"), *args]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stdout + r.stderr)
    return r


def check_local_branches(lst):
    """BR and BS jump within their own GROM: a target in another GROM is
    an error xga99 does not report."""
    import re
    text = open(lst).read()
    syms = {m.group(1).lower(): int(m.group(2), 16)
            for m in re.finditer(r"^\s*([A-Za-z_][\w]*)\.*\s*>([0-9A-Fa-f]{4})", text, re.M)}
    bad = []
    for m in re.finditer(r"^\d{4} ([0-9A-F]{4}) [0-9A-F]{2}\s+(?:\S+\s+)?(br|bs)\s+(\w+)", text, re.M):
        addr, target = int(m.group(1), 16), m.group(3).lower()
        if target in syms and (syms[target] & 0xE000) != (addr & 0xE000):
            bad.append(f"{addr:04X} {m.group(2)} {target}")
    if bad:
        raise SystemExit("BR/BS out of their GROM: " + ", ".join(bad))


def build(out_dir=OUT):
    os.makedirs(out_dir, exist_ok=True)
    import gentables
    gentables.generate()
    raw = os.path.join(out_dir, "editor.gbc")
    lst = os.path.join(out_dir, "editor.lst")
    xga99(os.path.join(ROOT, "src", "editor.gpl"), "-I", os.path.join(ROOT, "src"),
          "-o", raw, "-L", lst, "-S")
    check_local_branches(lst)
    code = open(raw, "rb").read()
    os.remove(raw)
    if len(code) > 0xA000:
        raise SystemExit("image too large")
    image = bytearray(code) + bytes(0xA000 - len(code))   # GROMs 3-7, all GRAM
    assert image[0] == 0xAA and image[3] == ord("G")
    path = os.path.join(out_dir, "GPLEDG.BIN")
    open(path, "wb").write(image)
    return path


if __name__ == "__main__":
    print(build())
