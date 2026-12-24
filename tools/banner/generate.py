import sys, os, json, base64, math, subprocess, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pix import *
import hero2 as sprite, scene, enemies, build, hud, cards

DT = 0.1
STEP = 4
P = scene.P
G = scene.GROUND
OFFS = [80, 260, 480]                 # scroll offset of each fight
WX = [o + 258 for o in OFFS]          # enemy world x
KINDS = ['slime', 'bat', 'mush']
assert WX[-1] < P - 8
CROP_X, CROP_W = 150, 190
TR = 60
TRNS = [255]*TR + [0]
BATY = G - 12

# ---- enemy offset tables: (dx, dy, flash)  ; None => enemy gone
A_TAB = {0:(0,0,0),1:(0,0,0),2:(-4,-3,0),3:(-8,-4,0),4:(-12,0,0),5:(-12,0,0),6:(-12,0,1),7:(-9,-3,1)}
B_TAB = {0:(0,0,0),1:(-3,-2,0),2:(-6,-5,0),3:(-9,-3,0),4:(-12,-6,0),5:(-12,-6,1),6:(-2,-9,1),7:(4,-10,0),8:(2,-8,0),
         9:(-4,-6,0),10:(-12,-6,0),11:(-12,-6,1),12:(-6,-9,1)}
AMAP = {155:132, 140:126, 135:120, 125:128, 75:105}
def remap(seq):
    return [(AMAP.get(a, a), h, l, t) for (a, h, l, t) in seq]
FIGHTS = [
  dict(kind='slime', seq=remap(build.SLASH_A), tab=A_TAB, hits=[6], die=7, base=G),
  dict(kind='bat',   seq=remap(build.SLASH_B), tab=B_TAB, hits=[5,11], die=12, base=BATY),
  dict(kind='mush',  seq=remap(build.SLASH_A), tab=A_TAB, hits=[6], die=7, base=G),
]
PREFIX = 3

