"""art_sprites.py - arte de sprites (ASCII) de HONG KONG 98. Paleta de sprites:
 . 0 transparente  k 1 negro   s 2 piel     h 3 pelo      b 4 mono azul   B 5 mono claro
 y 6 herramienta   w 7 blanco  m 8 magenta  c 9 cian      Y 10 oro        r 11 rojo
 g 12 gris         G 13 gris oscuro         o 14 naranja  v 15 violeta
"""

SPR_CMAP = {'.': 0, 'k': 1, 's': 2, 'h': 3, 'b': 4, 'B': 5, 'y': 6, 'w': 7, 'm': 8, 'c': 9,
            'Y': 10, 'r': 11, 'g': 12, 'G': 13, 'o': 14, 'v': 15}

# ------------------------------------------------------------------ WONG (16x24, mirando a la derecha)
HEAD = [
    "....h.hh.h..h...",
    "..hhhhhhhhhhh...",
    ".hhhhhhhhhhhhh..",
    "hhhhhhhhhhhhhh..",
    ".hhhhhhhkkkhhh..",
    "..hhhhhsswksh...",
    "..hhhhsssssss...",
    "...hhssssssss...",
    "....sssssskkk...",
    ".....ssssss.....",
]
HEAD_BLINK = HEAD[:5] + ["..hhhhhsskksh..."] + HEAD[6:]
HEAD_HURT = HEAD[:4] + [
    ".hhhhhhhhhhhhh..",
    "..hhhhhsskwkh...",
    "..hhhhssswsss...",
    "...hhssskwkss...",
    "....sssssskkk...",
    ".....sskkkks....",
]
TORSO = [
    "....GbbbbbG.....",
    "...bBbbbbbbB....",
    "..bBbbbbbbssGGyo",
    "..bBbbbbbGGGyyck",
    "..sbbbbbbGGGGG..",
    "...bbbbbbbbb....",
    "...bkkkykkkb....",
]
TORSO_SHOOT = [
    "....GbbbbbG.....",
    "...bBbbbbbbB....",
    "..bBbbbbbbbssGGY",
    "..bBbbbbbbGGGyyw",
    "..sbbbbbbbGGGGG.",
    "...bbbbbbbbb....",
    "...bkkkykkkb....",
]
TORSO_UP = [
    "....GbbbbbG.GY..",
    "...bBbbbbbbsGy..",
    "..bBbbbbbbbsGy..",
    "..bBbbbbbbbbG...",
    "..sbbbbbbbbb....",
    "...bbbbbbbbb....",
    "...bkkkykkkb....",
]
TORSO_HURT = [
    ".s..GbbbbbG..s..",
    ".sbbBbbbbbbBbs..",
    "..bBbbbbbbbbB...",
    "...bbbbbbbbb....",
    "...bbbbbbbbb....",
    "...bbbbbbbbb....",
    "...bkkkykkkb....",
]
LEGS_STAND = [
    "...bbbbbbbbb....",
    "...bbbb.bbbb....",
    "...bbbb.bbbb....",
    "...bbb...bbb....",
    "...bbb...bbb....",
    "..kkkk...kkkk...",
    "..kkkk...kkkk...",
]
LEGS_RUN1 = [
    "...bbbbbbbbb....",
    "..bbbbb.BBBB....",
    ".bbbb....BBBB...",
    ".bbb......BBB...",
    "bbb........BBB..",
    "kkk........kkkk.",
    "kk..........kkk.",
]
LEGS_RUN2 = [
    "...bbbbbbbbb....",
    "....bbbbBBBB....",
    ".....bbbBBB.....",
    ".....bbb.BBB....",
    "....bbb...BB....",
    "...kkkk...kkk...",
    "...kkkk.........",
]
LEGS_RUN3 = [
    "...bbbbbbbbb....",
    "..BBBBB.bbbb....",
    ".BBBB....bbbb...",
    ".BBB......bbb...",
    "BBB........bbb..",
    "kkk........kkkk.",
    "kk..........kkk.",
]
LEGS_RUN4 = [
    "...bbbbbbbbb....",
    "....BBBBbbbb....",
    ".....BBBbbb.....",
    ".....BBB.bbb....",
    "....BBB...bb....",
    "...kkkk...kkk...",
    "...........kkk..",
]
LEGS_JUMP = [
    "...bbbbbbbbb....",
    "...bbbbbbbbbb...",
    "..bbbb...BBBBk..",
    ".bbbb.....kkkk..",
    ".kkkk.....kkk...",
    ".kkk............",
    "................",
]
CROUCH = ["................"] * 6 + HEAD + [
    "...bBbbbbbbB....",
    "..bBbbbbbbssGGyo",
    "..bBbbbbbGGGyyck",
    "..sbbbbbbbbbb...",
    ".bbbbbBBBBBBB...",
    ".bbbbb..BBBBBB..",
    ".kkkkk...kkkkk..",
    ".kkkk.....kkkk..",
]
CROUCH_SHOOT = CROUCH[:17] + [
    "..bBbbbbbbbssGGY",
    "..bBbbbbbbGGGyyw",
] + CROUCH[19:]

