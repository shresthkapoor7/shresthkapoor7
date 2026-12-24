import math
from pix import *

F = {
'A':("010","101","111","101","101"),'B':("110","101","110","101","110"),'C':("011","100","100","100","011"),
'D':("110","101","101","101","110"),'E':("111","100","110","100","111"),'F':("111","100","110","100","100"),
'G':("011","100","101","101","011"),'H':("101","101","111","101","101"),'I':("111","010","010","010","111"),
'J':("001","001","001","101","010"),'K':("101","101","110","101","101"),'L':("100","100","100","100","111"),
'M':("101","111","111","101","101"),'N':("110","101","101","101","101"),'O':("010","101","101","101","010"),
'P':("110","101","110","100","100"),'R':("110","101","110","101","101"),'S':("011","100","010","001","110"),
'T':("111","010","010","010","010"),'U':("101","101","101","101","111"),'V':("101","101","101","101","010"),
'W':("101","101","111","111","101"),'X':("101","101","010","101","101"),'Y':("101","101","010","010","010"),
'Z':("111","001","010","100","111"),
'0':("111","101","101","101","111"),'1':("010","110","010","010","111"),'2':("110","001","010","100","111"),
'3':("110","001","010","001","110"),'4':("101","101","111","001","001"),'5':("111","100","110","001","110"),
'6':("011","100","111","101","111"),'7':("111","001","010","010","010"),'8':("111","101","111","101","111"),
'9':("111","101","111","001","110"),
'!':("010","010","010","000","010"),'.':("000","000","000","000","010"),'/':("001","001","010","100","100"),
'-':("000","000","000","111","000"),' ':("000","000","000","000","000"),
}
def text(im, x, y, s, c):
    for ch in s.upper():
        g = F.get(ch, F[' '])
        for j, row in enumerate(g):
            for i, b in enumerate(row):
                if b == '1': im.set(x+i, y+j, c)
        x += 4
    return x
def tw(s): return len(s)*4 - 1

def panel(w, h):
    im = Img(w, h)
    for j in range(h):
        for i in range(w):
            im.set(i, j, 61)
    for i in range(1, w-1): im.set(i, 0, 0); im.set(i, h-1, 0)
    for j in range(1, h-1): im.set(0, j, 0); im.set(w-1, j, 0)
    for i in range(2, w-2): im.set(i, 1, 41); im.set(i, h-2, 41)
    for j in range(2, h-2): im.set(1, j, 41); im.set(w-2, j, 41)
    for (i,j) in ((0,0),(w-1,0),(0,h-1),(w-1,h-1)): im.set(i, j, T)
    for (i,j) in ((1,1),(w-2,1),(1,h-2),(w-2,h-2)): im.set(i, j, 0)
    return im

def bar(im, x, y, w, fill=None, c=62):
    for i in range(w+2):
        im.set(x+i, y, 0); im.set(x+i, y+4, 0)
    for j in range(5): im.set(x, y+j, 0); im.set(x+w+1, y+j, 0)
    for j in range(1,4):
        for i in range(1, w+1): im.set(x+i, y+j, 50)
    if fill:
        for j in range(1,4):
            for i in range(1, fill+1): im.set(x+i, y+j, c if j > 1 else 9)

def build(st):
    st = dict(st, name='SHRESTH')
    lv = int(math.sqrt(st['commits']))
    # ---- box A (hero card)
    A = panel(104, 37)
    text(A, 5, 4, st['name'], 9)
    lvs = f"LV{lv}"; text(A, 104-5-tw(lvs), 4, lvs, 21)
    text(A, 5, 12, "HP", 62); bar(A, 17, 11, 82, fill=82, c=62)
    text(A, 5, 20, "XP", 63); bar(A, 17, 19, 82, fill=0)
    text(A, 5, 28, "SLAIN", 41); text(A, 5+4*5+10, 28, "/3", 41)
    # ---- box B (stats)
    rows = [("CONTRIBS", st['total']), ("REPOS", st['repos']), ("STARS", st['stars']), ("FOLLOW", st['followers'])]
    B = panel(86, 37)
    for n, (lab, v) in enumerate(rows):
        y = 4 + n*8
        text(B, 5, y, lab, 41)
        vs = str(v); text(B, 86-5-tw(vs), y, vs, 21 if lab != 'STARS' else 15)
    imgs = {'A': A, 'B': B}
    # xp segments (inner x of bar starts at A.x+17+1)
    segs = []
    for k in range(3):
        s = Img(27 if k < 2 else 28, 3)
        for j in range(3):
            for i in range(s.w): s.set(i, j, 63 if j else 9)
        segs.append(s)
    digits = []
    for d in range(4):
        g = Img(3, 5); text(g, 0, 0, str(d), 21); digits.append(g)
    lvup = panel(52, 13)
    text(lvup, 6, 4, "LEVEL UP!", 21)
    return st, lv, imgs, segs, digits, lvup
