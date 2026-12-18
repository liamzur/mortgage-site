#!/usr/bin/env python3
"""סרטוני יוטיוב באתר: מקור אחד לכל הסרטונים.

מוסיפים סרטון לרשימה VIDEOS ומריצים:  python3 tools/videos.py
הסקריפט:
  1. בונה מחדש את /sirtonim.html: הסרטונים מקובצים לפי סדרה (series), החדש ראשון.
     כשיש 2 סדרות ומעלה מופיעים כפתורי סינון. סרטון רגיל (format 'long') מוצג רחב 16:9,
     Shorts / רילס (format 'short') מוצגים לאורך 9:16.
  2. מטמיע סרטון במאמר שלו (אם יש article + after), פעם אחת, בין סימוני LZ-VIDEO.
  3. מוסיף למאמר VideoObject (schema) כדי שגוגל יציג את הסרטון בתוצאות.
אחר כך להריץ  python3 tools/sync_nav.py  (עמוד חדש מקבל את התפריט האחיד).
כל מספר בכיתוב חייב מקור או חישוב שאפשר לשחזר.

שדות לכל סרטון:
  id       מזהה היוטיוב (מה שאחרי watch?v= או shorts/)
  format   'short' (אנכי) או 'long' (רגיל, רוחבי)
  series   שם הסדרה שתחתיה הסרטון יופיע בעמוד, למשל 'משכנתא במספרים', 'משכנתא בהדמיה'
  title, date (ISO), caption (ההסבר מתחת לסרטון, עם המספרים)
  article, article_title, after   (לא חובה) המאמר שבו הסרטון יוטמע, ומחרוזת שלפניה הוא ייכנס
  also     (לא חובה) עמודים נוספים: רשימה של (עמוד, מחרוזת שלפניה הסרטון ייכנס). סרטון אחד לכל עמוד
"""
import html, json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# סדר הסדרות בעמוד. סדרה שלא ברשימה תופיע בסוף.
SERIES_ORDER = ['משכנתא בפשטות', 'משכנתא במספרים', 'משכנתא בהדמיה']