WONG_FRAMES = [
    ('IDLE', HEAD + TORSO + LEGS_STAND),
    ('BLINK', HEAD_BLINK + TORSO + LEGS_STAND),
    ('RUN1', HEAD + TORSO + LEGS_RUN1),
    ('RUN2', HEAD + TORSO + LEGS_RUN2),
    ('RUN3', HEAD + TORSO + LEGS_RUN3),
    ('RUN4', HEAD + TORSO + LEGS_RUN4),
    ('JUMP', HEAD + TORSO + LEGS_JUMP),
    ('SHOOT', HEAD + TORSO_SHOOT + LEGS_STAND),
    ('UP', HEAD + TORSO_UP + LEGS_STAND),
    ('HURT', HEAD_HURT + TORSO_HURT + LEGS_JUMP),
    ('CROUCH', CROUCH),
    ('CSHOOT', CROUCH_SHOOT),
    ('JSHOOT', HEAD + TORSO_SHOOT + LEGS_JUMP),
]

# ------------------------------------------------------------------ ENEMIGOS 16x16
TV_TOP = [
    "...k........k...",
    "....k......k....",
    ".....k....k.....",
    ".mmmmmmmmmmmmmm.",
    "mmGGGGGGGGGGGGmm",
    "mGGccccccccccGrm",
    "mGcrrcccccrrcGmm",
    "mGcckkcccckkcGmy",
    "mGccccccccccGGmm",
    "mGcckkkkkkkccGmy",
    "mGccckwkwkcccGmm",
    "mGGccccccccGGGmm",
    ".mmmmmmmmmmmmmm.",
]
TV_ALERT_TOP = (TV_TOP[:3] + [
    ".mmmmmmmmmmmmmm.",
    "mmGGGGGGGGGGGGmm",
    "mGGwwwwwwwwwwGrm",
    "mGwrrwwwwwrrwGmm",
    "mGwwrrwwwwrrwGmy",
    "mGwwwwwwwwwwGGmm",
    "mGwwrrrrrrrwwGmy",
    "mGwwwrwrwrwwwGmm",
    "mGGwwwwwwwwGGGmm",
    ".mmmmmmmmmmmmmm.",
])
TV_LEGS1 = ["..kk........kk..", ".kk..........kk.", "kkk..........kkk"]
TV_LEGS2 = ["...kk......kk...", "...kk......kk...", "..kkk......kkk.."]
TV_FRAMES = [TV_TOP + TV_LEGS1, TV_TOP + TV_LEGS2, TV_ALERT_TOP + TV_LEGS1]

