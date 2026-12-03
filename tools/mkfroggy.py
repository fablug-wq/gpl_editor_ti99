#!/usr/bin/env python3
"""examples/froggy.txt: the FROGGY listing, with its sprite patterns and
tables computed here."""
# writes examples/froggy.txt; the sprite tables are computed here
def sprite16(rows):
    v=[int(r.replace('.','0').replace('#','1'),2) for r in rows]
    return [x>>8 for x in v]+[x&255 for x in v]
FROG=["..##........##..",".####......####.",".####.####.####.","..############..",
      "...##########...","..#.########.#..",".#..########..#.",".#.##########.#.",
      "...##########...","...##########...","..#.########.#..",".#...######...#.",
      ".#....####....#.","##............##","#..............#","................"]
CAR=["................","................","...##......##...",".##############.",
     "################","##..########..##","##..########..##","################",
     "################","##..########..##","##..########..##","################",
     ".##############.","...##......##...","................","................"]
lanes=[(12,0x08,0),(-16,0x04,40),(20,0x07,20),(-12,0x0D,60),(16,0x0F,10)]
attr=[111,120,128,0x0B]; motion=[0,0,0,0]
for k,(v,c,off) in enumerate(lanes):
    for j in range(3):
        attr += [31+16*k,(off+85*j)&255,132,c]; motion += [0,v&255,0,0]
attr.append(0xD0)
def datalines(label, bs):
    out=[]; words=[(bs[i]<<8)|(bs[i+1] if i+1<len(bs) else 0) for i in range(0,len(bs),2)]
    for i in range(0,len(words),6):
        out.append(f"{label if i==0 else '':<6} DATA "+",".join(f">{w:04X}" for w in words[i:i+6]))
    return out
def bytelines(label, bs):
    out=[]
    for i in range(0,len(bs),12):
        out.append(f"{label if i==0 else '':<6} BYTE "+",".join(str(b) for b in bs[i:i+12]))
    return out
