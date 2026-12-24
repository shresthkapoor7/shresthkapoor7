"""Pixel stickers for the lower profile panel. Each is drawn on a small grid and shown at 2x."""
import base64
from pix import *

LEG = {'K':0,'W':9,'w':40,'g':49,'G':23,'d':24,'S':50,'Y':21,'O':15,'R':12,'r':10,'B':13,'b':25,'C':43,'c':44,'P':22,
       'n':2,'N':3,'L':4,'l':5,'s':7,'t':6,'e':8,'x':51,'z':52,'u':38,'v':39,'M':35,'m':36}

SWORD = [
"..........KK",
".........KWWK",
"........KWgK.",
".......KWgK..",
"......KWgK...",
"..K..KWgK....",
"..KKKWgK.....",
"...KOOK......",
"..KOYOK......",
".KBKKOK......",
"KBbK.........",
".KK..........",
]
GEAR = [
"....KKKK....",
"..K.KggK.K..",
".KgKKggKKgK.",
".KggggggggK.",
"..KgKKKKgK..",
"KKggKCCKggKK",
"KgggKCCKgggK",
"..KgKKKKgK..",
".KggggggggK.",
".KgKKggKKgK.",
"..K.KggK.K..",
"....KKKK....",
]
SEDIMENT = [
"............",
"..KKKKKKKK..",
".KeeeesseeeK",
".KsssstsssK.",
"KKKKKKKKKKK.",
"KbBBbBBBbBBK",
"KBBBBBbBBBBK",
"KKKKKKKKKKKK",
"KSdSSdSSdSSK",
"KdSSSSdSSSdK",
"KKKKKKKKKKKK",
"............",
]
CLOVER = [
"..KKK..KKK..",
".KLllK KlLlK"[:12],
"KLlLLKKLLlLK",
"KLLLLLLLLLLK",
".KLLLNNLLLK.",
"KLLLLNNLLLLK",
"KLlLLLLLLlLK",
".KLLKNNKLLK.",
"..KK.KNK.KK.",
".....KNK....",
"....KNK.....",
"....KK......",
]
CAP = [
"............",
"......KK....",
"....KKGGKK..",
"..KKGggggGKK",
"KKGgggwwgggGKK"[:12],
"KKKKGggggGKK",
"..KGGKKKKGGK"[:12],
"..KGGGGGGGGK",
".YK.KGGGGK..",
".Y.K.KKKK...",
".YY.........",
"............",
]
ROBOT = [
".....KK.....",
".....KR.....",
"..KKKKKKKK..",
".KggggggggK.",
".KgKKggKKgK.",
".KgKzzggzKgK"[:12],
".KgKKggKKgK.",
".KggggggggK.",
".KgKdKdKdgK.",
"..KKKKKKKK..",
".KGGKGGKGGK.",
".KK.KK.KK.K.",
]
TROPHY = [
"............",
".KKKKKKKKKK.",
"KYKYYYYYYKYK",
"KYKYWYYYYKYK",
"KYKYYYYYYKYK",
".KKYYYYYYKK.",
"...KYYYYK...",
"....KYYK....",
".....KYK....",
"....KYYK....",
"...KOOOOK...",
"...KKKKKK...",
]
# Empire-State-style tower (a generic art-deco skyscraper silhouette), 10 x 20
TOWER = [
"....KR....",
"....KW....",
"....Kg....",
"....KW....",
"...KKWK...",
"...KggK...",
"...KWgK...",
"..KKggKK..",
"..KgYgYgK.".replace('.K','K')[:10],
"..KgggggK.".replace('.K','K')[:10],
".KKgYgYgKK",
".KgggggggK",
".KgYgYgYgK",
".KgggggggK",
"KKgYgYgYgK",
"KgggggggdK",
"KgYgYgYgdK",
"KgggggggdK",
"KgYgYgYgdK",
"KKKKKKKKKK",
]

STICKERS = {
 'sword': SWORD, 'gear': GEAR, 'sediment': SEDIMENT, 'clover': CLOVER,
 'cap': CAP, 'robot': ROBOT, 'trophy': TROPHY, 'tower': TOWER,
}

def png_b64(rows):
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, '.') for r in rows]
    im = from_ascii(rows, LEG)
    pal = PAL
    trns = [255]*60 + [0]
    data = [[(60 if c == T else c) for c in r] for r in im.p]
    return base64.b64encode(png_indexed(data, im.w, im.h, pal, 8, trns)).decode(), im.w, im.h

if __name__ == '__main__':
    Z = 8
    pad = 2
    tot_w = sum(max(len(r) for r in STICKERS[n]) + pad for n in STICKERS)
    im = Img(tot_w, 22, 61)
    x = 1
    for n, rows in STICKERS.items():
        w = max(len(r) for r in rows)
        s = from_ascii([r.ljust(w, '.') for r in rows], LEG)
        im.paste(s, x, 1); x += w + pad
    rows = [[PAL[im.p[y//Z][x//Z]] if im.p[y//Z][x//Z] != 61 else (5,5,5) for x in range(tot_w*Z)] for y in range(22*Z)]
    open('stickers.png', 'wb').write(png_rgb(rows, tot_w*Z, 22*Z))
    print(tot_w*Z, 22*Z)
