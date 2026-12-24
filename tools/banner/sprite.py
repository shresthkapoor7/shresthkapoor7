from pix import *
import math

LEG = {'K':16,'B':16,'E':17,'e':18,'D':18,'M':11,'m':10,'L':20,'S':19,'W':10}

HEAD = [
"....KKKKKK.....",
"...KEEEEEEK....",
"..KEEDDEEEEK...",
"..KEEEEEEEEEK..",
".KEEEEEEEKKKKK.",
".KEEEEEEEKSSSSK",
".KEEEEEEEKSSKSK",
".KEEEEEEEKSSSSK",
"..KEEEEEEEKSSK.",
"..KEEEEEEEEKKK.",
]
TORSO = [
"..KEEEEEEWWWK..",
".KEEEEEEEEWWKK.",
".KEWEWEEEEEEEK.",
".KEEWEEEEEEEEK.",
".KEWEWEEEMMMEK.",
"..KEEEEEEEEEK..",
"..KKEEEEEEKK...",
]
LEG_STAND = [
"...KEEEEEK.....",
"...KEEKEEK.....",
"...KEeKEeK.....",
"...KmmKmmK.....",
"...KKKKKKKK....",
]
LEG_A = [   # spread, front leg forward
"...KEEEEEK.....",
"..KEEK.KEEK....",
".KEEK...KeeK...",
".KmmK...KmmK...",
".KKKKK..KKKKK..",
]
LEG_B = [   # spread, other leg forward
"...KEEEEEK.....",
"..KeeK.KEEK....",
".KeeK...KEEK...",
".KmmK...KmmK...",
".KKKKK..KKKKK..",
]

CW, CH = 40, 32     # sprite canvas
BX, BY = 8, 7       # body origin inside canvas

def bresenham(x0,y0,x1,y1):
    pts=[]; dx=abs(x1-x0); dy=-abs(y1-y0)
    sx=1 if x0<x1 else -1; sy=1 if y0<y1 else -1; err=dx+dy
    while True:
        pts.append((x0,y0))
        if x0==x1 and y0==y1: break
        e2=2*err
        if e2>=dy: err+=dy; x0+=sx
        if e2<=dx: err+=dx; y0+=sy
    return pts

def draw_sword(im, hx, hy, ang, blade=15):
    a = math.radians(ang)
    dx, dy = math.cos(a), -math.sin(a)       # screen coords
    px, py = -dy, dx                          # perpendicular
    # pommel + grip
    gx0, gy0 = hx - dx*3, hy - dy*3
    for (x,y) in bresenham(round(gx0),round(gy0),round(hx),round(hy)): im.set(x,y,11)
    im.set(round(gx0),round(gy0),12)
    # guard
    cx, cy = hx + dx*1.5, hy + dy*1.5
    for k in (-3,-2,-1,0,1,2,3):
        im.set(round(cx+px*k*0.9), round(cy+py*k*0.9), 12 if abs(k)<3 else 10)
    # blade (2px wide: bright edge + mid)
    sx, sy = hx + dx*3, hy + dy*3
    ex, ey = hx + dx*(3+blade), hy + dy*(3+blade)
    pts = bresenham(round(sx),round(sy),round(ex),round(ey))
    # outline first
    for (x,y) in pts:
        for ox in (-1,0,1):
            for oy in (-1,0,1):
                if im.get(x+ox,y+oy)==T: im.set(x+ox,y+oy,11)
    for (x,y) in pts:
        im.set(x,y,16)
        # thickness: add shade pixel on one side
        im.set(x+ (1 if abs(dy)>abs(dx) else 0), y + (0 if abs(dy)>abs(dx) else 1), 12)
    tx,ty = round(ex),round(ey)
    im.set(tx,ty,12)

def arc_trail(im, hx, hy, a1, a2, r=15):
    # crescent: thick at the leading end
    n = max(2, int(abs(a2-a1)))
    for i in range(n+1):
        t = i/n
        a = math.radians(a1 + (a2-a1)*t)
        thick = 1 + int(2*t)
        for k in range(thick):
            rr = r - k
            x = round(hx + math.cos(a)*rr); y = round(hy - math.sin(a)*rr)
            im.set(x, y, 12 if k==0 else (15 if k==1 else 10))

def make(pose='stand', ang=155, hilt=(10,13), lean=0, legs='stand', dy=0, trail=None, arm_up=False):
    im = Img(CW, CH)
    L = {'stand':LEG_STAND,'A':LEG_A,'B':LEG_B}[legs]
    legrows = L if dy==0 else L[1:]          # body drops 1px on spread frames
    by = BY + dy
    # sword goes behind body when carried
    behind = ang >= 100
    hx, hy = BX + hilt[0] + lean, by + hilt[1]
    if behind:
        draw_sword(im, hx, hy, ang)
    body = from_ascii(HEAD + TORSO, LEG)
    legs_img = from_ascii(legrows, LEG)
    # legs first, body over them
    im.paste(legs_img, BX, by + 17)
    # body leans: head+torso shift
    im.paste(body, BX + lean, by)
    # arm: shoulder -> hilt
    sx, sy = BX + lean + 9, by + 11
    for (x,y) in bresenham(sx, sy, hx, hy):
        im.set(x, y, 18); im.set(x, y+1, 17)
    im.set(hx, hy, 19); im.set(hx+1, hy, 19) if not behind else None
    if not behind:
        draw_sword(im, hx, hy, ang)
        if trail: arc_trail(im, hx-0, hy, *trail)
    elif trail:
        arc_trail(im, hx, hy, *trail)
    return im

if __name__ == '__main__':
    poses = [
      make('stand'),
      make(legs='A', dy=1), make(legs='B', dy=1),
      make(ang=150, hilt=(8,9), lean=-1),
      make(ang=95, hilt=(9,9)),
      make(ang=45, hilt=(11,10), lean=1, trail=(95,45)),
      make(ang=0, hilt=(12,12), lean=1, trail=(95,0)),
      make(ang=-40, hilt=(12,14), lean=1, trail=(60,-40)),
    ]
    Z = 10
    W = CW*len(poses)
    sheet = Img(W, CH, 3)
    for i,p in enumerate(poses): sheet.paste(p, i*CW, 0)
    rows = [[PAL[sheet.p[y//Z][x//Z]] for x in range(W*Z)] for y in range(CH*Z)]
    open('sprites.png','wb').write(png_rgb(rows, W*Z, CH*Z))
    print(W*Z, CH*Z)