src = r"""
* FROGGY: GET THE FROG ACROSS THE ROAD
* E S D X OR THE ARROWS MOVE IT
* THE CARS ARE SPRITES THE CONSOLE
* MOVES BY ITSELF (MOTION TABLE)
FY     EQU  >8310          FROG Y
FX     EQU  >8311          FROG X
FR     EQU  >8312          ROWS UP (0-6)
SCORE  EQU  >8313
LIVES  EQU  >8314
D      EQU  >8315
CNT    EQU  >8316
TT     EQU  >8317
T      EQU  >8318          A WORD
I      EQU  >831A          A WORD
KEY    EQU  >8375
TIMER  EQU  >8379
* THE SCREEN
START  ALL  32
       MOVE 1,G@VR1,#1     16X16 SPRITES
       MOVE 1,G@VR7,#7     BLACK BACKDROP
       ST   >F1,V@>0384    TEXT WHITE
       MOVE 11,V@>0384,V@>0385
       MOVE 2,G@COLS,V@>0391
       MOVE 16,G@ROAD,V@>0C40
       MOVE 8,G@GRASS,V@>0C80
       ST   144,V@>0040    GOAL GRASS
       MOVE 63,V@>0040,V@>0041
       ST   136,V@>0080    THE ROAD
       MOVE 319,V@>0080,V@>0081
       ST   137,V@>00A0    LANE LINES
       MOVE 31,V@>00A0,V@>00A1
       ST   137,V@>00E0
       MOVE 31,V@>00E0,V@>00E1
       ST   137,V@>0120
       MOVE 31,V@>0120,V@>0121
       ST   137,V@>0160
       MOVE 31,V@>0160,V@>0161
       ST   144,V@>01C0    START GRASS
       MOVE 63,V@>01C0,V@>01C1
       FMT
       ROW  0
       COL  2
       HTEXT 'SCORE 00'
       COL  20
       HTEXT 'LIVES 3'
       ROW  18
       COL  5
       HTEXT 'GET THE FROG ACROSS!'
       ROW  20
       COL  5
       HTEXT 'E S D X: MOVE IT'
       ROW  22
       COL  5
       HTEXT 'FCTN = : QUIT'
       FEND
* THE SPRITES
       MOVE 64,G@PATS,V@>0400
       MOVE 65,G@ATTR,V@>0300
       MOVE 64,G@MOTION,V@>0780
       ST   16,@>837A      16 MOVING
       CLR  @SCORE
       ST   3,@LIVES
       CALL BEGIN
       CALL SHOW
* THE GAME
MAIN   SCAN
       BR   CHECK
       CALL HOP
CHECK  CALL CRASH
       BS   HIT
       CEQ  6,@FR          ACROSS?
       BR   MAIN
       INC  @SCORE
       CALL G@>0034        A HAPPY TONE
       CALL SHOW
       CALL FASTER
       CALL BEGIN
       B    MAIN
HIT    CALL G@>0036        A SAD TONE
       DEC  @LIVES
       CALL SHOW
       CALL BEGIN
       ST   60,@CNT
       CALL PAUSE
       CZ   @LIVES
       BR   MAIN
* GAME OVER
       CLR  @>837A
       FMT
       ROW  16
       COL  11
       HTEXT 'GAME OVER'
       FEND
       ST   60,@CNT
       CALL PAUSE
WAIT   SCAN
       BR   WAIT
       ST   >D0,V@>0300
       RTN
* THE FROG BACK AT THE START
BEGIN  CLR  @FR
       ST   111,@FY
       ST   120,@FX
       B    PUT
* A KEY: E S D X OR THE ARROWS
HOP    ST   @KEY,@D
       CHE  'a',@D
       BR   HOP1
       SUB  32,@D
HOP1   CEQ  'E',@D
       BS   UP
       CEQ  11,@D
       BS   UP
       CEQ  'X',@D
       BS   DOWN
       CEQ  10,@D
       BS   DOWN
       CEQ  'S',@D
       BS   LEFT
       CEQ  8,@D
       BS   LEFT
       CEQ  'D',@D
       BS   RIGHT
       CEQ  9,@D
       BS   RIGHT
       RTN
UP     INC  @FR
       SUB  16,@FY
       B    PUT
DOWN   CZ   @FR
       BS   NOHOP
       DEC  @FR
       ADD  16,@FY
       B    PUT
LEFT   CZ   @FX
       BS   NOHOP
       SUB  8,@FX
       B    PUT
RIGHT  CEQ  240,@FX
       BS   NOHOP
       ADD  8,@FX
PUT    ST   @FY,V@>0300
       ST   @FX,V@>0301
NOHOP  RTN
* A CAR ON THE FROG? COND
* LANE K = 5-FR: SPRITES 3K+1 TO 3K+3
CRASH  CZ   @FR
       BS   SAFE
       CEQ  6,@FR
       BS   SAFE
       CLR  @I
       ST   5,@I+1
       SUB  @FR,@I+1
       ST   @I+1,@D
       ADD  @D,@I+1
       ADD  @D,@I+1
       INC  @I+1
       DSLL 2,@I           X OF ITS 1ST CAR
       ST   3,@CNT
CR1    ST   V@>0301(@I),@D
       SUB  @FX,@D
       CH   12,@D
       BR   CRHIT
       CHE  244,@D
       BS   CRHIT
       DADD 4,@I
       DEC  @CNT
       CZ   @CNT
       BR   CR1
SAFE   RTN
CRHIT  CEQ  @D,@D
       RTNC
* SCORE AND LIVES ON THE TOP ROW
SHOW   CLR  @T
       ST   @SCORE,@T+1
       DIV  10,@T
       ADD  '0',@T
       ADD  '0',@T+1
       ST   @T,V@>0008
       ST   @T+1,V@>0009
       ST   @LIVES,V@>001A
       ADD  '0',V@>001A
       RTN
* EVERY CAR A LITTLE FASTER
FASTER DST  5,@I
       ST   15,@CNT
FA1    ST   V@>0780(@I),@D
       CGT  0,@D
       BR   FA2
       CGE  48,@D
       BS   FA3
       ADD  4,@D
       B    FA3
FA2    CGT  >D0,@D
       BR   FA3
       SUB  4,@D
FA3    ST   @D,V@>0780(@I)
       DADD 4,@I
       DEC  @CNT
       CZ   @CNT
       BR   FA1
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
VR1    BYTE >E2
VR7    BYTE >01
COLS   BYTE >FE,>3C
ROAD   DATA 0,0,0,0,0,0,0,>00F0
GRASS  DATA >0020,>0004,>0040,>0008
""".strip('\n').split('\n')
src += datalines('PATS', sprite16(FROG)+sprite16(CAR))
src += bytelines('ATTR', attr)
src += bytelines('MOTION', motion)
out=[]; n=100
for l in src:
    t = (' '+l.strip()) if l.startswith(' ') else l
    # keep the columns for readability, but no more than the editor allows
    t = l if l[0]!=' ' else l
    assert len(t) <= 100, t
    out.append(f"{n} {t}"); n+=10
open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))), 'examples', 'froggy.txt'),'w').write("\n".join(out)+"\n")
print(len(out),'lines; longest', max(len(x) for x in out))
