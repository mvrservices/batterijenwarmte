#!/usr/bin/env python3
"""Maakt een ingesproken YouTube-video van een plan (JSON).

Gebruik:  python3 video/maak_video.py video/plannen/<slug>.json  <uitmap>

Levert in <uitmap>:  video.mp4, thumbnail.png, hoofdstukken.txt
Nodig: ffmpeg, playwright (chromium), piper-tts. De stem wordt zo nodig
van huggingface.co gedownload naar ~/.cache/piper.

Opbouw van een plan: zie video/VIDEO-GIDS.md.
"""
import json, os, re, subprocess, sys, tempfile, threading, functools, http.server, urllib.request, html
from pathlib import Path

W, H, FPS = 1280, 720, 30
PAD = 0.6
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
REPO = Path(__file__).resolve().parent.parent
SITE = REPO / 'batterijenwarmte'
STEM = 'nl_NL-alex-medium'
STEM_URL = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/nl/nl_NL/alex/medium/'


def sh(*a):
    subprocess.run(a, check=True)


def duur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ---------- stem ----------
def stemmodel():
    d = Path.home() / '.cache' / 'piper'
    d.mkdir(parents=True, exist_ok=True)
    m = d / f'{STEM}.onnx'
    for ext in ('.onnx', '.onnx.json'):
        f = d / f'{STEM}{ext}'
        if not f.exists():
            urllib.request.urlretrieve(STEM_URL + f'{STEM}{ext}', f)
    return m


def spreek(tekst, wav, model):
    p = subprocess.run([sys.executable, '-m', 'piper', '-m', str(model), '-f', str(wav),
                        '--sentence-silence', '0.4', '--length-scale', '1.08'],
                       input=tekst.encode(), capture_output=True)
    if p.returncode:
        raise SystemExit(p.stderr.decode()[-500:])


# ---------- vaste beelden ----------
def svg(naam, w='100%', h='100%'):
    return (SITE / naam).read_text().replace('<svg ', f'<svg width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" ', 1)


def thumb_html(t):
    e = html.escape
    return f'''<html><body style="margin:0"><div style="width:1280px;height:720px;position:relative;overflow:hidden;font-family:Inter,'Segoe UI',Roboto,Arial,sans-serif;background:linear-gradient(135deg,#0b3324,#145a3c 60%,#1f6f4a)">
<div style="position:absolute;right:-70px;top:90px;width:560px;height:560px">{svg('hero.svg')}</div>
<div id="tk" style="position:absolute;left:70px;top:80px;color:#fff;width:660px;z-index:2">
<div style="display:inline-block;background:#f2a516;color:#0b3324;font-weight:800;font-size:34px;padding:8px 20px;border-radius:10px">{e(t.get('label',''))}</div>
<div style="font-size:{t.get('grootte',150)}px;font-weight:900;line-height:1;margin-top:40px;letter-spacing:-.03em;text-shadow:0 6px 24px rgba(0,0,0,.35)">{e(t.get('groot',''))}<br><span style="color:#ffd166">{e(t.get('accent',''))}</span></div>
<div style="font-size:38px;font-weight:700;margin-top:34px;color:rgba(255,255,255,.9)">{e(t.get('onder',''))}</div></div>
<div style="position:absolute;left:70px;bottom:46px;display:flex;align-items:center;gap:14px;color:#fff;font-weight:800;font-size:28px"><div style="width:52px;height:52px">{svg('logo-icoon.svg')}</div>batterijenwarmte.online</div>
</div></body></html>'''


def eind_html(t):
    e = html.escape
    return f'''<html><body style="margin:0"><div style="width:1280px;height:720px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:Inter,'Segoe UI',Roboto,Arial,sans-serif;background:linear-gradient(135deg,#0b3324,#145a3c 60%,#1f6f4a);color:#fff;text-align:center">
<div style="width:120px;height:120px">{svg('logo-icoon.svg')}</div>
<div style="font-size:64px;font-weight:900;margin-top:36px;letter-spacing:-.02em">{e(t.get('kop','Reken het zelf uit'))}</div>
<div style="font-size:34px;font-weight:700;margin-top:22px;color:#ffd166">{e(t.get('url','batterijenwarmte.online'))}</div>
<div style="font-size:24px;margin-top:24px;color:rgba(255,255,255,.8)">{e(t.get('onder','Gratis · met je eigen cijfers · link in de beschrijving'))}</div>
</div></body></html>'''


