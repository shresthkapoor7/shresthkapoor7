"""Four collectible-style cards shown as diagonal "///" slivers in the lower-right panel.
Each sliver is a slanted window onto its card (name, art, type chip, caption). All art is original pixel art."""
import base64, math
from pix import *
import stickers

H = 156                           # smaller slivers
Y0 = 168 + (198 - H) // 2         # vertically centred in the lower panel
S, WC, P = 46, 104, 90            # slant (px the top leans right), sliver width, pitch (P < WC => they overlap)
X0 = 880 + 56 - (3*P + WC + S)    # last card bleeds 56px off the right edge
K = S / H
AW, AH, AS = 34, 20, 3            # art: 34x20 logical px shown at 3x (wider than the window; the slant crops it)

CARDS = [
  dict(key='school',   name='nyu · cs',      tag='SCHOOL',   cap=['cs @ nyu'],               col='#8b5cf6', dark='#150f2b', bar='#2a1d52', sprite='cap'),
  dict(key='focus',    name='ai agents',     tag='FOCUS',    cap=['tools for', 'ai agents'], col='#22d3ee', dark='#08181f', bar='#0f3a49', sprite='robot'),
  dict(key='research', name='ieee cog 2026', tag='RESEARCH', cap=['rulesweeper', 'with llms'], col='#fbbf24', dark='#1f1606', bar='#4a3508', sprite='trophy'),
  dict(key='based',    name='new york',      tag='BASED',    cap=['the big', 'apple'],       col='#fb7a3c', dark='#1e0f0a', bar='#4a2412', sprite=None),
]

def art_school():
    im = Img(AW, AH, 69)
    for y in range(AH):
        c = 69 if y < 6 else 70 if y < 11 else 71 if y < 15 else 3
        for x in range(AW): im.set(x, y, c)
    for (x, y) in ((3,2),(9,1),(21,3),(25,1),(16,4),(5,7),(24,8),(30,2),(12,8),(32,6)):
        im.set(x, y, 9)
        if y < 5: im.set(x, y+1, 72)
    for x in range(AW):
        im.set(x, 15, 4); im.set(x, 16, 3)
        for y in range(17, AH): im.set(x, y, 2)
        if x % 4 == 1: im.set(x, 14, 4)
    return im

def art_focus():
    im = Img(AW, AH, 73)
    for x in range(AW):
        for y in range(AH):
            if x % 5 == 0 or y % 5 == 0: im.set(x, y, 74)
    for (x, y) in ((0,0),(5,0),(10,5),(15,5),(20,10),(25,10),(30,0),(5,15),(10,15),(25,0),(30,15),(0,10),(15,15),(20,5)):
        im.set(x, y, 75)
        if x + 1 < AW: im.set(x+1, y, 76)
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
    for (x, y) in ((3,3),(27,4),(7,10),(24,9),(15,2),(31,12),(1,14),(20,5)): im.set(x, y, 80)
    return im

def art_based():
    im = Img(AW, AH, 81)
    for y in range(AH):
        c = 81 if y < 5 else 82 if y < 9 else 83 if y < 13 else 84
        for x in range(AW): im.set(x, y, c)
    for (x, y) in ((2,1),(8,3),(24,2),(30,4),(14,1),(28,1)): im.set(x, y, 9)
    for (bx, bw, bh) in ((0,4,8),(4,3,6),(7,4,10),(10,3,7),(24,4,9),(28,3,6),(31,3,10)):
        for x in range(bx, bx+bw):
            for y in range(AH-bh, AH): im.set(x, y, 85 if (x+y) % 7 else 86)
        for x in range(bx+1, bx+bw-1, 2):
            for y in range(AH-bh+2, AH-1, 3): im.set(x, y, 21)
    cx = AW // 2
    def block(x0, x1, y0, y1):
        for y in range(y0, y1+1):
            for x in range(x0, x1+1): im.set(x, y, 86 if x == x0 else 85)
    block(cx-4, cx+4, 11, AH-1); block(cx-3, cx+3, 8, 10); block(cx-2, cx+2, 5, 7); block(cx-1, cx+1, 3, 4)
    for y in range(0, 3): im.set(cx, y, 49)
    for (x, y) in [(cx-3,12),(cx-1,12),(cx+1,12),(cx+3,12),(cx-3,15),(cx-1,15),(cx+1,15),(cx+3,15),(cx-2,18),(cx,18),(cx+2,18),
                   (cx-2,9),(cx,9),(cx+2,9),(cx-1,6),(cx+1,6),(cx,4)]:
        im.set(x, y, 21)
    for x in range(AW): im.set(x, AH-1, 85)
    return im

ARTS = {'school': art_school, 'focus': art_focus, 'research': art_research, 'based': art_based}

def b64png(im):
    return base64.b64encode(png_indexed(im.p, im.w, im.h, PAL, 8)).decode()

def f(v): return f'{v:.1f}'

