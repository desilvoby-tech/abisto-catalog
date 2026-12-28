/* Абисто каталог: каталог товаров. Данные: /data/index.json, /data/c/<категория>.json, /data/search.json */
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const money = v => v == null ? 'Цена уточняется' : v.toFixed(2).replace('.', ',') + ' р.';
const PH = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="#f3f1ec"/><path d="M25 70l15-20 12 14 8-9 15 15z" fill="#d6d0c4"/><circle cx="38" cy="36" r="6" fill="#d6d0c4"/></svg>');
const PER = 24;
const app = $('#app');
const cache = {};
const J = async u => cache[u] || (cache[u] = fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.json(); }));
const getIndex = () => J('/data/index.json');
const getCat = s => J('/data/c/' + encodeURIComponent(s) + '.json');
const getSearch = () => J('/data/search.json').then(r => { if (!r.fixed) { r.forEach(x => { if (x[4] && x[4][0] === '/') x[4] = 'https://www.zeon.by' + x[4]; }); r.fixed = 1; } return r; });
const ls = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const lsSet = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { } };
let fav = ls('fav', []), cmp = ls('cmp', []), cart = ls('cart', {});
const TG = 'https://t.me/+375447319103';
const cartN = () => Object.values(cart).reduce((s, x) => s + x.q, 0);
const cartSave = () => { lsSet('cart', cart); counters(); };
function addCart(k, it) { cart[k] = cart[k] ? { ...cart[k], q: cart[k].q + 1 } : { q: 1, ...it }; cartSave(); }
const key = (c, id) => c + ':' + id;
const plural = (n, a) => a[n % 10 === 1 && n % 100 !== 11 ? 0 : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? 1 : 2];

const ARTICLES = {
  'kak-vybrat-noutbuk': {
    t: 'Как выбрать ноутбук', cat: 'noutbuki', d: 'На что смотреть при выборе ноутбука: процессор, память, накопитель, экран и батарея.',
    b: ['Начните с задач: для офиса и учёбы хватит четырёхъядерного процессора, 8 ГБ оперативной памяти и SSD от 256 ГБ.', 'Оперативная память: 8 ГБ — минимум для комфортной работы, 16 ГБ нужны для тяжёлых программ и игр.', 'Накопитель: SSD заметно быстрее HDD, берите SSD, даже если объём небольшой.', 'Экран: IPS-матрица даёт лучшие углы обзора и цвета, разрешение Full HD — разумный минимум.', 'Автономность и вес важны, если ноутбук часто носят с собой. Смотрите ёмкость аккумулятора в характеристиках.', 'Сравните две-три модели на странице сравнения: различия в характеристиках подсвечиваются.']
  },
  'kak-vybrat-router': {
    t: 'Как выбрать маршрутизатор', cat: 'besprovodnye_marshrutizatory', d: 'Стандарт Wi-Fi, диапазоны, скорость портов и покрытие: как выбрать роутер для дома.',
    b: ['Стандарт Wi-Fi: Wi-Fi 5 (802.11ac) подходит большинству квартир, Wi-Fi 6 (802.11ax) лучше при большом числе устройств.', 'Диапазоны: двухдиапазонный роутер (2,4 и 5 ГГц) стабильнее при нескольких устройствах.', 'Порты: гигабитные порты LAN и WAN нужны, если тариф провайдера быстрее 100 Мбит/с.', 'Покрытие: для большой квартиры или дома посмотрите точки доступа и mesh-системы.', 'Проверьте поддержку нужных вам протоколов провайдера (PPPoE, L2TP и другие) в характеристиках.']
  },
  'kak-vybrat-smartfon': {
    t: 'Как выбрать смартфон', cat: 'smartfony', d: 'Экран, память, камера и аккумулятор: на что смотреть при выборе смартфона.',
    b: ['Память: для повседневных задач хватит 128 ГБ накопителя и 6–8 ГБ оперативной памяти; если много снимаете, берите 256 ГБ и больше.', 'Экран: матрица OLED даёт глубокий чёрный и насыщенные цвета, частота 90–120 Гц делает прокрутку плавнее.', 'Аккумулятор: ёмкость от 4500 мА·ч обычно хватает на день активного использования; смотрите и на мощность быстрой зарядки.', 'Камера: количество мегапикселей важно меньше, чем размер матрицы и наличие стабилизации; сравнивайте примеры снимков в обзорах.', 'Проверьте поддержку нужных диапазонов связи и наличие NFC, если планируете платить телефоном.']
  },
  'kak-vybrat-televizor': {
    t: 'Как выбрать телевизор', cat: 'televizory', d: 'Диагональ, разрешение, тип матрицы и «умные» функции телевизора.',
    b: ['Диагональ подбирайте по расстоянию: для просмотра с 2,5–3 метров комфортны 50–55 дюймов, для небольшой комнаты хватит 43 дюймов.', 'Разрешение 4K (3840×2160) сейчас стандарт для диагоналей от 43 дюймов; Full HD оправдан только на небольших экранах.', 'Матрица: OLED и QLED дают лучшую картинку, чем базовые LED, но стоят дороже; для светлой комнаты важна яркость.', 'Для игр на консоли смотрите на частоту 120 Гц и поддержку HDMI 2.1.', 'Умная система (Android TV, Google TV и другие) нужна, если смотрите стриминг; иначе можно взять недорогую приставку отдельно.']
  },
  'kak-vybrat-ssd': {
    t: 'Как выбрать SSD', cat: 'ssd', d: 'Интерфейс, объём и ресурс SSD для компьютера и ноутбука.',
    b: ['Интерфейс: SATA подходит для старых компьютеров, NVMe (M.2) быстрее в несколько раз; проверьте, какой слот есть в вашем устройстве.', 'Объём: для системы и программ достаточно 500 ГБ, для игр и рабочих проектов берите 1 ТБ и больше.', 'Ресурс записи (TBW) показывает, сколько данных можно записать за срок службы; для обычного использования его хватает с запасом.', 'Для ноутбука и компактного ПК обратите внимание на формат (M.2 2280 самый распространённый) и нагрев.', 'Гарантия производителя на SSD обычно 3–5 лет, сохраняйте чек.']
  },
  'kak-vybrat-holodilnik': {
    t: 'Как выбрать холодильник', cat: 'holodilniki', d: 'Размер, тип охлаждения, класс энергопотребления и шум холодильника.',
    b: ['Размеры: измерьте нишу и дверные проёмы, оставьте по 2–3 см сзади и по бокам для вентиляции.', 'Объём: на семью из двух человек хватит около 250 литров, на четверых — 300–350 литров.', 'No Frost избавляет от ручной разморозки, но стоит дороже и немного шумнее капельной системы.', 'Класс энергопотребления A и выше экономит электричество при круглосуточной работе.', 'Инверторный компрессор тише и служит дольше обычного; смотрите на уровень шума в децибелах (35–40 дБ — тихо).']
  },
  'kak-vybrat-pylesos': {
    t: 'Как выбрать пылесос', cat: 'pylesosy', d: 'Тип пылесоса, мощность всасывания, фильтрация и время работы.',
    b: ['Тип: проводной даёт стабильную мощность, беспроводной удобнее для уборки без розетки, робот убирает по расписанию.', 'Ориентируйтесь на мощность всасывания, а не на потребляемую: она указана в ваттах или паскалях.', 'Фильтр HEPA задерживает мелкую пыль и подходит аллергикам.', 'У беспроводных моделей смотрите время работы (40–60 минут) и возможность сменить аккумулятор.', 'Для ковров нужна турбощётка, для паркета — мягкая насадка.']
  },
  'kak-vybrat-monitor': {
    t: 'Как выбрать монитор', cat: 'monitory', d: 'Диагональ, разрешение, матрица и частота: как выбрать монитор для работы и игр.',
    b: ['Диагональ и разрешение: 24 дюйма и Full HD подходят для офиса, 27 дюймов лучше смотрятся в QHD.', 'Матрица: IPS хороша для работы с цветом, VA даёт глубокий чёрный, TN быстрая, но уже в углах обзора.', 'Частота обновления: 60 Гц достаточно для работы, 120–165 Гц заметно для игр.', 'Интерфейсы: убедитесь, что у монитора есть вход, который есть и у вашей видеокарты или ноутбука (HDMI, DisplayPort, USB-C).', 'Подставка: регулировка по высоте и повороту снижает усталость при долгой работе.']
  }
};