VIDEOS = [
    {
        'id': 'cwMiySXJvuw',
        'format': 'short',
        'series': 'משכנתא בפשטות',
        'title': 'מה זה ריבית פריים? הסבר פשוט',
        'date': '2026-12-17T17:02:27+00:00',
        'caption': 'למה הפריים הוא מסלול גמיש, ומה קורה להחזר כשבנק ישראל מוריד או מעלה את הריבית. '
                   'העמלה של 0.1% שמוזכרת בסרטון נגבית כשפורעים בלי להודיע לבנק מראש, ואפשר להימנע ממנה.',
        'article': 'blog/mashkanta-maslul-zol.html',
        'article_title': 'המסלול הזול ביותר במשכנתא',
        'after': '<h3>ריבית קבועה לא צמודה (קל"צ)</h3>',
        'also': [('blog/tipim-hokhmat-mashkanta.html', '<h2 id="sec-5">')],
    },
    {
        'id': 'Xk-SxTLqE9s',
        'format': 'short',
        'series': 'משכנתא בפשטות',
        'title': 'משכנתא למתחילים, פרק 1: שלושה מונחים שחייבים להכיר',
        'date': '2026-12-15T17:02:39+00:00',
        'caption': 'פריים: ריבית שמשתנה לפי החלטת בנק ישראל. קל"צ (קבועה לא צמודה): הריבית וההחזר קבועים. '
                   'ק"צ (קבועה צמודה): הריבית קבועה, אבל המדד משפיע על קרן ההלוואה.',
        'article': 'blog/maslulei-mashkanta.html',
        'article_title': 'מסלולי המשכנתא',
        'after': '<h3>פריים</h3>',
        'also': [('blog/mashkanta-zugot-tzeirim.html', '<h2 id="sec-7">'), ('glossary.html', '<!-- CTA -->'),
                 ('faq.html', '<h2 class="faq-group" id="faq-michzur">')],
    },
    {
        'id': 'muh32tb3V0w',
        'format': 'short',
        'series': 'משכנתא בפשטות',
        'title': 'הסוד שהבנקאים לא מגלים לכם על המשכנתא',
        'date': '2026-12-13T17:03:05+00:00',
        'caption': 'עבדתי בבנק לפני שהפכתי ליועץ משכנתאות עצמאי. הטיפ הכי גדול שלי לפגישה בבנק: לא להסתפק בהצעה הראשונה.',
        'article': 'blog/mashkanta-ribit-klali.html',
        'article_title': 'למה כל לקוח מקבל ריבית אחרת',
        'after': '<div class="series-nav">',
        'also': [('blog/yoetz-mashkanta.html', '<h2 id="sec-4">'), ('blog/mashkanta-ishur-ekroni.html', '<h2 id="sec-tokef">'),
                 ('checklist-pgisha-babank.html', '<section class="ck-group ui-card" aria-labelledby="h-ask">')],
    },
    {
        'id': 'CBp6yBW1bkE',
        'format': 'short',
        'series': 'משכנתא במספרים',
        'title': 'חצי אחוז בריבית = 86 אלף ₪ במשכנתא',
        'date': '2026-12-09T10:50:08+00:00',
        'caption': 'משכנתא של מיליון ₪ ל-25 שנה: ב-4.5% ההחזר הוא 5,558 ₪ בחודש, ב-5% הוא 5,846 ₪. '
                   'ההפרש לאורך כל התקופה: כ-86 אלף ₪ (חישוב לפי לוח שפיצר).',
        'article': 'blog/mashkanta-ribit-keren.html',
        'article_title': 'ריבית וקרן: לאן הולך הכסף',
        'after': '<h2>למה זה חשוב לכם?</h2>',
        'also': [('blog/mashkanta-hashvaat-bankayim.html', '<h2 id="sec-3">'), ('blog/mashkanta-michzur-2026.html', '<h2 id="sec-4">'),
                 ('blog/mashkanta-michzur-matima.html', '<h3>2. ההכנסה שלך השתנתה')],
    },
    {
        'id': 'OClKAx2uaXA',
        'format': 'short',
        'series': 'משכנתא במספרים',
        'title': 'משכנתא ל-25 או ל-30 שנה? ההבדל שעולה כמעט 180 אלף ₪',
        'date': '2026-12-09T10:48:28+00:00',
        'caption': 'מיליון ₪, ריבית 5% קבועה: ב-30 שנה ההחזר 5,368 ₪ וב-25 שנה 5,846 ₪. '
                   '478 ₪ פחות בחודש, אבל כמעט 179 אלף ₪ יותר ריבית (חישוב לפי לוח שפיצר).',
        'article': 'blog/mashkanta-kitzur-shanim.html',
        'article_title': 'איך לקצר שנים מהמשכנתא',
        'after': '<h2 id="sec-3">',
        'also': [('blog/kama-mashkanta-efshar-lekabel.html', '<h2 id="sec-5">'), ('calculator.html', '<!-- FOOTER -->'),
                 ('blog/mashkanta-michzur-bazmano.html', '<h2 id="sec-3">')],
    },
]

# הרשתות. האייקונים (SVG) של פייסבוק, אינסטגרם וטיקטוק נלקחים מהפוטר של האתר.
SOCIAL = [
    {'key': 'youtube', 'name': 'יוטיוב', 'handle': '@liamzur', 'verb': 'להירשם לערוץ',
     'url': 'https://www.youtube.com/@liamzur?sub_confirmation=1'},
    {'key': 'instagram', 'name': 'אינסטגרם', 'handle': '@liamzur.mortgage', 'verb': 'לעקוב',
     'url': 'https://www.instagram.com/liamzur.mortgage'},
    {'key': 'tiktok', 'name': 'טיקטוק', 'handle': '@liam.zur', 'verb': 'לעקוב',
     'url': 'https://www.tiktok.com/@liam.zur'},
    {'key': 'facebook', 'name': 'פייסבוק', 'handle': 'ליאם צור', 'verb': 'לעקוב',
     'url': 'https://www.facebook.com/share/1GigYEYUtH/'},
]


def esc(s):
    return html.escape(s, quote=True)


def watch_url(v):
    return f"https://www.youtube.com/{'shorts/' + v['id'] if v['format'] == 'short' else 'watch?v=' + v['id']}"


