#!/usr/bin/env python3
"""
og_images.py — תמונת שיתוף (1200x630) לכל עמוד: מה שרואים בוואטסאפ ובפייסבוק כששולחים קישור.

שימוש (מתיקיית האתר):  python3 tools/og_images.py            כל העמודים שאין להם תמונה
                        python3 tools/og_images.py --all      לצייר הכול מחדש
                        python3 tools/og_images.py blog/x.html
הכותרת נלקחת מ-og:title. התמונה נשמרת ב-og/ והתגיות בעמוד מתעדכנות.
כרטיס הביקור (card.html) לא נכלל בכוונה: יש לו תצוגה משלו שליאם אישר.
דורש Google Chrome במחשב (מק).
"""
import glob, html, os, re, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SKIP = {'card.html', '404.html', 'thanks.html', 'google175a1456117b8473.html'}
FIXED = {'index.html': ('ליאם צור', 'יועץ משכנתאות. ליווי פיננסי שמלווה אתכם שנים קדימה')}
TPL = '''<!DOCTYPE html><html lang="he" dir="rtl"><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;700;900&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:#080808;color:#F5F0E8;font-family:Heebo,"Arial Hebrew",sans-serif;overflow:hidden;position:relative}
.ph{position:absolute;left:0;top:0;width:430px;height:630px;background:url("file://%(root)s/card-photo-1.jpg") center 12%%/cover}
.ph:after{content:"";position:absolute;inset:0;background:linear-gradient(to left,#080808 0,rgba(8,8,8,0) 38%%)}
.t{position:absolute;right:70px;top:0;width:690px;height:540px;display:flex;flex-direction:column;justify-content:center}
.bar{width:84px;height:6px;border-radius:3px;background:#C9A84C;margin-bottom:30px}
h1{font-weight:900;line-height:1.14;font-size:%(fs)dpx;text-wrap:balance}p{margin-top:24px;font-size:36px;line-height:1.35;color:#C9A84C;font-weight:700;text-wrap:balance}
.f{position:absolute;right:70px;bottom:46px;font-size:28px;color:#B0A89A}</style>
<div class="ph"></div><div class="t"><div class="bar"></div><h1>%(h)s</h1>%(p)s</div><div class="f">%(foot)s</div></html>'''

def name(f): return ('home' if f == 'index.html' else f.replace('/index.html', '-index').replace('.html', '').split('/')[-1]) + '.jpg'

def draw(f, title):
    if f in FIXED: h, p = FIXED[f]
    else:
        t = re.split(r'\s*\|\s*', title)[0]
        t = re.sub(r'\s+-\s+(ליאם צור|יועץ).*$', '', t)
        parts = re.split(r':\s+|\s+[—–]\s+', t, maxsplit=1)
        h, p = parts[0], parts[1] if len(parts) > 1 else ''
    fs = 84 if len(h) <= 18 else 72 if len(h) <= 30 else 60
    foot = 'liamzur.co.il' if f == 'index.html' else 'ליאם צור, יועץ משכנתאות · <span dir="ltr">liamzur.co.il</span>'
    with tempfile.TemporaryDirectory() as d:
        src, png = d + '/p.html', d + '/p.png'
        open(src, 'w', encoding='utf-8').write(TPL % dict(root=ROOT, fs=fs, h=html.escape(h, False), p=f'<p>{html.escape(p, False)}</p>' if p else '', foot=foot))
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', f'--user-data-dir={d}/u',
                        '--window-size=1200,630', '--virtual-time-budget=6000', f'--screenshot={png}', 'file://' + src], check=True, capture_output=True, timeout=60)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '82', png, '--out', 'og/' + name(f)], check=True, capture_output=True)

def main():
    args = [a for a in sys.argv[1:] if a != '--all']
    files = args or sorted(glob.glob('*.html') + glob.glob('blog/*.html') + glob.glob('ezor/*.html'))
    os.makedirs('og', exist_ok=True); n = 0
    for f in files:
        if f in SKIP: continue
        s = open(f, encoding='utf-8', newline='').read()
        m = re.search(r'<meta property="og:title" content="([^"]*)"', s)
        if not m: print('! אין og:title:', f); continue
        if args or '--all' in sys.argv or not os.path.exists('og/' + name(f)): draw(f, html.unescape(m[1])); n += 1
        url = 'https://liamzur.co.il/og/' + name(f)
        o = s
        for k, v in (('property="og:image"', url), ('name="twitter:image"', url), ('property="og:image:width"', '1200'), ('property="og:image:height"', '630')):
            s = re.sub(r'(<meta ' + k + r' content=")[^"]*', lambda x: x[1] + v, s)
        if s != o: open(f, 'w', encoding='utf-8', newline='').write(s)
    print('נוצרו', n, 'תמונות')

if __name__ == '__main__': main()