CSS = """*{transition:none!important;animation:none!important;scroll-behavior:auto!important}
html{scroll-behavior:auto!important}
.hl{box-shadow:0 0 0 4px #f2a516,0 0 26px rgba(242,165,22,.55)!important;border-radius:10px;position:relative;z-index:2}"""
SETUP = """(css)=>{let s=document.createElement('style');s.textContent=css;document.head.appendChild(s);
document.querySelectorAll('.reveal').forEach(e=>e.classList.add('zichtbaar','in-beeld'));
document.querySelectorAll('script[src*=goatcounter],script[data-goatcounter]').forEach(e=>e.remove());
window.EL=(sel)=>{if(sel.startsWith('tekst:')){let t=sel.slice(6);return [...document.querySelectorAll('h1,h2,h3,table,p,li')].find(e=>e.textContent.includes(t));}return document.querySelector(sel);};
window.Y=(sel,frac)=>{let e=EL(sel);if(!e)return null;let r=e.getBoundingClientRect();return Math.max(0,r.top+scrollY-innerHeight*frac);};}"""


class Pagina:
    def __init__(self, browser, base, pad):
        self.pad = pad
        self.pg = browser.new_page(viewport={'width': W, 'height': H})
        self.pg.goto(base + pad)
        self.pg.wait_for_timeout(1200)
        self.pg.evaluate(SETUP, CSS)
        self.pg.wait_for_timeout(200)
        self.y = 0.0
        self.hl_now = None
        self.vals = {}

    def y_of(self, sel, frac):
        y = self.pg.evaluate("([s,f])=>Y(s,f)", [sel, frac])
        if y is None:
            raise SystemExit(f'Element niet gevonden op {self.pad}: {sel}')
        return y

    def zet(self, y, hls, vals):
        for n, v in vals.items():
            if self.vals.get(n) != v:
                self.pg.evaluate("""([n,v])=>{let e=document.querySelector('[name="'+n+'"]')||document.getElementById(n);
                  if(e){e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));}}""", [n, v])
                self.vals[n] = v
        self.pg.evaluate("(y)=>window.scrollTo(0,y)", y)
        key = tuple(hls)
        if key != self.hl_now:
            self.pg.evaluate("""(ss)=>{document.querySelectorAll('.hl').forEach(e=>e.classList.remove('hl'));
              for(const s of ss){let e=EL(s);if(!e)continue;if(e.tagName==='INPUT'||e.tagName==='SELECT')e=e.parentElement;e.classList.add('hl');}}""", list(key))
            self.hl_now = key


def stil(png, uit, d, fade_in=False, fade_out=False):
    vf = f'format=yuv420p,loop=-1:1,trim=duration={d:.3f}'
    if fade_in:
        vf += ',fade=t=in:st=0:d=0.5'
    if fade_out:
        vf += f',fade=t=out:st={max(0, d - 0.6):.3f}:d=0.6'
    tmp = str(uit) + '.tmp.mp4'
    sh('ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(png), '-vf', vf, *ENC, tmp)
    os.replace(tmp, uit)


def film_pagina(p, uit, d, b):
    """b: {pagina, naar, hoogte, markeer, markeer_vanaf, waarden, waarden_vanaf}"""
    y0 = p.y
    y1 = p.y_of(b['naar'], b.get('hoogte', 0.3)) if b.get('naar') else (0.0 if b.get('boven') else y0)
    glide = 1.4 if abs(y1 - y0) > 4 else 0.0
    hl = b.get('markeer', [])
    hl_from = b.get('markeer_vanaf', glide)
    vals = b.get('waarden', {})
    val_from = b.get('waarden_vanaf', 0.0)
    tmp = str(uit) + '.tmp.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-', *ENC, tmp], stdin=subprocess.PIPE)
    last_key = last = None
    for i in range(int(round(d * FPS))):
        t = i / FPS
        y = y0 + (y1 - y0) * ease(t / glide) if glide else y1
        h = hl if t >= hl_from else []
        v = vals if t >= val_from else {}
        key = (round(y), tuple(h), tuple(sorted(v.items())))
        if key != last_key:
            p.zet(y, h, v)
            last = p.pg.screenshot(type='jpeg', quality=92)
            last_key = key
        ff.stdin.write(last)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit('ffmpeg fout')
    os.replace(tmp, uit)
    p.y = y1