def markup():
    out = []
    WW = 76                                   # art window width (left-aligned so it stays visible when overlapped)
    for i, c in enumerate(CARDS):
        col = c['col']
        def xl(yr): return X0 + i*P + S - K*yr
        def poly(y1, y2, ml, mr, fill, extra=''):
            pts = [(xl(y1)+ml, Y0+y1), (xl(y1)+WC-mr, Y0+y1), (xl(y2)+WC-mr, Y0+y2), (xl(y2)+ml, Y0+y2)]
            return f'<polygon points="{" ".join(f(x)+","+f(y) for x, y in pts)}" fill="{fill}" {extra}/>'
        def text(x, yr, s_, size, fill, cls='', extra=''):
            return f'<text x="{f(x)}" y="{Y0+yr}" font-size="{size}" class="{cls}" style="fill:{fill}{extra}" xml:space="preserve">{s_}</text>'
        wc = lambda yr: xl(yr) + 6 + WW/2          # centre of the art window at a given y
        out.append(f'<clipPath id="sl{i}">{poly(0, H, 0, 0, "#000")}</clipPath>')
        out.append(f'<clipPath id="ar{i}">{poly(28, 88, 8, WC-8-WW+2, "#000")}</clipPath>')
        out.append('<g>')
        out.append(poly(0, H, -5, 5, '#000', 'fill-opacity=".5"'))         # soft shadow cast onto the card underneath
        out.append(poly(0, H, 0, 0, col))                                   # frame
        out.append(poly(3, H-3, 3.2, 3.2, c['dark']))                       # body
        out.append(poly(5, H-5, 5, 5, 'none', f'stroke="{col}" stroke-opacity=".3"'))
        out.append(poly(7, 21, 7, 7, c['bar']))                             # name bar
        out.append(text(xl(14) + 11, 18, c['name'], 8, '#000', 'w', ';fill-opacity:.7'))
        out.append(text(xl(14) + 10, 17, c['name'], 8, '#ffffff', 'w'))
        out.append(poly(26, 90, 6, WC-6-WW, col))                           # art window (slanted)
        out.append(poly(27, 89, 7, WC-7-WW, '#05050a'))
        out.append(f'<image clip-path="url(#ar{i})" x="{f(wc(58) - AW*AS/2)}" y="{Y0+28}" width="{AW*AS}" height="{AH*AS}" '
                   f'xlink:href="data:image/png;base64,{b64png(ARTS[c["key"]]())}"/>')
        if c['sprite']:
            b, w, h = stickers.png_b64(stickers.STICKERS[c['sprite']])
            out.append(f'<image class="st" style="animation-delay:-{i*0.4:.1f}s" x="{f(wc(58) - w*AS/2)}" y="{Y0 + 28 + (AH*AS - h*AS)//2 - 2}" '
                       f'width="{w*AS}" height="{h*AS}" xlink:href="data:image/png;base64,{b}"/>')
        else:
            out.append(f'<rect class="bk" x="{f(wc(58))}" y="{Y0+28}" width="3" height="3" fill="#ff4d4d"/>')
        tw = len(c['tag'])*5.4 + 10                                          # type chip (slanted)
        x1 = xl(96) + 8; x2 = xl(108) + 8
        out.append(f'<polygon points="{f(x1)},{Y0+96} {f(x1+tw)},{Y0+96} {f(x2+tw)},{Y0+108} {f(x2)},{Y0+108}" fill="{col}"/>')
        out.append(text(xl(105) + 13, 105, c['tag'], 9, '#05050a', 'w'))
        for j, line in enumerate(c['cap']):                                  # captions follow the slant
            yr = 123 + j*12
            out.append(text(xl(yr - 3) + 10, yr, line, 9, '#cfcfe0'))
        out.append(f'<line x1="{f(xl(138)+8)}" y1="{Y0+138}" x2="{f(xl(138)+WC-8)}" y2="{Y0+138}" stroke="{col}" stroke-opacity=".35"/>')
        for n in range(3):                                                   # card-number pips
            out.append(f'<rect x="{f(xl(147)+10+n*8)}" y="{Y0+144}" width="4" height="4" fill="{col}" fill-opacity="{1 - n*0.3:.1f}" '
                       f'transform="rotate(45 {f(xl(147)+12+n*8)} {Y0+146})"/>')
        c0 = xl(0) - 30
        out.append(f'<g clip-path="url(#sl{i})"><polygon class="sh" style="animation-delay:-{i*1.5:.1f}s" '
                   f'points="{f(c0)},{Y0} {f(c0+20)},{Y0} {f(c0+20-S)},{Y0+H} {f(c0-S)},{Y0+H}" fill="#ffffff" fill-opacity=".16"/></g>')
        out.append('</g>')
    return ''.join(out)

if __name__ == '__main__':
    print('X0', X0, 'top-right of last sliver', X0 + 3*P + WC + S, 'bottom-right', X0 + 3*P + WC)
