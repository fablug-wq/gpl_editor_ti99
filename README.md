# GPL Editor for the TI-99/4A

A TI BASIC-like editor for GPL, the TI-99/4A's Graphics Programming
Language, running on the TI itself and written in GPL. You type numbered
lines, LIST them, RUN them: the editor assembles the listing into GRAM and
calls it, and a `RTN` in your program brings you back to `>`.

```
  TI GPL EDITOR - BY FABLUG

  ** READY **

 >100 START ALL 32
 >110  MOVE 5,G@MSG,V@>0149
 >120 WAIT SCAN
 >130  BR WAIT
 >140  RTN
 >150 MSG TEXT 'HELLO'
 >RUN
```

## What you need

- A TI-99/4A with the **32K memory expansion**.
- A **FinalGROM 99**: `dist/GPLEDG.BIN` is a GROM image for GROMs 3-7 with
  `G` in the header's reserved byte, so FinalGROM 99 turns it into
  writable GRAM. Copy it to the SD card; the TI menu shows
  `GPL EDITOR`.
- A disk system for SAVE and OLD (optional).

An emulator works too if it gives the cartridge GRAM: in js99er, tick
"GRAM enabled" in the options (the tests here run js99er in
[ti99-headless](https://github.com/fablug-wq/ti99-headless) with GRAM on).
Without GRAM the editor says `* NO GRAM: RUN NEEDS GRAM` under its title;
everything works except RUN and immediate statements, which answer
`* NO GRAM`.

The [user's manual](docs/MANUAL.md) explains the editor and GPL from the
beginning, with examples.

The [GPL Reference Guide](docs/html/gpl-manual.html)
([PDF](docs/gpl-manual.pdf)) is a beginner's guide to the GPL
language itself, laid out like TI's *User's Reference Guide*. It is also
in Italian: [Manuale GPL](docs/html/manuale-gpl.html)
([PDF](docs/manuale-gpl.pdf)).

## Using it

Lines are entered as in TI BASIC: a number from 1 to 32767, then a GPL
statement. Each line is checked when you press ENTER: a wrong line is not
stored and the editor says why. A number alone deletes the line. The text
after the number is kept as typed, so you can indent instructions under
their labels.

| Command | |
|---|---|
| `NEW` | erase the program and start the editor again |
| `LIST [n][-m]` | the program, or lines n to m (`LIST 100`, `LIST 100-`, `LIST -200`); `LIST NOLINE`: as a source, without numbers, in columns; `LIST WIDE`: on a 40-column screen, in columns (with NOLINE too); SPACE pauses it, FCTN-4 stops it, and CODE and LABELS |
| `RUN` | assemble the program into GRAM `>E000` and call it |
| `NUM [start][,step]` | offer line numbers (100, 10); ENTER on a number alone ends |
| `RES [start][,step]` | number the lines again (GPL refers to labels, not lines) |
| `DEL n[-m]` | delete lines |
| `EDIT n` | edit line n (as n and FCTN-X) |
| `CODE [n][-m]` | assemble (without running) and show each line's address and bytes |
| `LABELS` | assemble (without running) and show every label with its value |
| `SHOW expr` | show the value of an expression: `SHOW PATTAB` shows `>0800  2048` |
| `SIZE` | free bytes |
| `SAVE DSK1.NAME` | save the program as it is in memory (crunched): OLD loads it at once |
| `SAVE DSK1.NAME,TEXT` | save the listing as text (DIS/VAR), to read on a PC |
| `OLD DSK1.NAME` | load either; a text listing is crunched as it loads |
| `BYE` | back to the title screen |

A line without a number that is not a command is a GPL statement done at
once (immediate mode): `ALL 42`, `ST 'X',V@>0100`, `CALL SUB` after a RUN.
Immediate statements can use the labels of the last RUN; they cannot
define labels.

Keys, as in TI BASIC: FCTN-S / FCTN-D move the cursor, FCTN-2 inserts,
FCTN-1 deletes, FCTN-3 erases the line, a held key repeats. Type a line
number and press FCTN-E or FCTN-X, or type `EDIT n`: that line comes back
to be edited. While editing, FCTN-E and FCTN-X enter the line (as ENTER
does) and bring the line before or after it; ENTER ends the editing.

After RUN, a program returns with `RTN` and the editor prints `** DONE **`
(the screen is kept; character sets, colours, VDP registers and sprites are
reset). A program that never returns can be stopped with FCTN-= (QUIT):
select GPL EDITOR again and the program is still there, because it lives
in the 32K. The same holds after `BYE` or `EXIT`.

Errors: `* INCORRECT STATEMENT`, `* BAD VALUE`, `* UNDEFINED LABEL`,
`* DUPLICATE LABEL`, `* BRANCH OUT OF RANGE`, `* PROGRAM TOO LONG`,
`* MEMORY FULL`, `* BAD LINE NUMBER`, `* CAN'T DO THAT`, `* I/O ERROR`,
`* BAD NAME`, `* NO GRAM`, `* NAME TOO LONG`, `* NO CASSETTE`; during RUN with ` IN` and the line number.

## The GPL it accepts

The syntax is [xga99](https://github.com/endlos99/xdt99)'s (the order is
source, destination), and for the same program the editor writes the same
bytes as xga99 (the tests compare them, for every mnemonic).

- A line: `[label[:]] mnemonic operands [comment]`, or a comment line
  starting with `*` or `;`. A label is any first word that is not a
  mnemonic; a label with a mnemonic's name needs the colon (`B: RTN`).
  Labels have up to 6 significant characters (letters, digits, `_`).
- Everything after the operands and a space is a comment.
- All the GPL instructions of the GPL Programmer's Guide and xga99,
  including `I/O`, `COINC`, `PARSE`, `CONT`, `EXEC`, `RTNB`, `SWGR`, `RTGR`,
  and the pseudo-instructions `SB`, `RB`, `TBR` (bit numbers as in xga99:
  `SB 3,@X` sets the bit `>08`).
- Addresses: `@` CPU RAM, `*` CPU indirect, `V@` VDP RAM, `V*` VDP
  indirect, `G@` GROM/GRAM (MOVE only), `#` VDP register (MOVE only),
  indexed `@addr(@pad)` `V@addr(@pad)` `G@addr(@pad)`; anything else is an
  immediate value. The short and long forms are chosen as xga99 does.
- Expressions: decimal, `>hex`, `'c'` or `'cc'`, `$` (the statement's address),
  labels, joined by `+` and `-`.
- Directives: `BYTE`, `DATA`, `TEXT` (`'text'` or `>hex`), `STRI`, `EQU`,
  `BSS`, `END` (ignored).
- `FMT` with `HTEXT`, `VTEXT`, `HCHAR`, `VCHAR`, `COL+`, `ROW+`, `HSTR`,
  `BIAS`, `ROW`, `COL`, `FOR`, `FEND`.
- The console's bytes are predefined names, with no `EQU`: `STATUS`,
  `KEYBRD`, `KEY`, `JOYY`, `JOYX`, `RANDOM`, `TIMER`, `MOTION`, `VDPSTT`,
  `CB`, `YPT`, `XPT`, `DATSTK`, `SUBSTK`, `MAXMEM`, `FAC`, `ARG`, `SGN`,
  `EXP`, `VSPTR`, `VSTACK`, `FPERAD`, `ERCODE`, `VPAB` (xga99's names), and the VDP
  tables `SCREEN`, `SPRATT`, `COLTAB`, `SPRMOT`, `PATTAB`, `SPRPAT` (the
  manual has their addresses). A program's own `EQU` for one of them wins.
- `B` and `CALL` reach any address (`CALL G@>0018` calls the console's
  routines); `BR` and `BS` only the same GROM, as on the real machine.

Not there: `GROM`, `AORG`, `COPY`, macros, `*` and `/` in expressions.
An `EQU` used as a CPU or VDP address before its line is defined gets
the long address form (xga99 would choose the short one); the program
still works.

## Memory

| | |
|---|---|
| GRAM `>E000->FFFF` | your program (8 KB) |
| GRAM `>DF00` | an immediate statement |
| GRAM `>6000->DEFF` | the editor (do not write there: reload it from the SD card) |
| 32K `>A000->FFFF` | the editor: your listing and its labels |
| low 32K `>2000->3FFF` | free for your program |
| scratchpad `>8300->8349` | free: the editor keeps its state in the 32K and takes it back after RUN; `>834A->836F` is the console routines' (FAC), `>8370` and up GPL's own |
| VDP `>1000->117F` | used only by SAVE and OLD |

## Moving programs between the PC and the TI

`SAVE DSK1.NAME,TEXT` writes the listing as text, one line a record
(`100 START ALL 32`), so a disk tool (xdm99, TIImageTool) can extract it,
and OLD reads such files back. `tools/listing.py` converts:

```
python3 tools/listing.py number prog.gpl > prog.txt      # xga99 source -> listing
python3 tools/listing.py unnumber prog.txt > prog.gpl    # listing -> xga99 source
python3 tools/listing.py disk my.dsk prog.txt            # onto a disk image, for OLD
```

`dist/EXAMPLES.DSK` holds the programs in `examples/`, saved by the
editor: `OLD DSK1.HELLO`, `SPRITE`, `KEYS`, `COUNT`, `CHARS`,
`FROGGY`, a Frogger-like game in 234 lines (the cars are sprites the
console moves by itself, as in TI's Car Wars), and `COLLISION`, a game in
the style of the arcade Head On in 396 lines (four lanes of dots, a car
of the computer coming the other way; keys or joystick). Then `FIRST`,
the program of the manual's first session, and the examples of the GPL
guide, numbered as there: `I01CIAO`... `I10OMINO` (Italian) and
`E01HELLO`... `E10WALKER` (English).

## A program as a cartridge of its own

When a program works, `tools/mkcart.py` makes it a cartridge that needs
neither the editor nor GRAM nor the 32K:

```
SAVE DSK1.MYGAME,TEXT                                   (on the TI)
python3 tools/ext/xdt99/xdm99.py disk.dsk -e MYGAME     (on the PC)
python3 tools/mkcart.py MYGAME "MY GAME" -o MYGAMEG.BIN
```

`MYGAMEG.BIN` goes on the FinalGROM 99's SD card (the `G` at the end of
the name says it is a GROM image) and `MY GAME` appears in the TI menu.
The cartridge sets up the screen as the editor does before RUN, calls
the program from its first line, and goes back to the title screen when
the program returns. The predefined names a program uses get their
`EQU` lines, so xga99 knows them too. The program moves from `>E000` to `>6000`: labels
follow, and mkcart lists the addresses written in numbers that point into
the editor's GRAM (`G@>E100`, `B >E000`), to be changed into labels.

## How it works

Like TI BASIC, the editor *crunches* a line when it is entered: the text
is parsed once and stored with a compact object (bytes already assembled,
items for operands that use labels). RUN only walks the objects, in two
passes: the first gives the labels their values, the second writes the
bytes into GRAM. GPL runs at about half a millisecond an instruction, so
parsing text at every RUN would take a minute for a long program; this
way a line costs a fraction of a second when it is typed and 20-30 ms a
pass when it is run (FROGGY, 234 lines: OLD 11 s, RUN 15 s). Mnemonics
and labels are found through hash tables. SAVE keeps the crunched lines,
so OLD does not crunch them again; a text listing is crunched as OLD
reads it (about a quarter of a second a line). The text is kept
in tokens (a mnemonic or a frequent fragment such as `@>83` takes one
byte), so the 23 KB for the listing hold about 800 average lines.

```
src/editor.gpl   GROM 3: header, screen, line editor, commands, program store
src/disk.gpl     SAVE, OLD, NUM, RES, DEL
src/asm.gpl      GROM 4: crunch (parser) and the two-pass walker
src/tables.gpl   GROM 5: generated by tools/gentables.py (mnemonics, messages)
src/equ.gpl      the memory map
```

HANDOFF.md describes the inside in more detail.

## Building and testing

Python 3, Node.js 18+, git.

```
tools/setup.sh                   # xdt99 and ti99-headless into tools/ext
python3 tools/build.py           # build/GPLEDG.BIN
python3 tools/mkdisk.py          # dist/EXAMPLES.DSK (saved by the editor, in the emulator)
cd tests && python3 -m unittest test_editor -v      # about 3 minutes
```

The tests run the editor in an emulated TI-99/4A (js99er through
ti99-headless, with a small card module, `tools/gram_card.cjs`, that turns
GRAM on): they type lines and commands, compare the bytes the editor puts
in GRAM with xga99's for every instruction and addressing form, SAVE and
OLD on a disk, and run the example programs.

## Licence

MIT (LICENSE).
