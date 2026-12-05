# GPL Editor — User's Manual

GPL Editor 1.0 for the TI-99/4A

## Contents

1. [Introduction](#1-introduction)
2. [A first session](#2-a-first-session)
3. [Typing and editing lines](#3-typing-and-editing-lines)
4. [Program lines](#4-program-lines)
5. [Commands](#5-commands)
6. [Immediate statements](#6-immediate-statements)
7. [Running a program](#7-running-a-program)
8. [GPL in brief](#8-gpl-in-brief)
9. [Instruction reference](#9-instruction-reference)
10. [Writing programs: patterns](#10-writing-programs-patterns)
11. [The example programs](#11-the-example-programs)
12. [Saving, loading and the PC](#12-saving-loading-and-the-pc)
13. [Error messages](#13-error-messages)
14. [Limits and differences from xga99](#14-limits-and-differences-from-xga99)

---

## 1. Introduction

GPL (Graphics Programming Language) is the language TI wrote most of the
TI-99/4A's own software in: TI BASIC, the title screen and most of TI's
cartridges. Its programs live in GROM and run on an interpreter in the
console ROM. A GPL instruction is a few bytes that do a lot: move a block
of memory, fill the screen, compare two values in VDP RAM.

GPL Editor lets you write GPL on the TI itself, the way TI BASIC lets you
write BASIC: you type numbered lines, list them, change them, and RUN
them. When you RUN, the editor assembles your listing into GRAM (the
writable GROM a FinalGROM 99 provides) and calls it; when your program
ends with `RTN`, you are back at the `>` prompt.

### What you need

- A TI-99/4A with the 32K memory expansion.
- A FinalGROM 99 with `GPLEDG.BIN` on its SD card. The image asks the
  FinalGROM for GRAM mode, so the editor can write your program into
  cartridge memory.
- For SAVE and OLD, a disk system.

Select `GPL EDITOR` from the TI menu. The screen shows

```
  TI GPL EDITOR - BY FABLUG

  ** READY **

 >
```

and the blinking cursor waits for a line.

If a further line says `* NO GRAM: RUN NEEDS GRAM`, the cartridge memory
is not writable: the FinalGROM 99 is not giving GRAM to the image, or an
emulator has GRAM off (in js99er: "GRAM enabled" in the options). You can
still type, list, save and load programs and see their code with CODE,
but RUN and immediate statements answer `* NO GRAM`.

### Notation in this manual

`>8300` is a hexadecimal number (TI's notation). `V@` means VDP RAM, `G@`
GROM or GRAM, `@` CPU RAM (section 8). Keys are written as on the TI:
`FCTN-S` means FCTN held down while S is pressed.

---

## 2. A first session

Type these lines, pressing ENTER after each one. The spaces after the line
number are kept, so you can indent instructions under their labels the
way assembly listings do:

```
100 * MY FIRST GPL PROGRAM
110 START ALL 32
120  MOVE 5,G@MSG,V@>0149
130 WAIT SCAN
140  BR WAIT
150  RTN
160 MSG TEXT 'HELLO'
```

What it does, line by line:

- 100: a comment.
- 110: `START` is a label (a name for this place in the program); `ALL 32`
  fills the whole screen with character 32, the space: it clears the
  screen.
- 120: `MOVE 5,G@MSG,V@>0149` copies 5 bytes from the GRAM address `MSG`
  to VDP address `>0149`. The screen is VDP memory: `>0149` is row 10,
  column 9 (`10 * 32 + 9 = 329 = >0149`).
- 130-140: `SCAN` reads the keyboard and sets the *condition bit* when a
  key has just been pressed; `BR WAIT` branches back to `WAIT` while the
  condition bit is reset. Together: wait for a key.
- 150: `RTN` returns to whoever called the program: the editor.
- 160: the five characters of the message, at the label `MSG`.

Now type `LIST`:

```
 >LIST
  100 * MY FIRST GPL PROGRAM
  110 START ALL 32
  120  MOVE 5,G@MSG,V@>0149
  ...
```

and `RUN`. The screen clears, `HELLO` appears in the middle, and after a
key the editor prints `** DONE **`.

Change line 120 so the message goes one row lower: type `120`, then
FCTN-E (up arrow). The line comes back to the input line with the cursor
at its end. Move left with FCTN-S, type over `>0149` with `>0169`, press
ENTER, and RUN again.

---

## 3. Typing and editing lines

The input line is at the bottom of the screen and can be up to 111
characters long (four screen rows). Letters are turned into upper case
when the line is entered, except between quotes.

| Key | |
|---|---|
| ENTER | enter the line |
| FCTN-S, FCTN-D | cursor left, right |
| FCTN-2 (INS) | insert mode: what you type pushes the rest to the right (until the cursor moves) |
| FCTN-1 (DEL) | delete the character under the cursor |
| FCTN-3 (ERASE), FCTN-4 (CLEAR) | erase the input line |
| FCTN-E, FCTN-X | after a line number: fetch that line to edit it; while editing: enter the line and go to the one before / after |

A key held down repeats, as in TI BASIC.

**Editing a stored line**: type its number and press FCTN-E or FCTN-X,
or type `EDIT` and the number. The line comes back to the input line.
Change it and press ENTER: the new line replaces the old one. To make a
copy, change the line number too.

While you edit, FCTN-E (up) and FCTN-X (down) enter the line as ENTER
would and bring the line before or after it, so you can walk through the
program changing lines. Going past the first or the last line, or a
line with a mistake, ends the editing.

---

## 4. Program lines

A program line is

```
number [label[:]] [mnemonic [operands]] [comment]
```

- **number**: 1 to 32767. Lines are kept in number order. A number alone
  deletes that line. Typing a line with an existing number replaces it.
- **label**: a name for the line's address (or, with `EQU`, for a value).
  At most 6 characters (`COUNTER` gives `* NAME TOO LONG`, in a label
  and wherever a name is used); letters, digits and `_`, starting with a letter. A label is the first
  word of the line when that word is not a mnemonic. A label with the
  name of an instruction needs a colon (`B: RTN`, then `CALL B`) —
  without it, the editor reads the instruction. Watch out for names
  like `BACK`, `ALL`, `CASE`, `EXIT`, `SUB`, `ADD`, `INC`, `CLR`, `END`,
  `DATA`, `TEXT`, `COL`, `ROW`: they are instructions.
- **mnemonic and operands**: one GPL instruction or directive (sections 8
  and 9). Spaces after commas are allowed: `ST 1, @>8300`.
- **comment**: anything after the operands and a space. A line that
  starts with `*` or `;` is all comment.

  Good practice: start a comment after a statement with `;`, as in
  `ST 1,@>8300 ;SET THE FLAG` and `RTN ;BACK`. The editor takes a comment
  after a single space, but xga99 does not always: it wants two spaces
  or `;` (after one space it still reads operands), after an instruction
  without operands (`RTN`, `FMT`) it takes anything as a comment, and
  after `RAND` or `FEND` it reads the next word as an operand. With `;`
  a listing assembles the same here and on a PC.

Each line is checked when you press ENTER. A line with a mistake is not
stored: the editor answers with a message (section 13), and the line has
to be typed again (FCTN-E fetches only stored lines). Labels are not checked at entry (a label
may be defined later in the program): RUN checks them.

When a line is entered, the editor checks it and keeps its text in a
compact form (a mnemonic or a frequent fragment such as `@>83` takes one
byte), as TI BASIC keeps its lines in tokens. The checking and the
assembling are done in machine code, so entering a line and RUN are
quick.

---

## 5. Commands

Commands are typed without a line number.

### NEW

Erases the program and starts the editor again: a clean screen with
the title and `** READY **`, as when it is selected from the menu.

### LIST

```
LIST            the whole program
LIST 100        line 100
LIST 100-       from line 100 to the end
LIST -200       up to line 200
LIST 100-200    lines 100 to 200
```

`LIST NOLINE` (also `LIST 100-200 NOLINE`) shows the program as a
source listing, without line numbers: the label in column 0, the
mnemonic in column 7, the operands in column 13. Comment lines and
lines with a label alone stay at the left edge, so a mistyped
mnemonic (`SACN` for `SCAN`, taken as a label) stands out:

```
START  ALL   32
LOOP   SCAN
       BR    LOOP
SACN
* A COMMENT
```

A line longer than 28 characters goes on at the left edge of the next
row. With no numbers there is no line to EDIT: for that, LIST again.

`LIST WIDE` shows the listing on a 40-column screen (the VDP's text
mode, as in the Editor/Assembler's editor): 40 characters a row, two
colours, no sprites. The line number takes 5 columns, then come the
label in column 6, the mnemonic in 13, the operands in 19; a line that
does not fit goes on in the operand column of the next row:

```
   10 START  ALL   32
   20        DST   >0900,@FAC
   30 LOOP   SCAN
   40        BR    LOOP
12345        MOVE  >0010,G@TABLE1+8,V@>0
                   300
```

`LIST NOLINE WIDE` (or `WIDE NOLINE`, also with a range) has the columns
of NOLINE, 0, 7 and 13, and goes on in column 13. At the end of the
listing the 40-column screen stays until a key is pressed; then the
editor is back at 32 columns, with the last lines listed as LIST shows
them (FCTN-4 brings it back there too). The 40-column screen is only a
view: the line editor stays at 32 columns.

SPACE pauses a listing (CODE and LABELS too) until SPACE again.
FCTN-4 (CLEAR) stops it and brings back the prompt. A running program
has no break (section 7).

### RUN

Assembles the program into GRAM at `>E000` and calls it there: the first
line of the program is the first to run. If the listing has a mistake,
RUN stops before anything runs and says where (`* UNDEFINED LABEL IN
140`). Section 7 tells what happens around a RUN.

### NUM [start][,step]

Offers line numbers: `NUM` starts at 100 and steps by 10; `NUM 500,5`
starts at 500 and steps by 5. The editor types the number for you; type
the rest of the line. Press ENTER on a line with only its number to stop.
An error does not stop NUM: the same number is offered again.

### RES [start][,step]

Gives the lines new numbers, from `start` (100) by `step` (10). GPL lines
refer to each other by labels, never by line numbers, so nothing else
changes.

### DEL n[-m]

Deletes line n, or lines n to m (`DEL 100-`, up to the end).

### EDIT n

Brings line n to the input line to edit, as typing n and FCTN-X does
(section 3). `* BAD LINE NUMBER` if there is no such line.

### CODE [n][-m]

Assembles the program, without running it, and shows the lines that
produce code with their address and their bytes in hexadecimal (up to 32
bytes a line):

```
 >CODE
  110 >E000 BE 10 0A
  120 >E003 92 10
  130 >E005 40 03
```

The range works as in LIST (`CODE 120-130`). Useful to see what a line
became, or where a piece of the program is.

### LABELS

Assembles the program, without running it, and shows every label with its
value, in the order they are defined, two on a row:

```
 >LABELS
  COUNT  >8310  START  >E000
  LOOP   >E003  MSG    >E008
```

### SHOW expr

Shows the value of an expression, in hex and in decimal: `SHOW PATTAB`
shows `>0800  2048`. Expressions are those of the instructions: numbers,
`>hex`, `'c'`, `'cc'`, labels, predefined names, `+` and `-`
(`SHOW SPRATT+4`). The program's labels are known after a RUN.
SHOW is a command, like LIST: typed, not part of a program (a program
line `100 SHOW KEY` gives CAN'T DO THAT).

### SIZE

Prints how many bytes are free for the listing.

### SAVE DSK1.NAME

Saves the program as it is in memory, lines in their compact form (an
INT/VAR 254 file). OLD loads such a file at once.

### SAVE DSK1.NAME,TEXT

Saves the listing as a text file (DIS/VAR 128), one line a record, as
LIST shows it: `100 START ALL 32`. For a PC (section 12), or to keep a
listing that any later version of the editor reads.

### OLD DSK1.NAME

Loads a program saved by SAVE, or a listing saved by `SAVE ,TEXT`, or any
DIS/VAR file of numbered lines (made on a PC, for instance). The program
in memory is replaced. A text listing is checked line by line as it is
loaded (FROGGY's, 234 lines, in about 30 seconds, most of it the disk);
SAVE it afterwards (without `,TEXT`) and it loads at once. In a text
file, lines that do not start with a number are skipped. A line with a
mistake is loaded as it is; at the end OLD says the first mistake and its
line number, and RUN says it again until it is put right.

OLD also reads the files the editor saved before December 2026 (the
lines then carried their assembled form, which OLD leaves out).

SAVE and OLD work with disks (or any device that takes variable records).
The cassette (`CS1`, `CS2`) is refused with `* NO CASSETTE`: its routine
in the console takes fixed records only.

### BYE

Back to the title screen. The program stays in memory (section 7).

---

## 6. Immediate statements

A line without a number that is not a command is a GPL statement done at
once:

```
>ALL 42                    fills the screen with asterisks
>ST >41,V@>0000            an A in the top left corner
>MOVE 1,G@COLOR,#7         after a RUN: labels of the program work
>CALL DRAW                 calls a subroutine of the program
```

The statement is assembled at GRAM `>DF00` with a `RTN` after it and
called. It can use the labels of the last RUN (as long as the program
has not been changed since); it cannot define labels.

Immediate statements are handy to try an instruction, look at a value, or
test one subroutine of a program. A statement whose result is on the
screen may be scrolled away by the next prompt: write it somewhere you
can see, or look at it with another statement.

---

## 7. Running a program

### What RUN does

1. Pass 1: gives every label its value and writes the bytes into GRAM
   from `>E000` on.
2. Pass 2: does again the lines that use a label defined further down
   (its value was not known yet).
3. `CALL G@>E000`: your program runs.
4. When your program executes `RTN`, the editor resets the VDP registers,
   the colours, the character sets and the sprites, keeps what is on the
   screen, and prints `** DONE **`.

### Ending a program

- `RTN` (at the program's top level): back to the editor.
- `EXIT`: back to the title screen, as a reset does.
- A program that never ends: press FCTN-= (QUIT). GPL has no break key,
  but the console's QUIT works while interrupts run.

After QUIT, BYE or EXIT, select GPL EDITOR again: your program is still
there, because it is kept in the 32K memory expansion, which a reset does
not clear. Only switching the console off loses it — SAVE often.

### Memory

| Where | What | Yours? |
|---|---|---|
| GRAM `>E000->FFFF` | your program (8 KB) | yes |
| GRAM `>DF00->DFFF` | an immediate statement | — |
| GRAM `>6000->DEFF` | the editor | **no**: writing there breaks the editor until you reload it from the SD card |
| 32K `>2000->3FFF` | low memory expansion | yes, free |
| 32K `>A000->FFFF` | the editor: your listing and its labels | **no** |
| scratchpad `>8300->8349` | | yes: the editor takes its state back after RUN |
| scratchpad `>834A->836F` | the console routines' (FAC): character sets, DSRLNK, floating point | only if the program calls none of them |
| scratchpad `>8370->83FF` | GPL's own: stacks, keyboard, timer, status, workspace | read, do not disturb |
| VDP RAM | | yes; the editor uses `>1000->117F` only during SAVE and OLD |

Useful scratchpad bytes:

| | |
|---|---|
| `>8374` | keyboard mode for SCAN (the editor uses 5, as TI BASIC) |
| `>8375` | the key SCAN read (`>FF`: none) |
| `>8376`, `>8377` | joystick Y and X (keyboard modes 1 and 2) |
| `>8378` | a random number (RAND) |
| `>8379` | counts up every 1/60 second |
| `>837A` | number of sprites the console moves by itself |
| `>837C` | GPL status: the condition bit is `>20` |

### The screen

The editor leaves the VDP in TI BASIC's graphics mode: screen at VDP
`>0000` (32 columns × 24 rows; row r, column c is at `r*32+c`), colour
table at `>0380` (one byte for each group of 8 characters: foreground in
the high nibble, background in the low one), character patterns at
`>0800` (8 bytes a character: character n at `>0800+n*8`), sprite
attributes at `>0300`, sprite motion at `>0780`, sprite patterns from
`>0000` (pattern n at `n*8`; use patterns from 128 on, at `>0400`). The
characters 32 to 127 are TI BASIC's.

---

## 8. GPL in brief

### Three memories

- **CPU RAM**, `@`: the scratchpad (`>8300->83FF`, fast) and the 32K
  expansion. `@>8300` is the first scratchpad byte.
- **VDP RAM**, `V@`: 16 KB that hold the screen, the character patterns,
  colours and sprites. Writing to the screen is writing to VDP RAM.
- **GROM/GRAM**, `G@`: where the program itself is. Only MOVE reads or
  writes it: your messages, tables and patterns live here, and MOVE copies
  them to where they are used.

### Instructions and operands

Most instructions take a *source* and a *destination*, in that order:

```
ST   1,@>8300         store 1 into the byte at >8300
ADD  @>8301,@>8300    add the byte at >8301 to the byte at >8300
```

An instruction works on a byte; the same instruction with a `D` in front
works on a word (two bytes, high byte first): `DST >1234,@>8300` stores
`>12` at `>8300` and `>34` at `>8301`.

Operands:

| Form | Meaning |
|---|---|
| `5`, `>41`, `'A'`, `LABEL` | an immediate value (sources only) |
| `@addr` | CPU RAM (`@>8300`, `@COUNT`) |
| `*addr` | CPU indirect: the byte at addr is the offset of the data in the scratchpad (`>8300` + that byte) |
| `V@addr` | VDP RAM |
| `V*addr` | VDP indirect: the word at CPU address addr is the VDP address of the data |
| `@addr(@x)` | indexed: addr plus the word at scratchpad address x; also `V@addr(@x)`, and `G@addr(@x)` in MOVE |
| `G@addr` | GROM/GRAM: MOVE only |
| `#n` | VDP register n: MOVE's destination only |

`@0(@P)` reaches any CPU address: the address is the word in `P` (a
scratchpad word). With it a program can walk through the 32K.

### Expressions

Numbers in decimal (`100`), hexadecimal (`>64`) or as one or two
characters (`'d'` is `>0064`, `'00'` is `>3030`: `DST '00',V@30` writes
two zeros); labels; `$` (the address of the current statement); joined by
`+` and `-`: `MSG+5`, `END-START`, `>0100+32`.

### The condition bit

Comparisons, SCAN and some others set or reset the *condition bit*. `BS`
(branch if set) and `BR` (branch if reset) test it:

```
CEQ  13,@>8375        is the key ENTER?
BS   ENTERED          yes
```

After a comparison, `BS` and `BR` read the condition and reset it.

### Branches and subroutines

`B label` jumps anywhere. `BR` and `BS` jump only within the same GROM —
your program's 8 KB all are in one GROM, so inside your program they
always reach. `CALL label` calls a subroutine; `RTN` returns from it.
`CALL G@>xxxx` can call the console's own routines (section 10).

### Labels and EQU

```
COUNT  EQU  >8310          a name for a scratchpad byte
LOOP   DEC  @COUNT         LOOP: the address of this instruction
```

`EQU` gives a label any value; give names to your variables and use
them: `ST 10,@COUNT` reads better than `ST 10,@>8310`.

### Predefined names

The console's own bytes have names in every program, with no `EQU`
(the names xga99 knows too, and the VDP tables):
`ST @KEY,@N`, `CEQ 0,@TIMER`, `CALL G@>0018` after `DST >0900,@FAC`.

| Name | Address | What it is |
|------|---------|------------|
| `STATUS` | `>837C` | GPL status byte (`>20`: the condition bit) |
| `KEYBRD` | `>8374` | keyboard mode for `SCAN` (1, 2: left or right half and its joystick; 5: whole keyboard as in BASIC) |
| `KEY` | `>8375` | key code read by `SCAN` (`>FF`: none) |
| `JOYY` | `>8376` | joystick Y (`>04` up, `>FC` down) |
| `JOYX` | `>8377` | joystick X (`>04` right, `>FC` left) |
| `RANDOM` | `>8378` | number from `RAND` |
| `TIMER` | `>8379` | counts up once per frame (1/60 s) |
| `MOTION` | `>837A` | how many sprites the interrupt moves |
| `VDPSTT` | `>837B` | copy of the VDP status (`>20`: two sprites touch) |
| `CB` | `>837D` | character under the cursor for the console routines |
| `YPT` | `>837E` | screen row for the console routines |
| `XPT` | `>837F` | screen column for the console routines |
| `DATSTK` | `>8372` | data stack pointer |
| `SUBSTK` | `>8373` | subroutine stack pointer |
| `MAXMEM` | `>8370` | highest free VDP address |
| `FAC` | `>834A` | floating point accumulator; character set loaders read it |
| `ARG` | `>835C` | second floating point number |
| `SGN` | `>8375` | floating point: sign (same byte as `KEY`) |
| `EXP` | `>8376` | floating point: exponent (same byte as `JOYY`) |
| `FPERAD` | `>836C` | used by the floating point routines |
| `VSPTR` | `>836E` | VDP value stack pointer |
| `VSTACK` | `>836E` | the same |
| `ERCODE` | `>8354` | an error code (a name xga99 takes from the RAG assembler) |
| `VPAB` | `>8356` | pointer to the PAB name length for DSRLNK |
| `SCREEN` | `>0000` | VDP: the screen, 32×24 characters |
| `SPRATT` | `>0300` | VDP: sprite attributes, 4 bytes a sprite |
| `COLTAB` | `>0380` | VDP: colour table, a byte for each 8 characters |
| `SPRMOT` | `>0780` | VDP: sprite motion table, used with `MOTION` |
| `PATTAB` | `>0800` | VDP: character patterns, 8 bytes a character |
| `SPRPAT` | `>0000` | VDP: sprite patterns |

The VDP tables are where the console puts them when it starts a
cartridge, and where the editor puts them before RUN. Sprite patterns
start at `>0000`, under the screen: pattern n is at `>0000+8*n`, and the
first free ones are from 116 (`>03A0`) up. A program that wants sprites
to share the character patterns sets register 6 to 1: then sprite
pattern n is character n at `PATTAB`. VDP registers are written only
with MOVE, from a byte of the program:

```
 MOVE 1,G@ONE,#6
 ...
ONE BYTE 1
```

A program can give any of these names a value of its own (`KEY EQU
>8300`): its definition wins. Put such an `EQU` before the first line
that uses the name. LABELS lists only the program's own labels.

### Data

```
MSG    TEXT 'HELLO'        the characters
NAME   STRI 'BOB'          the length (3), then the characters
TAB    BYTE 1,2,>FF        bytes
ADDR   DATA START,>1234    words
SPACE  BSS  10             10 zero bytes
```

---

## 9. Instruction reference

Operands: `gs` source, `gd` destination, `imm` an immediate value. `D`
in brackets: there is a word version. Results that set the condition
bit are marked *cond*.

### Data

| | |
|---|---|
| `ST gs,gd` (D) | gd = gs |
| `EX gs,gd` (D) | exchange gs and gd |
| `CLR gd` (D) | gd = 0 |
| `MOVE count,gs,gd` | copy count bytes from gs to gd; any memories, GROM/GRAM (`G@`) and VDP registers (`#n`) included; count is a value or an address holding a word |
| `ALL imm` | fill the screen (768 bytes from VDP `>0000`) with the character imm |
| `BACK imm` | set the screen's backdrop colour (VDP register 7) |
| `PUSH gd`, `FETCH gd` | push gd on the data stack; fetch the next byte of the program after the CALL into gd (for subroutines that take a parameter byte) |

### Arithmetic and logic

| | |
|---|---|
| `ADD gs,gd` (D) | gd = gd + gs |
| `SUB gs,gd` (D) | gd = gd − gs |
| `MUL gs,gd` (D) | the word at gd = gd × gs (the result is twice the size) |
| `DIV gs,gd` (D) | the double-size number at gd divided by gs: quotient in gd, remainder after it (`DIV 7,@X` with 100 in the word `X`: 14 at `X`, 2 at `X+1`) |
| `INC gd`, `INCT gd` (D) | gd + 1, gd + 2 |
| `DEC gd`, `DECT gd` (D) | gd − 1, gd − 2 |
| `NEG gd`, `ABS gd`, `INV gd` (D) | negate, absolute value, invert all bits |
| `AND gs,gd`, `OR gs,gd`, `XOR gs,gd` (D) | bitwise |
| `SLL n,gd`, `SRL n,gd`, `SRA n,gd`, `SRC n,gd` (D) | shift left, shift right, arithmetic shift right, rotate right, by n |
| `SB bit,gd`, `RB bit,gd` | set / reset a bit (`SB 0,@X` sets the bit `>01`, `SB 7,@X` the bit `>80`) |
| `RAND [imm]` | a random number from 0 to imm (255 when omitted) into `>8378` |

### Comparisons (*cond*)

| | |
|---|---|
| `CEQ gs,gd` (D) | gd = gs |
| `CH gs,gd` (D) | gd > gs (unsigned: `CH 9,@X` is "X > 9") |
| `CHE gs,gd` (D) | gd ≥ gs (unsigned) |
| `CGT gs,gd`, `CGE gs,gd` (D) | the same, signed |
| `CLOG gs,gd` (D) | gd AND gs is 0 (no bit in common) |
| `TBR bit,gd` | that bit of gd is 0 |
| `CZ gd` (D) | gd is 0 |
| `H`, `GT`, `CARRY`, `OVF` | the condition from the status: logical high, arithmetic greater, carry, overflow |
| `COINC gs,gd` | coincidence of two objects (see the GPL Programmer's Guide) |

### Branches

| | |
|---|---|
| `B label` | go to label |
| `BS label`, `BR label` | go to label if the condition bit is set / reset |
| `CALL label` | call a subroutine (also `CALL G@>0034` and such: the console's) |
| `RTN`, `RTNC` | return (`RTNC` keeps the condition bit: a subroutine can answer yes or no) |
| `CASE gd` (D) | skip 2 × gd bytes: followed by a list of `BR`s, it jumps to the gd-th |
| `EXIT` | back to the title screen |

### Input, output, system

| | |
|---|---|
| `SCAN` | read the keyboard (mode in `>8374`): key in `>8375`; in the split keyboard modes 1 and 2 also a joystick, in `>8376-7`; *cond* if a key was just pressed |
| `I/O imm,gs` | sound lists, cassette, CRU (operation imm; see the GPL Programmer's Guide) |
| `XML imm` | call a machine-code routine through the console's XML tables |
| `PARSE`, `CONT`, `EXEC`, `RTNB`, `SWGR`, `RTGR` | instructions TI BASIC uses; rarely needed elsewhere |

### FMT: writing on the screen

`FMT` starts a block of screen-writing commands, ended by `FEND`. Inside,
a cursor (row, column) moves as text is written.

```
       FMT
       ROW  10            the cursor's row (0-23)
       COL  9             its column (0-31)
       HTEXT 'HELLO'      text, left to right
       VTEXT 'ABC'        text, top to bottom
       HCHAR 10,'*'       a character 10 times, left to right
       VCHAR 5,'|'        a character 5 times, downwards
       ROW+ 2             cursor 2 rows down
       COL+ 3             cursor 3 columns right
       FOR  4             repeat what comes up to the next FEND 4 times
       HTEXT 'AB'
       FEND
       HSTR 5,@>8320      5 characters from CPU RAM
       BIAS 96            a number added to every character written
       FEND               the end of the FMT block
```

Counts go from 1 to 32. A `FEND` closes the latest open `FOR`; the last
`FEND` closes the FMT block.

### Directives

| | |
|---|---|
| `label EQU expr` | label = expr |
| `BYTE e1,e2,...` | bytes |
| `DATA e1,e2,...` | words |
| `TEXT 'chars'` or `TEXT >hex` | characters (`''` is a quote) or bytes in hexadecimal |
| `STRI 'chars'` | the length, then the characters |
| `BSS n` | n zero bytes |
| `END` | ignored (the program ends with its last line) |

---

## 10. Writing programs: patterns

### Variables

Give scratchpad bytes and words names at the start:

```
100 N    EQU >8310          a byte
110 PTR  EQU >8312          a word
```

`KEY`, `TIMER`, `STATUS` and the other console names are already there
(section 8, "Predefined names").

Bytes from `>8300` to `>8349` are free (from `>834A` on, the console's
routines work: see section 7). Words take two bytes: `PTR` above
uses `>8312` and `>8313`.

### Text on the screen

The quickest way is MOVE from a message in the program:

```
 MOVE 11,G@MSG,V@>0149
MSG TEXT 'HELLO WORLD'
```

FMT is easier when the text goes to several places (section 9), and
counts characters for you.

### Waiting for a key, reading it

```
WAIT SCAN
 BR   WAIT                  no new key yet
 CEQ  13,@KEY               ENTER?
 BS   ENTERED
```

### Counted loops

```
 ST   10,@N
LOOP ...                     the body
 DEC  @N
 CZ   @N
 BR   LOOP                  ten times
```

### A pointer moving on the screen

```
 DST  >0140,@PTR            row 10, column 0
 ST   'A',V*PTR             a character where PTR points
 DINC @PTR                  the next column
```

### Subroutines

```
 CALL BEEP
 ...
BEEP CALL G@>0034           the console's "accept" tone
 RTN
```

A subroutine can answer yes or no through the condition bit: set it with
a comparison that is true (`CEQ @N,@N`) and return with `RTNC`; return
with `RTN` for no (RTN resets the condition).

### The console's routines

| | |
|---|---|
| `CALL G@>0034` | accept tone (the beep of a good key) |
| `CALL G@>0036` | error tone |
| `CALL G@>0018` | load TI BASIC's characters 32-95 at the VDP address in `>834A` |
| `CALL G@>004A` | lower case characters, at the address in `>834A` |

### Characters, colours, sprites

```
 MOVE 8,G@SMILE,V@>0C00     character 128's pattern (>0800 + 128*8)
 ST   >4B,V@>0390           colours of characters 128-135
 MOVE 1,G@BGCOL,#7          VDP register 7: the backdrop colour
 ST   128,V@>016F           character 128 on the screen
SMILE DATA >3C42,>A581,>A599,>423C
BGCOL BYTE >0F
```

Sprites: four bytes each at VDP `>0300` (row, column, pattern, colour),
then `>D0` after the last; with values in the motion table at `>0780` (row
speed, column speed, two spare bytes) and their number in `>837A`, the
console moves them by itself. `examples/sprite.txt` shows it all.

### Data in the program

Tables in your program are GRAM: read them with MOVE:

```
 MOVE 2,G@TABLE(@I),@VALUE  the word at TABLE + the word I
```

### Things to keep in mind

- `DECT`/`INCT` are byte instructions: for a word use `DDECT`/`DINCT`;
  the same holds for every instruction: `ST` on a word changes only its
  first byte.
- `*addr` reaches the scratchpad only; for the 32K use `@0(@P)`.
- `BS`/`BR` reset the condition bit; compare again before testing it
  again.
- Do not write into GRAM below `>E000` or into the 32K above `>A000`.

---

## 11. The example programs

`EXAMPLES.DSK` (in `dist/`) has the programs of this section, saved by
the editor: load one with `OLD DSK1.HELLO` and RUN it. The listings are
in `examples/` in the repository too. The disk also has `FIRST`, the
program of the first session (section 2), and the examples of the GPL
guide (`docs/html`), numbered as there: `I01CIAO` to `I10OMINO` in
Italian, `E01HELLO` to `E10WALKER` in English.

### HELLO — FMT

```
100 * HELLO: FMT WRITES ON THE SCREEN
110 START ALL 32
120  FMT
130  ROW 10
140  COL 9
150  HTEXT 'HELLO, WORLD!'
160  ROW 13
170  COL 7
180  HTEXT 'PRESS A KEY'
190  FEND
200 WAIT SCAN
210  BR WAIT
220  RTN
```

### KEYS — the keyboard and a VDP pointer

```
100 * KEYS: WHAT YOU TYPE, ENTER ENDS
110 K EQU >8375
120 POS EQU >8310
130 START ALL 32
140  DST >0140,@POS
150 LOOP SCAN
160  BR LOOP
170  CEQ 13,@K
180  BS DONE
190  ST @K,V*POS
200  DINC @POS
210  B LOOP
220 DONE RTN
```

`POS` holds the VDP address of the next character; `V*POS` writes there.

### COUNT — a subroutine and decimal numbers

```
100 * COUNT: 0 TO 99 IN DECIMAL
110 N EQU >8310
120 V EQU >8312
130 D EQU >8314
140 P EQU >8316
150 START ALL 32
160  DCLR @N
170 LOOP DST @N,@V
180  DST >016E,@P
210  DST 10,@D
220  CALL DIGIT
230  DST 1,@D
240  CALL DIGIT
250  DINC @N
260  DCEQ 100,@N
270  BR LOOP
280  RTN
290 * ONE DIGIT: V / D AT V*P
300 DIGIT ST '0',V*P
310 DL DCHE @D,@V
320  BR DD
330  DSUB @D,@V
340  INC V*P
350  B DL
360 DD DINC @P
370  RTN
```

`DIGIT` counts how many times `D` goes into `V`, adding one to the digit
on the screen each time.

### CHARS — a character of your own, colours, a tone

```
100 * CHARS: A NEW CHARACTER, COLOURS
110 START ALL 32
120  MOVE 8,G@SMILE,V@>0C00
130  ST >4B,V@>0390
140  MOVE 1,G@BGCOL,#7
150  ST 128,V@>016F
160  CALL G@>0034
170 WAIT SCAN
180  BR WAIT
190  RTN
200 SMILE DATA >3C42,>A581,>A599,>423C
210 BGCOL BYTE >0F
```

### SPRITE — a sprite that moves by itself

```
100 * SPRITE: A BALL MOVES BY ITSELF
105 * (MAGNIFIED: VDP REGISTER 1 = >E1)
110 START ALL 32
120  MOVE 8,G@BALL,V@>0400
130  MOVE 5,G@ATTR,V@>0300
140  MOVE 4,G@MOTION,V@>0780
150  ST 1,@>837A
155  MOVE 1,G@MAG,#1
160  FMT
170  ROW 22
180  COL 2
190  HTEXT 'PRESS A KEY'
200  FEND
210 WAIT SCAN
220  BR WAIT
230  ST >D0,V@>0300
240  CLR @>837A
250  RTN
260 BALL DATA >3C7E,>FFFF,>FFFF,>7E3C
270 ATTR BYTE 80,120,128,>05,>D0
280 MOTION BYTE 4,8,0,0
290 MAG BYTE >E1
```

### FROGGY — a game

FROGGY is a Frogger-like game in 234 lines: a frog crosses five lanes of
cars; each crossing scores a point and makes the cars faster; a car costs
a life, three end the game. Load it with `OLD DSK1.FROGGY`, RUN it, and
move the frog with E, S, D, X or the arrows. The listing is long; LIST
it a part at a time (`LIST 100-400`), or read `examples/froggy.txt`.

How it is made, the way TI's own GPL games are (Car Wars is GPL too):

- **The console moves the cars.** The 15 cars are sprites with a speed in
  the motion table at `>0780`, and `ST 16,@>837A` tells the console to
  move 16 sprites by itself, every 1/60 second. The program never moves
  a car: its main loop only reads the keyboard and checks for crashes.
- **The frog is sprite 0**, with speed 0: the program sets its position
  (`ST @FY,V@>0300`, `ST @FX,V@>0301`) after each hop.
- **16×16 sprites**: VDP register 1 = `>E2`. Their patterns are 32 bytes
  each at `>0400` (pattern 128, the frog) and `>0420` (132, the car).
- **The road** is three characters of its own, 136 (road), 137 (lane
  line) and 144 (grass), with their colours in the colour table, and
  filled into whole rows with the overlapping-MOVE trick:
  `ST 136,V@>0080` then `MOVE 319,V@>0080,V@>0081` copies each byte onto
  the next.
- **Crashes**: `CRASH` works out the frog's lane from its row, reads the
  X of that lane's three cars from the sprite table, and compares:
  `ST V@>0301(@I),@D`, `SUB @FX,@D`; a difference within 12 pixels either
  way (with wrap-around: `D <= 12` or `D >= 244`) is a crash. It answers
  with the condition bit (`CEQ @D,@D` and `RTNC`), and the caller does
  `BS HIT`.
- **Faster cars**: `FASTER` adds 4 to the speed of every car moving right
  and takes 4 from those moving left (signed comparisons `CGT`, `CGE`),
  up to 48.
- **Score and lives** are written as digits with `DIV 10,@T` (tens and
  units) and `ADD '0'`.
- **Waiting** uses the console's frame counter at `>8379`.

### COLLISION — a game in the style of Head On

COLLISION is an original game in the style of the 1979 arcade game Head
On (Sega/Gremlin), in 396 lines. Four rectangular lanes run one inside
the other, full of dots.
Your car (cyan) drives round them anticlockwise and picks up the dots;
the computer's car (red) drives clockwise. In the middle of each side
there is a gap in the walls, where you can move to the next lane in or
out. A head-on crash costs a life, three end the game. With all the dots
picked up, the next level starts, with both cars faster (up to level 9).

Load it with `OLD DSK1.COLLISION` and RUN it (RUN takes about 3 seconds:
the program is long). E, S, D, X, the arrows or joystick 1 choose the
lane: press the way you want to go before or at a gap, and the car turns
there. Q or the fire button makes your car faster while it is held. The
listing is in `examples/collision.txt`.

How it is made:

- **The program moves the cars.** The motion table is no use here: a car
  must turn at the corners and at the gaps. Both cars are sprites, and
  one routine, `MOVEC`, moves either of them pixel by pixel. Its 12 bytes
  (position, step, speed, lane, direction, cell) are copied to `>8300`
  with `MOVE 12,@PL,@RY`, moved, and copied back.
- **The screen is the map.** Each cell of a lane is a character that
  says which way the lane goes there: 128 top side, 129 right side, 130
  bottom, 131 left, 132-135 the corners; 8 more is the same cell with its
  dot eaten (`ADD 8`), and 152 is a gap. When a car reaches a cell
  (every 8 pixels), `CELL` reads the character with `ST V*RPOS,@C`. A
  dot is eaten and counted; `AND 7` gives the side or corner, and a
  table `TURN` gives the next direction, anticlockwise for you and
  clockwise for the computer (the table's second half, `RROT` = 8).
- **Changing lanes**: the way you last asked for is kept in `RWANT`. At a
  cell, if the character that way is a gap (152), the car goes there;
  otherwise the lane goes on. Directions are numbered 0 up, 1 right,
  2 down, 3 left, and the sides in the same order, so on a side the way
  out of the lanes is the side's own number and the way in is that
  number `XOR 2`.
- **The computer chases you**: at a gap, three times out of four
  (`RAND 3`), it heads for your lane.
- **Keys and joystick together**: keyboard mode 1 (`ST 1,@KEYBRD`) reads
  the left side of the keyboard (E 5, S 2, D 3, X 0, Q 18) and joystick
  1 (`JOYY`, `JOYX`: 4 or `>FC`; fire gives 18 too). Only one key is
  seen at a time, so on the keyboard Q and a turn do not go together; on
  the joystick they do. The program puts mode 5 back before it ends.
- **Speed in eighths of a pixel**: a car adds its speed to `RACC` once
  for every frame since the last pass (`TIMER`), and moves a pixel for
  each 8. A pass takes 1-3 frames, depending on what happens in it, and
  the cars keep the same speed anyway.
- **The lanes are drawn** with loops and the overlapping-MOVE trick, with
  a count in a word (`MOVE @N,V@1(@P),V@2(@P)`); the 12 gaps come from a
  table read with `MOVE 2,G@GAPS(@I),@P` (in GPL a GROM operand with an
  index only works in MOVE).
- **The score** is a word written in five digits with `DDIV 10,@N`, plus
  a 0 at the end.

---

## 12. Saving, loading and the PC

`SAVE DSK1.NAME,TEXT` writes the listing as text, one record a line,
exactly as LIST shows it. Any DIS/VAR file of numbered lines can be loaded
with `OLD`, whatever its record length (lines longer than 111 characters
are cut). A plain `SAVE` writes the program in its compact form, which
only the editor reads.

On a PC, the repository's `tools/listing.py` converts between such
listings and ordinary xga99 sources:

```
python3 tools/listing.py number prog.gpl > prog.txt      xga99 source -> listing
python3 tools/listing.py unnumber prog.txt > prog.gpl    listing -> xga99 source
python3 tools/listing.py disk my.dsk prog.txt            onto a disk image
```

### A program as a cartridge

A program that works can become a cartridge of its own, for the
FinalGROM 99 or an emulator, without the editor and without GRAM:

```
SAVE DSK1.MYGAME,TEXT                              on the TI
xdm99.py disk.dsk -e MYGAME                        on the PC: the file out of the disk
python3 tools/mkcart.py MYGAME "MY GAME" -o MYGAMEG.BIN
```

Put `MYGAMEG.BIN` on the SD card: the TI menu shows `MY GAME`. The
cartridge prepares the screen as the editor does before RUN (characters,
colours, VDP registers, keyboard mode 5), calls your program from its
first line, and when the program's `RTN` comes back, returns to the title
screen. Your program now sits at `>6000` instead of `>E000`: labels move
with it, but an address written as a number into the editor's GRAM
(`G@>E100`, `B >E000`) would not, and mkcart lists those lines.

### Back to xga99

A listing extracted from a disk image (`xdm99.py my.dsk -e NAME`) can be
assembled with xga99 after `unnumber`, and gives the same bytes the editor
puts in GRAM.

---

## 13. Error messages

At entry the message comes alone; during RUN it ends with `IN` and the
line number.

| Message | |
|---|---|
| `* INCORRECT STATEMENT` | the line cannot be read: an unknown mnemonic, a missing operand or comma, an operand of the wrong kind (`G@` outside MOVE), a missing quote |
| `* BAD VALUE` | a value out of range: an index outside the scratchpad, a VDP register above 7, a count outside 1-32 in FMT, an EQU that changed between the passes |
| `* UNDEFINED LABEL` | a label no line defines (or, in an immediate statement, a label before any RUN) |
| `* DUPLICATE LABEL` | two lines define the same label |
| `* BRANCH OUT OF RANGE` | `BR` or `BS` to an address in another GROM |
| `* PROGRAM TOO LONG` | the program goes past `>FFFF` |
| `* MEMORY FULL` | no room for the listing or its labels |
| `* BAD LINE NUMBER` | a line number not in 1-32767, or a NUM/RES that would go past it |
| `* CAN'T DO THAT` | RUN without a program; a command in a program line (`100 SHOW KEY`) |
| `* I/O ERROR` | SAVE or OLD failed: no such disk or file, disk full... |
| `* BAD NAME` | SAVE or OLD without a file name, or SAVE with something other than `,TEXT` after it |
| `* NO GRAM` | RUN or an immediate statement, and the cartridge memory is not writable (section 1) |
| `* NAME TOO LONG` | a label or a name of more than 6 characters |
| `* NO CASSETTE` | SAVE or OLD to `CS1` or `CS2`: the cassette is not supported |

---

## 14. Limits and differences from xga99

The editor accepts xga99's syntax and writes the same bytes as xga99 for
the same program (the tests check every mnemonic and addressing form). Not there:

- `GROM`, `AORG`, `COPY`, macros and conditional assembly: one program,
  from `>E000`.
- `*` and `/` in expressions, binary numbers.
- More than one string in a `TEXT`, `STRI` or `HTEXT` line.
- An `EQU` label used as a CPU or VDP address *before* the line that
  defines it gets the long address form (one or two bytes more than
  xga99 would use). The program works the same.
- A label is a label only when its name is not a mnemonic, unless it has
  a colon.
- Names have 6 characters at most; xga99 takes longer ones. So a
  listing from the editor always assembles with xga99, and to the same
  bytes.

Sizes: a line of up to 111 characters; a program of up to 8 KB; the
listing and its labels share about 23 KB (about 800 lines of average
length).
