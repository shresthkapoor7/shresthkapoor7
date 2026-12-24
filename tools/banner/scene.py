from pix import *
import hero2 as sprite, math, random

W, H, P = 440, 70, 800
GROUND = 57
PX = 220
SW = P + W + 20          # world strip width

def put(w, x, y, c):
    for ox in (-P, 0, P):
        w.set(x+ox, y, c)

def stamp(w, pts, cx, cy, outline=0):
    for (x,y), c in pts.items():
        put(w, cx+x, cy+y, c)
    if outline is None: return
    for (x,y) in pts:
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            if (x+dx,y+dy) not in pts:
                put(w, cx+x+dx, cy+y+dy, outline)

# ---------------- tree types ----------------
GREEN  = (1,2,3,4)
LIME   = (2,3,4,5)
AUTUMN = (14,35,36,37)
RUST   = (14,57,15,37)
BLOSS  = (14,22,22,9)

def oak_pts(r, pal, seed, ry=None):
    ry = ry or r+1
    pts = {}
    for y in range(-ry-1, ry+2):
        for x in range(-r-1, r+2):
            if (x*x)/(r*r+0.5) + (y*y)/(ry*ry+0.5) <= 1: pts[(x,y)] = 1
    d, b, m, l = pal
    for (x,y) in list(pts):
        lit = x*0.7 + y*0.8
        c = b
        if lit < -4: c = l
        elif lit < -1.5: c = m if (x+y)%2==0 else b
        elif lit > 5: c = d
        if hsh(seed,x,y) % 11 == 0: c = d if c==b else b
        if hsh(seed,y,x,7) % 13 == 0 and lit < 1: c = l if c==m else m
        pts[(x,y)] = c
    return pts

def pine_pts(h, seed, pal=(47,48,2,1)):
    pts = {}
    tiers = 3 if h < 26 else 4
    th = h // tiers
    for t in range(tiers):
        top = t*(th-1)
        for row in range(th+3):
            y = top + row
            hw = 1 + row*0.75 + t*1.6
            for x in range(-int(hw)-1, int(hw)+2):
                if abs(x) <= hw:
                    c = pal[1] if x < 0 else pal[3] if x > hw*0.45 else pal[2]
                    if x < -hw*0.55 and (x+y)%2==0: c = 3 if pal[1]==2 else 4
                    if hsh(seed,x,y)%9==0: c = pal[2]
                    pts[(x,y)] = c
    return pts

