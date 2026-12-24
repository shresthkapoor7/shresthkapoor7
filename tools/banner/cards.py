"""Four tall collectible-style cards (school / focus / research / based) that fill the lower-right panel.
All art here is original pixel art generated in code."""
import base64, math
from pix import *
import stickers

CARD_W, CARD_H, GAP = 132, 188, 6
X0 = 880 - 4*CARD_W - 3*GAP           # flush to the right edge
Y0 = 178                              # 10px gap under the game scene; cards run down to the bottom of the svg
AW, AH, AS = 28, 20, 4                # art window: 28x20 logical px, shown at 4x -> 112x80

CARDS = [
  dict(key='school',   name='nyu · cs',      tag='SCHOOL',   cap=['cs @ nyu'],               col='#8b5cf6', dark='#150f2b', bar='#2a1d52', sprite='cap'),
  dict(key='focus',    name='ai agents',     tag='FOCUS',    cap=['tools for', 'ai agents'], col='#22d3ee', dark='#08181f', bar='#0f3a49', sprite='robot'),
  dict(key='research', name='ieee cog 2026', tag='RESEARCH', cap=['rulesweeper', 'x llms'],  col='#fbbf24', dark='#1f1606', bar='#4a3508', sprite='trophy'),
  dict(key='based',    name='new york',      tag='BASED',    cap=['the big', 'apple'],       col='#fb7a3c', dark='#1e0f0a', bar='#4a2412', sprite=None),
]

def art_school():
    im = Img(AW, AH, 69)
    for y in range(AH):
        c = 69 if y < 6 else 70 if y < 11 else 71 if y < 15 else 3
        for x in range(AW): im.set(x, y, c)
    for (x, y) in ((3,2),(9,1),(21,3),(25,1),(16,4),(5,7),(24,8)): im.set(x, y, 9); im.set(x, y+1, 72) if y < 5 else None
    for x in range(AW):                       # grass strip with tufts
        im.set(x, 15, 4); im.set(x, 16, 3)
        for y in range(17, AH): im.set(x, y, 2)
        if x % 4 == 1: im.set(x, 14, 4)
    return im

def art_focus():
    im = Img(AW, AH, 73)
    for x in range(AW):
        for y in range(AH):
            if x % 5 == 0 or y % 5 == 0: im.set(x, y, 74)
    for (x, y) in ((0,0),(5,0),(10,5),(15,5),(20,10),(25,10),(5,15),(10,15),(25,0),(20,15),(0,10)):
        im.set(x, y, 75); im.set(x+1, y, 76) if x+1 < AW else None
    return im

def art_research():
    im = Img(AW, AH, 77)
    cx, cy = AW/2 - 0.5, AH - 1
    for y in range(AH):
        for x in range(AW):
            a = math.atan2(cy - y, x - cx)
            im.set(x, y, 78 if int(a * 7) % 2 == 0 else 77)
    for x in range(AW):
        im.set(x, AH-2, 79); im.set(x, AH-1, 80)
    for (x, y) in ((3,3),(24,4),(7,10),(21,9),(13,2)): im.set(x, y, 80)
    return im

def art_based():
    im = Img(AW, AH, 81)
    for y in range(AH):
        c = 81 if y < 5 else 82 if y < 9 else 83 if y < 13 else 84
        for x in range(AW): im.set(x, y, c)
    for (x, y) in ((2,1),(8,3),(20,2),(25,4),(14,1)): im.set(x, y, 9)
    # skyline
    for (bx, bw, bh) in ((0,4,8),(4,3,6),(7,4,10),(19,4,9),(23,5,7)):
        for x in range(bx, bx+bw):
            for y in range(AH-bh, AH): im.set(x, y, 85 if (x+y) % 7 else 86)
        for x in range(bx+1, bx+bw-1, 2):
            for y in range(AH-bh+2, AH-1, 3): im.set(x, y, 21)
    # the tower: art-deco setbacks + mast
    cx = 14
    def block(x0, x1, y0, y1):
        for y in range(y0, y1+1):
            for x in range(x0, x1+1):
                c = 86 if x == x0 else 85
                im.set(x, y, c)
    block(cx-4, cx+4, 11, AH-1); block(cx-3, cx+3, 8, 10); block(cx-2, cx+2, 5, 7); block(cx-1, cx+1, 3, 4)
    for y in range(0, 3): im.set(cx, y, 49)
    for (x, y) in [(cx-3,12),(cx-1,12),(cx+1,12),(cx+3,12),(cx-3,15),(cx-1,15),(cx+1,15),(cx+3,15),(cx-2,18),(cx,18),(cx+2,18),
                   (cx-2,9),(cx,9),(cx+2,9),(cx-1,6),(cx+1,6),(cx,4)]:
        im.set(x, y, 21)
    for x in range(AW):
        im.set(x, AH-1, 85)
    return im

