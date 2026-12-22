#!/usr/bin/env python3
"""Выгрузка раздела «Компьютеры и сети» с zeon.by в data/ и img/p/.

Берётся обычная цена (без клубной карты). Фото скачиваются как есть, с водяным
знаком Zeon, в WebP. Повторный запуск обновляет цены и докачивает только новые товары.

Переменные окружения:
  COMMIT=1          коммитить и пушить после каждой категории
  LIMIT_CATS=N      обработать только первые N категорий (проверка)
  LIMIT_ITEMS=N     не больше N товаров на категорию (проверка)
  PHOTOS=3          сколько фото на товар
  DELAY=0.35        пауза между запросами, сек.
"""
import io, json, os, re, subprocess, sys, time, traceback
from datetime import date
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from PIL import Image

BASE = "https://www.zeon.by"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
IMG = os.path.join(ROOT, "img", "p")
PHOTOS = int(os.environ.get("PHOTOS", "3"))
DELAY = float(os.environ.get("DELAY", "0.35"))
LIMIT_CATS = int(os.environ.get("LIMIT_CATS", "0"))
LIMIT_ITEMS = int(os.environ.get("LIMIT_ITEMS", "0"))
COMMIT = os.environ.get("COMMIT") == "1"
TODAY = date.today().isoformat()

GROUPS = {
    "kompyutery_i_komplektuyuschie": "Комплектующие и компьютеры",
    "noutbuki_i_aksessuary": "Ноутбуки и аксессуары",
    "periferiya": "Периферия",
    "setevoe_oborudovanie": "Сетевое оборудование",
    "tehnika_dlya_pechati_i_dizayna": "Печать и дизайн",
}

S = requests.Session()
S.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
})
LOG = []


def log(*a):
    line = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(line, flush=True)
    LOG.append(line)


def get(url, binary=False, tries=4):
    last = None
    for i in range(tries):
        try:
            time.sleep(DELAY)
            r = S.get(url, timeout=40)
            if r.status_code == 200:
                return r.content if binary else r.text
            last = f"HTTP {r.status_code}"
            if r.status_code in (403, 429, 503):
                time.sleep(5 * (i + 1))
            elif r.status_code == 404:
                return None
        except Exception as e:  # noqa
            last = repr(e)
            time.sleep(3 * (i + 1))
    log("FAIL", url, last)
    return None


def slugify(seg):
    return re.sub(r"[^a-z0-9_-]", "-", seg.lower()).strip("-")


