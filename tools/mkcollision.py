#!/usr/bin/env python3
"""examples/collision.txt: the COLLISION listing, with its car shapes computed
here (one 8x8 sprite pattern for each way the car can face)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import listing  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CAR_UP = ["...##...",
          ".######.",
          ".######.",
          "..####..",
          "..####..",
          ".######.",
          ".######.",
          "..####.."]


def rotate(rows):
    """a quarter turn clockwise"""
    return ["".join(rows[7 - c][r] for c in range(8)) for r in range(8)]


def pattern(rows):
    return [int(r.replace(".", "0").replace("#", "1"), 2) for r in rows]


def datalines(label, bs):
    words = [(bs[i] << 8) | bs[i + 1] for i in range(0, len(bs), 2)]
    return [f"{label if i == 0 else '':<6} DATA " + ",".join(f">{w:04X}" for w in words[i:i + 4])
            for i in range(0, len(words), 4)]


cars, shape = [], CAR_UP                 # up, right, down, left: the directions 0-3
for _ in range(4):
    cars += pattern(shape)
    shape = rotate(shape)

SRC = r"""
* COLLISION: PICK UP THE DOTS, DODGE THE CAR
* E S D X OR THE ARROWS OR JOYSTICK 1
* CHANGE LANE IN THE GAPS; Q OR FIRE
* GOES FASTER
* A CAR: 12 BYTES. THE ONE MOVING IS
* COPIED TO RY..RWANT AND BACK
RY     EQU  >8300          SPRITE Y
RX     EQU  >8301          SPRITE X
RDY    EQU  >8302          STEP Y
RDX    EQU  >8303          STEP X
RSTEP  EQU  >8304          PIXELS TO THE CELL
RACC   EQU  >8305          SPEED, IN 1/8 PIXEL
RRING  EQU  >8306          LANE 0-3, 0 OUTSIDE
RDIR   EQU  >8307          0 UP 1 RIGHT 2 DOWN 3 LEFT
RPOS   EQU  >8308          THE CELL IT GOES TO
RROT   EQU  >830A          0 YOU, 8 THE COMPUTER
RWANT  EQU  >830B          A LANE CHANGE OR >FF
PL     EQU  >830C          YOUR CAR
CO     EQU  >8318          THE COMPUTER CAR
SPD    EQU  >8324
C      EQU  >8325
D      EQU  >8326
CNT    EQU  >8327
TT     EQU  >8328
BOOST  EQU  >8329
SCORE  EQU  >832A          A WORD
DOTS   EQU  >832C          A WORD
LIVES  EQU  >832E
LEVEL  EQU  >832F
NEWSC  EQU  >8330
LAST   EQU  >8331
P      EQU  >8332          WORDS FROM HERE
I      EQU  >8334
Q      EQU  >8336
R      EQU  >8338
N      EQU  >833A          4 BYTES
W      EQU  >833E
HT     EQU  >8340
T      EQU  >8342
K      EQU  >8344
BASE   EQU  >8345          SPEED OF THE LEVEL
ELAP   EQU  >8346          FRAMES SINCE THE LAST PASS
* THE SCREEN
START  ALL  32
       MOVE 1,G@VR1,#1     8X8 SPRITES
       MOVE 1,G@VR7,#7     BLACK BACKDROP
       ST   >F0,V@>0384    TEXT WHITE
       MOVE 11,V@>0384,V@>0385
       MOVE 4,G@COLS,V@>0390
       MOVE 8,G@DOT,V@>0C00
       MOVE 56,V@>0C00,V@>0C08
       CLR  V@>0C40        NO DOT
       MOVE 63,V@>0C40,V@>0C41
       MOVE 8,G@WALL,V@>0C80
       CLR  V@>0CC0        A GAP
       MOVE 7,V@>0CC0,V@>0CC1
       MOVE 32,G@CARS,V@>0400
       ST   1,@KEYBRD      LEFT KEYS, JOYSTICK 1
       CLR  @>837A
       FMT
       ROW  0
       COL  1
       HTEXT 'SCORE'
       COL  24
       HTEXT 'LIVES'
       FEND
       DCLR @SCORE
       ST   3,@LIVES
       ST   1,@LEVEL
       CALL LANES
       CALL BEGIN
       CALL SHOW
* THE GAME: A PASS A FRAME OR MORE
MAIN   ST   @TIMER,@LAST
FRAME  CEQ  @TIMER,@LAST
       BS   FRAME
       ST   @TIMER,@ELAP
       SUB  @LAST,@ELAP
       ADD  @ELAP,@LAST
       CH   3,@ELAP        NO MORE THAN 3
       BR   FR0
       ST   3,@ELAP
FR0    CALL INPUT
       MOVE 12,@PL,@RY
       ST   @BASE,@SPD
       ADD  @BOOST,@SPD
       CALL MOVEC
       MOVE 12,@RY,@PL
       MOVE 12,@CO,@RY
       ST   @BASE,@SPD
       CALL MOVEC
       MOVE 12,@RY,@CO
       CALL PUT
       CALL CRASH
       BS   HIT
       CZ   @NEWSC
       BS   FR1
       CALL SHOW
       CLR  @NEWSC
