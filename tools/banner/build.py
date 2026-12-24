import sys, math, pickle
sys.path.insert(0,'.')
from pix import *
import sprite, scene

STEP = 4
O1, O2 = 100, 292
BUSH1 = O1 + 220 + 38
BUSH2 = O2 + 220 + 38
CYCLE = [('stand',0), ('A',1), ('stand',0), ('B',1)]

def walk_pose(c):
    legs, dy = CYCLE[c % 4]
    return sprite.make(legs=legs, dy=dy)

SLASH_A = [
 (155,(10,13),0,None),(155,(10,13),0,None),
 (140,(8,10),-1,None),(135,(7,9),-1,None),(135,(7,9),-1,None),
 (75,(10,10),0,None),
 (35,(12,11),1,(80,35)),
 (-5,(13,13),1,(70,-5)),
 (-35,(13,14),1,(40,-40)),
 (-35,(13,14),1,None),
 (-10,(12,13),0,None),
 (60,(11,12),0,None),
 (125,(10,13),0,None),
 (155,(10,13),0,None),
]
SLASH_B = [
 (155,(10,13),0,None),
 (140,(8,10),-1,None),(135,(7,9),-1,None),(135,(7,9),-1,None),
 (75,(10,10),0,None),
 (30,(12,11),1,(80,30)),
 (-10,(13,13),1,(70,-10)),
 (-35,(13,14),1,None),
 (10,(11,12),0,None),
 (45,(8,9),-1,None),
 (40,(8,9),-1,None),
 (20,(12,11),1,(60,15)),
 (-25,(13,13),1,(40,-30)),
 (-40,(13,14),1,None),
 (-35,(13,14),1,None),
 (-5,(12,13),0,None),
 (70,(11,12),0,None),
 (125,(10,13),0,None),
 (155,(10,13),0,None),
]

def specks(cx, cy, t):
    out = []
    if t <= 0: return out
    for k in range(9):
        a = (k/9)*math.pi*1.1 + 0.2
        v = 2.2 + (k % 3)*0.9
        x = cx + math.cos(a)*v*t*1.5
        y = cy - math.sin(a)*v*t*1.2 + 0.5*t*t*0.35
        out.append((round(x), round(y), [9,8,7,6][k % 4] if t < 5 else 5))
    return out

def build_frames():
    frames = []
    st = {'off': 0, 'walk': 0}
    cut = {BUSH1: 0, BUSH2: 0}
    def bushes():
        out = []
        for wx0 in (BUSH1, BUSH2):
            for k in (-1, 0, 1):
                out.append((wx0 + k*scene.P, cut[wx0] if k == 0 else 0, 0))
        return out
    def walk_to(target):
        while st['off'] < target:
            st['off'] += STEP
            spr = walk_pose(st['walk']); st['walk'] += 1
            frames.append(scene.frame(st['off'], spr, 0, {'bushes': bushes()}))
    def slash(seq, bush_wx, hit_idx):
        t_hit = None
        for i, (ang, hilt, lean, trail) in enumerate(seq):
            if i == hit_idx:
                cut[bush_wx] = 1; t_hit = 0
            spr = sprite.make(ang=ang, hilt=hilt, lean=lean, trail=trail)
            ex = {'bushes': bushes()}
            if t_hit is not None:
                t = i - hit_idx
                sx = bush_wx - st['off']
                ex['specks'] = specks(sx, scene.GROUND-6, t) if t < 8 else []
            frames.append(scene.frame(st['off'], spr, 0, ex))
    walk_to(O1); slash(SLASH_A, BUSH1, 6)
    walk_to(O2); slash(SLASH_B, BUSH2, 5)
    walk_to(scene.P)
    return frames

def sheet(fr, sel, name, Z=2):
    imgs = [fr[min(i, len(fr)-1)] for i in sel]
    rows = []
    for im in imgs:
        for y in range(scene.H*Z):
            rows.append([PAL[im.p[y//Z][x//Z]] for x in range(scene.W*Z)])
    open(name, 'wb').write(png_rgb(rows, scene.W*Z, scene.H*Z*len(imgs)))

if __name__ == '__main__':
    fr = build_frames()
    print(len(fr), 'frames')
    pngs = [png_indexed(f.p, scene.W, scene.H) for f in fr]
    print('total png bytes', sum(len(p) for p in pngs), 'avg', sum(len(p)) // len(pngs) if False else sum(len(p) for p in pngs)//len(pngs))
    pickle.dump(pngs, open('frames.pkl', 'wb'))
    n1 = O1//STEP
    sheet(fr, [0, 5, n1, n1+4, n1+6, n1+7, n1+8, n1+10], 'sheet.png')
