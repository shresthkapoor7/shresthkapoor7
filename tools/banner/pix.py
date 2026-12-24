import zlib, struct, math

PAL = [(0,0,0)]*64
_c = {0:'0a0a14',1:'14301f',2:'1f5c33',3:'38893c',4:'5cb046',5:'8ed457',6:'b88a4c',7:'e4c680',8:'f4e6b4',9:'ffffff',
10:'d3202a',11:'7d0f18',12:'ff4d4d',13:'6b4528',14:'3a2414',15:'ffb347',16:'0c0c12',17:'1d1d26',18:'383846',19:'f7ddc9',20:'d6aa92',
21:'ffd84a',22:'ff7fb0',23:'9a9fb0',24:'6a6f82',25:'a8723f',26:'e8c488',27:'a37c44',28:'0e6b72',29:'22b8aa',30:'8bf2de',
31:'2d1659',32:'6b3fb8',33:'a97cf2',34:'ffe44d',35:'b3501a',36:'f0872c',37:'ffc361',38:'f6e9ca',39:'cfb88c',40:'e9edf7',41:'aab1c8',
42:'e8302f',43:'6aa8ff',44:'6fc3ff',45:'bfe8ff',46:'6f9bc4',47:'17604f',48:'2f9a78',49:'c9cddb',50:'4a4f66',51:'2f7fd8',52:'62b5f5',53:'c4e9ff',54:'1c4fa0',55:'8a5a2e',56:'f2d2a0',57:'d9732a',58:'4b3b16',60:'ff00ff',61:'0b1020',62:'3fdc6a',63:'3ab4ff',64:'262f4a',65:'1f8a3b',66:'2fb350',67:'56d364',68:'a6f5a0',69:'2a1650',70:'4b2a8f',71:'7c4dff',72:'b794ff',73:'07202b',74:'0e4a5e',75:'22d3ee',76:'8cf3ff',77:'3b2a05',78:'7a5a0c',79:'fbbf24',80:'ffe08a',81:'10143a',82:'1f2a6b',83:'ff8a3d',84:'ffc27a',85:'1a1a2e',86:'2b2f55'}
PAL = [tuple(int(_c.get(i,'ff00ff')[k:k+2],16) for k in (0,2,4)) for i in range(96)]
T = 255  # transparent

def png_indexed(rows, w, h, pal=PAL, bits=4, trns=None):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        r = rows[y]
        if bits == 4:
            for x in range(0, w, 2):
                a = r[x]; b = r[x+1] if x+1 < w else 0
                raw.append((a << 4) | b)
        else:
            raw.extend(r)
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, bits, 3, 0, 0, 0))
    out += chunk(b'PLTE', b''.join(bytes(c) for c in pal))
    if trns: out += chunk(b'tRNS', bytes(trns))
    out += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    out += chunk(b'IEND', b'')
    return out

def png_rgb(rows, w, h):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            raw.extend(rows[y][x])
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    out += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    out += chunk(b'IEND', b'')
    return out

class Img:
    def __init__(s, w, h, fill=T):
        s.w, s.h = w, h
        s.p = [[fill]*w for _ in range(h)]
    def set(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h and c != T:
            s.p[y][x] = c
    def get(s, x, y):
        if 0 <= x < s.w and 0 <= y < s.h: return s.p[y][x]
        return T
    def rect(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.set(x+i, y+j, c)
    def paste(s, o, ox, oy):
        for j in range(o.h):
            for i in range(o.w):
                c = o.p[j][i]
                if c != T: s.set(ox+i, oy+j, c)
    def crop(s, x0, w):
        n = Img(w, s.h)
        for j in range(s.h):
            n.p[j] = s.p[j][x0:x0+w]
        return n

def from_ascii(rows, leg):
    h = len(rows); w = max(len(r) for r in rows)
    im = Img(w, h)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in leg: im.set(i, j, leg[ch])
    return im

def hsh(*a):
    v = 2166136261
    for x in a:
        v = ((v ^ (x & 0xffffffff)) * 16777619) & 0xffffffff
        v ^= v >> 13
    return v & 0xffff