def figure(v, link_more=True):
    vid, t = v['id'], esc(v['title'])
    src = f"https://www.youtube-nocookie.com/embed/{vid}?autoplay=1&playsinline=1&rel=0"
    play = ("var f=document.createElement('iframe');"
            f"f.src='{src}';"
            "f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';"
            "f.allowFullscreen=true;f.title=this.getAttribute('aria-label');this.replaceWith(f)")
    more = ' <a href="/sirtonim.html">לכל הסרטונים ←</a>' if link_more else ''
    wide = ' lz-video--wide' if v['format'] == 'long' else ''
    return (f'<figure class="lz-video{wide}">'
            f'<div class="lz-video-frame"><button type="button" aria-label="נגן: {t}" onclick="{esc(play)}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="{t}" width="480" height="360" loading="lazy" decoding="async">'
            f'</button></div>'
            f'<figcaption><strong>{t}</strong>{esc(v["caption"])}{more}</figcaption></figure>')


def video_object(v):
    return {
        '@type': 'VideoObject',
        'name': v['title'],
        'description': v['caption'],
        'thumbnailUrl': f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg",
        'uploadDate': v['date'],
        'contentUrl': watch_url(v),
        'embedUrl': f"https://www.youtube-nocookie.com/embed/{v['id']}",
        'publisher': {'@type': 'Organization', 'name': 'ליאם צור - ייעוץ משכנתאות', 'url': 'https://liamzur.co.il/'},
    }


def embed_in_articles():
    places = [(v, page, after) for v in VIDEOS
              for page, after in ([(v['article'], v['after'])] if v.get('article') else []) + v.get('also', [])]
    for v, page, after in places:
        p = ROOT / page
        h = p.read_text(encoding='utf-8')
        tag = f"LZ-VIDEO:{v['id']}"
        block = f'<!-- {tag} -->\n  {figure(v)}\n  <!-- /{tag} -->\n  '
        if tag in h:
            h = re.sub(rf'<!-- {tag} -->[\s\S]*?<!-- /{tag} -->\n  ', lambda m: block, h, count=1)
        else:
            assert h.count(after) == 1, f"anchor not unique in {p.name}"
            h = h.replace(after, block + after, 1)
        ld = f'<script type="application/ld+json" id="ld-{v["id"]}">' + json.dumps(
            {'@context': 'https://schema.org', **video_object(v)}, ensure_ascii=False) + '</script>'
        if f'id="ld-{v["id"]}"' in h:
            h = re.sub(rf'<script type="application/ld\+json" id="ld-{v["id"]}">.*?</script>', lambda m: ld, h, count=1)
        else:
            h = h.replace('</head>', ld + '\n</head>', 1)
        p.write_text(h, encoding='utf-8')
        print('  embedded', v['id'], '→', page)