def fight_frames(fi, off):
    f = FIGHTS[fi]; bx = WX[fi] - off; seq = f['seq']; frames = []
    for i in range(PREFIX + len(seq)):
        s = i - PREFIX
        hero = sprite.make() if s < 0 else sprite.make(ang=seq[s][0], hilt=seq[s][1], lean=seq[s][2], trail=seq[s][3])
        under, over = [], []
        ex_on = (i < PREFIX + 1)
        kind = f['kind']; base = f['base']
        sidx = max(s, 0)
        tab = f['tab']
        alive = sidx <= f['die']
        if alive:
            dx, dy, fl = tab.get(sidx, tab[max(k for k in tab if k <= sidx)])
            if s < 0: dx, dy, fl = 0, 0, 0
            ex = bx + dx; ey = base + dy
            fr = (i//2) if kind != 'bat' else (i % 2)
            if kind == 'bat': ey += (0 if i % 2 else -1)
            def _e(im, o, kind=kind, ex=ex, ey=ey, fr=fr, fl=fl):
                enemies.shadow_e(im, ex, G)
                enemies.draw_enemy(im, kind, ex, ey, fr, flash=bool(fl))
            under.append(_e)
            if ex_on:
                def _x(im, o, ex=ex, ey=ey, kind=kind):
                    top = ey - SPR_H[kind]
                    enemies.exclaim(im, ex, max(0, top - 10))
                over.append(_x)
            if s in f['hits']:
                def _s(im, o, ex=ex, ey=ey): enemies.star(im, ex-7, ey-5, True)
                over.append(_s)
            elif s-1 in f['hits'] and alive:
                def _s2(im, o, ex=ex, ey=ey): enemies.star(im, ex-3, ey-8, False)
                over.append(_s2)
        else:
            ddx, ddy, _ = tab[f['die']]
            px = bx + ddx; py = base + ddy - 6
            t = s - f['die']
            def _p(im, o, px=px, py=py, t=t): enemies.poof(im, px, py, t)
            over.append(_p)
            if t >= 3:
                tt = t - 3
                hx, hy = 238, G - 17
                cx = px + (0 if tt < 2 else (hx - px) * (0.55 if tt == 2 else 1.0))
                cy = py - (3 + tt*3 if tt < 2 else 8) + (0 if tt < 2 else (hy - (py-8)) * (0.55 if tt == 2 else 1.0))
                if tt <= 3:
                    def _c(im, o, cx=round(cx), cy=round(cy), tt=tt): enemies.clover_item(im, cx, cy, tt)
                    over.append(_c)
                else:
                    def _sp(im, o, hx=hx, hy=hy): enemies.star(im, hx, hy, False)
                    over.append(_sp)
        frames.append(scene.frame(off, hero, 0, {'under': under, 'over': over}))
    return frames

SPR_H = {k: v[0].h for k, v in enemies.SPR.items()}

def timeline():
    tl = []; st = {'off': 0, 'walk': 0}
    def walk_to(target):
        while st['off'] < target:
            st['off'] += STEP
            tl.append(('walk', st['off'], st['walk'] % 4)); st['walk'] += 1
    for fi, o in enumerate(OFFS):
        walk_to(o)
        fr = fight_frames(fi, o)
        for i, im in enumerate(fr):
            tl.append(('pause', o, im.crop(CROP_X, CROP_W), fi+1, i == 0))
    walk_to(P)
    return tl

def pct(i, n): return f"{i/n*100:.3f}".rstrip('0').rstrip('.') + '%'

def toggle_kf(name, frames, N, T):
    fs = sorted(frames); runs = []
    for f in fs:
        if runs and runs[-1][1] == f: runs[-1][1] = f+1
        else: runs.append([f, f+1])
    parts = []
    if runs[0][0] != 0: parts.append("0%{opacity:0}")
    for a, b in runs:
        parts.append(f"{pct(a,N)}{{opacity:1}}")
        if b < N: parts.append(f"{pct(b,N)}{{opacity:0}}")
    return "@keyframes %s{%s}.%s{opacity:0;animation:%s %.2fs steps(1,end) infinite}" % (name, "".join(parts), name, name, T)

def scroll_css(tl, N, T):
    offs = [e[1] for e in tl]; runs = []; k = 0
    while k < N:
        j = k
        if k+1 < N and offs[k+1] != offs[k]:
            while j+1 < N and offs[j+1] != offs[j]: j += 1
            runs.append(('move', k, j))
        else:
            while j+1 < N and offs[j+1] == offs[j]: j += 1
            runs.append(('hold', k, j))
        k = j+1
    raw = []
    for kind, a, b in runs:
        if kind == 'move':
            raw.append((a, offs[a]-STEP, b-a+1)); raw.append((b+1, offs[b], None))
        else:
            raw.append((a, offs[a], 1)); raw.append((b+1, offs[a], None))
    out = []
    for fidx, off, steps in raw:
        if out and out[-1][0] == fidx: out[-1] = (fidx, off, steps if steps else out[-1][2])
        else: out.append((fidx, off, steps))
    kfs = []
    for fidx, off, steps in out:
        tf = f"animation-timing-function:steps({steps},end);" if steps else ""
        kfs.append(f"{pct(fidx,N)}{{transform:translateX({-off}px);{tf}}}")
    if out[-1][0] != N: kfs.append(f"100%{{transform:translateX({-offs[-1]}px)}}")
    return "@keyframes sc{" + "".join(kfs) + "}.sc{animation:sc %.2fs linear infinite}" % T

def idx_rows(im):
    return [[(TR if c == T else c) for c in r] for r in im.p]
def spng(im): return png_indexed(idx_rows(im), im.w, im.h, PAL, 8, TRNS)
def b64(b): return base64.b64encode(b).decode()
TRNS_H = [255]*60 + [0, 246, 255, 255]
def hpng(im): return png_indexed(idx_rows(im), im.w, im.h, PAL, 8, TRNS_H)

def banner(stats):
    tl = timeline(); N = len(tl); T = N*DT
    css = [scroll_css(tl, N, T)]
    for pose in range(4):
        css.append(toggle_kf(f"w{pose}", [k for k, e in enumerate(tl) if e[0]=='walk' and e[2]==pose], N, T))
    crops = [(k, e) for k, e in enumerate(tl) if e[0]=='pause']
    for n, (k, e) in enumerate(crops): css.append(toggle_kf(f"c{n}", [k], N, T))
    # idle cycle that divides the loop evenly
    ip = T / round(T/0.4)
    css.append(f"@keyframes ia{{0%{{opacity:1}}50%{{opacity:0}}}}@keyframes ib{{0%{{opacity:0}}50%{{opacity:1}}}}.ia{{animation:ia {ip:.4f}s steps(1,end) infinite}}.ib{{opacity:0;animation:ib {ip:.4f}s steps(1,end) infinite}}")
    for fi in range(3):
        k0 = next(k for k, e in enumerate(tl) if e[0]=='pause' and e[3]==fi+1)
        css.append(f"@keyframes d{fi}{{0%{{opacity:1}}{pct(k0,N)}{{opacity:0}}100%{{opacity:0}}}}.d{fi}{{animation:d{fi} {T:.2f}s steps(1,end) infinite}}")
    kills = []
    for fi in range(3):
        k0 = next(k for k, e in enumerate(tl) if e[0]=='pause' and e[3]==fi+1)
        kills.append(k0 + PREFIX + FIGHTS[fi]['die'] + 1)
    for k in range(3): css.append(toggle_kf(f"xp{k}", list(range(kills[k], N)), N, T))
    bounds = [0] + kills + [N]
    for d in range(4): css.append(toggle_kf(f"ko{d}", list(range(bounds[d], bounds[d+1])), N, T))
    css.append(toggle_kf("lvup", list(range(kills[2]+3, min(N, kills[2]+19))), N, T))
    css.append('.px{image-rendering:pixelated}@media(prefers-reduced-motion:reduce){.sc,.w1,.w2,.w3,.ia,.ib,.d0,.d1,.d2{animation:none}.w0,.ko0{animation:none;opacity:1}.xp0,.xp1,.xp2,.ko1,.ko2,.ko3,.lvup{animation:none;opacity:0}.ib{opacity:0}}')
    world = scene.build_world()
    defs = []; world_items = []
    for kind in ('slime','bat','mush'):
        for fr in (0,1):
            s = enemies.SPR[kind][fr]
            defs.append(f'<image id="{kind}{fr}" width="{s.w}" height="{s.h}" xlink:href="data:image/png;base64,{b64(spng(s))}"/>')
    sh = Img(13, 1, 27)
    defs.append(f'<image id="shd" width="13" height="1" xlink:href="data:image/png;base64,{b64(spng(sh))}"/>')
    # world-placed enemies (period copies where visible)
    def place(kind, wx, extra_cls):
        s0 = enemies.SPR[kind][0]; base = BATY if kind == 'bat' else G
        x = wx - s0.w//2; y = base - s0.h + 1
        bob = -1 if kind == 'bat' else 0
        return (f'<g class="{extra_cls}"><use xlink:href="#shd" x="{wx-6}" y="{G}"/>'
                f'<use class="ia" xlink:href="#{kind}0" x="{x}" y="{y}"/>'
                f'<use class="ib" xlink:href="#{kind}1" x="{x}" y="{y+bob if kind=="bat" else y}"/></g>')
    for fi, kind in enumerate(KINDS):
        world_items.append(place(kind, WX[fi], f'd{fi}'))
        if WX[fi] + P < scene.SW + 8:
            world_items.append(place(kind, WX[fi] + P, ''))
    wpng = []
    for pose in range(4):
        legs, dy = build.CYCLE[pose]
        sp = sprite.make(legs=legs, dy=dy)
        full = Img(sprite.CW, sprite.CH)
        for dx in range(-6, 7):
            full.set(16+dx, sprite.CH-1, 27)
            if abs(dx) < 6: full.set(16+dx, sprite.CH-2, 27)
        full.paste(sp, 0, 0)
        wpng.append(spng(full))
    seen = {}; uses = []
    for n, (k, e) in enumerate(crops):
        im = e[2]; png = png_indexed(im.p, im.w, im.h, PAL, 8)
        if png not in seen:
            seen[png] = f'k{n}'
            defs.append(f'<image id="k{n}" width="{im.w}" height="{im.h}" xlink:href="data:image/png;base64,{b64(png)}"/>')
        uses.append(f'<use class="c{n}" xlink:href="#{seen[png]}" x="{CROP_X}"/>')
    out = [f'<svg class="px" x="0" y="28" width="880" height="140" viewBox="0 0 {scene.W} {scene.H}" preserveAspectRatio="none" overflow="hidden">']
    out.append('<defs>' + ''.join(defs) + '</defs><g class="sc">')
    out.append(f'<image width="{world.w}" height="{world.h}" xlink:href="data:image/png;base64,{b64(png_indexed(world.p, world.w, world.h, PAL, 8))}"/>')
    out.extend(world_items); out.append('</g>')
    for pose in range(4):
        out.append(f'<image class="w{pose}" x="{scene.PX-16}" y="{G-(sprite.CH-1)}" width="{sprite.CW}" height="{sprite.CH}" xlink:href="data:image/png;base64,{b64(wpng[pose])}"/>')
    out.extend(uses)
    st, lv, himgs, segs, digits, lvup = hud.build(stats)
    AX, AY, BX_, BY_ = 4, 3, 350, 3
    out.append(f'<image x="{AX}" y="{AY}" width="{himgs["A"].w}" height="{himgs["A"].h}" xlink:href="data:image/png;base64,{b64(hpng(himgs["A"]))}"/>')
    out.append(f'<image x="{BX_}" y="{BY_}" width="{himgs["B"].w}" height="{himgs["B"].h}" xlink:href="data:image/png;base64,{b64(hpng(himgs["B"]))}"/>')
    sx = AX + 18
    for k, s in enumerate(segs):
        out.append(f'<image class="xp{k}" x="{sx}" y="{AY+20}" width="{s.w}" height="{s.h}" xlink:href="data:image/png;base64,{b64(spng(s))}"/>'); sx += s.w
    for d, g in enumerate(digits):
        out.append(f'<image class="ko{d}" x="{AX+31}" y="{AY+28}" width="3" height="5" xlink:href="data:image/png;base64,{b64(spng(g))}"/>')
    out.append(f'<image class="lvup" x="194" y="4" width="{lvup.w}" height="{lvup.h}" xlink:href="data:image/png;base64,{b64(hpng(lvup))}"/>')
    out.append('</svg>')
    return ''.join(out), ''.join(css), N, T, tl

LOGIN = os.environ.get('GITHUB_REPOSITORY_OWNER') or 'shresthkapoor7'
QUERY = """query($login:String!,$after:String){user(login:$login){followers{totalCount}
repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100,after:$after){totalCount pageInfo{hasNextPage endCursor}
nodes{stargazerCount primaryLanguage{name}}}
contributionsCollection{totalCommitContributions contributionCalendar{totalContributions}}}}"""

def _token():
    t = os.environ.get('STATS_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if t: return t
    try: return subprocess.check_output(['gh', 'auth', 'token'], text=True).strip()
    except Exception: return None

def fetch_stats():
    tok = _token()
    if not tok: raise RuntimeError('no GitHub token available')
    stars = 0; langs = {}; after = None; user = None
    while True:
        req = urllib.request.Request('https://api.github.com/graphql',
            data=json.dumps({'query': QUERY, 'variables': {'login': LOGIN, 'after': after}}).encode(),
            headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json', 'User-Agent': 'banner-generator'})
        data = json.load(urllib.request.urlopen(req, timeout=30))
        if 'errors' in data: raise RuntimeError(data['errors'])
        user = data['data']['user']; repos = user['repositories']
        for n in repos['nodes']:
            stars += n['stargazerCount']
            if n['primaryLanguage']: langs[n['primaryLanguage']['name']] = langs.get(n['primaryLanguage']['name'], 0) + 1
        if not repos['pageInfo']['hasNextPage']: break
        after = repos['pageInfo']['endCursor']
    return dict(total=user['contributionsCollection']['contributionCalendar']['totalContributions'],
                commits=user['contributionsCollection']['totalCommitContributions'],
                repos=user['repositories']['totalCount'],
                stars=stars, followers=user['followers']['totalCount'],
                lang=max(langs, key=langs.get) if langs else '')

def main():
    cache = os.path.join(HERE, 'stats.json')
    try:
        stats = fetch_stats()
        json.dump(stats, open(cache, 'w'), indent=2, sort_keys=True); open(cache, 'a').write('\n')
        print('fetched stats:', stats)
    except Exception as e:
        if not os.path.exists(cache): raise
        print('WARNING: could not fetch stats (%s); using cached stats.json' % e)
        stats = json.load(open(cache))
    mk, css, N, T, tl = banner(stats)
    t = open(os.path.join(HERE, 'template.svg')).read()
    out = t.replace('<!--BANNER-->', mk).replace('/*BANNER_CSS*/', css).replace('<!--CARDS-->', cards.markup())
    import xml.dom.minidom as m; m.parseString(out)          # refuse to write a broken SVG
    dest = os.path.join(HERE, '..', '..', 'assets', 'header.svg')
    open(dest, 'w').write(out)
    print('wrote assets/header.svg: %d frames, %.1fs loop, %d KB' % (N, T, len(out)//1024))

if __name__ == '__main__':
    main()
