from pix import *
import math, sprite as S
from sprite import bresenham, draw_sword, arc_trail

L = {'K':0,'E':17,'D':18,'B':16,'R':10,'r':11,'Q':12,'S':19,'s':20,'W':9,'O':15}

HEAD = [   # 16 x 11, facing right
"........KKKK....",
"...K..KKEEEEKK..",
"..KEKKEEDDEEEEK.",
".KEEEEEEEEEEEEEK",
"..KEEEEEEEEEEEEK",
"..KKRRRRRRRRRRRK",
"..KRKKEEEEKSSSSK",
"...KKEEEEEKSWKSK",
"....KEEEEEKSSSSK",
"....KKEEEEKsSSK.",
"......KKEEKKKK..",
]
TORSO = [  # 16 x 7
"..KRRRRRRRRRRK..",
".KRRKEEEEEEEEK..",
"..KKKEREREEEEK..",
"....KEERREEEEK..",
"....KEREREEEEK..",
"....KOOrrrrrrK..",
".....KEEEEEEK...",
]
LEG_STAND = [
"....KEEEEEEK....",
"....KEEKEEEK....",
"....KEEKEEDK....",
"....KEEKEEEK....",
"....KRRKRRRK....",
"...KEEEKEEEKK...",
"...KKKKKKKKKKK..",
]
LEG_A = [
"....KEEEEEEK....",
"...KEEK.KEEEK...",
"..KEEK...KEEDK..",
"..KEEK....KEEK..",
"..KRRK....KRRK..",
".KEEEK...KEEEKK.",
".KKKKK...KKKKKK.",
]
LEG_B = [
"....KEEEEEEK....",
"...KEEK.KEEEK...",
"..KDEK...KEEEK..",
"..KEEK....KEEK..",
"..KRRK....KRRK..",
".KEEEK...KEEEKK.",
".KKKKK...KKKKKK.",
]
HEAD_H, TORSO_H, LEG_H = len(HEAD), len(TORSO), len(LEG_STAND)
BODY_H = HEAD_H + TORSO_H + LEG_H    # 25

CW, CH = 40, 34
BX, BY = 8, 8

def make(pose='stand', ang=132, hilt=(10,13), lean=0, legs='stand', dy=0, trail=None, arm_up=False):
    im = Img(CW, CH)
    Lg = {'stand':LEG_STAND,'A':LEG_A,'B':LEG_B}[legs]
    legrows = Lg if dy == 0 else Lg[1:]
    by = BY + dy
    behind = ang >= 100
    hx, hy = BX + hilt[0] + lean, by + hilt[1] + 1
    if behind: S.draw_sword(im, hx, hy, ang)
    im.paste(from_ascii(legrows, L), BX, by + HEAD_H + TORSO_H)
    body = from_ascii(HEAD + TORSO, L)
    im.paste(body, BX + lean, by)
    sx, sy = BX + lean + 9, by + HEAD_H + 1
    for (x, y) in S.bresenham(sx, sy, hx, hy):
        im.set(x, y, 18); im.set(x, y+1, 17)
    im.set(hx, hy, 19); im.set(hx+1, hy, 19) if not behind else None
    if not behind:
        S.draw_sword(im, hx, hy, ang)
    if trail: S.arc_trail(im, hx, hy, *trail)
    return im

if __name__ == '__main__':
    poses = [make(), make(legs='A', dy=1), make(legs='B', dy=1), make(ang=135, hilt=(8,10), lean=-1),
             make(ang=35, hilt=(12,11), lean=1, trail=(80,35)), make(ang=-5, hilt=(13,13), lean=1, trail=(70,-5))]
    Z = 10
    Wd = CW*len(poses)
    sheet = Img(Wd, CH, 3)
    for i,p in enumerate(poses): sheet.paste(p, i*CW, 0)
    rows = [[PAL[sheet.p[y//Z][x//Z]] for x in range(Wd*Z)] for y in range(CH*Z)]
    open('hero2.png','wb').write(png_rgb(rows, Wd*Z, CH*Z))