MASCOT1 = [
    "....rrrrrrr.....",
    "...rrrrwrrrr....",
    "..rrrrrrrrrrrr..",
    "..rrrrrrrrrrrrrr",
    "...YYYYYYYYYY...",
    "..YYYYYYYYYYYY..",
    ".YYYkkYYYYkkYYY.",
    ".YYYkwYYYYkwYYY.",
    ".YYYYYYYYYYYYYY.",
    ".YrYYYYYYYYYYrY.",
    ".YYYkkkkkkkkYYY.",
    "..YYYkrrrrkYYY..",
    "...YYYkkkkYYY...",
    "..o.YYYYYYYY.o..",
    ".oo..o....o..oo.",
    "....ooo..ooo....",
]
MASCOT2 = [
    "................",
    "....rrrrrrr.....",
    "...rrrrwrrrr....",
    "..rrrrrrrrrrrrrr",
    "..YYYYYYYYYYYY..",
    ".YYYYYYYYYYYYYY.",
    "oYYYkkYYYYkkYYYo",
    "oYYYkwYYYYkwYYYo",
    ".YYYYYYYYYYYYYY.",
    ".YrYYYYYYYYYYrY.",
    ".YYYYkkkkkkYYYY.",
    "..YYYYkrrkYYYY..",
    "...YYYYYYYYYY...",
    "....YYYYYYYY....",
    "....o......o....",
    "...ooo....ooo...",
]
GHOST1 = [
    "................",
    "..vvvvvvvvvvvv..",
    ".vwwgwwwwgwwwwv.",
    ".vwgwwgwwwwgwwv.",
    ".vwwkkwwwwkkwwv.",
    ".vwgkkwgwwkkgwv.",
    ".vwwwwwwgwwwwwv.",
    ".vwwgwkkkkwwgwv.",
    ".vwwwkwwwwkwwwv.",
    ".vgwwwwwgwwwwgv.",
    "..vvvvvvvvvvvv..",
    "...vcv..vcv.....",
    "..vcv..vcv..vc..",
    "...v..vcv..vcv..",
    "......v.....v...",
    "................",
]
GHOST2 = GHOST1[:2] + [
    ".vwwwwgwwwwgwwv.",
    ".vgwwwwwgwwwwwv.",
    ".vwwkkwwwwkkwgv.",
    ".vwwkkgwwgkkwwv.",
    ".vwgwwwwwwwwwwv.",
    ".vwwwwkkkkwwwwv.",
    ".vwgwkwwwwkwgwv.",
    ".vwwwwgwwwwwwwv.",
] + [
    "..vvvvvvvvvvvv..",
    ".....vcv..vcv...",
    "...vcv..vcv..v..",
    "..vcv..vcv..vcv.",
    "...v.....v...v..",
    "................",
]
EXPL1 = [
    "................",
    "......Y.........",
    "...o..YY...o....",
    "....oYYwY.oo....",
    ".....YwwwYo.....",
    "..oYYwwwwwYYo...",
    "...YwwwwwwwY....",
    "..YYwwwwwwwYYo..",
    "...oYwwwwwwY....",
    "....YYwwwYYo....",
    "...oo.YwYY..o...",
    "..o....YY.......",
    "........o.......",
    "................",
    "................",
    "................",
]
EXPL2 = [
    "...r.......r....",
    ".r...o..o.....r.",
    "....oo.YY.oo....",
    "..o.YY....YY.o..",
    ".....Y.oo.Y.....",
    ".oo.......o..oo.",
    "...Y.o....o.Y...",
    "r..Y........Y..r",
    "...Y.o....o.Y...",
    ".oo..o....o..oo.",
    ".....Y.oo.Y.....",
    "..o.YY....YY.o..",
    "....oo.YY.oo....",
    ".r...o..o.....r.",
    "...r.......r....",
    "................",
]
PUFF1 = [
    "................",
    "................",
    "....g..w..g.....",
    "..w..gvgw...g...",
    "...gvwgvwgv.....",
    ".g.wgvwgwvg.w...",
    "...vgwvgwvgw....",
    "..wgvwgvgwvg.g..",
    "...gwvgwgvw.....",
    ".g..vgwvgw..w...",
    "...w..gvw.g.....",
    ".....g...w......",
    "................",
    "................",
    "................",
    "................",
]
PUFF2 = [
    "................",
    "..g....w....g...",
    "w....g...v.....w",
    "...v.....g..g...",
    ".g....w......v..",
    "....g....g......",
    "v.....v.....w...",
    "...w.....g....g.",
    ".g....g...v.....",
    "....v.....w..g..",
    "w.....g........v",
    "...g.....v..g...",
    ".v....w.........",
    "....g.....g...w.",
    "................",
    "................",
]
CLAW = [
    "....mmmmmmmm....",
    "...mggggggggm...",
    "..mgwggggggwgm..",
    "..mggGGGGGGggm..",
    "..mgGrrrrrrGgm..",
    "..mggGGGGGGggm..",
    "...mmmmmmmmmm...",
    "..gg..gggg..gg..",
    ".ggg..gggg..ggg.",
    ".gGg..gGGg..gGg.",
    ".gGg..gGGg..gGg.",
    ".gGg..gGGg..gGg.",
    ".gg...gGGg...gg.",
    "..g....gg....g..",
    "..w....ww....w..",
    "................",
]
CLAW_HOT = [l.replace('r', 'Y').replace('m', 'r') for l in CLAW]

