#!/usr/bin/env python3
"""Пререндер: статический HTML для категорий (c/<slug>.html) и первых N товаров категории (p/<slug>/<id>.html).
GitHub Pages отдаёт их по адресам /c/<slug> и /p/<slug>/<id>; после загрузки js/app.js заменяет содержимое.
Запуск из корня: python3 scraper/prerender.py [N=5]   (после enrich/seo)"""
import json, glob, os, re, sys, shutil
from html import escape as e
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://catalog.abisto.by'
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
tpl = open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()
idx = json.load(open(os.path.join(ROOT, 'data/index.json'), encoding='utf8'))
cats = {c['slug']: c for c in idx['cats']}
day = idx.get('updated', '')
for d in ('c', 'p'): shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
os.makedirs(os.path.join(ROOT, 'c'))

def money(v): return (f"{v:.2f}".replace('.', ',') + ' р.') if v is not None else 'цена уточняется'
def page(title, desc, url, body, ld=(), img=None, typ='website'):
    full = e(title + ' — Абисто каталог'); d = e(desc, True)
    head = (f'<title>{full}</title>\n<link rel="canonical" href="{url}">\n<meta name="robots" content="index,follow,max-image-preview:large">\n'
            f'<meta property="og:type" content="{typ}"><meta property="og:site_name" content="Абисто каталог"><meta property="og:locale" content="ru_BY">'
            f'<meta property="og:title" content="{full}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}">'
            + (f'<meta property="og:image" content="{e(img, True)}">' if img else '')
            + ''.join(f'<script type="application/ld+json" data-ld="1">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld))
    h = re.sub(r'<title>.*?</title>', '', tpl, flags=re.S)
    h = re.sub(r'<meta name="description"[^>]*>', f'<meta name="description" content="{d}">\n{head}', h, count=1)
    return h.replace('<div class="skel"></div>', body, 1)
def crumbs(items): return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(items)]}
def key_specs(p): return [(k, v) for g in (p.get('spec') or []) for k, v in g[1] if v and len(v) <= 40][:5]

cnt_c = cnt_p = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'data/c/*.json'))):
    slug = os.path.basename(f)[:-5]; c = cats.get(slug)
    if not c: continue
    items = json.load(open(f, encoding='utf8'))
    cp = [('Каталог', '/'), (c['group'], f"/g/{c['g']}"), (c['name'], f'/c/{slug}')]
    lst = ''.join(f'<li><a href="/p/{slug}/{p["id"]}">{e(p["name"])}</a> — {money(p.get("price"))}</li>' for p in items[:48])
    pm = f', цены от {money(c["pmin"])}' if c.get('pmin') else ''
    body = (f'<div class="crumbs"><a href="/">Каталог</a> / <a href="/g/{c["g"]}">{e(c["group"])}</a> / {e(c["name"])}</div>'
            f'<h1>{e(c["name"])}</h1><p>{c["count"]} товаров{pm}. Фильтры по характеристикам, сравнение моделей.</p><ul>{lst}</ul>')
    open(os.path.join(ROOT, 'c', slug + '.html'), 'w', encoding='utf8').write(
        page(f'{c["name"]}: купить, цены и характеристики', f'{c["name"]}: {c["count"]} товаров{pm}. Фильтры по характеристикам, сравнение моделей.', f'{SITE}/c/{slug}', body, [crumbs(cp)]))
    cnt_c += 1
    os.makedirs(os.path.join(ROOT, 'p', slug), exist_ok=True)
    pick = sorted(items, key=lambda p: (not p.get('spec'), 0))[:N]  # сначала с характеристиками
    for p in pick:
        ph = p.get('photos') or ([p['thumb']] if p.get('thumb') else [])
        ks = key_specs(p)
        desc = f'{p["name"]}: цена {money(p.get("price"))}, характеристики и фото.' + (' ' + ', '.join(f'{k}: {v}' for k, v in ks) + '.' if ks else '')
        url = f'{SITE}/p/{slug}/{p["id"]}'
        spec = ''.join(f'<tr class="gh"><th colspan="2">{e(g)}</th></tr>' + ''.join(f'<tr><th>{e(a)}</th><td>{e(b)}</td></tr>' for a, b in rows) for g, rows in (p.get('spec') or []))
        body = (f'<div class="crumbs"><a href="/">Каталог</a> / <a href="/g/{c["g"]}">{e(c["group"])}</a> / <a href="/c/{slug}">{e(c["name"])}</a></div><h1>{e(p["name"])}</h1>'
                + (f'<img class="big" src="{e(ph[0], True)}" alt="{e(p["name"], True)}">' if ph else '')
                + f'<div class="price">{money(p.get("price"))}</div><div class="mut">Код: {e(str(p.get("code") or p["id"]))}{" · " + e(p["brand"]) if p.get("brand") else ""}</div>'
                + (f'<h2>Характеристики</h2><table>{spec}</table>' if spec else ''))
        ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': p['name'], 'image': ph, 'sku': str(p.get('code') or p['id']), 'url': url, 'description': desc}
        if p.get('brand'): ld['brand'] = {'@type': 'Brand', 'name': p['brand']}
        if p.get('price') is not None: ld['offers'] = {'@type': 'Offer', 'url': url, 'seller': {'@type': 'Organization', 'name': 'abi1'}, 'priceCurrency': 'BYN', 'price': p['price'], 'availability': 'https://schema.org/InStock'}
        open(os.path.join(ROOT, 'p', slug, f'{p["id"]}.html'), 'w', encoding='utf8').write(
            page(p['name'], desc, url, body, [ld, crumbs(cp + [(p['name'], f'/p/{slug}/{p["id"]}')])], ph[0] if ph else None, 'product'))
        cnt_p += 1
print('категорий', cnt_c, 'товаров', cnt_p)
