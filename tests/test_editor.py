"""The GPL editor in an emulated TI-99/4A: the assembler against xga99,
the editor's commands, programs run."""
import os
import unittest


from harness import Editor, xga99_bytes, UCODE, ROOT, OPS
import listing  # noqa: E402 (harness puts tools on the path)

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

    def same_as_xga99(self, lines, xga99_lines=None):
        ref = xga99_bytes(xga99_lines or lines)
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

    def test_predefined_names(self):
        """Console names need no EQU; a program's own definition wins."""
        lines = [" ST @KEY,@>8300", " DST @TIMER,V@>0100", " CLR @STATUS", " ST 1,@KEYBRD",
                 " DST @FAC,@VPAB", " ST @VDPSTT,@RANDOM", " DST @ARG,@FPERAD", " ST @SGN,@EXP",
                 " DST @VSPTR,@VSTACK", " ST @ERCODE,@MAXMEM", " ST @JOYX,@JOYY", " DCLR @YPT",
                 " ST @XPT,@CB", " ST @MOTION,@DATSTK", " ST @SUBSTK,V@>0102",
                 " MOVE 8,G@$,V@PATTAB+>208", " ST 1,V@SCREEN+33", " CLR V@COLTAB(@YPT)",
                 " MOVE 4,V@SPRATT,V@SPRMOT", " DST >0800,V@SPRPAT+>3A0", " RTN"]
        self.same_as_xga99(lines, listing.predef_equs(lines) + lines)
        own = ["KEY EQU >A000", " ST @KEY,@TIMER", " ST @RANDOM,@JOYY", "RANDOM EQU >8301", " RTN"]
        self.same_as_xga99(own, listing.predef_equs(own) + own)
        self.assertEqual(listing.predef_equs(own), ["JOYY    EQU  >8376", "TIMER   EQU  >8379"])

    def test_pass2_only_where_needed(self):
        """Pass 1 writes the code; pass 2 does again only the lines with a
        forward label (also the first statement) and, when the program
        defines a predefined name it used before, the lines that took a
        predefined value; an EQU or BSS with a forward label makes pass 2
        go over every line. The bytes are xga99's all the same."""
        self.same_as_xga99([" RTN", " B L2", " CALL L3", " DATA L2,L3+2,$", "L2 DATA Y",
                            " BR L3", "X EQU Y+1", " DATA X,N", "Y EQU 5",
                            "L3 MOVE 2,G@L2,V@>0100", " BSS N", "N EQU 3", " RTN"])
        own = [" RTN", " ST @MOTION,@>8300", " DST @TIMER,@KEY", "MOTION EQU >8301", " RTN"]
        self.same_as_xga99(own, listing.predef_equs(own) + own)
        with Editor() as e:                       # a predefined value taken first: its
            e.load([" RTN", " ST @MOTION,@>8300",  # size changes in pass 2, as before
                    "L DATA 0", "MOTION BYTE 0"])
            self.assertEqual(run(e)[-2], "* BAD VALUE IN 30")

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
                 ("10 ST 'ABC',@>8300", "* INCORRECT STATEMENT"),        # two characters at most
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
        for prog, msg in [(["B NOWHRE"], "* UNDEFINED LABEL IN 10"),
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
            rows = [r.rstrip() for r in e.screen() if r.strip()]
            self.assertEqual(rows, ["  TI GPL EDITOR - BY FABLUG", "  ** READY **", " >"])
            self.assertEqual([r.rstrip() for r in e.screen()[-5:]],
                             ["  TI GPL EDITOR - BY FABLUG", "", "  ** READY **", "", " >"])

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

    def test_no_gram(self):
        """Without GRAM (an emulator with it off): said at the start, and
        RUN and immediate statements refuse instead of doing nothing."""
        with Editor(gram=False) as e:
            e.wait_prompt()
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertEqual(rows[:3], ["TI GPL EDITOR - BY FABLUG", "** READY **",
                                        "* NO GRAM: RUN NEEDS GRAM"])
            e.enter("10 ALL 42")
            e.enter("RUN")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* NO GRAM")
            e.enter("ALL 42")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* NO GRAM")
            e.enter("CODE")                               # assembling works
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "10 >E000 07 2A")
        with Editor() as e:
            self.assertNotIn("* NO GRAM: RUN NEEDS GRAM", [r.strip() for r in e.screen()])

    def test_edit_command(self):
        """EDIT n, then up/down enter the line and go on to the next."""
        def last(e, n=2):
            return [r.strip() for r in e.screen() if r.strip()][-n:]
        with Editor() as e:
            for l in ["10 ST 1,@>8300", "20 ST 2,@>8300", "30 ST 3,@>8300"]:
                e.enter(l)
            e.enter("EDIT 20")
            self.assertEqual(last(e), [">EDIT 20", ">20 ST 2,@>8300"])
            e.type("{LEFT}" * 8 + "5{DOWN}")              # entered, then line 30
            self.assertEqual(e.program()[1], (20, "ST 5,@>8300"))
            self.assertEqual(last(e, 1), [">30 ST 3,@>8300"])
            e.type("{UP}{UP}")
            self.assertEqual(last(e, 1), [">10 ST 1,@>8300"])
            e.type("{UP}")                                # before the first: the end
            self.assertEqual(last(e, 1), [">"])
            e.type("30{DOWN}{DOWN}")                      # after the last: the end
            self.assertEqual(last(e, 1), [">"])
            e.type("EDIT 10\r9\r")                       # ENTER: the end
            self.assertEqual(e.program()[0], (10, "ST 1,@>83009"))
            self.assertEqual(last(e, 1), [">"])
            e.enter("EDIT 99")
            self.assertEqual(last(e), ["* BAD LINE NUMBER", ">"])
            e.type("EDIT 20\r{LEFT}{LEFT}{LEFT}{LEFT}{LEFT}{LEFT}{LEFT}X{DOWN}")
            e.wait_prompt()
            self.assertEqual(last(e, 2), ["* INCORRECT STATEMENT", ">"])   # editing ends
            self.assertEqual(e.program()[1], (20, "ST 5,@>8300"))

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

    def test_old_format1_and_mistakes(self):
        """OLD reads the older format (lines with their objects: left out);
        a listing with a mistake loads whole, the first mistake said at
        the end, and RUN says it again."""
        with Editor(dsk={1: os.path.join(ROOT, "tests", "format1.dsk")}) as e:
            e.command("OLD DSK1.HELLO")
            self.assertEqual(e.program()[0], (100, "* HELLO: FMT WRITES ON THE SCREEN"))
            e.type("RUN")
            e.m.press("ENTER")
            e.m.wait_text("HELLO, WORLD!", max_frames=3000, offset=0)
            e.m.frames(30)
            e.m.press("A")
            e.m.wait_text("** DONE **", max_frames=600)
            e.command("OLD DSK1.COLLISION")
            self.assertEqual(len(e.program()), 396)
            e.type("RUN")
            e.m.press("ENTER")
            e.m.wait_text("LEVEL 1", max_frames=3000, offset=0)
        with Editor() as e:
            e.load([" RTN", " ST 300,@>8300", " CLR #9", " RTN"])   # mistakes: as OLD
            e.enter("SAVE DSK1.SRC,TEXT")                              # of a PC file
            e.enter("NEW")
            e.command("OLD DSK1.SRC")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* INCORRECT STATEMENT IN 30")
            self.assertEqual([t for n, t in e.program()], [" RTN", " ST 300,@>8300", " CLR #9", " RTN"])
            self.assertEqual(run(e)[-2], "* INCORRECT STATEMENT IN 30")

    def test_insert_in_long_program(self):
        """A line inserted or changed with more listing after it than there
        is free memory: what follows moves up in place (it used to go
        through a spare place, past >FFFF onto the 9900 code at >2000)."""
        prog = [(10 * (i + 1), " BYTE 1,2,3,4,5,6,7,8,9,10,11,12,13,14") for i in range(500)]
        with Editor() as e:
            e.load(prog)
            e.command("SIZE")
            free = int(e.last_lines(3)[-2].split()[0])
            self.assertLess(free, 5000)
            e.enter("5 * HEAD")
            e.enter("6 * AND MORE")
            e.enter("2500 BYTE 9")
            e.enter("2505 * MIDDLE")
            prog[249] = (2500, " BYTE 9")
            prog[250:250] = [(2505, " * MIDDLE")]
            prog[0:0] = [(5, " * HEAD"), (6, " * AND MORE")]
            self.assertEqual([(n, t.strip()) for n, t in e.program()],
                             [(n, t.strip()) for n, t in prog])
            e.enter("7 * STILL TYPING")
            self.assertEqual(e.program()[2], (7, "* STILL TYPING"))
            fast = open(os.path.join(ROOT, "build", "fast.bin"), "rb").read()[:0x1D60]
            self.assertEqual(e.m.ram(0x2000, len(fast)), fast)    # (not its data)

    def test_save_text(self):
        """SAVE ,TEXT: a listing (DIS/VAR); OLD crunches it as it loads."""
        prog = ["START ALL 32", " MOVE 5,G@MSG,V@>2000", " RTN", "MSG TEXT 'Hello'"]
        with Editor() as e:
            for i, l in enumerate(prog):
                e.enter(f"{(i + 1) * 10} {l}")
            e.enter("SAVE DSK1.SRC,TEXT")
            f = e.m.files(1)["SRC"]
            self.assertEqual(f["reclen"], 128)
            self.assertEqual([r.decode() for r in f["records"]],
                             [f"{(i + 1) * 10} {l}" for i, l in enumerate(prog)])
            e.enter("SAVE DSK1.BIN")
            f = e.m.files(1)["BIN"]
            self.assertEqual((f["reclen"], f["records"][0]), (254, b"GPLED\x02"))
            self.assertEqual(len(f["records"]), 1 + len(prog))
            e.enter("NEW")
            e.command("OLD DSK1.SRC")
            self.assertEqual([t for n, t in e.program()], prog)
            self.assertLess(e.text_bytes(), sum(map(len, prog)))  # in tokens already
            e.enter("SAVE DSK1.X,LIST")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* BAD NAME")

    def test_show(self):
        with Editor() as e:
            def shown(line):
                e.enter(line)
                return [r.strip() for r in e.screen() if r.strip()][-2]
            self.assertEqual(shown("SHOW PATTAB"), ">0800  2048")
            self.assertEqual(shown("SHOW SPRATT+4-'A'"), ">02C3  707")
            self.assertEqual(shown("SHOW 0"), ">0000  0")
            e.enter("10 TOP EQU >E1FF")
            e.enter("20 KEY EQU >8300")
            e.enter("30 RTN")
            self.assertEqual(shown("SHOW TOP"), "* UNDEFINED LABEL")    # known after RUN
            run(e)
            self.assertEqual(shown("SHOW TOP+1"), ">E200  57856")
            self.assertEqual(shown("SHOW KEY"), ">8300  33536")         # the program's wins
            self.assertEqual(shown("SHOW 1 2"), "* INCORRECT STATEMENT")
            self.assertEqual(shown("40 SHOW KEY"), "* CAN'T DO THAT")       # not in a program
            self.assertEqual(shown("40  SHOW KEY"), "* CAN'T DO THAT")
            self.assertEqual(shown("40 LIST 1"), "* CAN'T DO THAT")
            self.assertEqual(shown("40 SHOWX 1"), "* INCORRECT STATEMENT")

    def test_immediate(self):
        with Editor() as e:
            e.enter("ST 'X',V@>2000")
            self.assertEqual(e.m.vram(0x2000, 1), b"X")
            e.enter("ST >41,@YPT")                        # predefined names
            e.enter("ST @YPT,V@>2002")
            self.assertEqual(e.m.vram(0x2002, 1), b"A")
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
        disk = os.path.join(ROOT, "dist", "EXAMPLES.DSK")
        with Editor(dsk={1: disk}) as e:
            for name, shown, after in [("HELLO", "HELLO, WORLD!", "A"), ("SPRITE", "PRESS A KEY", "A"),
                                       ("KEYS", None, "GPL!\r"), ("COUNT", None, None),
                                       ("CHARS", None, "A"), ("FIRST", "HELLO", "A"),
                                       ("I01CIAO", "CIAO MONDO!", "A"), ("E01HELLO", "HELLO WORLD!", "A")]:
                e.command("OLD DSK1." + name)
                self.assertLess(e.text_bytes(), sum(len(t) for n, t in e.program()))  # in tokens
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

    def test_froggy(self):
        """The game: the frog hops, a car costs a life, three end it."""
        with Editor(dsk={1: os.path.join(ROOT, "dist", "EXAMPLES.DSK")}) as e:
            e.command("OLD DSK1.FROGGY")
            e.type("RUN")
            e.m.press("ENTER")
            e.m.wait_text("LIVES 3", max_frames=6000)
            e.m.frames(30)
            fy, fx = e.m.vram(0x300, 2)
            self.assertEqual((fy, fx), (111, 120))
            e.m.type("D")                                   # right
            e.m.frames(10)
            self.assertEqual(e.m.vram(0x300, 2), bytes([111, 128]))
            e.m.type("S")
            e.m.frames(10)
            x0 = e.m.vram(0x305, 1)[0]                     # the cars move by themselves
            e.m.frames(10)
            self.assertNotEqual(e.m.vram(0x305, 1)[0], x0)
            e.m.type("E")                                   # into the first lane
            e.m.frames(2)                                   # (or hit at once)
            self.assertTrue(e.m.vram(0x300, 1)[0] == 95 or e.m.ram(0x8314, 1)[0] == 2)
            for _ in range(600):                            # a car comes
                e.m.frames(5)
                if e.m.ram(0x8314, 1)[0] < 3:
                    break
            self.assertEqual(e.m.ram(0x8314, 1)[0], 2)
            e.m.frames(10)                                  # HIT puts it back
            self.assertEqual(e.m.vram(0x300, 1)[0], 111)    # at the start
            self.assertIn("LIVES 2", e.screen()[0])
            for _ in range(2):                              # and twice more
                e.m.frames(80)
                e.m.type("E")
                for _ in range(600):
                    e.m.frames(5)
                    if "GAME OVER" in " ".join(e.screen()) or e.m.vram(0x300, 1)[0] == 111:
                        break
            e.m.wait_text("GAME OVER", max_frames=3000)
            e.m.frames(80)
            e.m.type("A")
            e.m.wait_text("** DONE **", max_frames=600)

    def test_collision(self):
        """The game: the lanes, the cars run by themselves, a lane change,
        a dot eaten, the next level, head-on crashes end it."""
        def player():                                   # y, x, ring of your car
            r = e.m.ram(0x830C, 12)
            return r[0], r[1], r[6]
        with Editor(dsk={1: os.path.join(ROOT, "dist", "EXAMPLES.DSK")}) as e:
            e.command("OLD DSK1.COLLISION")
            e.type("RUN")
            e.m.press("ENTER")
            # offset=0: a screen full of walls (characters >127) would
            # make the guess TI BASIC's offset 96
            e.m.wait_text("LEVEL 1", max_frames=6000, offset=0)
            self.assertEqual(e.m.vram(2 * 32 + 1, 1)[0], 132)     # the outer lane's corner
            self.assertEqual(e.m.vram(3 * 32 + 15, 1)[0], 152)    # a gap between lanes
            self.assertIn("LIVES 3", e.m.screen_text(0)[0])
            y, x, ring = player()
            self.assertEqual((y, ring), (175, 0))                 # on the bottom of the outer lane
            e.m.frames(20)
            self.assertGreater(player()[1], x)                    # driving right by itself
            self.assertGreater(e.m.word(0x832A), 0)               # dots eaten
            e.m.hold("E")                                         # up at the gap
            e.m.frames(60)
            e.m.release()
            y, x, ring = player()
            self.assertLess(y, 175)
            self.assertGreater(ring, 0)
            self.assertEqual(e.m.vram(0x0303, 1)[0], 0x07)        # the cars' colours
            e.m.poke(0x832C, bytes([0, 1]))                       # one dot left
            e.m.wait_text("LEVEL 2", max_frames=1200, offset=0)
            self.assertEqual(e.m.ram(0x8345)[0], 9)               # faster
            self.assertEqual(player()[2], 0)                      # back at the start
            for lives in (2, 1):                                  # the computer car comes
                for _ in range(300):                              # head on: a life
                    e.m.frames(5)
                    if e.m.ram(0x832E)[0] == lives:
                        break
                self.assertEqual(e.m.ram(0x832E)[0], lives)
            e.m.wait_text("GAME OVER", max_frames=3000, offset=0)
            e.m.frames(80)
            e.m.type("A")
            e.m.wait_text("** DONE **", max_frames=600, offset=0)

    def test_list_noline(self):
        """LIST NOLINE: no line numbers, label in column 0, mnemonic in 7,
        operands in 13; comments and label-only lines as they are."""
        with Editor() as e:
            for l in ["10 START ALL 32", "20  DST >0900,@FAC", "30 LOOP SCAN", "40   BR LOOP",
                      "50 SACN", "60 * ST @>8300 IN A COMMENT", "70 X:  ST   @>8300,@>8302",
                      "80 ABCDEF RTN"]:
                e.enter(l)
            def listed(cmd):
                e.enter(cmd)
                rows = [r[2:].rstrip() for r in e.screen()]
                i = rows.index(cmd)
                return rows[i + 1:-1]
            self.assertEqual(listed("LIST NOLINE"),
                             ["START  ALL   32", "       DST   >0900,@FAC", "LOOP   SCAN",
                              "       BR    LOOP", "SACN", "* ST @>8300 IN A COMMENT",
                              "X:     ST    @>8300,@>8302",
                              "ABCDEF RTN"])
            self.assertEqual(listed("LIST 30-50 NOLINE"), ["LOOP   SCAN", "       BR    LOOP", "SACN"])
            e.enter("LIST NOLIN")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* INCORRECT STATEMENT")

    def test_no_cassette(self):
        """SAVE and OLD refuse CS1, CS2 (the cassette takes fixed records
        only) before calling the DSR; the program stays."""
        with Editor() as e:
            e.enter("10 START RTN")
            for cmd in ["SAVE CS1", "SAVE CS2,TEXT", "OLD CS1", "OLD CS1.X"]:
                e.enter(cmd)
                self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* NO CASSETTE")
            e.enter("SAVE C")                               # one character: not CS
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* I/O ERROR")
            e.enter("LIST")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "10 START RTN")

    def test_list_wide(self):
        """LIST WIDE: the 40-column text mode; the number in 5 columns, then
        label, mnemonic and operands in columns 6, 13 and 19; rows that go
        on start at the operand column. At the end a key brings back the
        32-column screen, the lines listed there as LIST shows them."""
        lines = ["10 START ALL 32", "20  DST >0900,@FAC", "30 LOOP SCAN", "40   BR LOOP",
                 "50 SACN", "60 * ST @>8300 IN A COMMENT", "70 X:  ST   @>8300,@>8302",
                 "12345  MOVE >0010,G@TABLE1+8,V@>0300"]
        with Editor() as e:
            for l in lines:
                e.enter(l)
            def wide(cmd):
                e.type(cmd)
                e.m.press("ENTER")
                e.m.wait_input()
                self.assertEqual(e.m.screen_mode(), "text")
                return [r.rstrip() for r in e.screen() if r.strip()]
            self.assertEqual(wide("LIST WIDE"),
                             ["   10 START  ALL   32", "   20        DST   >0900,@FAC",
                              "   30 LOOP   SCAN", "   40        BR    LOOP", "   50 SACN",
                              "   60 * ST @>8300 IN A COMMENT", "   70 X:     ST    @>8300,@>8302",
                              "12345        MOVE  >0010,G@TABLE1+8,V@>0", "                   300"])
            e.m.press("A")
            e.wait_prompt()
            self.assertEqual(e.m.screen_mode(), "graphics")
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertEqual(rows[:3], ["10 START ALL 32", "20  DST >0900,@FAC", "30 LOOP SCAN"])
            self.assertEqual(rows[-3:], ["12345  MOVE >0010,G@TABLE1+8", ",V@>0300", ">"])
            for cmd in ["LIST 30-50 NOLINE WIDE", "LIST 30-50 WIDE NOLINE"]:
                self.assertEqual(wide(cmd), ["LOOP   SCAN", "       BR    LOOP", "SACN"])
                e.m.press("ENTER")
                e.wait_prompt()
                self.assertEqual([r[2:].rstrip() for r in e.screen() if r.strip()],
                                 ["LOOP   SCAN", "       BR    LOOP", "SACN", ""])
            e.enter("LIST WIDER")
            self.assertEqual(e.m.screen_mode(), "graphics")
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* INCORRECT STATEMENT")
            e.enter("SHOW 1")                               # and the editor goes on
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], ">0001  1")

    def test_list_pause_and_break(self):
        """SPACE pauses LIST until SPACE again; FCTN-4 stops it, and LIST
        WIDE then shows the 32-column screen where it got to."""
        for wide in (False, True):
            with Editor() as e:
                e.load([(n, " MOVE >0010,G@TABLE1+8,V@>0300") for n in range(100, 3100, 10)])
                e.type("LIST WIDE" if wide else "LIST")
                e.m.press("ENTER")
                e.m.frames(60)
                e.m.press("SPACE")
                e.m.frames(30)                      # the line in print ends first
                paused = e.screen()
                e.m.frames(120)
                self.assertEqual(e.screen(), paused)
                e.m.press("SPACE")
                e.m.frames(60)
                self.assertNotEqual(e.screen(), paused)
                e.m.press("FCTN", "4")
                e.wait_prompt()
                self.assertEqual(e.m.screen_mode(), "graphics")
                rows = [r.strip() for r in e.screen() if r.strip()]
                self.assertEqual(rows[-1], ">")
                self.assertEqual(rows[-2], "@>0300")
                last = int(rows[-3].split()[0])
                self.assertTrue(100 < last < 1000)
                self.assertEqual(rows[-5], "%d  MOVE >0010,G@TABLE1+8,V" % (last - 10))
                e.enter("SHOW 1")
                self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], ">0001  1")

    def test_names_six_characters(self):
        """A label or a name in an expression has 6 characters at most."""
        with Editor() as e:
            for line in ["10 ABCDEFG RTN", "10  B ABCDEFG", "ST 1,@COUNTER"]:
                e.enter(line)
                self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], "* NAME TOO LONG")
            e.enter("10 ABCDEF B ABCDEF")
            self.assertEqual(e.program(), [(10, "ABCDEF B ABCDEF")])

    def test_break_stops_list(self):
        with Editor() as e:
            e.load([(n, " RTN") for n in range(100, 1100, 10)])
            e.type("LIST")
            e.m.press("ENTER")
            e.m.frames(30)
            e.m.press("FCTN", "4")
            e.wait_prompt()
            rows = [r.strip() for r in e.screen() if r.strip()]
            self.assertTrue(any(r.startswith("100 ") for r in rows))
            self.assertFalse(any(r.startswith("1090 ") for r in rows))    # stopped before the end
            self.assertEqual(rows[-1], ">")
            e.enter("SHOW 1")                               # and the editor goes on
            self.assertEqual([r.strip() for r in e.screen() if r.strip()][-2], ">0001  1")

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