# ------------------------------------------------------------------ 8x8
BOLT_H = [
    "........",
    "...c....",
    "..cwc.c.",
    "ccwwwcwc",
    "cwwwwwcc",
    ".cwc....",
    "..c.....",
    "........",
]
BOLT_V = [''.join(BOLT_H[x][7 - y] for x in range(8)) for y in range(8)]
COUPON = [
    "........",
    "rrrrrrrr",
    "rwwwwwwr",
    "rwrwwrwr",
    "rwwwrwwr",
    "rwrwwrwr",
    "rrrrrrrr",
    "........",
]
BATTERY = [
    "...gg...",
    ".kkkkkk.",
    ".kYYYYk.",
    ".kYwwYk.",
    ".kYYYYk.",
    ".kGGGGk.",
    ".kGGGGk.",
    ".kkkkkk.",
]
CHAIN = [
    "..kkkk..",
    ".kmggmk.",
    "kmgwggmk",
    "kgwgggGk",
    "kgggggGk",
    "kmgggGmk",
    ".kmGGmk.",
    "..kkkk..",
]
SPARK = [
    "........",
    "...Y....",
    ".Y.w.Y..",
    "..www...",
    "Ywwwwwy.",
    "..www...",
    ".Y.w.Y..",
    "...Y....",
]

