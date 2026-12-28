#!/usr/bin/env python3
"""Собирает данные каталога из выгрузки zeon_raw.json (её делает браузер, т.к. zeon.by
показывает ботам страницу проверки).

  python3 scraper/build.py data/raw   (все *.json из папки, позднее перекрывает раннее)
  python3 scraper/build.py файл.json [файл2.json ...]

Результат: data/index.json, data/search.json, data/c/<категория>.json, sitemap.xml, robots.txt.
Цены: обычные, без клубной карты. Фото ведут на zeon.by (с их водяным знаком).
"""
import json, os, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
ZEON = "https://www.zeon.by"
SITE = "https://catalog.abisto.by"


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


def load(srcs):
    files = []
    for s in srcs:
        if os.path.isdir(s):
            files += sorted(os.path.join(s, f) for f in os.listdir(s) if f.endswith(".json"))
        else:
            files.append(s)
    raw = {}
    for f in files:
        for k, v in json.load(open(f, encoding="utf8")).items():
            if isinstance(v, dict) and v.get("items"):
                raw[k] = v
    return raw


def main(srcs):
    raw = load(srcs)
    today = date.today().isoformat()
    cats, search, urls, purls = [], [], [SITE + "/"], []
    cdir = os.path.join(DATA, "c")
    os.makedirs(cdir, exist_ok=True)
    # история цен: сравниваем с предыдущей сборкой, пишем только изменения (data/h/<категория>.json)
    try:
        prev_date = json.load(open(os.path.join(DATA, "index.json"), encoding="utf8")).get("updated") or today
    except Exception:
        prev_date = today
    old = {}
    for f in os.listdir(cdir):
        try:
            old[f[:-5]] = {str(p["id"]): p.get("price") for p in json.load(open(os.path.join(cdir, f), encoding="utf8"))}
        except Exception:
            pass
    hdir = os.path.join(DATA, "h")
    os.makedirs(hdir, exist_ok=True)
    for f in os.listdir(cdir):
        os.remove(os.path.join(cdir, f))
    for slug, c in sorted(((k, v) for k, v in raw.items() if isinstance(v, dict)), key=lambda kv: (kv[1].get("gk", 9), kv[1]["name"])):
        out = []
        for it in c["items"]:
            name = it.get("name") or ""
            if not name:
                continue
            brand = it.get("brand") or (name.split()[1] if len(name.split()) > 1 else "")
            photos = [ZEON + p for p in (it.get("photos") or [])[:5]]
            thumb = ZEON + it["thumb"] if it.get("thumb") else (photos[0] if photos else "")
            if not photos and thumb:
                photos = [thumb.replace("_395.", "_800.")]
            p = {"id": it["id"], "cat": slug, "name": name, "brand": brand, "price": it.get("price"),
                 "code": it.get("code", ""), "spec": it.get("spec", []), "photos": photos, "thumb": thumb}
            if it.get("warranty"):
                p["warranty"] = it["warranty"]
            out.append(p)
        out.sort(key=lambda p: (p["price"] is None, p["price"] or 0))
        if not out:
            continue
        dump(os.path.join(cdir, slug + ".json"), out)
        po = old.get(slug)
        if po and prev_date != today:
            hp = os.path.join(hdir, slug + ".json")
            try:
                hist = json.load(open(hp, encoding="utf8"))
            except Exception:
                hist = {}
            for p in out:
                o, n = po.get(str(p["id"])), p["price"]
                if o is not None and n is not None and o != n:
                    h = hist.setdefault(str(p["id"]), [[prev_date, o]])
                    if h[-1][0] != today:
                        h.append([today, n])
            if hist:
                dump(hp, hist)
        prices = [p["price"] for p in out if p["price"]]
        cats.append({"slug": slug, "name": c["name"], "group": c["group"], "count": len(out),
                     "pmin": min(prices) if prices else None})
        urls.append(f"{SITE}/c/{slug}")
        for p in out:
            t = p["thumb"][len(ZEON):] if p["thumb"].startswith(ZEON) else p["thumb"]
            search.append([p["id"], slug, p["name"], p["price"], t])
            purls.append(f"{SITE}/p/{slug}/{p['id']}")
    dump(os.path.join(DATA, "index.json"), {"updated": today, "cats": cats})
    dump(os.path.join(DATA, "search.json"), search)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in (urls + purls)[:50000]:
            f.write(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print("категорий:", len(cats), "товаров:", len(search))


if __name__ == "__main__":
    main(sys.argv[1:])
