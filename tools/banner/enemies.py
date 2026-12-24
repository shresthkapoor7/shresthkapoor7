from pix import *
import math

# legend: K outline, d/m/l body dark/mid/light, w white, e eye-black, y yellow, r red tongue
SLIME = {'K':0,'d':28,'m':29,'l':30,'w':9,'e':0,'r':42}
SLIME_A = [
".....KKKKKK.....",
"...KKmmmmmmKK...",
"..KmmllmmmmmmK..",
".KmllwmmmmmmmmK.",
".KmlmmmmmmmmmmK.",
"KmmmmwwmmwwmmmmK",
"KmmmmweemweemmmK",
"KmmmmwwmmwwmmmmK",
"KmdmmmmmrrmmmmdK",
"KddddmmmmmmmdddK",
".KKKddddddddKKK.",
]
SLIME_B = [   # squashed, wider stance
"................",
"....KKKKKKKK....",
"..KKmmmmmmmmKK..",
".KmmllmmmmmmmmK.",
".KmllwmmmmmmmmmK",
"KmlmmmwwmmwwmmmK",
"KmmmmmweemweemmK",
"KmmmmmwwmmwwmmmK",
"KmmdmmmmrrmmmdmK",
"KddddddmmmmddddK",
".KKKKKKKKKKKKKK.",
]
BAT = {'K':0,'d':31,'m':32,'l':33,'y':34,'w':9}
BAT_A = [   # wings up
"K..................K",
"KK.......KK.......KK",
"KmK.....KddK.....KmK",
"KmmK...KddddK...KmmK",
"KlmmK.KdddddddK.KmmlK",
]
# build bat properly below (hand-written full sprites)
BAT_UP = [
"..K..............K..",
".KmK............KmK.",
".KmmK....KK....KmmK.",
"KlmmmK..KddK..KmmmlK",
"KlmmmmKKddddKKmmmmlK",
".KmmmmmKdyddyKmmmmK.",
"..KKmmmKddddddKmmKK.",
"....KKKKdwddwdKKKK..",
"........KddddK......",
".........KKKK.......",
]
BAT_DN = [
"....................",
"........KK..KK......",
"......KKddKKddKK....",
"..KKKKddddddddddKKKK",
".KmmmKdyddddydKmmmK.",
"KlmmmmKdddddddKmmmlK",
"KlmmmmmKdwddwKmmmmlK",
".KKmmmmmKddddKmmmKK.",
"...KKmmKKKKKKKKmKK..",
".....KKK......KKK...",
]
MUSH = {'K':0,'o':35,'c':36,'h':37,'s':38,'t':39,'e':0,'w':9}
MUSH_A = [
"....KKKKKKKK....",
"..KKccchhhcccKK.",
".KcccchhwwhcccK.",
"KccwwccchhccwwcK",
"KcwwwwcccccwwwcK",
"KoccwwccccccwwoK",
"KKooccccccccooKK",
".KKKKKKKKKKKKKK.",
"...KsseeKeessK..",
"...KssssKsssdK..",
"...KsssssssstK..",
"....KtttttttK...",
"....KKK..KKK....",
]
MUSH_B = [
"................",
"....KKKKKKKK....",
"..KKccchhhcccKK.",
".KcccchhwwhcccK.",
"KccwwccchhccwwcK",
"KcwwwwcccccwwwcK",
"KoccwwccccccwwoK",
"KKooccccccccooKK",
".KKKKKKKKKKKKKK.",
"...KsseeKeessK..",
"...KssssKsssdK..",
"..KKtssssssttKK.",
"..KKK.KKKKK.KKK.",
]

def mk(rows, leg):
    return from_ascii(rows, leg)

SPR = {
 'slime': ([mk(SLIME_A, SLIME), mk(SLIME_B, SLIME)]),
 'bat':   ([mk(BAT_UP, BAT), mk(BAT_DN, BAT)]),
 'mush':  ([mk(MUSH_A, MUSH), mk(MUSH_B, MUSH)]),
}

def draw_enemy(im, kind, cx, base_y, fr=0, flash=False, mirror=False):
    s = SPR[kind][fr % 2]
    x0 = cx - s.w//2; y0 = base_y - s.h + 1
    for j in range(s.h):
        for i in range(s.w):
            c = s.p[j][i]
            if c == T: continue
            ii = (s.w-1-i) if mirror else i
            if flash and c != 0: c = 9 if (i+j)%5 else 40
            im.set(x0+ii, y0+j, c)

def exclaim(im, cx, cy):
    rows = [
    ".KKKKK.",
    "KwwwwwK",
    "KwwRwwK",
    "KwwRwwK",
    "KwwRwwK",
    "KwwwwwK",
    "KwwRwwK",
    ".KwwwK.",
    "..KKK..",
    ]
    mp = {'K':0,'w':9,'R':42}
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch in mp: im.set(cx-3+i, cy+j, mp[ch])

def star(im, cx, cy, big=True):
    pts = [(0,0,9),(1,0,34),(-1,0,34),(0,1,34),(0,-1,34),(2,0,21),(-2,0,21),(0,2,21),(0,-2,21)]
    if big: pts += [(2,2,15),(-2,2,15),(2,-2,15),(-2,-2,15),(3,0,15),(-3,0,15),(0,3,15),(0,-3,15)]
    for dx,dy,c in pts: im.set(cx+dx, cy+dy, c)

def poof(im, cx, cy, t):
    if t <= 0: return
    r = 2 + t*2
    for k in range(10):
        a = k/10*2*math.pi + t*0.3
        rr = r + (k%3)
        x = cx + math.cos(a)*rr; y = cy + math.sin(a)*rr*0.8
        s = max(1, 4 - t//2)
        c = 40 if t < 3 else 41
        for dx in range(s):
            for dy in range(s):
                im.set(round(x)+dx-s//2, round(y)+dy-s//2, c)
        if t < 5: im.set(round(x), round(y), 9)

def clover_item(im, cx, cy, tw=0):
    pts = [(-1,-2),(1,-2),(-2,-1),(-1,-1),(0,-1),(1,-1),(2,-1),(-1,0),(0,0),(1,0),(-2,1),(-1,1),(0,1),(1,1),(2,1),(-1,2),(1,2)]
    for dx,dy in pts: im.set(cx+dx, cy+dy, 5 if (dx+dy)%2 else 4)
    im.set(cx, cy, 9); im.set(cx, cy+3, 2); im.set(cx, cy+4, 2)
    if tw % 2 == 0: im.set(cx+3, cy-3, 9); im.set(cx-3, cy+2, 34)
    else: im.set(cx-3, cy-3, 34); im.set(cx+3, cy+2, 9)

def shadow_e(im, cx, y, rw=6):
    for dx in range(-rw, rw+1):
        c = im.get(cx+dx, y)
        if c in (6,7,8): im.set(cx+dx, y, 27)

if __name__ == '__main__':
    Z = 8
    im = Img(110, 24, 7)
    for n,k in enumerate(('slime','bat','mush')):
        draw_enemy(im, k, 12+n*34, 20, 0)
        draw_enemy(im, k, 28+n*34, 20, 1)
    exclaim(im, 100, 2)
    star(im, 100, 15)
    rows = [[PAL[im.p[y//Z][x//Z]] for x in range(110*Z)] for y in range(24*Z)]
    open('enemies.png','wb').write(png_rgb(rows, 110*Z, 24*Z))