def trunk_pts(wd, h, col=(13,14,25)):
    pts = {}
    for j in range(h):
        for i in range(wd):
            pts[(i - wd//2, j)] = col[2] if i==0 else col[0] if i < wd-1 else col[1]
    return pts

def birch_pts(seed, pal=LIME):
    pts = oak_pts(5, pal, seed, 6)
    for (x,y) in list(pts): pts[(x,y-10)] = pts.pop((x,y))
    for j in range(-4, 10):
        for i in (-1,0,1):
            c = 9 if i<1 else 40
            if i==0 and hsh(seed,j)%3==0: c = 0
            pts[(i,j)] = c
    return pts

def dead_pts(seed):
    pts = {}
    def line(x0,y0,x1,y1,th=1):
        for (x,y) in sprite.bresenham(x0,y0,x1,y1):
            for k in range(th): pts[(x+k,y)] = 13 if k==0 else 14
    line(0,0,0,-18,2); line(0,-10,-7,-17); line(0,-13,6,-20); line(-4,-14,-8,-12); line(3,-16,7,-15)
    for (x,y) in list(pts):
        if y > -3: pts[(x,y)] = 14
    return pts

def boulder_pts(r, seed, ry=None):
    ry = ry or int(r*0.75)
    pts = {}
    for y in range(-ry, 1):
        for x in range(-r, r+1):
            if (x*x)/(r*r+0.3) + ((y+ry*0.2)**2)/(ry*ry+0.3) <= 1:
                lit = x*0.6 + y*1.0
                c = 23
                if lit < -4: c = 49
                elif lit > 2: c = 24
                if hsh(seed,x,y)%10==0: c = 24 if c==23 else 23
                pts[(x,y)] = c
    return pts

# ---------------- zone tools ----------------
Z1, Z2, Z3, Z4 = (0,300), (300,470), (470,640), (640,800)

def zone_of(x):
    x %= P
    for i,(a,b) in enumerate((Z1,Z2,Z3,Z4)):
        if a <= x < b: return i+1

def hills(w, x0, x1):
    for x in range(x0, x1):
        far = 22 + int(5*math.sin(x/23.0) + 3*math.sin(x/9.0+1))
        near = 28 + int(3*math.sin(x/17.0+2) + 2*math.sin(x/7.0))
        for y in range(0, 34):
            if y < far: c = 44 if y < 14 else 45
            elif y < near: c = 46
            else: c = 4 if y>near+1 else 5
            if y == near: c = 5
            if far == y: c = 46
            for ox in (-P,0,P): w.set(x+ox, y, c)
        # sky gradient
    for x in range(x0, x1):
        for y in range(0, 12):
            if y < 4: 
                for ox in (-P,0,P): 
                    if w.get(x+ox,y)==44: w.set(x+ox,y,44 if (x+y)%2==0 else 44)

def cloud(w, cx, cy):
    pts = {}
    for (dx,dy,r) in ((0,0,5),(-6,2,4),(6,2,4),(11,3,3),(-11,3,3)):
        for y in range(-r, r+1):
            for x in range(-r*2, r*2+1):
                if (x*x)/(4.0*r*r) + (y*y)/(r*r) <= 1: pts[(dx+x//1, dy+y)] = 9 if y < 2 else 40
    for (x,y),c in pts.items(): 
        if y+cy < 26: put(w, cx+x, cy+y, c)

def cottage(w, x, base):
    # walls
    for j in range(14):
        for i in range(24):
            c = 38 if i < 12 else 39
            put(w, x+i, base-13+j, c)
    for i in range(24):
        put(w, x+i, base-14, 0); put(w, x+i, base+1, 0)
    for j in range(15): put(w, x-1, base-13+j, 0); put(w, x+24, base-13+j, 0)
    # roof
    for r in range(9):
        for i in range(-r-2, 26+r+2-(8-r)*0):
            pass
    for j in range(9):
        left = x - 3 + j; right = x + 26 - j
        for i in range(left, right+1):
            c = 36 if (i+j)%4 else 35
            if j == 0: c = 0
            put(w, i, base-14-8+j+1 if False else base-22+j, c)
    for i in range(x-3, x+27): put(w, i, base-13, 35)
    # door and window
    for j in range(8):
        for i in range(5): put(w, x+3+i, base-7+j, 55 if i%2==0 else 13)
    for j in range(4):
        for i in range(5): put(w, x+14+i, base-9+j, 51 if j<2 else 52)
    for i in range(5): put(w, x+14+i, base-10, 0); put(w, x+14+i, base-5, 0)
    for j in range(5): put(w, x+13, base-10+j, 0); put(w, x+19, base-10+j, 0)
    put(w, x+16, base-9, 9)
    # chimney
    for j in range(5): put(w, x+19, base-27+j, 50); put(w, x+20, base-27+j, 24)

def flowers(w, x, y, kind):
    cols = {0:21, 1:22, 2:43, 3:9}
    c = cols[kind]
    put(w, x, y, c); put(w, x-1, y, c if kind!=3 else 21); put(w, x+1, y, c); put(w, x, y-1, c); put(w, x, y+1, 4 if y%2 else 2)
    put(w, x, y, 21 if kind!=0 else 12)

def clover(w, x, y, c=5):
    for (dx,dy) in [(1,0),(3,0),(0,1),(1,1),(2,1),(3,1),(4,1),(1,2),(2,2),(3,2),(0,3),(1,3),(2,3),(3,3),(4,3),(1,4),(3,4)]:
        put(w, x+dx, y+dy, c)
    put(w, x+2, y+2, 2)

def tuft(w, x, y, c=4):
    for (dx,dy) in ((0,1),(1,0),(2,1),(1,1)): put(w, x+dx, y+dy, c)

def build_world():
    w = Img(SW, H, 3)
    rnd = random.Random(11)
    # ----- backdrops (top band y 0..33) per zone
    for x in range(SW):
        z = zone_of(x)
        for y in range(0, 36):
            if z == 1: c = 1
            elif z == 2: c = 14 if y > 12 else 58
            elif z == 3: c = 44
            else: c = 50 if y < 30 else 24
            w.set(x, y, c)
    hills(w, *Z3)
    for (a,b) in (Z3,):
        pass
    # rock face (zone 4): strata and cracks
    for x in range(Z4[0], Z4[1]):
        for y in range(0, 34):
            c = 50
            if (y % 7) == 3: c = 24
            if (y % 7) == 4: c = 23 if hsh(x//3,y)%3 else 49
            if hsh(x//2, y//7, 4) % 17 == 0 and y%7 not in (3,4): c = 24
            if x % 29 == (hsh(y//7, 9) % 29): c = 0
            put(w, x, y, c)
    # ----- grass base y>=34
    for y in range(34, H):
        for x in range(SW):
            z = zone_of(x)
            c = {1:3, 2:3, 3:4, 4:3}[z]
            w.set(x, y, c)
    for x in range(SW):
        z = zone_of(x)
        w.set(x, 33, 1 if z!=3 else 5); w.set(x, 34, 2 if z != 3 else 4)
    # zone ground tints
    for x in range(SW):
        z = zone_of(x)
        for y in range(35, 43):
            if z == 2 and hsh(x,y)%5==0: w.set(x,y,57 if y%2 else 15)      # fallen leaves
            if z == 4 and hsh(x,y)%7==0: w.set(x,y,23)
    # ----- zone 1: pine forest (mixed pine shades, dense)
    CL = (108, 190)
    for k in range(0, 32):
        cx = Z1[0] + 6 + k*9 + rnd.randrange(-2,3)
        if cx > Z1[1]+8: break
        if CL[0] < cx < CL[1] or k % 4 == 1: continue
        h = rnd.choice([20,24,28])
        pal = (47,48,2,1) if k%3 else (1,2,3,4)
        stamp(w, pine_pts(h, 50+k, pal), cx, 2 + (28-h)//3 + (k%2)*0)   # back
    for k in range(0, 20):
        cx = Z1[0] + 12 + k*15 + rnd.randrange(-3,4)
        if cx > Z1[1]+8: break
        if CL[0] < cx < CL[1] or k % 5 == 3: continue
        h = rnd.choice([22,26,30])
        pal = (47,48,2,1) if k%2 else (1,3,4,5)
        top = 34 - h - 5
        stamp(w, pine_pts(h, 90+k, pal), cx, max(0,top)+4)
        stamp(w, trunk_pts(3,5), cx, 31)
        if k % 5 == 2: 
            stamp(w, boulder_pts(5,k), cx+9, 38)
    # ----- clearing in zone 1: sunlit sky, a blossom oak, pond and a log
    hills(w, CL[0], CL[1])
    for (cx,cy) in ((128,5),(176,9)): cloud(w, cx, cy)
    for cx in (CL[0]-1, CL[1]+1):
        stamp(w, pine_pts(30, cx, (47,48,2,1)), cx, 3); stamp(w, trunk_pts(3,5), cx, 31)
    stamp(w, oak_pts(9, BLOSS, 777), 126, 21); stamp(w, trunk_pts(4,7,(13,14,25)), 126, 29)
    stamp(w, oak_pts(6, LIME, 778), 172, 24); stamp(w, trunk_pts(3,5), 172, 30)
    for y in range(-4, 5):
        for x in range(-22, 23):
            if (x*x)/(22.0*22) + (y*y)/(4.2*4.2) <= 1:
                c = 51
                if y <= -2: c = 54
                if (x*3 + y*5) % 11 == 0: c = 52
                if y >= 2 and (x+y) % 6 == 0: c = 53
                put(w, 150+x, 39+y, c)
    for x in range(-23, 24):
        for y in range(-5, 6):
            if abs((x*x)/(23.0*23) + (y*y)/(5.0*5.0) - 1) < 0.12 and w.get(150+x, 39+y) not in (51,52,53,54):
                put(w, 150+x, 39+y, 14 if (x+y)%3 else 13)
    for (lx,ly) in ((141,39),(152,41),(160,38)):
        for dx,dy in ((0,0),(1,0),(-1,0),(0,1),(1,1),(-1,1)): put(w, lx+dx, ly+dy, 4 if dy==0 else 3)
        put(w, lx, ly, 22 if lx==152 else 9)
    for rx in (130,133,168,171):
        for j in range(5): put(w, rx, 36+j, 4 if j<2 else 3); 
        put(w, rx, 35, 13)
    for j in range(4):
        for i in range(16): put(w, 176+i, 33+j, 13 if j<3 else 14)
    for j in range(4): put(w, 176, 33+j, 26); put(w, 191, 33+j, 26)
    # ----- zone 2: autumn grove (mixed oaks + birches)
    for k in range(0, 14):
        cx = Z2[0] + 4 + k*13 + rnd.randrange(-3,4)
        pal = rnd.choice([AUTUMN, RUST, AUTUMN, LIME, BLOSS])
        stamp(w, oak_pts(8, pal, 200+k), cx, 6)
    for k in range(0, 9):
        cx = Z2[0] + 10 + k*19 + rnd.randrange(-3,4)
        kind = k % 3
        if kind == 0:
            stamp(w, birch_pts(300+k, rnd.choice([LIME,AUTUMN])), cx, 22)
        elif kind == 1:
            stamp(w, oak_pts(9, rnd.choice([RUST,AUTUMN,BLOSS]), 400+k), cx, 17); stamp(w, trunk_pts(4,6,(13,14,25)), cx, 28)
        else:
            stamp(w, oak_pts(4, AUTUMN, 500+k, 11), cx, 19); stamp(w, trunk_pts(2,6), cx, 29)
    # ----- zone 3: meadow
    for (x,y) in ((486,6),(548,3),(610,8)): cloud(w, x, y)
    cottage(w, 535, 36)
    for cx,pal in ((492,GREEN),(512,LIME),(600,GREEN),(624,BLOSS)):
        stamp(w, oak_pts(8, pal, cx), cx, 22); stamp(w, trunk_pts(3,6), cx, 29)
    for x in range(470, 640, 7):
        put(w, x, 35, 9) if hsh(x,1)%4==0 else None
    # ----- zone 4: highland (dead trees, boulders, tall pines at the seam)
    for cx in (668, 700, 748):
        stamp(w, dead_pts(cx), cx, 33)
    for (cx,r) in ((655,8),(690,6),(725,9),(762,7),(782,5)):
        stamp(w, boulder_pts(r, cx), cx, 37)
    # seam: pines straddling zone borders (hide hard edges)
    for cx in (299, 470, 640, 799, 1, 798):
        stamp(w, pine_pts(28, cx, (47,48,2,1)), cx, 3); stamp(w, trunk_pts(3,5), cx, 31)
    # ----- grass dressing
    for n in range(150):
        x = rnd.randrange(0, P); y = rnd.choice([rnd.randrange(37,41), rnd.randrange(62,68)])
        tuft(w, x, y, 5 if zone_of(x)==3 else 4)
    for x in range(0, P, 5):
        z = zone_of(x)
        if z == 3 and hsh(x,3)%2==0: flowers(w, x+rnd.randrange(0,4), rnd.choice([37,38,39,40,63,64,65,66,67]), rnd.randrange(0,4))
        if z == 2 and hsh(x,5)%6==0: flowers(w, x, rnd.choice([38,39,64,66]), 0)
        if z == 1 and hsh(x,7)%14==0: flowers(w, x, rnd.choice([39,65]), 3)
    for (x,y) in [(40,38),(150,36),(236,63),(120,64),(402,64),(350,37),(70,37),(560,63),(430,37),(700,64),(745,38),(215,38)]:
        clover(w, x, y, 5)
    # ----- path
    for x in range(SW):
        xm = x % P
        top = 43 + (hsh(xm//6, 1) % 3) - 1
        bot = 61 + (hsh(xm//7, 2) % 3) - 1
        for y in range(top, bot):
            c = 7
            if y == top or y == bot-1: c = 6
            elif y == top+1 or y == bot-2: c = 7 if (xm+y)%2 else 8
            elif (hsh(xm, y) % 23) == 0: c = 6
            elif (hsh(xm, y, 5) % 41) == 0: c = 8
            w.set(x, y, c)
        w.set(x, top-1, 14 if xm%3 else 2); w.set(x, bot, 14 if xm%4 else 2)
    for (x,y) in [(30,52),(120,48),(210,55),(290,50),(380,53),(440,47),(500,54),(560,49),(610,52),(660,50),(720,53),(770,48)]:
        for ox in (0,P):
            w.set(x+ox,y,23); w.set(x+1+ox,y,23); w.set(x+ox,y+1,24)
    # ----- bottom band dressing per zone
    for x in range(SW):
        xm = x % P; z = zone_of(xm)
        if z == 4:                     # low stone wall
            for y in range(63, 70):
                c = 23 if (y+ (xm//5)%2)%3 else 24
                if y == 63: c = 49
                if xm % 5 == 0: c = 50
                w.set(x, y, c)
        if z == 2:                     # stream
            for y in range(64, 70):
                c = 51 if y > 64 else 52
                if (xm//3 + y)%5 == 0: c = 53
                w.set(x, y, c)
            w.set(x, 63, 13)
    for x0 in list(range(8, Z1[1], 72)) + list(range(Z3[0]+4, Z3[1], 72)):
        for seg in range(0, 36, 12):
            xx = x0 + seg
            for ox in (0,P):
                for j in range(8):
                    w.set(xx+ox, 62+j, 25 if j else 26); w.set(xx+1+ox, 62+j, 13)
        for ox in (0,P):
            for xx in range(x0, x0+36):
                w.set(xx+ox, 65, 26); w.set(xx+ox, 66, 25)
    return w

def shadow(im, cx, y):
    for dx in range(-6, 7):
        for dy in (-1,0):
            if abs(dx) < 6:
                c = im.get(cx+dx, y+dy)
                if c in (6,7,8): im.set(cx+dx, y+dy, 27)

WORLD = None
def frame(offset, spr, spr_dy, extras):
    global WORLD
    if WORLD is None: WORLD = build_world()
    im = WORLD.crop(offset, W)
    for fn in extras.get('under', []): fn(im, offset)
    shadow(im, PX, GROUND)
    sx0 = PX - 16
    sy0 = GROUND - (sprite.CH-1) + spr_dy
    im.paste(spr, sx0, sy0)
    for fn in extras.get('over', []): fn(im, offset)
    return im