def num(t):
    m = re.search(r"(\d[\d\s]*[.,]?\d*)", t or "")
    if not m:
        return None
    try:
        return float(m.group(1).replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def diagnose():
    for u in (BASE + "/", BASE + "/kompyutery_i_seti/setevoe_oborudovanie/kommutatory/",
              BASE + "/content/thumb/items/img_rd242887_001_800.jpg"):
        try:
            r = S.get(u, timeout=40)
            log("DIAG", u, r.status_code, r.headers.get("content-type"), r.headers.get("server"), len(r.content),
                re.sub(r"\s+", " ", r.text[:500]) if "text" in (r.headers.get("content-type") or "") else "")
        except Exception as e:  # noqa
            log("DIAG FAIL", u, repr(e))


def discover():
    diagnose()
    html = get(BASE + "/")
    if not html:
        raise SystemExit("zeon.by недоступен")
    soup = BeautifulSoup(html, "lxml")
    seen, cats = set(), []
    for a in soup.find_all("a", href=True):
        p = re.sub(r"^https?://(www\.)?zeon\.by", "", a["href"])
        m = re.match(r"^/kompyutery_i_seti/([^/]+)/([^/]+)/$", p)
        if not m or p in seen:
            continue
        seen.add(p)
        g = m.group(1)
        if g not in GROUPS:
            continue
        name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        cats.append({"path": p, "slug": slugify(m.group(2)), "name": name, "group": GROUPS[g], "gslug": g})
    order = list(GROUPS)
    cats.sort(key=lambda c: (order.index(c["gslug"]), c["name"]))
    return cats


def parse_cards(html):
    soup = BeautifulSoup(html, "lxml")
    out = []
    for c in soup.select(".catalog-item"):
        a = c.select_one(".catalog-item-title a") or c.select_one("a[href*='/product/']")
        if not a:
            continue
        href = a["href"]
        m = re.search(r"/product/(\d+)-", href)
        if not m:
            continue
        art = c.select_one(".catalog-item-article")
        price = c.select_one(".catalog-item-price")
        btn = c.select_one(".but_car")
        img = c.select_one(".catalog-item-img img")
        out.append({
            "id": int(m.group(1)),
            "url": urljoin(BASE, href),
            "name": a.get_text(" ", strip=True),
            "code": re.sub(r"\D", "", art.get_text()) if art else "",
            "price": num(price.get_text()) if price else None,
            "avail": btn.get_text(" ", strip=True) if btn else "",
            "thumb": urljoin(BASE, img["src"]) if img and img.get("src") else "",
        })
    return out, soup


def last_page(soup, path):
    mx = 1
    for a in soup.find_all("a", href=True):
        m = re.search(re.escape(path) + r"page(\d+)/", a["href"])
        if m:
            mx = max(mx, int(m.group(1)))
    return mx


def parse_product(html):
    soup = BeautifulSoup(html, "lxml")
    d = {}
    h1 = soup.find("h1")
    d["name"] = h1.get_text(" ", strip=True) if h1 else ""
    desc = soup.select_one(".flx-pr-card-descr")
    txt = desc.get_text(" ", strip=True) if desc else ""
    for key, field in (("Производитель", "brand"), ("Гарантия", "warranty"), ("Парт. номер", "pn")):
        m = re.search(key + r":\s*(.+?)(?=\s+(?:Производитель|Гарантия|Парт\. номер|Рейтинг|Код):|$)", txt)
        if m:
            d[field] = m.group(1).strip()
    pr = soup.select_one(".pr-card-prices")
    if pr:
        m = re.search(r"Без клубной карты\s*([\d\s.,]+)", pr.get_text(" ", strip=True))
        if m:
            d["price_plain"] = num(m.group(1))
    groups, cur = [], None
    t = soup.select_one(".table_harak")
    if t:
        for p in t.find_all("p", recursive=False):
            spans = p.find_all("span", recursive=False)
            val = p.select_one("span.value")
            if val is not None and len(spans) >= 2:
                k = spans[0].get_text(" ", strip=True)
                v = val.get_text(" ", strip=True)
                if cur is None:
                    cur = ["Основные", []]
                    groups.append(cur)
                cur[1].append([k, v])
            else:
                b = p.find("b")
                if b:
                    cur = [b.get_text(" ", strip=True), []]
                    groups.append(cur)
    d["spec"] = [g for g in groups if g[1]]
    photos = []
    for a in soup.select("a.lightgallery"):
        h = a.get("href") or ""
        if h and "/content/" in h:
            u = urljoin(BASE, h.split("?")[0])
            if u not in photos:
                photos.append(u)
    d["photo_urls"] = photos
    return d


def save_img(url, dest, maxside):
    if os.path.exists(dest):
        return True
    raw = get(url, binary=True)
    if not raw:
        return False
    try:
        im = Image.open(io.BytesIO(raw))
        im = im.convert("RGB")
        im.thumbnail((maxside, maxside))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        im.save(dest, "WEBP", quality=78, method=4)
        return True
    except Exception as e:  # noqa
        log("IMG FAIL", url, repr(e))
        return False


def load(path, default):
    try:
        with open(path, encoding="utf8") as f:
            return json.load(f)
    except Exception:
        return default


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        log("git", " ".join(args), "->", (r.stderr or r.stdout).strip()[:300])
    return r.returncode == 0


def publish(msg):
    dump(os.path.join(DATA, "_status.json"), {"updated": TODAY, "msg": msg})
    with open(os.path.join(DATA, "_log.txt"), "w", encoding="utf8") as f:
        f.write("\n".join(LOG[-400:]))
    if not COMMIT:
        return
    git("add", "data", "img")
    if git("diff", "--cached", "--quiet"):
        return
    git("-c", "user.name=catalog-bot", "-c", "user.email=bot@abisto.by", "commit", "-m", msg)
    for _ in range(3):
        if git("pull", "--rebase", "--autostash", "origin", "main") and git("push", "origin", "HEAD:main"):
            return
        time.sleep(5)


def main():
    cats = discover()
    log("категорий найдено:", len(cats))
    if not cats:
        raise SystemExit("не найдено ни одной категории (zeon.by отдал страницу проверки)")
    if LIMIT_CATS:
        cats = cats[:LIMIT_CATS]
    index = []
    total = 0
    for ci, cat in enumerate(cats, 1):
        try:
            items = {}
            html = get(BASE + cat["path"])
            if not html:
                continue
            cards, soup = parse_cards(html)
            pages = last_page(soup, cat["path"])
            if not cards:
                log("НЕТ КАРТОЧЕК", cat["path"], html[:1500].replace("\n", " "))
            for it in cards:
                items[it["id"]] = it
            for pg in range(2, pages + 1):
                if LIMIT_ITEMS and len(items) >= LIMIT_ITEMS:
                    break
                h = get(f"{BASE}{cat['path']}page{pg}/")
                if not h:
                    continue
                cs, _ = parse_cards(h)
                if not cs:
                    break
                for it in cs:
                    items[it["id"]] = it
            if LIMIT_ITEMS:
                items = dict(list(items.items())[:LIMIT_ITEMS])
            log(f"[{ci}/{len(cats)}] {cat['name']}: страниц {pages}, товаров {len(items)}")

            fpath = os.path.join(DATA, "c", cat["slug"] + ".json")
            old = {p["id"]: p for p in load(fpath, [])}
            res = []
            for it in items.values():
                p = old.get(it["id"])
                if not p or not p.get("spec") and not p.get("detail_tried"):
                    det = get(it["url"])
                    d = parse_product(det) if det else {}
                    p = {"id": it["id"], "detail_tried": True}
                    p["name"] = d.get("name") or it["name"]
                    for k in ("brand", "warranty", "pn"):
                        if d.get(k):
                            p[k] = d[k]
                    p["spec"] = d.get("spec", [])
                    urls = d.get("photo_urls") or ([it["thumb"]] if it["thumb"] else [])
                    ph = []
                    for n, u in enumerate(urls[:PHOTOS], 1):
                        rel = f"img/p/{it['id']}_{n}.webp"
                        if save_img(u, os.path.join(ROOT, rel), 800):
                            ph.append("/" + rel)
                    if ph:
                        t = f"img/p/{it['id']}_t.webp"
                        if save_img(urls[0], os.path.join(ROOT, t), 320):
                            p["thumb"] = "/" + t
                    p["photos"] = ph
                    if not p.get("brand"):
                        p["brand"] = it["name"].split()[1] if len(it["name"].split()) > 1 else ""
                p["code"] = it["code"]
                p["url"] = it["url"]
                p["price"] = it["price"]
                p["avail"] = it["avail"]
                p["cat"] = cat["slug"]
                res.append(p)
            res.sort(key=lambda p: (p["price"] is None, p["price"] or 0))
            dump(fpath, res)
            index.append({"slug": cat["slug"], "name": cat["name"], "group": cat["group"], "count": len(res),
                          "pmin": min([p["price"] for p in res if p["price"]], default=None)})
            total += len(res)
            publish(f"Данные zeon.by: {cat['name']} ({len(res)})")
        except Exception:
            log("ОШИБКА в категории", cat["path"], traceback.format_exc()[-600:])
    # индекс по всем категориям, которые есть на диске
    have = {c["slug"]: c for c in index}
    for c in cats:
        if c["slug"] not in have:
            old = load(os.path.join(DATA, "c", c["slug"] + ".json"), [])
            if old:
                have[c["slug"]] = {"slug": c["slug"], "name": c["name"], "group": c["group"], "count": len(old),
                                   "pmin": min([p["price"] for p in old if p.get("price")], default=None)}
    ordered = [have[c["slug"]] for c in cats if c["slug"] in have]
    dump(os.path.join(DATA, "index.json"), {"updated": TODAY, "cats": ordered})
    search = []
    for c in ordered:
        for p in load(os.path.join(DATA, "c", c["slug"] + ".json"), []):
            search.append([p["id"], c["slug"], p["name"], p.get("price"), p.get("thumb", "")])
    dump(os.path.join(DATA, "search.json"), search)
    log("ГОТОВО. Товаров:", len(search))
    publish(f"Данные zeon.by обновлены: {len(search)} товаров, цены на {TODAY}")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        log("STOP", e)
        publish("zeon.by недоступен из GitHub Actions")
        sys.exit(1)
