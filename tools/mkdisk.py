#!/usr/bin/env python3
"""dist/EXAMPLES.DSK: the listings in examples/ as DIS/VAR 80 files,
for OLD DSK1.HELLO and so on (xdm99 makes the disk image)."""
import glob
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XDT99 = os.environ.get("XDT99", os.path.join(ROOT, "tools", "ext", "xdt99"))


def mkdisk(path=os.path.join(ROOT, "dist", "EXAMPLES.DSK")):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        os.remove(path)
    xdm = [sys.executable, os.path.join(XDT99, "xdm99.py"), path]
    subprocess.run(xdm + ["-X", "sssd", "-n", "GPLEDITOR"], check=True)
    for f in sorted(glob.glob(os.path.join(ROOT, "examples", "*.txt"))):
        name = os.path.splitext(os.path.basename(f))[0].upper()
        subprocess.run(xdm + ["-a", f, "-n", name, "-f", "DIS/VAR80"], check=True)
    return path


if __name__ == "__main__":
    print(mkdisk())