/* ---------- состояние избранного и сравнения ---------- */
function counters() {
  $('#nf').textContent = fav.length || ''; $('#nc').textContent = cmp.length || ''; $('#ncart').textContent = cartN() || '';
  const b = $('#bar');
  if (b) { b.hidden = !cmp.length || location.pathname === '/compare'; b.innerHTML = cmp.length ? `<span>В сравнении: ${cmp.length}</span><a href="/compare">Сравнить</a><a href="#" id="clr">Очистить</a>` : ''; }
}
function toggleFav(k) { fav = fav.includes(k) ? fav.filter(x => x !== k) : [...fav, k]; lsSet('fav', fav); counters(); document.querySelectorAll(`[data-fav="${k}"]`).forEach(b => b.classList.toggle('on', fav.includes(k))); }
function toggleCmp(k, on) {
  const c = k.split(':')[0];
  if (on) { if (cmp.length && cmp[0].split(':')[0] !== c) cmp = []; if (cmp.length >= 4) { alert('В сравнении может быть до 4 товаров'); return false; } if (!cmp.includes(k)) cmp.push(k); }
  else cmp = cmp.filter(x => x !== k);
  lsSet('cmp', cmp); counters();
  document.querySelectorAll('[data-cmp]').forEach(x => x.checked = cmp.includes(x.dataset.cmp)); return true;
}

/* ---------- характеристики ---------- */
const flat = p => p._f || (p._f = fromName(p, derive(Object.fromEntries((p.spec || []).flatMap(g => g[1])))));
/* производные характеристики: у zeon.by одни и те же свойства названы по-разному */
function fromName(p, o) {
  const n = p.name || '', put = (k, v) => { if (v && !o[k]) o[k] = v; };
  if (p.cat === 'smartfony' || p.cat === 'planshety') {
    const m = n.match(/(\d+)\s?GB\s*\/\s*(\d+)\s?(GB|TB)/i), m2 = n.match(/\b(\d+)\s?(GB|TB)\b(?!\s*\/)/i);
    if (m) { put('Оперативная память', m[1] + ' ГБ'); put('Встроенная память', m[2] + (m[3].toUpperCase() === 'TB' ? ' ТБ' : ' ГБ')); }
    else if (m2) put('Встроенная память', m2[1] + (m2[2].toUpperCase() === 'TB' ? ' ТБ' : ' ГБ'));
    const c = n.match(/\(([^()]+)\)\s*$/) || n.match(/\(([а-яё\s-]+)\)/i); if (c && c[1].length < 24) put('Цвет', c[1].toLowerCase());
    put('Сеть', /\b5G\b/.test(n) ? '5G' : p.cat === 'planshety' ? (/Wi-?Fi/i.test(n) ? 'Wi-Fi' : '') : '');
  }
  if (p.cat === 'monitory') put('Тип', /^игровой/i.test(n) ? 'игровой' : /curved|изогнут/i.test(n) ? 'изогнутый' : 'обычный');
  if (p.cat === 'televizory') {
    const t = n.match(/^(MiniLED|Mini LED|OLED|QLED|NanoCell|QD-OLED|LED)\b/i); put('Технология', t ? t[1].replace('Mini LED', 'MiniLED') : '');
    put('Разрешение', /\b8K\b/i.test(n) ? '8K' : /\b4K\b|UHD/i.test(n) ? '4K' : '');
    put('Smart TV', /smart|google tv|android tv|яндекс|webos|tizen/i.test(n) ? 'да' : '');
  }
  return o;
}
function derive(o) {
  const ram = o['Объем оперативной памяти'] || o['Объём оперативной памяти'] || o['Объём памяти'] || o['Объем памяти'];
  if (ram && /^\d+(\.\d+)?( ?ГБ)?$/.test(ram.trim())) o['Оперативная память'] = parseFloat(ram) + ' ГБ';
  if (o['Емкость накопителя'] && !o['Ёмкость накопителя']) o['Ёмкость накопителя'] = o['Емкость накопителя'];
  delete o['Емкость накопителя'];
  const cpu = o['Процессор'];
  if (cpu) { const m = cpu.match(/^(Intel Core Ultra \d|Intel Core i\d|AMD Ryzen \d|Apple M\d|Qualcomm Snapdragon X|Intel Celeron|Intel Pentium|AMD Athlon|Intel N\d+|Intel Processor)/i); o['Серия процессора'] = m ? m[1] : cpu.split(' ').slice(0, 2).join(' '); }
  const gpu = o['Модель видеокарты']; if (gpu && /встро/i.test(gpu)) o['Видеокарта'] = 'встроенная'; else if (gpu) o['Видеокарта'] = 'дискретная';
  return o;
}
const keySpecs = p => { const f = flat(p), top = ['Серия процессора', 'Оперативная память', 'Ёмкость накопителя', 'Диагональ экрана', 'Разрешение экрана', 'Видеокарта'].filter(k => f[k]).map(k => [k, f[k]]);
  return top.length >= 3 ? top.slice(0, 5) : (p.spec || []).flatMap(g => g[1]).filter(([k, v]) => v && v.length <= 32 && !/гаранти|страна|артикул/i.test(k)).slice(0, 5); };
const img = p => (p.thumb || (p.photos && p.photos[0]) || PH);