# ------------------------------------------------------------------ enemigos de las fases 2-5
INSPECTOR1 = [
    "....bbbbbbb.....",
    "...bbbbbbbbb....",
    "...bbYbbbbbbb...",
    "..bbbbbbbbbbbb..",
    "....sssssss.....",
    "....skssks......",
    "....sssssss.....",
    ".....skkkss.....",
    "....GGGGGGG.....",
    "...GGGYGGGGG....",
    "..sGGGGGGGGGs...",
    "...GGGGGGGGG....",
    "...GGGG.GGGG....",
    "...bbb...bbb....",
    "...bbb...bbb....",
    "..kkkk...kkkk...",
]
INSPECTOR2 = INSPECTOR1[:12] + [
    "...GGGGGGGG.....",
    "....bbb.bbb.....",
    "...bbb...bb.....",
    "..kkkk..kkkk....",
]
INSPECTOR3 = INSPECTOR1[:8] + [
    "....GGGGGGG.www.",
    "...GGGYGGGGwwww.",
    "..sGGGGGGGGswww.",
    "...GGGGGGGGG.w..",
] + INSPECTOR1[12:]
ROBOT1 = [
    "......kk........",
    "......Yk........",
    "...gggggggggg...",
    "..ggGGGGGGGGgg..",
    "..gGccGGGGccGg..",
    "..gGccGGGGccGg..",
    "..ggGGGGGGGGgg..",
    "...gggggggggg...",
    ".oo.oooooooo.oo.",
    "o.o.oGGGGGGo.o.o",
    "..o.oGrGGGGo.o..",
    "..o.oooooooo.o..",
    "....gg....gg....",
    "...kkkk..kkkk...",
    "...kGGk..kGGk...",
    "...kkkk..kkkk...",
]
ROBOT2 = ROBOT1[:8] + [
    ".oo.oooooooo.ooy",
    "o.o.oGGGGGGo.oyy",
    "..o.oGGGrGGo..y.",
    "..o.oooooooo....",
] + ROBOT1[12:13] + [
    "...kkkk..kkkk...",
    "...kGkk..kkGk...",
    "...kkkk..kkkk...",
]
PRESENTER1 = [
    "...mmmmmmmmmm...",
    "..mGGGGGGGGGGm..",
    "..mGsssssssGGm..",
    "..mGshhhhhhsGm..",
    "..mGsskssksGGm..",
    "..mGssssssssGm..",
    "..mGsskkkksGGm..",
    "..mGGsssssGGGm..",
    "..mmmmmmmmmmmm..",
    ".....wwrrww.....",
    "....wwwrrwww....",
    "...k..wrrw..k...",
    "..kk...ww...kk..",
    ".kk....gg....kk.",
    "......gGGg......",
    "................",
]
PRESENTER2 = PRESENTER1[:6] + [
    "..mGsskwwksGGm..",
    "..mGGskkkkGGGm..",
] + PRESENTER1[8:]
ANTENNA1 = [
    ".w............w.",
    "..g..........g..",
    "...g........g...",
    "....g......g....",
    ".....g....g.....",
    "......gYYg......",
    ".......gg.......",
    ".......gg.......",
    ".......Gg.......",
    ".......Gg.......",
    "......GGgg......",
    ".....GGGggg.....",
    "....mmmmmmmm....",
    "...mGGrGGGGGm...",
    "...mGGGGGGrGm...",
    "...mmmmmmmmmm...",
]
ANTENNA2 = [l.replace('w', 'c').replace('YY', 'ww') for l in ANTENNA1]
ANTENNA2[0] = "cwc..........cwc"
WHEEL1 = [
    ".....kkkkkk.....",
    "...kkGGGGGGkk...",
    "..kGGgggggggGk..",
    ".kGggggwgggggGk.",
    ".kGgggggwggggGk.",
    "kGggggggwgggggGk",
    "kGgwwwwgGgwwwwGk",
    "kGgggggGrGgggggk",
    "kGgggggGGGgggggk",
    "kGgggggwgggggggk",
    "kGggggwggggggGGk",
    ".kGgggwgggggggk.",
    ".kGggwgggggggGk.",
    "..kGGgggggggGk..",
    "...kkGGGGGGkk...",
    ".....kkkkkk.....",
]
WHEEL2 = [''.join(r[15 - i] for r in WHEEL1) for i in range(16)]
HEADLINE = [
    "wwwwwwwwwwwwwwww",
    "wkkkkkkwwkkkkkkw",
    "wwwwwwwwwwwwwwww",
    "wkkkkwkkkkkwkkkw",
    "wkkkkwkkkkkwkkkw",
    "wwwwwwwwwwwwwwww",
    "wrrrrrrrrrrrrrrw",
    "wwwwwwwwwwwwwwww",
]
ORB = [
    "..vvvv..",
    ".vwwwwv.",
    "vwwvvwwv",
    "vwvmmvwv",
    "vwvmmvwv",
    "vwwvvwwv",
    ".vwwwwv.",
    "..vvvv..",
]
COIN = [
    "..YYYY..",
    ".YooooY.",
    "YoYYYYoY",
    "YoYooYoY",
    "YoYooYoY",
    "YoYYYYoY",
    ".YooooY.",
    "..YYYY..",
]
ARROW = [
    "..YYYY..",
    "..YooY..",
    "..YooY..",
    "YYYooYYY",
    ".YooooY.",
    "..YooY..",
    "...YY...",
    "........",
]
