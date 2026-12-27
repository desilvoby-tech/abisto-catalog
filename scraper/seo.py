#!/usr/bin/env python3
"""Генерация sitemap (индекс + части по <=45000 URL) и robots.txt.
Запуск из корня: python3 scraper/seo.py"""
import json, glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://catalog.abisto.by'
idx = json.load(open(os.path.join(ROOT, 'data/index.json'), encoding='utf8'))
day = idx.get('updated', '')
urls = [f'{SITE}/'] + sorted({f"{SITE}/g/{c['g']}" for c in idx['cats'] if 'g' in c}) + [f"{SITE}/c/{c['slug']}" for c in idx['cats']] \
    + [f'{SITE}/articles/{a}' for a in ('kak-vybrat-noutbuk', 'kak-vybrat-router', 'kak-vybrat-monitor')]
for f in sorted(glob.glob(os.path.join(ROOT, 'data/c/*.json'))):
    slug = os.path.basename(f)[:-5]
    urls += [f"{SITE}/p/{slug}/{p['id']}" for p in json.load(open(f, encoding='utf8'))]
for old in glob.glob(os.path.join(ROOT, 'sitemap*.xml')): os.remove(old)
N = 45000; parts = [urls[i:i + N] for i in range(0, len(urls), N)]
hdr = '<?xml version="1.0" encoding="UTF-8"?>\n'
for n, part in enumerate(parts, 1):
    with open(os.path.join(ROOT, f'sitemap-{n}.xml'), 'w', encoding='utf8') as o:
        o.write(hdr + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc><lastmod>{day}</lastmod></url>\n' for u in part) + '</urlset>\n')
with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf8') as o:
    o.write(hdr + '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<sitemap><loc>{SITE}/sitemap-{n}.xml</loc><lastmod>{day}</lastmod></sitemap>\n' for n in range(1, len(parts) + 1)) + '</sitemapindex>\n')
open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /search\nDisallow: /compare\nDisallow: /favorites\nDisallow: /cart\nDisallow: /*?*b=\nDisallow: /*?*f=\nDisallow: /*?*s=\nSitemap: {SITE}/sitemap.xml\n')
print(len(urls), 'urls,', len(parts), 'parts')