ARTS = {'school': art_school, 'focus': art_focus, 'research': art_research, 'based': art_based}

def b64png(im):
    return base64.b64encode(png_indexed(im.p, im.w, im.h, PAL, 8)).decode()

def shadowed(x, y, s, fill, size=8):
    return (f'<text x="{x+1}" y="{y+1}" font-size="{size}" class="g" fill="#000000" fill-opacity=".7" xml:space="preserve">{s}</text>'
            f'<text x="{x}" y="{y}" font-size="{size}" class="g" fill="{fill}" xml:space="preserve">{s}</text>')

def markup():
    out = ['<defs>']
    for i in range(4):
        out.append(f'<clipPath id="cc{i}"><rect width="{CARD_W}" height="{CARD_H}" rx="6"/></clipPath>')
    out.append('</defs>')
    for i, c in enumerate(CARDS):
        x = X0 + i*(CARD_W + GAP); y = Y0
        col = c['col']
        out.append(f'<g transform="translate({x} {y})" class="card">')
        # frame + body
        out.append(f'<rect width="{CARD_W}" height="{CARD_H}" rx="6" fill="{col}"/>')
        out.append(f'<rect x="3" y="3" width="{CARD_W-6}" height="{CARD_H-6}" rx="4" fill="{c["dark"]}"/>')
        out.append(f'<rect x="4.5" y="4.5" width="{CARD_W-9}" height="{CARD_H-9}" rx="3" fill="none" stroke="{col}" stroke-opacity=".35"/>')
        # name bar
        out.append(f'<rect x="7" y="9" width="{CARD_W-14}" height="18" rx="2" fill="{c["bar"]}"/>')
        out.append(shadowed(12, 22, c['name'], '#ffffff'))
        # art window
        out.append(f'<rect x="9" y="32" width="{AW*AS+4}" height="{AH*AS+4}" rx="2" fill="{col}"/>')
        out.append(f'<rect x="10" y="33" width="{AW*AS+2}" height="{AH*AS+2}" fill="#05050a"/>')
        out.append(f'<image x="11" y="34" width="{AW*AS}" height="{AH*AS}" xlink:href="data:image/png;base64,{b64png(ARTS[c["key"]]())}"/>')
        if c['sprite']:
            b, w, h = stickers.png_b64(stickers.STICKERS[c['sprite']])
            sx = 11 + (AW*AS - w*AS)//2; sy = 34 + (AH*AS - h*AS)//2 - 4
            out.append(f'<image class="st" style="animation-delay:-{i*0.4:.1f}s" x="{sx}" y="{sy}" width="{w*AS}" height="{h*AS}" xlink:href="data:image/png;base64,{b}"/>')
        else:
            out.append(f'<rect class="bk" x="{11 + 14*AS}" y="34" width="4" height="4" fill="#ff4d4d"/>')
        # type chip
        tw = len(c['tag'])*8 + 10
        out.append(f'<rect x="9" y="122" width="{tw}" height="14" rx="2" fill="{col}"/>')
        out.append(f'<text x="14" y="133" font-size="8" class="g" fill="#05050a" xml:space="preserve">{c["tag"]}</text>')
        # caption
        for j, line in enumerate(c['cap']):
            out.append(f'<text x="10" y="{150 + j*13}" font-size="8" class="g" fill="#cfcfe0" xml:space="preserve">{line}</text>')
        # footer
        out.append(f'<line x1="9" y1="169" x2="{CARD_W-9}" y2="169" stroke="{col}" stroke-opacity=".35"/>')
        out.append(f'<text x="10" y="182" font-size="8" class="g" fill="{col}" xml:space="preserve">0{i+1}/04</text>')
        out.append(f'<text x="{CARD_W-10}" y="182" font-size="8" class="g" fill="#6b6b80" text-anchor="end" xml:space="preserve">SK 26</text>')
        # holographic sheen
        out.append(f'<g clip-path="url(#cc{i})"><polygon class="sh" style="animation-delay:-{i*1.5:.1f}s" points="0,0 22,0 2,{CARD_H} -20,{CARD_H}" fill="#ffffff" fill-opacity=".16"/></g>')
        out.append('</g>')
    return ''.join(out)

if __name__ == '__main__':
    Z = 4
    sheet = Img(AW*4 + 3*2, AH, 61)
    for i, k in enumerate(('school','focus','research','based')):
        sheet.paste(ARTS[k](), i*(AW+2), 0)
    rows = [[PAL[sheet.p[y//Z][x//Z]] for x in range(sheet.w*Z)] for y in range(sheet.h*Z)]
    open('cards_art.png','wb').write(png_rgb(rows, sheet.w*Z, sheet.h*Z))
    print('X0', X0, 'cards end at', X0 + 4*CARD_W + 3*GAP)
