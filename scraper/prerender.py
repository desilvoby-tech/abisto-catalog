#!/usr/bin/env python3
"""Готовые страницы для поисковиков (HTTP 200): главная, разделы /c/, группы /g/, советы /articles/, а также sitemap.xml и 404.html.
Запуск после build.py: python3 scraper/prerender.py (повторный запуск безопасен; нужен node — читает советы из js/app.js).
Шаблон — index.html: меняйте шапку и подвал в нём, содержимое <main> скрипт пишет сам, а js/app.js заменяет его живой страницей.
Страницы товаров /p/<раздел>/<id>/ делаются для разделов из products.CATS (тексты — scraper/products.py); у остальных товаров
своих страниц нет, сервер отдаёт 404. В sitemap.xml только адреса, которые отвечают 200; lastmod меняется, только если изменилась страница."""
import collections, datetime, html, json, os, re, shutil, subprocess, sys
sys.dont_write_bytecode = True
import products
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://catalog.abisto.by'
e = lambda s: html.escape(str(s), True)
rd = lambda p: open(f'{R}/{p}', encoding='utf8').read()
money = lambda v: f'{v:.2f}'.replace('.', ',') + ' р.'
def plural(n, a='товар товара товаров'):
    a = a.split()
    return f'{n} ' + a[0 if n % 10 == 1 and n % 100 != 11 else 1 if 2 <= n % 10 <= 4 and not 10 <= n % 100 < 20 else 2]

base = rd('index.html')
base = re.sub(r'<main class="wrap" id="app">.*?</main>', '<main class="wrap" id="app"><div class="skel"></div></main>', base, count=1, flags=re.S)
base = re.sub(r'\s*<!--seo-->.*?<!--/seo-->', '', base, flags=re.S)
base = re.sub(r'<title>.*?</title>', '<title>Абисто каталог — цены и характеристики</title>', base, count=1)
assert base.count('<div class="skel"></div></main>') == 1 and '</head>' in base
with open(f'{R}/404.html', 'w', encoding='utf8') as f: f.write(base)
urls = []

today = datetime.date.today().isoformat()
try: was = dict(re.findall(r'<loc>' + re.escape(SITE) + r'(.*?)</loc><lastmod>(.*?)</lastmod>', rd('sitemap.xml')))
except FileNotFoundError: was = {}
mod = {}