FR1    DCZ  @DOTS
       BR   FRAME
* ALL THE DOTS: THE NEXT LEVEL
       CALL G@>0034        A HAPPY TONE
       CEQ  9,@LEVEL
       BS   FR2
       INC  @LEVEL
FR2    ST   30,@CNT
       CALL PAUSE
       CALL LANES
       CALL BEGIN
       B    MAIN
HIT    CALL G@>0036        A SAD TONE
       DEC  @LIVES
       CALL SHOW
       ST   60,@CNT
       CALL PAUSE
       CZ   @LIVES
       BS   OVER
       CALL BEGIN
       B    MAIN
OVER   FMT
       ROW  12
       COL  11
       HTEXT 'GAME OVER'
       FEND
       ST   60,@CNT
       CALL PAUSE
WAIT   SCAN
       BR   WAIT
       ST   >D0,V@>0300
       ST   5,@KEYBRD
       RTN
* THE LANES WITH THEIR DOTS
LANES  ST   144,V@>0020    ALL WALL
       MOVE 735,V@>0020,V@>0021
       DST  >003F,@P
       ST   23,@CNT
LA1    ST   32,V*P
       DADD 32,@P
       DEC  @CNT
       CZ   @CNT
       BR   LA1
       DST  65,@P          ROW 2 COLUMN 1
       DST  29,@W
       DST  21,@HT
       ST   4,@K
LA2    DST  @W,@N
       DSUB 3,@N
       ST   132,V*P        TOP LEFT
       ST   128,V@1(@P)
       MOVE @N,V@1(@P),V@2(@P)
       DST  @P,@R
       DADD @W,@R
       DDEC @R
       ST   133,V*R        TOP RIGHT
       DST  @P,@Q
       ST   @HT+1,@CNT
       DECT @CNT
LA3    DADD 32,@Q
       DADD 32,@R
       ST   131,V*Q        LEFT SIDE
       ST   129,V*R        RIGHT SIDE
       DEC  @CNT
       CZ   @CNT
       BR   LA3
       DADD 32,@Q
       DADD 32,@R
       ST   135,V*Q        BOTTOM LEFT
       ST   130,V@1(@Q)
       MOVE @N,V@1(@Q),V@2(@Q)
       ST   134,V*R        BOTTOM RIGHT
       DADD 66,@P
       DSUB 4,@W
       DSUB 4,@HT
       DEC  @K
       CZ   @K
       BR   LA2
       DCLR @I             THE GAPS
       ST   12,@CNT
LA4    MOVE 2,G@GAPS(@I),@P
       ST   152,V*P
       DINCT @I
       DEC  @CNT
       CZ   @CNT
       BR   LA4
       DST  329,@P         THE MIDDLE
       ST   5,@CNT
LA5    ST   32,V*P
       MOVE 12,V*P,V@1(@P)
       DADD 32,@P
       DEC  @CNT
       CZ   @CNT
       BR   LA5
       FMT
       ROW  11
       COL  11
       HTEXT 'COLLISION'
       ROW  13
       COL  12
       HTEXT 'LEVEL'
       FEND
       ST   @LEVEL,V@434
       ADD  '0',V@434
       DST  288,@DOTS
       ST   7,@BASE
       ADD  @LEVEL,@BASE
       RTN
* BOTH CARS AT THE START
BEGIN  MOVE 12,G@PLINIT,@PL
       MOVE 12,G@COINIT,@CO
       CLR  @BOOST
       ST   >D0,V@>0308
       ST   >07,V@>0303    YOU: CYAN
       ST   >09,V@>0307    THE COMPUTER: RED
* THE SPRITES: PLACE AND SHAPE
PUT    MOVE 2,@PL,V@>0300
       ST   @PL+7,@D
       ADD  128,@D
       ST   @D,V@>0302
       MOVE 2,@CO,V@>0304
       ST   @CO+7,@D
       ADD  128,@D
       ST   @D,V@>0306
       RTN
* THE KEYS AND THE JOYSTICK
INPUT  CLR  @BOOST
       SCAN
       ST   @KEY,@D
       CEQ  18,@D          Q OR FIRE
       BR   IN1
       ST   8,@BOOST
       B    IN2
IN1    CH   5,@D
       BS   IN2
       CLR  @T
       ST   @D,@T+1
       MOVE 1,G@KMAP(@T),@D
       CEQ  >FF,@D
       BS   IN2
       ST   @D,@PL+11
IN2    CEQ  4,@JOYY
       BR   IN3
       CLR  @PL+11
IN3    CEQ  >FC,@JOYY
       BR   IN4
       ST   2,@PL+11
IN4    CEQ  4,@JOYX
       BR   IN5
       ST   1,@PL+11
IN5    CEQ  >FC,@JOYX
       BR   IN6
       ST   3,@PL+11
