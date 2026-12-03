"""The GPL editor in an emulated TI-99/4A: the assembler against xga99,
the editor's commands, programs run."""
import os
import unittest

from harness import Editor, xga99_bytes, UCODE, ROOT, OPS

HERE = os.path.dirname(os.path.abspath(__file__))


def corpus(name):
    return [l for l in open(os.path.join(HERE, name)).read().split("\n") if l.strip()]


def run(e, max_frames=6000):
    """RUN: until ** DONE ** or an error; the last rows."""
    e.enter("ALL 32")                       # a clean screen (an immediate statement)
    e.type("RUN")
    e.m.press("ENTER")
    for _ in range(max_frames // 10):
        e.m.frames(10)
        rows = [r.strip() for r in e.screen()]
        if any("DONE" in r or r.startswith("*") for r in rows):
            e.m.frames(10)
            return [r.strip() for r in e.screen() if r.strip()]
    raise AssertionError("RUN did not end: " + repr(rows))


class Assembler(unittest.TestCase):
    """The bytes in GRAM after RUN are xga99's (the program starts with
    RTN: RUN only returns)."""

    def same_as_xga99(self, lines):
        ref = xga99_bytes(lines)
        with Editor() as e:
            e.load(lines)
            rows = run(e)
            self.assertIn("** DONE **", rows)
            got = e.gram(UCODE, len(ref))
        if got != ref:
            # the first line that differs
            pos = 0
            for i, l in enumerate(lines):
                b = xga99_bytes(lines[:i + 1])
                if got[pos:len(b)] != b[pos:]:
                    self.fail(f"{l!r}: xga99 {b[pos:].hex(' ')}, editor {got[pos:len(b)].hex(' ')}")
                pos = len(b)
            self.fail("differs")

    def test_instructions(self):
        self.same_as_xga99(corpus("corpus_basic.gpl"))

    def test_labels_and_expressions(self):
        self.same_as_xga99([" RTN"] + corpus("corpus_labels.gpl"))

    def test_every_mnemonic(self):
        """A line for every entry of the mnemonic table."""
        sample = {0: "{}", 1: "{} 1,@>8300", 2: "{} 5", 3: "{} >6000", 4: "{} $",
                  5: "{} @>8300", 6: "{} 1,@>8300", 7: "{} 2,@>8300,V@>0100", 8: "{} 5",
                  9: "{} 1,2", 10: "{} 1,>1234", 11: "{} 'AB'", 12: "{} 'AB'",
                  13: "Q {} 1", 15: "{} 2", 16: "{} 3,@>8300"}
        fmt = {"HTEXT": "{} 'AB'", "VTEXT": "{} 'AB'", "HCHAR": "{} 2,'A'", "VCHAR": "{} 2,'A'",
               "COL+": "{} 1", "ROW+": "{} 1", "HSTR": "{} 2,@>8300", "BIAS": "{} 1",
               "ROW": "{} 1", "COL": "{} 1", "FOR": "{} 2"}
        lines, names = [" RTN"], set()
        for name, f, o in OPS:
            if f in sample:
                lines.append(" " + sample[f].format(name) if f != 13 else sample[f].format(name))
                names.add(name)
        lines.append(" FMT")
        for name, f, o in OPS:
            if name in fmt:
                lines.append(" " + fmt[name].format(name))
                names.add(name)
        lines += [" FEND", " FEND"]
        names |= {"FMT", "FEND", "END"}               # END: ignored by both
        self.assertEqual(names, {n for n, f, o in OPS})
        self.same_as_xga99(lines)

    def test_fmt(self):
        self.same_as_xga99(corpus("corpus_fmt.gpl"))

    def test_errors(self):
        cases = [("10 ST 1", "* INCORRECT STATEMENT"),
                 ("10 FOO 1,@>8300", "* INCORRECT STATEMENT"),
                 ("10 ST 1,G@>6000", "* INCORRECT STATEMENT"),
                 ("10 MOVE 1,@>8300,#9", "* BAD VALUE"),
                 ("10 MOVE 1,@>8300,#LBL", None),        # checked at RUN
                 ("10 ST 1,@>8300(@>2000)", "* BAD VALUE"),
                 ("10 TEXT 'ABC", "* INCORRECT STATEMENT"),
                 ("0 RTN", "* BAD LINE NUMBER"),
                 ("40000 RTN", "* BAD LINE NUMBER")]
        with Editor() as e:
            for line, msg in cases:
                e.enter(line)
                rows = [r.strip() for r in e.screen() if r.strip()]
                if msg:
                    self.assertEqual(rows[-2], msg, line)
                else:
                    self.assertEqual(rows[-2], ">" + line, line)
            e.enter("20 LBL EQU 9")
            self.assertEqual(e.program(), [(10, "MOVE 1,@>8300,#LBL"), (20, "LBL EQU 9")])
            rows = run(e)
            self.assertIn("* BAD VALUE IN 10", rows)

    def test_run_errors(self):
        for prog, msg in [(["B NOWHERE"], "* UNDEFINED LABEL IN 10"),
                          (["X RTN", "X RTN"], "* DUPLICATE LABEL IN 20"),
                          ([" RTN", " BR >C000"], "* BRANCH OUT OF RANGE IN 20")]:
            with Editor() as e:
                e.load(prog)
                self.assertIn(msg, run(e), prog)


class Commands(unittest.TestCase):

    def test_lines_list_delete(self):
        with Editor() as e:
            e.enter("20 RTN")
            e.enter("10 START ALL 32")
            e.enter("30  * indented comment")
            e.enter("15 st 'a',v@>100")
            self.assertEqual(e.program(), [(10, "START ALL 32"), (15, "ST 'a',V@>100"),
                                           (20, "RTN"), (30, " * INDENTED COMMENT")])
            e.enter("15")                                # delete
            e.enter("20 B START")                        # replace
            e.enter("LIST")
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertEqual(rows[-4:-1], ["10 START ALL 32", "20 B START", "30  * INDENTED COMMENT"])
            e.enter("LIST 20")
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertEqual(rows[-2], "20 B START")
            e.enter("LIST 15-")
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertEqual(rows[-3:-1], ["20 B START", "30  * INDENTED COMMENT"])
            e.enter("NEW")
            self.assertEqual(e.program(), [])

    def test_tokens(self):
        """Lines are stored in tokens and come back as typed."""
        lines = ["START ST 1,@>8300", "   DST >0000,V@>8300", "MSG TEXT 'ST @>83 ,V@>'",
                 " RTN;NO SPACE", "RTN: RTN", " B   START", "   ", "V@> EQU 1", "LOOP0 ST >0000,@>8301"]
        typed = [l for l in lines if l.strip() and l != "V@> EQU 1"]
        with Editor() as e:
            for i, l in enumerate(lines):
                e.enter(f"{(i + 1) * 10} {l}")
            got = [t for n, t in e.program()]
            self.assertEqual(got, typed)
            raw = sum(len(t) for t in typed)
            self.assertLess(e.text_bytes(), raw * 0.8)
            e.enter("ALL 32")
            e.enter("LIST")
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertIn("30 MSG TEXT 'ST @>83 ,V@>'", rows)
            self.assertIn("20    DST >0000,V@>8300", rows)
            e.enter("SAVE DSK1.TOK")
            e.enter("NEW")
            e.enter("OLD DSK1.TOK")
            self.assertEqual([t for n, t in e.program()], typed)
            self.assertIn("** DONE **", run(e))           # crunched again at RUN
            self.assertEqual([t for n, t in e.program()], typed)
            e.type("30{UP}\r")                           # recalled and entered again
            self.assertEqual([t for n, t in e.program()], typed)

    def test_code_labels(self):
        prog = ["COUNT EQU >8310", "START ST 10,@COUNT", "LOOP DEC @COUNT", " BR LOOP", " RTN",
                "MSG TEXT 'HELLO'"]
        ref = xga99_bytes(prog)
        with Editor() as e:
            for i, l in enumerate(prog):
                e.enter(f"{(i + 1) * 10} {l}")
            e.enter("ALL 32")
            e.enter("CODE")
            rows = [r.strip() for r in e.screen() if r.strip()]
            code = rows[rows.index(">CODE") + 1:-1]
            self.assertEqual(code[0], "20 >E000 BE 10 0A")
            self.assertEqual(bytes.fromhex("".join(r.split(" ", 2)[2] for r in code)), ref)
            e.enter("CODE 30-40")
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertEqual(rows[-3:-1], ["30 >E003 92 10", "40 >E005 40 03"])
            e.enter("LABELS")
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertEqual(rows[-3:-1], ["COUNT  >8310  START  >E000", "LOOP   >E003  MSG    >E008"])

    def test_res_del_num(self):
        with Editor() as e:
            for i in range(1, 6):
                e.enter(f"{i} BYTE {i}")
            e.enter("RES")
            self.assertEqual([n for n, t in e.program()], [100, 110, 120, 130, 140])
            e.enter("RES 10,5")
            self.assertEqual([n for n, t in e.program()], [10, 15, 20, 25, 30])
            e.enter("DEL 15-25")
            self.assertEqual(e.program(), [(10, "BYTE 1"), (30, "BYTE 5")])
            e.enter("NUM 40,20")
            e.enter("BYTE 6")                            # after the offered "40 "
            e.enter("BYTE 7")                            # 60
            e.enter("")                                  # 80 alone: the end
            self.assertEqual(e.program(), [(10, "BYTE 1"), (30, "BYTE 5"), (40, "BYTE 6"), (60, "BYTE 7")])

    def test_edit_with_up(self):
        with Editor() as e:
            e.enter("10 ST 1,@>8300")
            e.type("10{UP}")                             # the line comes back to edit
            e.type("{LEFT}{LEFT}{LEFT}{LEFT}{LEFT}{LEFT}{LEFT}{LEFT}2\r")
            self.assertEqual(e.program(), [(10, "ST 2,@>8300")])
            e.type("10{UP}" + "{LEFT}" * 11 + "{INS}D\r")      # insert at the S
            self.assertEqual(e.program(), [(10, "DST 2,@>8300")])
            e.type("10{UP}" + "{LEFT}" * 7 + "{INS}0\r")
            self.assertEqual(e.program(), [(10, "DST 20,@>8300")])
            e.type("10{UP}" + "{LEFT}" * 13 + "{DEL}\r")       # delete the D
            self.assertEqual(e.program(), [(10, "ST 20,@>8300")])

    def test_size_and_bye(self):
        with Editor() as e:
            e.enter("SIZE")
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertTrue(rows[-2].endswith("BYTES FREE"), rows[-2])
            e.enter("10 RTN")
            e.enter("SIZE")
            rows2 = [r.strip() for r in e.screen() if r.strip()]
            self.assertLess(int(rows2[-2].split()[0]), int(rows[-2].split()[0]))

    def test_save_old(self):
        with Editor() as e:
            prog = ["START ALL 32", " MOVE 5,G@MSG,V@>2000", " RTN", "MSG TEXT 'Hello'"]
            for i, l in enumerate(prog):
                e.enter(f"{(i + 1) * 10} {l}")
            e.enter("SAVE DSK1.HELLO")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-1], ">")
            e.enter("NEW")
            e.enter("OLD DSK1.HELLO")
            self.assertEqual([t for n, t in e.program()], ["START ALL 32", " MOVE 5,G@MSG,V@>2000",
                                                         " RTN", "MSG TEXT 'Hello'"])
            rows = run(e)
            self.assertIn("** DONE **", rows)
            self.assertEqual(e.m.vram(0x2000, 5), b"Hello")
            e.enter("OLD DSK1.NOFILE")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* I/O ERROR")
            e.enter("OLD DSK9.X")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* I/O ERROR")

    def test_immediate(self):
        with Editor() as e:
            e.enter("ST 'X',V@>2000")
            self.assertEqual(e.m.vram(0x2000, 1), b"X")
            e.enter("10 VALUE EQU >41")
            e.enter("20 RTN")
            e.enter("ST VALUE,V@>2001")                  # no RUN yet: unknown
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* UNDEFINED LABEL")
            run(e)
            e.enter("ST VALUE,V@>2001")
            self.assertEqual(e.m.vram(0x2001, 1), b"A")
            e.enter("LOOP RTN")                           # no labels here
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* INCORRECT STATEMENT")


