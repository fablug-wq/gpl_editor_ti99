"""Test harness: the editor in ti99-headless (js99er with GRAM on), and
xga99 as the reference assembler."""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(ROOT, "tools", "ext")
sys.path.insert(0, os.environ.get("TI99HEADLESS", os.path.join(EXT, "ti99-headless")))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import ti99headless                     # noqa: E402
from ti99headless import Machine        # noqa: E402
import build                            # noqa: E402
from gentables import OPS, FRAGMENTS    # noqa: E402

CARD = os.path.join(ROOT, "tools", "gram_card.cjs")
PSTART, HPEND, HSYMOK = 0xA460, 0xA002, 0xA004
UCODE = 0xE000

_image = None


def image():
    global _image
    if _image is None:
        _image = build.build(os.path.join(ROOT, "build"))
    return _image


class Editor:
    """The GPL editor running in a headless TI-99/4A."""

    def __init__(self, gram=True, **kw):
        self.m = Machine(image(), cards=[(CARD, {})] if gram else [], **kw)
        self.m.menu(2)
        self.m.wait_text("READY", max_frames=600)

    def close(self):
        self.m.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    def type(self, text):
        self.m.type(text)

    def enter(self, line):
        """Type a line and ENTER, and wait until the editor waits for a key
        again (the break key check in its output reads KSCAN too)."""
        self.m.type(line + "\r")
        self.m.wait_input()

    def screen(self):
        return self.m.screen_text()

    def last_lines(self, n=6):
        lines = [l.rstrip() for l in self.screen()]
        return [l for l in lines[-n:]]

    def command(self, line, max_frames=30000):
        """Type a line and wait until the editor waits for a key again
        (for lines that take long: KSCAN is not called meanwhile)."""
        self.m.type(line)
        self.m.press("ENTER")
        self.m.wait_input(max_frames=max_frames)

    def load(self, lines):
        """Put a program into the 32K as the editor stores it: lines is
        [(number, text)] (or texts, numbered 10, 20...)."""
        data = bytearray()
        for i, l in enumerate(lines):
            num, text = l if isinstance(l, tuple) else (10 * (i + 1), l)
            t = text.encode("ascii")
            data += bytes([num >> 8, num & 255, len(t)]) + t + b"\xff\xff"   # text only
        self.m.poke(PSTART, bytes(data))
        end = PSTART + len(data)
        self.m.poke(HPEND, bytes([end >> 8, end & 255]))
        self.m.poke(HSYMOK, b"\0")
        self.m.poke(0xA00D, b"\1")           # text-only lines are there

    def text_bytes(self):
        """The bytes the stored texts take (in tokens)."""
        end = self.m.word(HPEND)
        mem = self.m.ram(PSTART, end - PSTART)
        total, i = 0, 0
        while i < len(mem):
            ln = mem[i + 2]
            total += ln
            i += 3 + ln
            olen = (mem[i] << 8) | mem[i + 1]
            i += 2 + (0 if olen == 0xFFFF else olen)
        return total

    def object_lengths(self):
        """The object length field of every record (>FFFF: text only)."""
        end = self.m.word(HPEND)
        mem = self.m.ram(PSTART, end - PSTART)
        out, i = [], 0
        while i < len(mem):
            i += 3 + mem[i + 2]
            olen = (mem[i] << 8) | mem[i + 1]
            out.append(olen)
            i += 2 + (0 if olen == 0xFFFF else olen)
        return out

    def program(self):
        """The program in the 32K: [(number, text)]."""
        end = self.m.word(HPEND)
        mem = self.m.ram(PSTART, end - PSTART)
        out, i = [], 0
        while i < len(mem):
            n, ln = (mem[i] << 8) | mem[i + 1], mem[i + 2]
            out.append((n, detoken(mem[i + 3:i + 3 + ln])))
            i += 3 + ln
            olen = (mem[i] << 8) | mem[i + 1]
            i += 2 + (0 if olen == 0xFFFF else olen)
        return out

    def gram(self, addr, n):
        return bytes(self.m.card(0, op="read", addr=addr, n=n))

    def wait_prompt(self, max_frames=3000):
        """Wait until the editor waits for a key again."""
        self.m.wait_input(max_frames=max_frames) if hasattr(self.m, "wait_input") else self.m.frames(60)


def detoken(text):
    """A stored line's text, out of its tokens (see encode in asm.gpl)."""
    out = ""
    for k, b in enumerate(text):
        if b < 0x80:
            out += chr(b)
        elif b - 0x80 < len(OPS):
            out += OPS[b - 0x80][0] + (" " if k + 1 < len(text) else "")
        else:
            out += FRAGMENTS[b - 0x80 - len(OPS)]
    return out


def xga99_bytes(lines, grom=UCODE):
    """Assemble lines (xga99 syntax) at grom with xga99: the bytes."""
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "t.gpl")
        out = os.path.join(d, "t.gbc")
        with open(src, "w") as f:
            f.write(f"        grom >{grom:04x}\n        aorg >{grom & 0x1fff:04x}\n")
            for l in lines:
                f.write(l + "\n")
        r = subprocess.run([sys.executable, os.path.join(EXT, "xdt99", "xga99.py"), src, "-q", "-o", out],
                           capture_output=True, text=True)
        if r.returncode:
            raise AssertionError(r.stdout + r.stderr)
        data = open(out, "rb").read()
        return data