/* ---------- мета, SEO ---------- */
function meta(title, desc) {
  document.title = title + (title.includes('Абисто') ? '' : ' — Абисто каталог');
  let m = document.querySelector('meta[name=description]'); if (!m) { m = document.createElement('meta'); m.name = 'description'; document.head.appendChild(m); }
  m.content = desc || 'Каталог компьютеров, комплектующих и сетевого оборудования с ценами и характеристиками.';
  document.querySelectorAll('script[data-ld]').forEach(s => s.remove());
  let k = document.querySelector('link[rel=canonical]'); if (!k) { k = document.createElement('link'); k.rel = 'canonical'; document.head.appendChild(k); }
  const cp = location.pathname; k.href = location.origin + (/^\/(c|g|articles|p)\//.test(cp) ? cp.replace(/\/*$/, '/') : cp);
}
function ld(obj) { const s = document.createElement('script'); s.type = 'application/ld+json'; s.dataset.ld = 1; s.textContent = JSON.stringify(obj); document.head.appendChild(s); }

/* ---------- компоненты ---------- */
const card = p => {
  const k = key(p.cat, p.id), sp = p.spec ? keySpecs(p) : [];
  return `<div class="pc"><button class="fav${fav.includes(k) ? ' on' : ''}" data-fav="${k}" aria-label="В избранное">♥</button>
<a class="im" href="/p/${p.cat}/${p.id}/"><img loading="lazy" src="${esc(img(p))}" alt="${esc(p.name)}" onerror="this.src='${PH}'"></a>
<a class="t" href="/p/${p.cat}/${p.id}/">${esc(p.name)}</a>
${sp.length ? `<div class="sp">${sp.map(([a, b]) => esc(a) + ': ' + esc(b)).join(' · ')}</div>` : '<div></div>'}
<div class="side"><div class="pr">${p.price == null ? '<span class="mut">Цена уточняется</span>' : 'от ' + money(p.price)}</div>
<label class="cmpl"><input type="checkbox" data-cmp="${k}"${cmp.includes(k) ? ' checked' : ''}> Сравнить</label></div></div>`;
};
function carousel(items, id) {
  return `<div class="sl car"><button class="arr l" data-sc="${id}:-1" aria-label="Назад">‹</button><div class="track" id="${id}">${items.map(card).join('')}</div><button class="arr r" data-sc="${id}:1" aria-label="Вперёд">›</button></div>`;
}
function pagination(page, pages, mk) {
  if (pages < 2) return '';
  const set = new Set([1, pages, page, page - 1, page + 1, page - 2, page + 2].filter(x => x >= 1 && x <= pages));
  let out = '', last = 0;
  [...set].sort((a, b) => a - b).forEach(n => { if (n - last > 1) out += '<span style="background:none;border:0;color:var(--mut)">…</span>'; out += n === page ? `<span>${n}</span>` : `<a href="${mk(n)}" data-pg="${n}">${n}</a>`; last = n; });
  return `<div class="pg">${out}</div>`;
}

/* ---------- шапка: каталог, поиск ---------- */
const ctile = c => `<a class="ct" href="/c/${c.slug}/"><span class="ci"><img src="${esc(c.img || PH)}" alt="" loading="lazy" onerror="this.src='${PH}'"></span><b>${esc(c.name)}</b><span class="mut">${c.count} ${plural(c.count, ['товар', 'товара', 'товаров'])}</span></a>`;
async function buildMega() {
  const { cats } = await getIndex();
  const groups = {};
  cats.forEach(c => (groups[c.group] ||= []).push(c));
  $('#mega').innerHTML = `<div class="mi">${Object.entries(groups).map(([g, l]) => `<div><h3><a href="/g/${l[0].g}/">${esc(g)}</a></h3><ul>${l.map(c => `<li><a href="/c/${c.slug}/">${esc(c.name)}</a> <span>${c.count}</span></li>`).join('')}</ul></div>`).join('')}</div>`;
  $('#foot-cats').innerHTML = cats.slice(0, 8).map(c => `<a href="/c/${c.slug}/">${esc(c.name)}</a>`).join('<br>');
}
let sT;
async function suggest(q) {
  const box = $('#sug'); q = q.trim().toLowerCase();
  if (q.length < 2) { box.hidden = true; return; }
  const [{ cats }, all] = await Promise.all([getIndex(), getSearch()]);
  const words = q.split(/\s+/);
  const cm = cats.filter(c => c.name.toLowerCase().includes(q)).slice(0, 4);
  const pm = all.filter(r => words.every(w => r[2].toLowerCase().includes(w))).slice(0, 6);
  box.innerHTML = (cm.length ? '<div class="h">Разделы</div>' + cm.map(c => `<a href="/c/${c.slug}/"><span class="t">${esc(c.name)}</span><span class="mut">${c.count}</span></a>`).join('') : '') +
    (pm.length ? '<div class="h">Товары</div>' + pm.map(r => `<a href="/p/${r[1]}/${r[0]}/"><img src="${esc(r[4] || PH)}" alt=""><span class="t">${esc(r[2])}</span><b>${r[3] == null ? '' : money(r[3])}</b></a>`).join('') + `<a href="/search?q=${encodeURIComponent(q)}"><span class="t">Все результаты</span></a>` : '') || '<div class="h">Ничего не найдено</div>';
  box.hidden = false;
}

/* ---------- страницы ---------- */
async function home() {
  const { cats, updated } = await getIndex();
  const total = cats.reduce((s, c) => s + c.count, 0);
  const has = s => cats.find(c => c.slug === s);
  const lap = has('noutbuki'), net = has('besprovodnye_marshrutizatory');
  meta('Абисто каталог — цены и характеристики', `Каталог: ${total} товаров с ценами и характеристиками. Электроника, компьютеры, бытовая техника и товары для дома.`);
  const groups = {}; cats.forEach(c => (groups[c.group] ||= []).push(c));
  const slides = [
    { c: 's1', t: 'Каталог техники и товаров для дома', s: `${total} ${plural(total, ['товар', 'товара', 'товаров'])} с ценами и характеристиками в одном месте`, h: '#catalog', l: 'Открыть каталог' },
    lap && { c: 's2', t: 'Ноутбуки', s: `Выбирайте по процессору, памяти и экрану${lap.pmin ? ', цены от ' + money(lap.pmin) : ''}`, h: '/c/noutbuki/', l: 'Смотреть ноутбуки' },
    net && { c: 's3', t: 'Сетевое оборудование', s: 'Роутеры, коммутаторы, точки доступа и адаптеры', h: '/c/besprovodnye_marshrutizatory/', l: 'К сетевому оборудованию' },
    { c: 's4', t: 'Как выбрать', s: 'Короткие советы по выбору ноутбука, роутера и монитора', h: '/articles/kak-vybrat-noutbuk/', l: 'Читать советы' }
  ].filter(Boolean);
  const popular = [...cats].sort((a, b) => b.count - a.count).slice(0, 10);
  app.innerHTML = `<h1 style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);margin:0">Абисто каталог: цены и характеристики</h1><div class="sl"><button class="arr l" data-sc="hero:-1" aria-label="Назад">‹</button><div class="track" id="hero">${slides.map(s => `<div class="slide ${s.c}"><b>${esc(s.t)}</b><span>${esc(s.s)}</span><a class="btn" href="${s.h}">${esc(s.l)}</a></div>`).join('')}</div><button class="arr r" data-sc="hero:1" aria-label="Вперёд">›</button></div>
<div class="dots" id="dots">${slides.map((_, i) => `<i class="${i ? '' : 'on'}"></i>`).join('')}</div>
<h2>Популярные разделы</h2><div class="cgrid">${popular.map(ctile).join('')}</div>
<div id="rails"><div class="skel"></div></div>
<h2 id="catalog">Каталог</h2><div class="tiles">${Object.entries(groups).map(([g, l]) => `<div class="tile"><a class="gh" href="/g/${l[0].g}/"><span class="gi">${l.filter(c => c.img).slice(0, 4).map(c => `<img src="${esc(c.img)}" alt="" loading="lazy" onerror="this.style.visibility='hidden'">`).join('')}</span><b>${esc(g)}</b></a>${l.slice(0, 6).map(c => `<a href="/c/${c.slug}/" style="display:block;font-size:14px">${esc(c.name)}</a>`).join('')}<a href="/g/${l[0].g}/" class="mut" style="display:block;font-size:13px;margin-top:4px">Все ${l.length} →</a></div>`).join('')}</div>
<h2>Советы по выбору</h2><div class="tiles">${Object.entries(ARTICLES).map(([s, a]) => `<a class="tile" href="/articles/${s}/"><b>${esc(a.t)}</b><span class="mut">${esc(a.d)}</span></a>`).join('')}</div>
<p class="mut">Цены указаны на ${esc(updated || '')}, уточняйте при заказе.</p>`;
  autoplay('hero', 'dots');
  const rails = [['smartfony', 'Смартфоны'], ['noutbuki', 'Ноутбуки'], ['televizory', 'Телевизоры'], ['holodilniki', 'Холодильники'], ['monitory', 'Мониторы'], ['besprovodnye_marshrutizatory', 'Маршрутизаторы']].filter(([s]) => has(s)).slice(0, 4);
  const lists = await Promise.all(rails.map(([s]) => getCat(s).catch(() => [])));
  const rv = ls('rv', []);
  $('#rails').innerHTML = (rv.length ? `<h2>Недавно просмотренные</h2>${carousel(rv, 'rv')}` : '') + rails.map(([s, n], i) => {
    const l = lists[i].filter(r => r.price != null && r.thumb);
    const pick = l.length > 12 ? Array.from({ length: 12 }, (_, k) => l[Math.floor(k * l.length / 12)]) : l;
    return pick.length ? `<h2>${n} <a class="mut" href="/c/${s}/" style="font-size:14px">все ${has(s).count} →</a></h2>${carousel(pick.map(r => ({ id: r.id, cat: r.cat, name: r.name, price: r.price, thumb: r.thumb })), 'r' + i)}` : '';
  }).join('');
}

function autoplay(id, dotsId) {
  const t = document.getElementById(id); if (!t) return; const d = document.getElementById(dotsId);
  const upd = () => { const i = Math.round(t.scrollLeft / t.clientWidth); [...d.children].forEach((x, k) => x.classList.toggle('on', k === i)); };
  t.addEventListener('scroll', upd, { passive: true });
  let hold = false; t.addEventListener('pointerenter', () => hold = true); t.addEventListener('pointerleave', () => hold = false);
  const iv = setInterval(() => { if (!document.body.contains(t)) return clearInterval(iv); if (hold || document.hidden) return; const n = Math.round(t.scrollLeft / t.clientWidth) + 1; t.scrollTo({ left: n >= t.children.length ? 0 : n * t.clientWidth }); }, 6000);
}

const KEYPRI = /^(серия процессора|оперативная память|видеокарта|диагональ экрана|разрешение экрана|тип)$|процессор|оперативн|память|накопител|ssd|hdd|диагональ|разрешение|матриц|видеокарт|графическ|тип|назначение|цвет|мощность|объ[её]м|емкость|ёмкость|частота|интерфейс|материал|размер|страна/i;
function fgroup(title, name, entries, selected, open, pre) {
  const LIM = 8, cut = entries.length > LIM + 2;
  return `<details${open ? ' open' : ''}><summary>${esc(title)}</summary>${entries.length > 12 ? '<input class="fs" type="search" data-fs placeholder="Найти в списке" aria-label="Поиск">' : ''}<div class="fl${cut ? ' cut' : ''}">${entries.map(([v, n], i) => {
    const val = pre + v, on = selected.includes(val);
    return `<label${i >= LIM && !on ? ' class="x"' : ''}><input type="checkbox" name="${name}" value="${esc(val)}"${on ? ' checked' : ''}> ${esc(v)} <span class="mut">${n}</span></label>`;
  }).join('')}</div>${cut ? `<button type="button" class="more" data-more>Показать все ${entries.length}</button>` : ''}</details>`;
}
const PRIO = ['Серия процессора', 'Оперативная память', 'Ёмкость накопителя', 'Диагональ экрана', 'Разрешение экрана', 'Видеокарта', 'Тип'];
const prio = k => { const i = PRIO.indexOf(k); return i < 0 ? 99 : i; };
function facets(items) {
  const brands = {}; items.forEach(p => { if (p.brand && p.brand !== 'Другие') brands[p.brand] = (brands[p.brand] || 0) + 1; });
  const withSpec = items.filter(p => p.spec && p.spec.length).length;
  const map = {};
  items.forEach(p => Object.entries(flat(p)).forEach(([k, v]) => { if (v && v.length <= 40 && !/^(нет|да)$/i.test(v) || (v && /^(нет|да)$/i.test(v) && /wi-?fi|bluetooth|nfc|lan|hdmi|подсветк/i.test(k))) ((map[k] ||= {})[v] = (map[k][v] || 0) + 1); }));
  const specs = Object.entries(map).map(([k, vals]) => ({ k, vals, cov: Object.values(vals).reduce((a, b) => a + b, 0) / items.length, n: Object.keys(vals).length }))
    .filter(f => f.cov >= .12 && f.n >= 2 && f.n <= 40 && !/гаранти|артикул|парт|код|модель процессора|количество потоков|крышки|максимальная частота|слотов|конфигурация|^объ[её]м памяти$|^объем оперативной памяти$|модель видеокарты/i.test(f.k))
    .sort((a, b) => (prio(a.k) - prio(b.k)) || (KEYPRI.test(b.k) - KEYPRI.test(a.k)) || (b.cov - a.cov)).slice(0, 14);
  return { brands: Object.entries(brands).sort((a, b) => b[1] - a[1]), specs, withSpec };
}

async function groupPage(n) {
  const { cats } = await getIndex(), l = cats.filter(c => String(c.g) === String(n));
  if (!l.length) return notfound();
  const g = l[0].group, total = l.reduce((s, c) => s + c.count, 0);
  meta(`${g}: каталог товаров`, `${g}: ${l.length} разделов, ${total} товаров с ценами и характеристиками.`);
  app.innerHTML = `<div class="crumbs"><a href="/">Каталог</a> / ${esc(g)}</div><h1>${esc(g)}</h1><div class="mut" style="margin-bottom:10px">${l.length} разделов, ${total} ${plural(total, ['товар', 'товара', 'товаров'])}</div><div class="cgrid">${[...l].sort((a, b) => b.count - a.count).map(ctile).join('')}</div>`;
}

async function category(slug, qs) {
  const [{ cats }, items] = await Promise.all([getIndex(), getCat(slug).catch(() => null)]);
  const c = cats.find(x => x.slug === slug);
  if (!c || !items) return notfound();
  const prices = items.map(p => p.price).filter(v => v != null), lo = Math.floor(Math.min(...prices, 0) || 0), hi = Math.ceil(Math.max(...prices, 0) || 0);
  const F = items._F || (items._F = facets(items));
  meta(`${c.name}: купить, цены и характеристики`, `${c.name}: ${c.count} ${plural(c.count, ['товар', 'товара', 'товаров'])}${c.pmin ? ', цены от ' + money(c.pmin) : '.'} Фильтры по характеристикам, сравнение моделей.`);
  const st = { b: qs.getAll('b'), f: qs.getAll('f'), a: qs.get('a') || '', z: qs.get('z') || '', s: qs.get('s') || 'p', v: qs.get('v') || ls('view', 'list'), pg: +qs.get('page') || 1 };
  const sel = (arr, v) => arr.includes(v) ? ' checked' : '';
  app.innerHTML = `<div class="crumbs"><a href="/">Каталог</a> / <a href="/g/${c.g}/">${esc(c.group)}</a> / ${esc(c.name)}</div><h1>${esc(c.name)}</h1>
<div class="lay"><aside class="box flt" id="flt"><button class="btn line fbtn" id="fclose" style="margin-bottom:8px">Показать товары</button>
<details open><summary>Цена, р.</summary><div class="rng"><input type="number" id="a" placeholder="от ${lo}" value="${esc(st.a)}"><input type="number" id="z" placeholder="до ${hi}" value="${esc(st.z)}"></div></details>
${F.brands.length > 1 ? fgroup('Производитель', 'b', F.brands, st.b, true, '') : ''}
${F.specs.map((f, i) => fgroup(f.k, 'f', Object.entries(f.vals).sort((a, b) => b[1] - a[1]), st.f, i < 2 || st.f.some(x => x.startsWith(f.k + '::')), f.k + '::')).join('')}
${F.withSpec && F.withSpec < items.length ? `<p class="mut" style="font-size:12px">Характеристики указаны у ${F.withSpec} из ${items.length} товаров — фильтры по ним учитывают только их.</p>` : ''}
<button class="btn line" id="reset" style="margin-top:10px">Сбросить фильтры</button></aside>
<section><div class="bar"><button class="btn line fbtn" id="fopen">Фильтры</button><b id="cnt"></b><span class="sp1"></span>
<select id="s" aria-label="Сортировка"><option value="p">Сначала дешевле</option><option value="d">Сначала дороже</option><option value="n">По названию</option></select>
<button class="btn line" id="vw">${st.v === 'list' ? 'Плитка' : 'Список'}</button></div><div id="chips" class="chips sel"></div><div id="res"></div></section></div>`;
  $('#s').value = st.s;
  const read = () => ({
    b: [...document.querySelectorAll('input[name=b]:checked')].map(x => x.value), f: [...document.querySelectorAll('input[name=f]:checked')].map(x => x.value),
    a: $('#a').value, z: $('#z').value, s: $('#s').value, v: st.v, pg: st.pg
  });
  const apply = (S, push) => {
    let l = items.filter(p => {
      if (S.b.length && !S.b.includes(p.brand)) return false;
      const a = +S.a || 0, z = +S.z || 1e12; if ((S.a || S.z) && (p.price == null || p.price < a || p.price > z)) return false;
      const byK = {}; S.f.forEach(x => { const [k, v] = x.split('::'); (byK[k] ||= []).push(v); });
      return Object.entries(byK).every(([k, vs]) => vs.includes(flat(p)[k]));
    });
    l = [...l].sort((x, y) => S.s === 'n' ? x.name.localeCompare(y.name, 'ru') : (x.price == null) - (y.price == null) || (S.s === 'd' ? y.price - x.price : x.price - y.price));
    const pages = Math.max(1, Math.ceil(l.length / PER)), page = Math.min(S.pg, pages);
    const q = new URLSearchParams(); S.b.forEach(x => q.append('b', x)); S.f.forEach(x => q.append('f', x));
    if (S.a) q.set('a', S.a); if (S.z) q.set('z', S.z); if (S.s !== 'p') q.set('s', S.s);
    const mk = n => { const r = new URLSearchParams(q); if (n > 1) r.set('page', n); const t = r.toString(); return `/c/${slug}/` + (t ? '?' + t : ''); };
    history[push ? 'pushState' : 'replaceState']({}, '', mk(page));
    $('#cnt').textContent = `Найдено: ${l.length}`;
    const ch = [];
    if (S.a || S.z) ch.push(['p', '', `Цена${S.a ? ' от ' + S.a : ''}${S.z ? ' до ' + S.z : ''}`]);
    S.b.forEach(x => ch.push(['b', x, x])); S.f.forEach(x => ch.push(['f', x, x.replace('::', ': ')]));
    $('#chips').innerHTML = ch.length ? ch.map(([t, v, tx]) => `<button type="button" class="chip" data-rm="${t}" data-v="${esc(v)}">${esc(tx)} ✕</button>`).join('') + '<button type="button" class="chip clr" data-rm="all">Сбросить всё</button>' : '';
    $('#res').innerHTML = (l.length ? `<div class="${S.v === 'list' ? 'list' : 'grid'}">${l.slice((page - 1) * PER, page * PER).map(card).join('')}</div>` + pagination(page, pages, mk) : '<div class="box">Ничего не найдено. Измените фильтры.</div>');
  };
  apply(st, false);
  const flt = $('#flt');
  flt.addEventListener('change', () => { st.pg = 1; apply(read(), false); });
  flt.addEventListener('input', e => { if (e.target.type === 'number') { st.pg = 1; apply(read(), false); } });
  $('#s').addEventListener('change', () => { st.pg = 1; apply(read(), false); });
  $('#reset').addEventListener('click', () => nav(`/c/${slug}/`));
  $('#chips').addEventListener('click', e => {
    const b = e.target.closest('[data-rm]'); if (!b) return;
    if (b.dataset.rm === 'all') return nav(`/c/${slug}/`);
    if (b.dataset.rm === 'p') { $('#a').value = ''; $('#z').value = ''; }
    else document.querySelectorAll(`input[name=${b.dataset.rm}]`).forEach(x => { if (x.value === b.dataset.v) x.checked = false; });
    st.pg = 1; apply(read(), false);
  });
  flt.addEventListener('click', e => { const m = e.target.closest('[data-more]'); if (!m) return; const fl = m.previousElementSibling; const cut = fl.classList.toggle('cut'); m.textContent = cut ? `Показать все ${fl.children.length}` : 'Свернуть'; });
  flt.addEventListener('input', e => { if (!e.target.dataset.fs) return; const q = e.target.value.trim().toLowerCase(), fl = e.target.nextElementSibling; fl.classList.toggle('cut', false); [...fl.children].forEach(l => { l.hidden = !!q && !l.textContent.toLowerCase().includes(q); }); });
  $('#vw').addEventListener('click', () => { st.v = st.v === 'list' ? 'grid' : 'list'; lsSet('view', st.v); $('#vw').textContent = st.v === 'list' ? 'Плитка' : 'Список'; apply(read(), false); });
  $('#fopen').addEventListener('click', () => flt.classList.add('open')); $('#fclose').addEventListener('click', () => { flt.classList.remove('open'); scrollTo(0, 0); });
  $('#res').addEventListener('click', e => { const a = e.target.closest('[data-pg]'); if (a) { e.preventDefault(); st.pg = +a.dataset.pg; apply(read(), true); scrollTo({ top: 0 }); } });
}

function priceHist(h) {
  if (h.length < 2) return '';
  const ps = h.map(x => x[1]), lo = Math.min(...ps), hi = Math.max(...ps), W = 260, H = 60;
  const X = i => 6 + i * (W - 12) / (h.length - 1), Y = v => hi === lo ? H / 2 : H - 8 - (v - lo) * (H - 16) / (hi - lo);
  return `<h3 style="margin-top:14px">История цены</h3><svg viewBox="0 0 ${W} ${H}" width="100%" style="max-width:300px" role="img" aria-label="График цены"><polyline fill="none" stroke="currentColor" stroke-width="2" points="${h.map((x, i) => X(i) + ',' + Y(x[1])).join(' ')}"/>${h.map((x, i) => `<circle cx="${X(i)}" cy="${Y(x[1])}" r="3" fill="currentColor"/>`).join('')}</svg><div class="mut">${h.slice(-4).map(x => esc(x[0]) + ': ' + money(x[1])).join(' → ')}</div>`;
}
/* готовая страница товара (scraper/prerender.py): описание, статья, заголовок и разметка берутся из неё */
const grab = d => { const a = d.getElementById('about'); return a && { k: a.dataset.k, html: a.outerHTML, title: d.title, desc: (d.querySelector('meta[name=description]') || {}).content, ld: [...d.querySelectorAll('script[data-ld]')].map(x => x.textContent) }; };
const BOOT = grab(document);
const ownPage = async k => BOOT && BOOT.k === k ? BOOT : fetch(`/p/${k.replace(':', '/')}/`).then(r => r.ok ? r.text() : '').then(t => t ? grab(new DOMParser().parseFromString(t, 'text/html')) : null).catch(() => null);
async function product(cat, id) {
  const [{ cats }, items] = await Promise.all([getIndex(), getCat(cat).catch(() => null)]);
  const c = cats.find(x => x.slug === cat), p = items && items.find(x => String(x.id) === String(id));
  if (!p) return notfound();
  lsSet('rv', [{ id: p.id, cat, name: p.name, price: p.price, thumb: p.thumb }, ...ls('rv', []).filter(x => !(x.cat === cat && x.id === p.id))].slice(0, 12));
  const k = key(cat, p.id), ph = p.photos && p.photos.length ? p.photos : [img(p)];
  const own = c.p ? await ownPage(k) : null;
  if (own) { meta(own.title, own.desc); document.title = own.title; own.ld.forEach(t => ld(JSON.parse(t))); } else {
  meta(p.name, `${p.name}: цена ${p.price == null ? 'уточняется' : money(p.price)}, характеристики и фото.${keySpecs(p).length ? ' ' + keySpecs(p).map(([a, b]) => a + ': ' + b).join(', ') + '.' : ''}`);
  ld({ '@context': 'https://schema.org', '@type': 'Product', name: p.name, image: ph.map(x => new URL(x, location.origin).href), sku: p.code, brand: p.brand ? { '@type': 'Brand', name: p.brand } : undefined, offers: p.price == null ? undefined : { '@type': 'Offer', priceCurrency: 'BYN', price: p.price, availability: 'https://schema.org/InStock' } });
  }
  const near = items.filter(x => x.id !== p.id && x.price != null && p.price != null).sort((a, b) => Math.abs(a.price - p.price) - Math.abs(b.price - p.price)).slice(0, 12);
  const sums = keySpecs(p);
  const { updated } = await getIndex();
  const hist = await fetch(`/data/h/${cat}.json`).then(r => r.ok ? r.json() : {}).catch(() => ({}));
  const hp = hist[String(p.id)] || [];
  app.innerHTML = `<div class="crumbs"><a href="/">Каталог</a> / <a href="/g/${c.g}/">${esc(c.group)}</a> / <a href="/c/${cat}/">${esc(c.name)}</a></div><h1>${esc(p.name)}</h1>
<div class="prod"><div><img class="big" id="big" src="${esc(ph[0])}" alt="${esc(p.name)}, фото 1" onerror="this.src='${PH}'">${ph.length > 1 ? `<div class="th">${ph.map((x, i) => `<img src="${esc(x)}" data-big="${esc(x)}" class="${i ? '' : 'on'}" alt="${esc(p.name)}, фото ${i + 1}">`).join('')}</div>` : ''}</div>
<div><div class="box"><div class="mut">Код: ${esc(p.code || p.id)}${p.brand ? ' · ' + esc(p.brand) : ''}${p.warranty ? ' · гарантия ' + esc(p.warranty) : ''}</div>
<div class="price">${p.price == null ? 'Цена уточняется' : money(p.price)}</div><div class="mut">Цена на ${esc(updated || '')}, уточняйте при заказе</div>
${priceHist(hp)}<h3 style="margin-top:14px">Предложения магазинов</h3><table><tr><th>Магазин</th><th>Цена</th></tr><tr><td>abi1</td><td><b>${money(p.price)}</b></td></tr></table>
<div class="bar" style="margin:12px 0 0"><button class="btn" data-cart="${k}" data-ci="${esc(JSON.stringify({ cat, id: p.id, name: p.name, price: p.price, thumb: p.thumb }))}">В корзину</button><label class="cmpl"><input type="checkbox" data-cmp="${k}"${cmp.includes(k) ? ' checked' : ''}> Сравнить</label><button class="btn line" data-fav="${k}">${fav.includes(k) ? '♥ В избранном' : '♡ В избранное'}</button></div></div>
${sums.length ? `<div class="box" style="margin-top:12px"><h3>Кратко</h3><div>${sums.map(([a, b]) => `<div><span class="mut">${esc(a)}:</span> ${esc(b)}</div>`).join('')}</div></div>` : ''}</div></div>
<h2>Характеристики</h2>${p.spec && p.spec.length ? `<div class="box scroll"><table>${p.spec.map(([g, rows]) => `<tr class="gh"><th colspan="2">${esc(g)}</th></tr>` + rows.map(([a, b]) => `<tr><th>${esc(a)}</th><td>${esc(b)}</td></tr>`).join('')).join('')}</table></div>` : '<div class="box mut">Характеристики уточняются.</div>'}
${own ? own.html : ''}
${near.length ? `<h2>Похожие товары</h2>${carousel(near, 'sim')}` : ''}`;
  app.querySelectorAll('[data-big]').forEach(t => t.addEventListener('click', () => { $('#big').src = t.dataset.big; app.querySelectorAll('.th img').forEach(x => x.classList.toggle('on', x === t)); }));
  $('#big').addEventListener('click', () => { const lb = document.createElement('div'); lb.className = 'lb'; lb.innerHTML = `<img src="${esc($('#big').src)}" alt="">`; lb.onclick = () => lb.remove(); document.body.appendChild(lb); });
  const fb = app.querySelector('button[data-fav]'); fb.addEventListener('click', () => { toggleFav(k); fb.textContent = fav.includes(k) ? '♥ В избранном' : '♡ В избранное'; });
}

async function comparePage() {
  meta('Сравнение товаров', 'Сравнение характеристик выбранных товаров.');
  if (!cmp.length) { app.innerHTML = '<h1>Сравнение</h1><div class="box">Отметьте товары галочкой «Сравнить».</div>'; return; }
  const l = (await Promise.all(cmp.map(async k => { const [c, id] = k.split(':'); const it = await getCat(c).catch(() => []); return it.find(x => String(x.id) === id); }))).filter(Boolean);
  const keys = [...new Set(l.flatMap(p => Object.keys(flat(p))))];
  const only = ls('onlydiff', false);
  app.innerHTML = `<h1>Сравнение</h1><div class="bar"><label class="cmpl"><input type="checkbox" id="od"${only ? ' checked' : ''}> Только различия</label></div>
<div class="box scroll"><table><tr><th></th>${l.map(p => `<td><a href="/p/${p.cat}/${p.id}/"><b>${esc(p.name)}</b></a><br><img src="${esc(img(p))}" alt="" style="width:90px;height:90px;object-fit:contain;background:#fff"></td>`).join('')}</tr>
<tr><th>Цена</th>${l.map(p => `<td><b>${money(p.price)}</b></td>`).join('')}</tr>
${keys.map(k => { const d = new Set(l.map(p => flat(p)[k] || '—')).size > 1; return `<tr class="${d ? 'diff' : 'same'}"${only && !d ? ' hidden' : ''}><th>${esc(k)}</th>${l.map(p => `<td>${esc(flat(p)[k] || '—')}</td>`).join('')}</tr>`; }).join('')}</table></div><p class="mut">Жёлтым выделены различия.</p>`;
  $('#od').addEventListener('change', e => { lsSet('onlydiff', e.target.checked); document.querySelectorAll('tr.same').forEach(r => r.hidden = e.target.checked); });
}


function cartPage() {
  meta('Корзина', 'Заявка на заказ товаров из каталога.');
  const items = Object.entries(cart), total = items.reduce((s, [, x]) => s + (x.price || 0) * x.q, 0);
  app.innerHTML = `<h1>Корзина</h1>${items.length ? `<div class="box scroll"><table><tr><th>Товар</th><th>Цена</th><th>Кол-во</th><th>Сумма</th><th></th></tr>${items.map(([k, x]) => `<tr><td><a href="/p/${x.cat}/${x.id}/">${esc(x.name)}</a></td><td>${x.price == null ? '—' : money(x.price)}</td><td><button class="btn line" data-q="${k}:-1">−</button> ${x.q} <button class="btn line" data-q="${k}:1">+</button></td><td>${x.price == null ? '—' : money(x.price * x.q)}</td><td><button class="btn line" data-q="${k}:0" aria-label="Убрать">×</button></td></tr>`).join('')}</table></div>
<p class="price">Итого: ${money(total)}</p><div class="box" style="max-width:480px"><h3>Заявка на заказ</h3><p class="mut">Оформление пока без оплаты на сайте: заявка уходит продавцу в Telegram, он подтвердит наличие и цену.</p>
<label>Имя<br><input id="co-n" class="inp" autocomplete="name" style="width:100%"></label><br><label>Телефон<br><input id="co-p" class="inp" type="tel" autocomplete="tel" placeholder="+375 ..." style="width:100%"></label><br><label>Комментарий<br><textarea id="co-c" class="inp" rows="2" style="width:100%"></textarea></label>
<p><button class="btn" id="co-go">Отправить заявку в Telegram</button></p><div class="mut" id="co-msg"></div></div>` : '<div class="box">Корзина пуста. Нажмите «В корзину» на странице товара.</div>'}`;
}
function sendOrder() {
  const n = ($('#co-n').value || '').trim(), p = ($('#co-p').value || '').trim(), c = ($('#co-c').value || '').trim(), msg = $('#co-msg');
  if (!n || p.replace(/\D/g, '').length < 9) { msg.textContent = 'Укажите имя и телефон.'; return; }
  const items = Object.values(cart), total = items.reduce((s, x) => s + (x.price || 0) * x.q, 0);
  const text = ['Заявка с catalog.abisto.by', `Имя: ${n}`, `Телефон: ${p}`, c && `Комментарий: ${c}`, '', ...items.map((x, i) => `${i + 1}. ${x.name} — ${x.q} шт. × ${x.price == null ? 'цена уточняется' : money(x.price)}\n${location.origin}/p/${x.cat}/${x.id}/`), '', `Итого: ${money(total)}`].filter(x => x !== false && x !== '' || x === '').join('\n');
  const done = () => { msg.innerHTML = 'Текст заявки скопирован. В открывшемся Telegram вставьте его в чат и отправьте. Если чат не открылся, <a href="' + TG + '" target="_blank" rel="noopener">откройте его вручную</a>.'; };
  (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(done, () => { msg.innerHTML = 'Скопируйте текст и отправьте в Telegram:<br><textarea class="inp" rows="8" style="width:100%" readonly>' + esc(text) + '</textarea>'; });
  window.open(TG, '_blank', 'noopener');
}

/* ---------- конфигуратор компьютера и страница «Как заказать» ---------- */
const CFG = [['processory', 'Процессор'], ['materinskie_platy', 'Материнская плата'], ['operativnaya_pamyat', 'Оперативная память'], ['videokarty', 'Видеокарта'], ['ssd', 'SSD'], ['zhestkie_diski', 'Жёсткий диск'], ['bloki_pitaniya', 'Блок питания'], ['korpusa', 'Корпус'], ['sistemy_ohlazhdeniya', 'Охлаждение']];
let cfgSel = ls('cfg', {});
async function configuratorPage() {
  meta('Конфигуратор компьютера', 'Соберите компьютер из комплектующих каталога: выберите процессор, плату, память, видеокарту и другие части, посмотрите итоговую цену и отправьте заявку.');
  const lists = await Promise.all(CFG.map(([s]) => getCat(s).catch(() => [])));
  const rows = CFG.map(([s, n], i) => {
    const items = lists[i].filter(p => p.price != null);
    const cur = cfgSel[s];
    return `<tr><th>${n}</th><td><select data-cfg="${s}" style="max-width:100%"><option value="">— не выбрано —</option>${items.slice(0, 400).map(p => `<option value="${p.id}"${String(cur) === String(p.id) ? ' selected' : ''}>${esc(p.name.slice(0, 90))} — ${money(p.price)}</option>`).join('')}</select></td><td id="cfg-p-${s}"></td></tr>`;
  }).join('');
  app.innerHTML = `<h1>Конфигуратор компьютера</h1><p class="mut">Выберите комплектующие из каталога (в списке до 400 самых дешёвых товаров каждой категории; остальные ищите через поиск). Совместимость деталей (сокет, тип памяти, мощность блока питания, размеры) автоматически не проверяется: сверяйте по характеристикам.</p>
<div class="box scroll"><table>${rows}</table></div><p class="price" id="cfg-total"></p><p><button class="btn" id="cfg-add">Добавить сборку в корзину</button> <button class="btn line" id="cfg-clr">Сбросить</button></p><div class="mut" id="cfg-msg"></div>`;
  window._cfgLists = Object.fromEntries(CFG.map(([s], i) => [s, lists[i]]));
  cfgTotal();
}
function cfgPicked() {
  return CFG.map(([s]) => { const p = (window._cfgLists[s] || []).find(x => String(x.id) === String(cfgSel[s])); return p ? [s, p] : null; }).filter(Boolean);
}
function cfgTotal() {
  const picked = cfgPicked(), sum = picked.reduce((t, [, p]) => t + p.price, 0);
  CFG.forEach(([s]) => { const e = $('#cfg-p-' + s), p = (picked.find(x => x[0] === s) || [])[1]; if (e) e.innerHTML = p ? `<a href="/p/${s}/${p.id}/">${money(p.price)}</a>` : ''; });
  const t = $('#cfg-total'); if (t) t.textContent = picked.length ? `Итого: ${money(sum)} (${picked.length} из ${CFG.length} позиций)` : 'Выберите комплектующие.';
}
function infoPage() {
  meta('Как заказать', 'Как оформить заявку на товар из каталога Абисто, способы связи, оплата и доставка.');
  app.innerHTML = `<h1>Как заказать</h1><div class="box"><ol><li>Добавьте товары в корзину на странице товара или соберите компьютер в <a href="/configurator">конфигураторе</a>.</li><li>В корзине укажите имя и телефон. Заявка скопируется и откроет чат в Telegram: вставьте текст и отправьте.</li><li>Продавец подтвердит наличие, итоговую цену, способ оплаты и доставки.</li></ol></div>
<h2>Оплата и доставка</h2><div class="box">Условия оплаты и доставки согласует продавец при подтверждении заявки. Цены в каталоге справочные, указаны на дату обновления данных и могут отличаться.</div>
<h2>Контакты</h2><div class="box"><a href="${TG}" target="_blank" rel="noopener">Telegram: +375 44 731-91-03</a></div>
<h2>О каталоге</h2><div class="box">Абисто каталог собирает цены, характеристики и фото товаров по категориям, позволяет сравнивать товары, отмечать избранное, смотреть историю цен и отправлять заявки. Фото принадлежат их правообладателям.</div>`;
}

async function favPage() {
  meta('Избранное', 'Избранные товары.');
  const l = (await Promise.all(fav.map(async k => { const [c, id] = k.split(':'); const it = await getCat(c).catch(() => []); return it.find(x => String(x.id) === id); }))).filter(Boolean);
  app.innerHTML = `<h1>Избранное</h1>${l.length ? `<div class="grid">${l.map(card).join('')}</div>` : '<div class="box">Пока пусто. Нажмите ♥ на карточке товара.</div>'}`;
}

async function searchPage(q) {
  meta(`Поиск: ${q}`, `Результаты поиска по запросу «${q}».`);
  const all = await getSearch(), words = q.toLowerCase().split(/\s+/).filter(Boolean);
  const r = all.filter(x => words.every(w => x[2].toLowerCase().includes(w))).slice(0, 120).map(x => ({ id: x[0], cat: x[1], name: x[2], price: x[3], thumb: x[4] }));
  app.innerHTML = `<h1>Поиск: ${esc(q)}</h1>${r.length ? `<div class="mut" style="margin-bottom:8px">Найдено: ${r.length}${r.length === 120 ? '+' : ''}</div><div class="grid">${r.map(card).join('')}</div>` : '<div class="box">Ничего не найдено.</div>'}`;
}

function article(s) {
  const a = ARTICLES[s]; if (!a) return notfound();
  meta(a.t, a.d);
  app.innerHTML = `<div class="crumbs"><a href="/">Каталог</a> / Советы</div><div class="art"><h1>${esc(a.t)}</h1><ul>${a.b.map(x => `<li>${esc(x)}</li>`).join('')}</ul><p><a class="btn" href="/c/${a.cat}/">Смотреть товары</a></p></div>`;
}
function notfound() { meta('Страница не найдена', ''); app.innerHTML = '<h1>Страница не найдена</h1><p><a href="/">Вернуться в каталог</a></p>'; }

/* ---------- маршрутизация ---------- */
async function route() {
  const p = decodeURIComponent(location.pathname).replace(/\/+$/, '') || '/', qs = new URLSearchParams(location.search), m = p.split('/');
  $('#mega').hidden = true; $('#sug').hidden = true;
  try {
    if (p === '/') await home();
    else if (m[1] === 'g' && m[2]) await groupPage(m[2]);
    else if (m[1] === 'c' && m[2]) await category(m[2], qs);
    else if (m[1] === 'p' && m[2] && m[3]) await product(m[2], m[3]);
    else if (p === '/compare') await comparePage();
    else if (p === '/favorites') await favPage();
    else if (p === '/cart') cartPage();
    else if (p === '/configurator') await configuratorPage();
    else if (p === '/info') infoPage();
    else if (p === '/search') await searchPage(qs.get('q') || '');
    else if (m[1] === 'articles' && m[2]) article(m[2]);
    else notfound();
  } catch (e) { console.error(e); app.innerHTML = '<h1>Не удалось загрузить данные</h1><p>Попробуйте обновить страницу.</p>'; }
  counters();
}
function nav(u) { history.pushState({}, '', u); route(); scrollTo(0, 0); }
addEventListener('popstate', route);
document.addEventListener('click', e => {
  const sc = e.target.closest('[data-sc]'); if (sc) { const [id, d] = sc.dataset.sc.split(':'), t = document.getElementById(id); t.scrollBy({ left: +d * (id === 'hero' ? t.clientWidth : 460) }); return; }
  const ac = e.target.closest('[data-cart]'); if (ac) { addCart(ac.dataset.cart, JSON.parse(ac.dataset.ci)); ac.textContent = 'Добавлено ✓'; setTimeout(() => ac.textContent = 'В корзину', 1500); return; }
  const qb = e.target.closest('[data-q]'); if (qb) { const s = qb.dataset.q, i = s.lastIndexOf(':'), k = s.slice(0, i), d = s.slice(i + 1); if (!cart[k]) return; if (+d === 0 || cart[k].q + +d < 1) delete cart[k]; else cart[k].q += +d; cartSave(); cartPage(); return; }
  if (e.target.id === 'co-go') { sendOrder(); return; }
  if (e.target.id === 'cfg-clr') { cfgSel = {}; lsSet('cfg', cfgSel); configuratorPage(); return; }
  if (e.target.id === 'cfg-add') { const pk = cfgPicked(); if (!pk.length) { $('#cfg-msg').textContent = 'Сначала выберите комплектующие.'; return; } pk.forEach(([s, p]) => addCart(key(s, p.id), { cat: s, id: p.id, name: p.name, price: p.price, thumb: p.thumb })); $('#cfg-msg').innerHTML = 'Добавлено в корзину. <a href="/cart">Перейти в корзину</a>'; return; }
  const f = e.target.closest('[data-fav]'); if (f && f.tagName === 'BUTTON' && f.classList.contains('fav')) { toggleFav(f.dataset.fav); return; }
  if (e.target.id === 'clr') { e.preventDefault(); cmp = []; lsSet('cmp', cmp); counters(); document.querySelectorAll('[data-cmp]').forEach(x => x.checked = false); if (location.pathname === '/compare') route(); return; }
  if (!e.target.closest('.sbox')) $('#sug').hidden = true;
  if (!e.target.closest('#mega,#cbtn')) $('#mega').hidden = true;
  const a = e.target.closest('a[href]'); if (!a || a.target || e.ctrlKey || e.metaKey || e.shiftKey || a.dataset.pg) return;
  const u = new URL(a.href, location.href); if (u.origin !== location.origin) return;
  if (u.hash && u.pathname === location.pathname) return;
  if (!/^\/(c|g|p|compare|favorites|cart|configurator|info|search|articles)?(\/|$)/.test(u.pathname) && u.pathname !== '/') return;
  e.preventDefault(); nav(u.pathname + u.search + u.hash);
});
document.addEventListener('change', e => { const c = e.target.dataset && e.target.dataset.cmp; if (c) { if (!toggleCmp(c, e.target.checked)) e.target.checked = false; } });
$('#cbtn').addEventListener('click', () => { $('#mega').hidden = !$('#mega').hidden; });
$('#q').addEventListener('input', e => { clearTimeout(sT); sT = setTimeout(() => suggest(e.target.value), 150); });
$('#q').addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.value.trim()) nav('/search?q=' + encodeURIComponent(e.target.value.trim())); });
$('#theme').addEventListener('click', () => { const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'; document.documentElement.dataset.theme = t; lsSet('theme', t); });
document.documentElement.dataset.theme = ls('theme', matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
buildMega().catch(() => { }); route();
document.addEventListener('change', e => { const s = e.target.dataset && e.target.dataset.cfg; if (s) { cfgSel[s] = e.target.value || undefined; lsSet('cfg', cfgSel); cfgTotal(); } });