def main(plan_pad, uitmap):
    plan = json.loads(Path(plan_pad).read_text())
    uit = Path(uitmap)
    (uit / 'delen').mkdir(parents=True, exist_ok=True)
    werk = Path(tempfile.mkdtemp())

    # site bouwen en lokaal serveren
    sh(sys.executable, str(REPO / 'bouw' / 'build.py'), str(SITE / 'pages'), str(werk / 'site'))
    class Stil(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Stil, directory=str(werk / 'site'))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}/'

    # stem
    model = stemmodel()
    scenes = plan['scenes']
    for i, s in enumerate(scenes):
        spreek(s['tekst'], uit / 'delen' / f'{i:02d}.wav', model)
    duren = [duur(uit / 'delen' / f'{i:02d}.wav') + PAD for i in range(len(scenes))]
    duren[-1] += 1.5

    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        vast = b.new_page(viewport={'width': W, 'height': H})
        vast.set_content(thumb_html(plan['thumbnail'])); vast.wait_for_timeout(400)
        vast.evaluate("""()=>{const g=document.querySelector('#tk>div:nth-child(2)');let f=parseFloat(getComputedStyle(g).fontSize);
          const past=()=>g.scrollWidth<=660&&document.getElementById('tk').getBoundingClientRect().bottom<=620;
          while(!past()&&f>48){f-=4;g.style.fontSize=f+'px';}}""")
        vast.screenshot(path=str(uit / 'thumbnail.png'))
        vast.set_content(eind_html(plan.get('eind', {}))); vast.wait_for_timeout(400)
        vast.screenshot(path=str(werk / 'eind.png'))
        paginas = {}
        for i, (s, d) in enumerate(zip(scenes, duren)):
            f = uit / 'delen' / f'{i:02d}.mp4'
            beeld = s['beeld']
            if beeld == 'thumbnail':
                stil(uit / 'thumbnail.png', f, d, fade_in=(i == 0))
            elif beeld == 'eind':
                stil(werk / 'eind.png', f, d, fade_in=(i == 0 or scenes[i - 1]['beeld'] != 'eind'), fade_out=(i == len(scenes) - 1))
            else:
                pad = beeld['pagina']
                if pad not in paginas or beeld.get('opnieuw'):
                    paginas[pad] = Pagina(b, base, pad)
                film_pagina(paginas[pad], f, d, beeld)
        b.close()
    srv.shutdown()

    # samenvoegen
    lijst = werk / 'lijst.txt'
    lijst.write_text(''.join(f"file '{uit / 'delen' / f'{i:02d}.mp4'}'\n" for i in range(len(scenes))))
    sh('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lijst), '-c', 'copy', str(werk / 'beeld.mp4'))
    inp, flt = [], ''
    for i, d in enumerate(duren):
        inp += ['-i', str(uit / 'delen' / f'{i:02d}.wav')]
        flt += f'[{i}:a]aresample=48000,apad,atrim=0:{duur(uit / "delen" / f"{i:02d}.mp4"):.3f}[a{i}];'
    flt += ''.join(f'[a{i}]' for i in range(len(duren))) + f'concat=n={len(duren)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[out]'
    sh('ffmpeg', '-y', '-loglevel', 'error', *inp, '-filter_complex', flt, '-map', '[out]', '-c:a', 'aac', '-b:a', '160k', str(werk / 'stem.m4a'))
    sh('ffmpeg', '-y', '-loglevel', 'error', '-i', str(werk / 'beeld.mp4'), '-i', str(werk / 'stem.m4a'), '-map', '0:v', '-map', '1:a', '-c', 'copy', '-shortest', str(uit / 'video.mp4'))

    # hoofdstukken
    t, regels = 0.0, []
    for i, s in enumerate(scenes):
        if s.get('hoofdstuk'):
            regels.append('%d:%02d %s' % (int(t) // 60, int(t) % 60, s['hoofdstuk']))
        t += duur(uit / 'delen' / f'{i:02d}.mp4')
    (uit / 'hoofdstukken.txt').write_text('\n'.join(regels) + '\n')
    print(f"Klaar: {uit / 'video.mp4'} ({duur(uit / 'video.mp4'):.1f} s)")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
