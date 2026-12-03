#!/usr/bin/env python3
"""Listings between the PC and the GPL editor.

  listing.py number src.gpl [start step] > prog.txt
        an xga99 source to a numbered listing (labels in column 1,
        instructions indented)
  listing.py unnumber prog.txt > src.gpl
        a numbered listing (SAVE, then xdm99 -e) back to an xga99 source
  listing.py disk image.dsk prog.txt [NAME ...]
        put listings on a disk image as DIS/VAR 80 files, for OLD
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re  # noqa: E402

from gentables import OPS, PREDEF  # noqa: E402

MNEMONICS = {name for name, f, o in OPS}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def number(lines, start=100, step=10):
    out, n = [], start
    for line in lines:
        line = line.rstrip()
        if not line.strip():
            continue
        text = " " + line.strip() if line[0] in " \t" else line
        if len(text) > 105:
            raise SystemExit(f"line too long for the editor: {line!r}")
        out.append(f"{n} {text}")
        n += step
    return out


def unnumber(lines):
    out = []
    for line in lines:
        line = line.rstrip("\n")
        num, _, text = line.partition(" ")
        if not num.isdigit():
            continue
        word = text.split(" ", 1)[0].upper()
        if text.startswith(" ") or (word in MNEMONICS and not word.endswith(":")):
            out.append("       " + text.strip())
        else:
            out.append(text)
    return predef_equs(out) + out


TOKEN = re.compile(r"'[^']*'|>[0-9A-Fa-f]+|[A-Za-z_]\w*")


def predef_equs(src):
    """EQU lines for the editor's predefined names (KEY, TIMER, ...) a
    source uses without defining them, so xga99 knows them too."""
    defined, used = set(), set()
    for line in src:
        if not line.strip() or line.startswith("*"):
            continue
        if not line[0].isspace():
            label, _, line = line.partition(" ")
            defined.add(label.rstrip(":").upper())
        rest = line.strip()
        mnem, _, rest = rest.partition(" ")
        rest = rest.lstrip()
        operands = re.match(r"(?:'[^']*'|[^\s'])*", rest).group(0)   # up to the comment
        used |= {t.upper() for t in TOKEN.findall(operands) if t[0] not in "'>"}
    return [f"{name:<8}EQU  >{v:04X}" for name, v in PREDEF if name in used - defined]


def disk(image, files, names=None):
    xdm = [sys.executable, os.path.join(os.environ.get("XDT99", os.path.join(ROOT, "tools", "ext", "xdt99")),
                                        "xdm99.py"), image]
    if not os.path.exists(image):
        subprocess.run(xdm + ["-X", "sssd"], check=True)
    for i, f in enumerate(files):
        name = names[i] if names and i < len(names) else os.path.splitext(os.path.basename(f))[0].upper()
        subprocess.run(xdm + ["-a", f, "-n", name[:10], "-f", "DIS/VAR80"], check=True)


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    cmd = argv[1]
    if cmd == "number":
        args = [int(a) for a in argv[3:5]]
        print("\n".join(number(open(argv[2]).read().split("\n"), *args)))
    elif cmd == "unnumber":
        print("\n".join(unnumber(open(argv[2]).read().split("\n"))))
    elif cmd == "disk":
        files = [a for a in argv[3:] if os.path.exists(a)]
        names = [a for a in argv[3:] if not os.path.exists(a)]
        disk(argv[2], files, names)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
