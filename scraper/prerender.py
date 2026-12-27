#!/usr/bin/env python3
"""Статические страницы c/<slug>/index.html: HTTP 200, свои title/description/canonical и список товаров для роботов.
Запуск после build.py: python3 scraper/prerender.py"""
import json, html, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base = open(f'{R}/index.html', encoding='utf8').read()
e = html.escape
def page(path, title, desc, h1, body=''):
    s = base
    s = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', s, count=1)
    s = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{e(desc, True)}">', s, count=1)
    s = s.replace('</head>', f'<link rel="canonical" href="https://catalog.abisto.by{path}">\n<meta property="og:title" content="{e(title, True)}"><meta property="og:type" content="website"></head>', count=1)
    s = s.replace('<main class="wrap" id="app"><div class="skel"></div></main>', f'<main class="wrap" id="app"><h1>{e(h1)}</h1><noscript>{body}</noscript><div class="skel"></div></main>', count=1)
    d = f'{R}{path}'; os.makedirs(d, exist_ok=True)
    open(f'{d}/index.html', 'w', encoding='utf8').write(s)
idx = json.load(open(f'{R}/data/index.json', encoding='utf8'))
n = 0
for c in idx['cats']:
    try: items = json.load(open(f'{R}/data/c/{c["slug"]}.json', encoding='utf8'))[:30]
    except Exception: items = []
    lis = ''.join(f'<li><a href="/p/{c["slug"]}/{e(str(p["id"]))}">{e(p["name"])}</a>{" — " + str(p["price"]) + " р." if p.get("price") is not None else ""}</li>' for p in items)
    pm = f', от {c["pmin"]} р.' if c.get('pmin') else ''
    page(f'/c/{c["slug"]}/', f'{c["name"]} — цены и характеристики | Абисто каталог',
         f'{c["name"]}: {c["count"]} товаров{pm}. Характеристики, фото, сравнение цен.', c['name'], f'<ul>{lis}</ul>')
    n += 1
page('/cart/', 'Корзина — Абисто каталог', 'Заявка на заказ товаров из каталога.', 'Корзина')
page('/compare/', 'Сравнение товаров — Абисто каталог', 'Сравнение характеристик товаров.', 'Сравнение')
page('/favorites/', 'Избранное — Абисто каталог', 'Избранные товары.', 'Избранное')
print('prerendered', n, 'categories')