def social_icons(base):
    """הסמלים בגרסה הרשמית של כל רשת, בלי שינוי צורה או צבע.
    צורת הסמל (path) של פייסבוק, אינסטגרם וטיקטוק נלקחת מהפוטר; הצבעים לפי הנחיות המותג."""
    paths = {}
    for s in SOCIAL:
        m = re.search(rf'<a href="{re.escape(s["url"].split("?")[0])}"[^>]*class="social-btn"[^>]*>\s*<svg[^>]*><path d="([^"]+)"', base)
        if m:
            paths[s['key']] = m.group(1)
    for s in SOCIAL:
        k = s['key']
        if k == 'youtube':
            # מלבן אדום מעוגל ומשולש לבן
            s['svg'] = ('<svg viewBox="0 0 28 20" aria-hidden="true"><path fill="#FF0000" d="M27.4 3.1A3.5 3.5 0 0 0 24.9.6C22.7 0 14 0 14 0S5.3 0 3.1.6A3.5 3.5 0 0 0 .6 3.1C0 5.3 0 10 0 10s0 4.7.6 6.9a3.5 3.5 0 0 0 2.5 2.5C5.3 20 14 20 14 20s8.7 0 10.9-.6a3.5 3.5 0 0 0 2.5-2.5C28 14.7 28 10 28 10s0-4.7-.6-6.9z"/>'
                        '<path fill="#FFFFFF" d="M11.2 14.3 18.5 10l-7.3-4.3z"/></svg>')
        elif k == 'instagram':
            # הסמל במעבר הצבעים הרשמי
            s['svg'] = ('<svg viewBox="0 0 24 24" aria-hidden="true"><defs><radialGradient id="lz-ig" cx="0.3" cy="1.07" r="1.3">'
                        '<stop offset="0" stop-color="#FFDD55"/><stop offset=".1" stop-color="#FFDD55"/><stop offset=".5" stop-color="#FF543E"/><stop offset="1" stop-color="#C837AB"/></radialGradient></defs>'
                        f'<path fill="url(#lz-ig)" d="{paths[k]}"/></svg>')
        elif k == 'tiktok':
            # הסמל הרשמי: תכלת ואדום מאחור, והסמל עצמו בצבע הטקסט (שחור בבהיר, לבן בכהה)
            d = paths[k]
            s['svg'] = ('<svg viewBox="0 0 24 24" aria-hidden="true">'
                        f'<path fill="#25F4EE" transform="translate(-.7 -.7)" d="{d}"/>'
                        f'<path fill="#FE2C55" transform="translate(.7 .7)" d="{d}"/>'
                        f'<path fill="currentColor" d="{d}"/></svg>')
        elif k == 'facebook':
            # עיגול כחול ו-f לבן
            s['svg'] = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11.7" fill="#FFFFFF"/>'
                        f'<path fill="#0866FF" d="{paths[k]}"/></svg>')


def follow_block():
    tiles = '\n'.join(
        f'      <a class="lz-follow-tile lz-follow-{s["key"]}" href="{s["url"]}" target="_blank" rel="noopener" '
        f'aria-label="{esc(s["verb"])} ב{esc(s["name"])}: {esc(s["handle"])}">'
        f'<span class="lz-follow-icon">{s["svg"]}</span>'
        f'<span class="lz-follow-name">{esc(s["name"])}</span>'
        f'<span class="lz-follow-handle" dir="ltr">{esc(s["handle"])}</span>'
        f'<span class="lz-follow-go">{esc(s["verb"])} ←</span></a>'
        for s in SOCIAL)
    return f'''  <section class="ui-card lz-follow" id="follow">
    <div class="ui-tag">עקבו אחריי</div>
    <h2>הסרטון הבא, <span>אצלכם ראשונים</span></h2>
    <p class="lz-follow-sub">כל סרטון חדש עולה לכל הרשתות. בחרו איפה נוח לכם, לחיצה אחת ואתם בפנים.</p>
    <div class="lz-follow-grid">
{tiles}
    </div>
    <p class="lz-follow-call">שאלה על המשכנתא שלכם? <a href="tel:0523434916">שיחה ראשונה חינם · 052-343-4916</a></p>
  </section>'''


def series_sections(vids):
    order = {s: i for i, s in enumerate(SERIES_ORDER)}
    groups = {}
    for v in vids:
        groups.setdefault(v['series'], []).append(v)
    names = sorted(groups, key=lambda s: (order.get(s, 99), s))
    chips = ''
    if len(names) > 1:
        chips = ('  <div class="ui-chips lz-video-chips" role="group" aria-label="סינון לפי סדרה">'
                 '<button type="button" class="ui-chip" aria-pressed="true" data-series="all">הכל</button>'
                 + ''.join(f'<button type="button" class="ui-chip" aria-pressed="false" data-series="{esc(n)}">{esc(n)}</button>' for n in names)
                 + '</div>\n')
    out = []
    for n in names:
        items = groups[n]
        longs = [v for v in items if v['format'] == 'long']
        shorts = [v for v in items if v['format'] == 'short']
        grids = ''
        for kind, lst in (('wide', longs), ('', shorts)):
            if lst:
                cls = 'lz-video-grid lz-video-grid--wide' if kind else 'lz-video-grid'
                grids += f'    <div class="{cls}">\n' + '\n'.join(
                    f'      <div>{figure(v, link_more=False)}'
                    + (f'<p class="lz-video-more"><a href="/{v["article"]}">ההסבר המלא: {esc(v["article_title"])} ←</a></p>' if v.get('article') else '')
                    + '</div>' for v in lst) + '\n    </div>\n'
        count = f'{len(items)} סרטונים' if len(items) > 1 else 'סרטון אחד'
        out.append(f'  <section class="ui-card lz-series" data-series="{esc(n)}">\n'
                   f'    <div class="lz-series-head"><h2>{esc(n)}</h2><span class="lz-series-count">{count}</span></div>\n'
                   f'{grids}  </section>')
    script = ''
    if chips:
        script = ('<script>document.querySelectorAll(".lz-video-chips .ui-chip").forEach(function(b){b.addEventListener("click",function(){'
                  'var s=b.dataset.series;document.querySelectorAll(".lz-video-chips .ui-chip").forEach(function(x){x.setAttribute("aria-pressed",x===b)});'
                  'document.querySelectorAll(".lz-series").forEach(function(sec){sec.hidden=!(s==="all"||sec.dataset.series===s)})})});</script>')
    return chips + '\n'.join(out), script