IN6    RTN
* MOVE A CAR SPD/8 PIXELS A FRAME
MOVEC  ST   @ELAP,@K
MV0    ADD  @SPD,@RACC
       DEC  @K
       CZ   @K
       BR   MV0
MV1    CH   7,@RACC
       BR   MV2
       SUB  8,@RACC
       ADD  @RDY,@RY
       ADD  @RDX,@RX
       DEC  @RSTEP
       CZ   @RSTEP
       BR   MV1
       CALL CELL
       B    MV1
MV2    RTN
* ON A CELL: A DOT, THEN THE WAY ON
CELL   ST   V*RPOS,@C
       CZ   @RROT
       BR   CE1
       CHE  136,@C
       BS   CE1
       ADD  8,@C           EAT THE DOT
       ST   @C,V*RPOS
       DINC @SCORE
       DDEC @DOTS
       ST   1,@NEWSC
CE1    CEQ  152,@C         IN A GAP: GO ON
       BS   CE4
       AND  7,@C           A SIDE 0-3, A CORNER 4-7
       CZ   @RROT
       BS   CE2
       CALL CHASE
CE2    CEQ  >FF,@RWANT
       BS   CE3
       CLR  @T
       ST   @RWANT,@T+1
       DSLL 1,@T
       MOVE 2,G@OFF(@T),@P
       DADD @RPOS,@P
       CEQ  152,V*P        A GAP THAT WAY?
       BR   CE3
       ST   @RWANT,@RDIR
       INC  @RRING         IN, UNLESS THE WAY
       CEQ  @C,@RDIR       IS THE SIDE ITSELF
       BR   CE4
       DECT @RRING
       B    CE4
CE3    CLR  @T             ALONG THE LANE
       ST   @C,@T+1
       ADD  @RROT,@T+1
       MOVE 1,G@TURN(@T),@RDIR
CE4    ST   >FF,@RWANT
       CLR  @T
       ST   @RDIR,@T+1
       MOVE 1,G@DYT(@T),@RDY
       MOVE 1,G@DXT(@T),@RDX
       DSLL 1,@T
       MOVE 2,G@OFF(@T),@Q
       DADD @Q,@RPOS
       ST   8,@RSTEP
       RTN
* THE COMPUTER TURNS TO YOUR LANE
* (3 TIMES OUT OF 4)
CHASE  CH   3,@C
       BS   CH9
       RAND 3
       CZ   @RANDOM
       BS   CH9
       ST   @C,@D          OUT: THE SIDE
       CH   @PL+6,@RRING
       BS   CH1
       CEQ  @PL+6,@RRING
       BS   CH9
       XOR  2,@D           IN: THE OTHER WAY
CH1    ST   @D,@RWANT
CH9    RTN
* THE CARS TOUCH? COND
CRASH  ST   @PL,@D
       SUB  @CO,@D
       ADD  6,@D
       CH   12,@D
       BS   CR1
       ST   @PL+1,@D
       SUB  @CO+1,@D
       ADD  6,@D
       CH   12,@D
       BS   CR1
       CEQ  @D,@D
       RTNC
CR1    RTN
* SCORE AND LIVES ON THE TOP ROW
SHOW   DCLR @N
       DST  @SCORE,@N+2
       DST  11,@P
       ST   5,@CNT
SH1    DDIV 10,@N
       ST   @N+3,@D
       ADD  '0',@D
       ST   @D,V*P
       DST  @N,@N+2
       DCLR @N
       DDEC @P
       DEC  @CNT
       CZ   @CNT
       BR   SH1
       ST   '0',V@12
       ST   @LIVES,V@30
       ADD  '0',V@30
       RTN
* WAIT CNT FRAMES
PAUSE  ST   @TIMER,@TT
PA1    CEQ  @TIMER,@TT
       BS   PA1
       DEC  @CNT
       CZ   @CNT
       BR   PAUSE
       RTN
* DATA
VR1    BYTE >E0
VR7    BYTE >01
COLS   BYTE >B0,>10,>50,>10
DOT    DATA >0000,>0018,>1800,>0000
WALL   DATA >FFFF,>FFFF,>FFFF,>FFFF
GAPS   DATA 111,175,239,559,623,687
       DATA 386,388,390,408,410,412
PLINIT BYTE 175,96,0,0,1,0,0,1
       DATA 716
       BYTE 0,>FF
COINIT BYTE 15,144,0,0,1,0,0,1
       DATA 82
       BYTE 8,>FF
TURN   BYTE 3,0,1,2,2,3,0,1
       BYTE 1,2,3,0,1,2,3,0
DYT    BYTE >FF,0,1,0
DXT    BYTE 0,1,0,>FF
OFF    DATA >FFE0,1,32,>FFFF
KMAP   BYTE 2,>FF,3,1,>FF,0
""".strip("\n").split("\n")

src = SRC + datalines("CARS", cars)

if __name__ == "__main__":
    out = listing.number(src)
    path = os.path.join(ROOT, "examples", "collision.txt")
    open(path, "w").write("\n".join(out) + "\n")
    print(path, len(out), "lines")