def page(path, title, desc, body, crumbs=(), index=True, extra='', lds=(), og='website'):
    s = re.sub(r'<title>.*?</title>', lambda _: f'<title>{e(title)}</title>', base, count=1)
    s = re.sub(r'<meta name="description" content=".*?">', lambda _: f'<meta name="description" content="{e(desc)}">', s, count=1)
    ld = ''
    if crumbs:
        ld = '<script type="application/ld+json" data-ld="1">' + json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(crumbs, 1)]}, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    ld += ''.join('<script type="application/ld+json" data-ld="1">' + json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>' for x in lds)
    seo = (f'\n<!--seo--><link rel="canonical" href="{SITE}{path}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
           f'<meta property="og:url" content="{SITE}{path}"><meta property="og:type" content="{og}">' + extra + ('' if index else '<meta name="robots" content="noindex,follow">') + ld + '<!--/seo-->')
    s = s.replace('</head>', seo + '\n</head>', 1)
    nav = '<div class="crumbs">' + ' / '.join(f'<a href="{u}">{e(n)}</a>' for n, u in crumbs[:-1]) + f' / {e(crumbs[-1][0])}</div>' if crumbs else ''
    s = s.replace('<div class="skel"></div></main>', nav + body + '</main>', 1)
    os.makedirs(R + path, exist_ok=True)
    fn = f'{R}{path}index.html'
    old = open(fn, encoding='utf8').read() if os.path.exists(fn) else None
    if old != s:
        with open(fn, 'w', encoding='utf8') as f: f.write(s)
    if index: urls.append(path); mod[path] = today if old != s or path not in was else was[path]

idx = json.loads(rd('data/index.json'))
cats, day = idx['cats'], idx['updated']
arts = json.loads(subprocess.run(['node', '-e', r'''const s=require("fs").readFileSync(process.argv[1],"utf8"),m=s.match(/const ARTICLES = (\{[\s\S]*?\n\});/);console.log(JSON.stringify(eval("("+m[1]+")")))''',
                                  f'{R}/js/app.js'], capture_output=True, text=True, check=True).stdout)
groups = collections.OrderedDict()
for c in cats: groups.setdefault(c['g'], []).append(c)
dup = {n for n, k in collections.Counter(c['name'] for c in cats).items() if k > 1}
li = lambda c: f'<li><a href="/c/{c["slug"]}/">{e(c["name"])}</a> <span class="mut">{plural(c["count"])}</span></li>'

total = sum(c['count'] for c in cats)
page('/', 'Абисто каталог — цены и характеристики', f'Каталог: {plural(total)} с ценами и характеристиками. Электроника, компьютеры, бытовая техника и товары для дома.',
     f'<h1>Абисто каталог</h1><p>{plural(total)} в {len(cats)} разделах: цены, фото и характеристики.</p>'
     + ''.join(f'<h2><a href="/g/{g}/">{e(l[0]["group"])}</a></h2><ul>{"".join(map(li, l))}</ul>' for g, l in groups.items())
     + '<h2>Советы по выбору</h2><ul>' + ''.join(f'<li><a href="/articles/{s}/">{e(a["t"])}</a></li>' for s, a in arts.items()) + '</ul>')
for g, l in groups.items():
    n, k = l[0]['group'], sum(c['count'] for c in l)
    page(f'/g/{g}/', f'{n}: каталог товаров — Абисто каталог', f'{n}: {plural(len(l), "раздел раздела разделов")}, {plural(k)} с ценами и характеристиками.',
         f'<h1>{e(n)}</h1><p>{plural(len(l), "раздел раздела разделов")}, {plural(k)}.</p><ul>{"".join(map(li, sorted(l, key=lambda c: -c["count"])))}</ul>', [('Каталог', '/'), (n, f'/g/{g}/')])
for c in cats:
    items = json.loads(rd(f'data/c/{c["slug"]}.json'))
    pr = [p['price'] for p in items if p.get('price') is not None]
    brands = [b for b in collections.Counter(p.get('brand') for p in items if p.get('brand') and p['brand'] != 'Другие').most_common(8)]
    n = c['name']
    full = f'{n} ({brands[0][0]}{", " + brands[1][0] if len(brands) > 1 else ""})' if n in dup and brands else n
    text = f'В разделе «{n}» {plural(len(items))}' + (f' ценой от {money(min(pr))} до {money(max(pr))}' if len(set(pr)) > 1 else f', цена {money(pr[0])}' if pr else '')
    text += '' if text.endswith('.') else '.'
    if len(brands) > 1: text += ' Чаще всего встречаются: ' + ', '.join(f'{b} ({k})' for b, k in brands) + '.'
    near = [x for x in groups[c['g']] if x is not c]
    i = groups[c['g']].index(c); near = (near[i:] + near[:i])[:12]
    own = c['slug'] in products.CATS
    a = lambda p: f'<a href="/p/{c["slug"]}/{p["id"]}/">{e(p["name"])}</a>' if own else e(p['name'])
    rows = ''.join(f'<li>{a(p)}{" — " + money(p["price"]) if p.get("price") is not None else ""}</li>' for p in (items if own else items[:40]))
    page(f'/c/{c["slug"]}/', f'{full}: купить, цены и характеристики — Абисто каталог',
         f'{full}: {plural(len(items))}{", цены от " + money(min(pr)) if pr else "."} Фильтры по характеристикам, сравнение моделей.',
         f'<h1>{e(n)}</h1><p>{e(text)}</p><ul>{rows}</ul>' + (f'<h2>Ещё в разделе «{e(c["group"])}»</h2><ul>{"".join(map(li, near))}</ul>' if near else ''),
         [('Каталог', '/'), (c['group'], f'/g/{c["g"]}/'), (n, f'/c/{c["slug"]}/')])
# товары
np_ = 0
for c in cats:
    if c['slug'] not in products.CATS: c.pop('p', None); continue
    c['p'] = 1                                         # js/app.js берёт текст с готовой страницы
    sec = products.Section(c['slug'], c['name'], json.loads(rd(f'data/c/{c["slug"]}.json'))); keep = set()
    for p in sec.items:
        r = sec.build(p); keep.add(str(p['id'])); np_ += 1
        x = f'<meta name="keywords" content="{e(r["kw"])}"><meta name="twitter:card" content="summary_large_image">' + (f'<meta property="og:image" content="{e(r["image"])}"><meta property="og:image:alt" content="{e(p["name"])}">' if r['image'] else '') + (f'<meta property="product:price:amount" content="{r["price"]:.2f}"><meta property="product:price:currency" content="BYN">' if r['price'] is not None else '')
        page(r['path'], r['title'], r['desc'], r['body'], [('Каталог', '/'), (c['group'], f'/g/{c["g"]}/'), (c['name'], f'/c/{c["slug"]}/'), (p['name'], r['path'])], extra=x, lds=r['ld'], og='product')
    d = f'{R}/p/{c["slug"]}'
    for x in os.listdir(d):
        if x not in keep: shutil.rmtree(f'{d}/{x}')     # товара больше нет в данных
with open(f'{R}/data/index.json', 'w', encoding='utf8') as f: json.dump(idx, f, ensure_ascii=False, separators=(',', ':'))
for s, a in arts.items():
    page(f'/articles/{s}/', f'{a["t"]} — Абисто каталог', a['d'], f'<div class="art"><h1>{e(a["t"])}</h1><ul>{"".join(f"<li>{e(x)}</li>" for x in a["b"])}</ul><p><a class="btn" href="/c/{a["cat"]}/">Смотреть товары</a></p></div>',
         [('Каталог', '/'), (a['t'], f'/articles/{s}/')])
page('/cart/', 'Корзина — Абисто каталог', 'Заявка на заказ товаров из каталога.', '<h1>Корзина</h1>', index=False)
page('/compare/', 'Сравнение товаров — Абисто каталог', 'Сравнение характеристик товаров.', '<h1>Сравнение</h1>', index=False)
page('/configurator/', 'Конфигуратор компьютера — Абисто каталог', 'Соберите компьютер из комплектующих каталога: процессор, плата, память, видеокарта, SSD, блок питания, корпус. Итоговая цена и заявка.', '<h1>Конфигуратор компьютера</h1><p>Выберите комплектующие из каталога и посмотрите итоговую цену сборки.</p>', [('Каталог', '/'), ('Конфигуратор компьютера', '/configurator/')])
page('/info/', 'Как заказать — Абисто каталог', 'Как оформить заявку на товар из каталога, оплата, доставка и контакты.', '<h1>Как заказать</h1><p>Добавьте товары в корзину, укажите имя и телефон и отправьте заявку в Telegram. Продавец подтвердит наличие, цену, оплату и доставку.</p>', [('Каталог', '/'), ('Как заказать', '/info/')])
page('/favorites/', 'Избранное — Абисто каталог', 'Избранные товары.', '<h1>Избранное</h1>', index=False)

live = {c['slug'] for c in cats}                       # разделы, которых больше нет в данных
for d in os.listdir(f'{R}/c'):
    if d not in live and os.path.isfile(f'{R}/c/{d}/index.html'): shutil.rmtree(f'{R}/c/{d}'); print('удалён раздел', d)
with open(f'{R}/sitemap.xml', 'w', encoding='utf8') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{mod[u]}</lastmod></url>\n' for u in urls) + '</urlset>\n')
print('страниц:', len(urls), 'разделов:', len(cats), 'групп:', len(groups), 'товаров:', np_, 'советов:', len(arts))