class Cartridge(unittest.TestCase):
    """tools/mkcart.py: a program of the editor as a cartridge of its own."""

    def test_froggy_cartridge(self):
        import tempfile
        import mkcart
        from harness import Machine
        with tempfile.TemporaryDirectory() as d:
            out, size, warnings = mkcart.mkcart(os.path.join(ROOT, "examples", "froggy.txt"), "Froggy",
                                                os.path.join(d, "FROGGYG.BIN"))
            self.assertEqual(warnings, [])
            self.assertLess(size, 0x2000)
            with Machine(out) as m:                     # no GRAM, no editor
                m.frames(120)
                m.type(" ")
                m.wait_text("2 FOR FROGGY", max_frames=600)
                m.menu(2)
                m.wait_text("LIVES 3", max_frames=600)
                m.frames(30)
                m.type("D")
                m.frames(10)
                self.assertEqual(m.vram(0x300, 2), bytes([111, 128]))
                self.assertEqual(m.vram(0x0C40 + 15, 1), b"\xf0")     # its own characters

    def test_collision_cartridge(self):
        import tempfile
        import mkcart
        from harness import Machine
        with tempfile.TemporaryDirectory() as d:
            out, size, warnings = mkcart.mkcart(os.path.join(ROOT, "examples", "collision.txt"), "Collision",
                                                os.path.join(d, "COLLISIONG.BIN"))
            self.assertEqual(warnings, [])
            self.assertLess(size, 0x2000)
            with Machine(out) as m:                     # no GRAM, no editor
                m.frames(120)
                m.type(" ")
                m.wait_text("2 FOR COLLISION", max_frames=600)
                m.menu(2)
                m.wait_text("LEVEL 1", max_frames=900, offset=0)
                self.assertEqual(m.vram(0x0C80, 8), b"\xff" * 8)       # its own characters
                m.joystick(1, "UP")                                     # up at the gap
                m.frames(40)
                m.joystick(1)
                self.assertGreater(m.ram(0x830C + 6)[0], 0)             # another lane
                def driven(frames):                     # pixels, around the corners too
                    n, (y, x) = 0, m.ram(0x830C, 2)
                    for _ in range(frames):
                        m.frames(1)
                        y1, x1 = m.ram(0x830C, 2)
                        n += abs(y1 - y) + abs(x1 - x)
                        y, x = y1, x1
                    return n
                normal = driven(30)
                m.joystick(1, "FIRE")                   # faster
                fast = driven(30)
                m.joystick(1)
                self.assertGreater(normal, 20)
                self.assertGreater(fast, normal * 3 // 2)

    def test_warnings(self):
        import tempfile
        import mkcart
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "p.txt")
            open(src, "w").write("10 START B >E000\n20  MOVE 1,G@>E100,V@0\n30  RTN\n")
            out, size, warnings = mkcart.mkcart(src, "x", os.path.join(d, "XG.BIN"))
            self.assertEqual(len(warnings), 2)


if __name__ == "__main__":
    unittest.main()
