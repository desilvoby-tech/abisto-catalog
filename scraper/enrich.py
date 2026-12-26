#!/usr/bin/env python3
"""Постобработка data/c/*.json и data/index.json после build.py:
 1. нормализация производителей (регистр, «ноутбук»/«монитор»/серии вместо бренда);
 2. фото категории (img) и slug группы (gslug) в index.json.
Запуск: python3 scraper/enrich.py   (из корня репозитория)
"""
import json, glob, re, os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')
SERIES = {  # серия -> бренд
    'ideapad': 'Lenovo', 'thinkpad': 'Lenovo', 'thinkbook': 'Lenovo', 'legion': 'Lenovo', 'loq': 'Lenovo', 'thinkvision': 'Lenovo', 'yoga': 'Lenovo',
    'zenbook': 'ASUS', 'vivobook': 'ASUS', 'expertbook': 'ASUS', 'tuf': 'ASUS', 'rog': 'ASUS', 'proart': 'ASUS', 'zephyrus': 'ASUS',
    'aspire': 'Acer', 'nitro': 'Acer', 'swift': 'Acer', 'predator': 'Acer', 'extensa': 'Acer', 'travelmate': 'Acer',
    'odyssey': 'Samsung', 'macbook': 'Apple', 'imac': 'Apple', 'iphone': 'Apple', 'ipad': 'Apple', 'galaxy': 'Samsung',
    'redmi': 'Xiaomi', 'matepad': 'Huawei', 'matebook': 'Huawei', 'pavilion': 'HP', 'omen': 'HP', 'victus': 'HP', 'probook': 'HP', 'elitebook': 'HP',
    'vostro': 'Dell', 'inspiron': 'Dell', 'latitude': 'Dell', 'alienware': 'Dell', 'katana': 'MSI', 'modern': 'MSI', 'thin': 'MSI', 'prestige': 'MSI',
}
GENERIC = {'ноутбук', 'монитор', 'телевизор', 'для', 'игровой', 'станция', '2-в-1', 'miniled', 'oled', 'qled', 'led', 'смартфон', 'планшет',
           'холодильник', 'стиральная', 'машина', 'пылесос', 'робот', 'набор', 'комплект', 'умный', 'беспроводной', 'проводной', 'мини'}


def tokens(name):
    return [t.strip('.,()"«»') for t in re.split(r'[\s/]+', name) if t.strip('.,()"«»')]


def main():
    files = sorted(glob.glob(os.path.join(D, 'c', '*.json')))
    data = {f: json.load(open(f, encoding='utf8')) for f in files}
    # 1. частоты брендов по регистру -> каноническое написание
    forms = Counter()
    for items in data.values():
        for p in items:
            if p.get('brand'): forms[p['brand']] += 1
    byl = {}
    for b, n in forms.items():
        byl.setdefault(b.lower(), []).append((n, b))
    canon = {}
    for l, v in byl.items():
        v.sort(reverse=True)
        best = v[0][1]
        # если есть форма с заглавными только в начале (Asus) и ALLCAPS — берём самую частую
        canon[l] = best
    total = {l: sum(n for n, _ in v) for l, v in byl.items()}
    known = {l for l, t in total.items() if t >= 5 and l not in GENERIC and l not in SERIES and not re.fullmatch(r'[а-яё]+', l) or l in ('сила', 'яндекс', 'гравитон')}
    def junk(b):
        l = b.lower()
        return (not b) or l in GENERIC or l in SERIES or (b == l and re.fullmatch(r'[а-яё\-]+', l) is not None and l not in ('сила', 'яндекс', 'гравитон', 'атлант')) or re.fullmatch(r'[\d\-\.,x×]+', l) is not None
    fixed = unk = 0
    for items in data.values():
        for p in items:
            b = (p.get('brand') or '').strip()
            if not junk(b):
                nb = canon.get(b.lower(), b)
            else:
                nb = None
                for t in tokens(p['name'])[:8]:
                    tl = t.lower()
                    if tl in SERIES:
                        nb = SERIES[tl]; break
                    if tl in known:
                        nb = canon[tl]; break
                if nb is None:
                    nb = 'Другие'; unk += 1
            if nb != p.get('brand'): fixed += 1
            p['brand'] = nb
    for f, items in data.items():
        json.dump(items, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('brands fixed', fixed, 'unknown', unk)

    # 2. фото категорий и slug групп
    ip = os.path.join(D, 'index.json')
    idx = json.load(open(ip, encoding='utf8'))
    for c in idx['cats']:
        items = data.get(os.path.join(D, 'c', c['slug'] + '.json')) or []
        ph = [p for p in items if p.get('thumb') and p.get('price') is not None]
        if ph:
            ph.sort(key=lambda p: p['price'])
            c['img'] = ph[len(ph) // 2]['thumb']  # товар средней цены — обычно сам товар, а не аксессуар
    gs = {}
    for c in idx['cats']:
        gs.setdefault(c['group'], len(gs) + 1)
    for c in idx['cats']:
        c['g'] = gs[c['group']]
    json.dump(idx, open(ip, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('cats with img', sum(1 for c in idx['cats'] if c.get('img')), 'of', len(idx['cats']))


if __name__ == '__main__':
    main()