def build_page():
    base = (ROOT / 'odot.html').read_text(encoding='utf-8')
    social_icons(base)
    head_end = base.index('</head>')
    head = base[:head_end]
    head = re.sub(r'<title>.*?</title>', '<title>סרטוני משכנתא | ליאם צור, יועץ משכנתאות</title>', head, count=1)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="סרטוני משכנתא קצרים וברורים: מה זה ריבית פריים, שלושה מונחים שחייבים להכיר, כמה עולה חצי אחוז בריבית, 25 או 30 שנה ועוד. ליאם צור, יועץ משכנתאות.">', head, count=1)
    head = head.replace('https://liamzur.co.il/odot.html', 'https://liamzur.co.il/sirtonim.html')
    head = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="סרטוני משכנתא | ליאם צור">', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="משכנתא בדקה: מספרים אמיתיים, מוסברים.">', head)
    head = re.sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="סרטוני משכנתא | ליאם צור">', head)
    head = re.sub(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="משכנתא בדקה: מספרים אמיתיים, מוסברים.">', head)
    head = re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>\s*', '', head)
    vids = sorted(VIDEOS, key=lambda v: v['date'], reverse=True)
    schema = [
        {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'סרטוני משכנתא',
         'url': 'https://liamzur.co.il/sirtonim.html',
         'mainEntity': {'@type': 'ItemList', 'itemListElement': [
             {'@type': 'ListItem', 'position': i + 1, 'item': video_object(v)} for i, v in enumerate(vids)]}},
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'דף הבית', 'item': 'https://liamzur.co.il/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'סרטונים', 'item': 'https://liamzur.co.il/sirtonim.html'}]},
    ]
    head += ''.join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n' for s in schema)

    body = base[head_end:]
    start = body.index('<div class="ui-breadcrumb">')
    end = body.index('</main>') + len('</main>')
    sections, script = series_sections(vids)
    content = f'''<div class="ui-breadcrumb"><a href="/">דף הבית</a><span>›</span>סרטונים</div>
<section class="ui-hero">
  <div class="ui-tag">סרטונים</div>
  <h1>משכנתא <span>בדקה</span></h1>
  <p class="ui-sub">סרטונים קצרים בשפה פשוטה: המונחים שצריך להכיר, וכמה עולה כל החלטה במשכנתא. מתחת לכל סרטון יש הסבר קצר.</p>
  <div class="ui-actions"><a class="ui-btn-ghost" href="#follow">לעקוב ולקבל את הסרטון הבא</a></div>
</section>
<main class="ui-main lz-videos-main">
{sections}
{follow_block()}
</main>
<style>.ui-hero .ui-actions{{margin-top:22px;}}.lz-video-more{{text-align:center;margin:10px 0 0;font-size:.85rem;}}.lz-video-more a{{color:var(--gold);font-weight:700;text-decoration:none;}}.lz-video-chips{{margin:0 0 22px;}}</style>
{script}'''
    body = body[:start] + content + body[end:]
    (ROOT / 'sirtonim.html').write_text(head + body, encoding='utf-8')
    print('  built sirtonim.html:', len(vids), 'videos in', len({v['series'] for v in vids}), 'series')


if __name__ == '__main__':
    embed_in_articles()
    build_page()