class Programs(unittest.TestCase):

    def test_examples_from_disk(self):
        import mkdisk
        disk = mkdisk.mkdisk(os.path.join(ROOT, "build", "EXAMPLES.DSK"))
        with Editor(dsk={1: disk}) as e:
            for name, shown, after in [("HELLO", "HELLO, WORLD!", "A"), ("SPRITE", "PRESS A KEY", "A"),
                                       ("KEYS", None, "GPL!\r"), ("COUNT", None, None),
                                       ("CHARS", None, "A")]:
                e.enter("OLD DSK1." + name)
                e.enter("ALL 32")
                e.type("RUN")
                e.m.press("ENTER")
                if shown:
                    e.m.wait_text(shown, max_frames=3000)
                    e.m.frames(30)
                if after:
                    e.m.frames(60)
                    e.m.type(after)
                e.m.wait_text("** DONE **", max_frames=3000)
                if name == "KEYS":
                    self.assertIn("GPL!", [r.strip() for r in e.screen()])
                if name == "CHARS":
                    self.assertEqual(e.m.vram(0x0C00, 8), bytes.fromhex("3C42A581A599423C"))
                if name == "COUNT":
                    self.assertIn("99", [r.strip() for r in e.screen()])

    def test_hello_and_key(self):
        prog = ["* HELLO WORLD", "START ALL 32", " MOVE 11,G@MSG,V@>0149",
                "WAIT SCAN", " BR WAIT", " RTN", "MSG TEXT 'HELLO WORLD'"]
        with Editor() as e:
            e.load(prog)
            e.type("RUN")
            e.m.press("ENTER")
            e.m.wait_text("HELLO WORLD", max_frames=3000)
            e.m.frames(30)
            self.assertNotIn("** DONE **", [r.strip() for r in e.screen()])
            e.m.press("A")
            e.m.wait_text("** DONE **", max_frames=600)

    def test_loop_subroutine_data(self):
        # writes 0..9 as digits with a counted loop and a subroutine
        prog = ["N EQU >8310", "P EQU >8312", " ST 0,@N", " DST >2000,@P",
                "LOOP CALL PUT", " INC @N", " CEQ 10,@N", " BR LOOP", " RTN",
                "PUT ST @N,V*P", " ADD '0',V*P", " DINC @P", " RTN"]
        with Editor() as e:
            e.load(prog)
            self.assertIn("** DONE **", run(e))
            self.assertEqual(e.m.vram(0x2000, 10), b"0123456789")

    def test_quit_keeps_program(self):
        with Editor() as e:
            e.enter("10 LOOP B LOOP")                    # never returns
            e.type("RUN")
            e.m.press("ENTER")
            e.m.frames(120)
            e.m.press("FCTN", "=")                       # QUIT
            e.m.wait_text("TEXAS INSTRUMENTS", max_frames=600)
            e.m.menu(2)
            e.m.wait_text("READY", max_frames=600)
            self.assertEqual(e.program(), [(10, "LOOP B LOOP")])

    def test_program_survives_reset(self):
        with Editor() as e:
            e.enter("10 RTN")
            e.enter("BYE")                              # back to the title screen
            e.m.wait_text("TEXAS INSTRUMENTS", max_frames=600)
            e.m.menu(2)
            e.m.wait_text("READY", max_frames=600)
            self.assertEqual(e.program(), [(10, "RTN")])


if __name__ == "__main__":
    unittest.main()
