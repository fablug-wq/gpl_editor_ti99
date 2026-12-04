#!/usr/bin/env python3
"""dist/EXAMPLES.DSK: the programs in examples/ (FIRST is the one of the
manual's first session) and the examples of the GPL guide, docs/html/esempi
(Italian, I01CIAO...) and docs/html/examples (English, E01HELLO...), saved
by the editor itself (SAVE DSK1.NAME: crunched, so OLD loads them at once).
The listings are loaded into the editor in the emulator, crunched with CODE
and saved; this takes a few minutes."""
import glob
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XDT99 = os.environ.get("XDT99", os.path.join(ROOT, "tools", "ext", "xdt99"))
sys.path.insert(0, os.path.join(ROOT, "tests"))


def listing(path):
    out = []
    for line in open(path):
        num, _, text = line.rstrip("\n").partition(" ")
        if num.isdigit():
            out.append((int(num), text))
    return out


def programs():
    """(disk name, listing file) of every program on the disk"""
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "examples", "*.txt"))):
        out.append((os.path.splitext(os.path.basename(f))[0].upper(), f))
    for prefix, folder in (("I", "esempi"), ("E", "examples")):
        for f in sorted(glob.glob(os.path.join(ROOT, "docs", "html", folder, "*.txt"))):
            out.append(((prefix + os.path.splitext(os.path.basename(f))[0].upper())[:10], f))
    names = [n for n, _ in out]
    assert len(set(names)) == len(names), names
    return out


def mkdisk(path=os.path.join(ROOT, "dist", "EXAMPLES.DSK")):
    from harness import Editor
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        blank = os.path.join(d, "blank.dsk")
        subprocess.run([sys.executable, os.path.join(XDT99, "xdm99.py"), blank, "-X", "sssd",
                        "-n", "GPLEDITOR"], check=True)
        with Editor(dsk={1: blank}) as e:
            for name, f in programs():
                e.enter("NEW")
                e.load(listing(f))
                e.command("CODE 1")                # crunches every line, shows none
                rows = [r.strip() for r in e.screen() if r.strip()]
                if rows[-2].startswith("*"):
                    raise SystemExit(f"{name}: {rows[-2]}")
                e.command(f"SAVE DSK1.{name}")
                rows = [r.strip() for r in e.screen() if r.strip()]
                if rows[-2].startswith("*"):
                    raise SystemExit(f"{name}: {rows[-2]}")
            e.enter("SIZE")                        # the last SAVE is done
            e.m.disk_image(1, path)
    return path


if __name__ == "__main__":
    print(mkdisk())
