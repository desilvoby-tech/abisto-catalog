"""Тексты страниц товаров для поисковиков: описание, статья, варианты, сравнение цен, вопросы и ответы, ключевые слова, alt.
Всё берётся из данных каталога: характеристики, название, цена. Чего в данных нет, то не выдумывается, а выносится в «Что уточнить».
Когда в data/c/<раздел>.json появятся новые характеристики, тексты дополнятся сами. Подключает scraper/prerender.py."""
import collections, html, re, zlib
SITE = 'https://catalog.abisto.by'
# раздел: (вид в ед. числе, род. мн., вин. ед., статья-совет)
CATS = {
    'smartfony': ('смартфон', 'смартфонов', 'смартфон', 'kak-vybrat-smartfon'),
    'noutbuki': ('ноутбук', 'ноутбуков', 'ноутбук', 'kak-vybrat-noutbuk'),
    'televizory': ('телевизор', 'телевизоров', 'телевизор', 'kak-vybrat-televizor'),
    'holodilniki': ('холодильник', 'холодильников', 'холодильник', 'kak-vybrat-holodilnik'),
    'stiralnye_mashiny': ('машина', 'машин', 'машину', None),
}
def tidy(s): return re.sub(r'(\d)\.(\d)(?=\d?″)', r'\1,\2', re.sub(r'(?<!\.)\.\.(?!\.)', '.', s))
e = lambda s: html.escape(str(s), True)
def money(v): return f'{v:,.2f}'.replace(',', '\u00a0').replace('.', ',') + '\u00a0р.'
def plural(n, a='товар товара товаров'):
    a = a.split(); return f'{n} ' + a[0 if n % 10 == 1 and n % 100 != 11 else 1 if 2 <= n % 10 <= 4 and not 10 <= n % 100 < 20 else 2]
def pick(p, salt, *v): return v[zlib.crc32(f'{p["id"]}{salt}'.encode()) % len(v)]
def unit(v, u): return f'{v}\u00a0{u}' if re.fullmatch(r'[\d\s.,]+', v or '') else (v or '')
def num(v):
    m = re.search(r'\d+(?:[.,]\d+)?', (v or '').replace(' ', '').replace('\u00a0', '')); return float(m[0].replace(',', '.')) if m else None
def g(x): return f'{x:g}'.replace('.', ',')
def cap(s): return s[:1].upper() + s[1:]

TWO = {'Schaub': 'Schaub Lorenz', 'Lorenz': 'Schaub Lorenz', 'Zigmund': 'Zigmund & Shtain', 'General': 'General'}
ALIAS = {'cyborg': 'MSI', 'venture': 'MSI', 'pulse': 'MSI', 'megabook': 'Tecno', 'сма': 'ATLANT', 'evo': '', 'ground': '', 'max': '', 'pro': '', 'side': '', 'другие': '', 'h': '', 'wm': '', 'nova': ''}
def brand(p, known):
    b = p.get('brand') or ''
    if b.lower() in ALIAS or (re.search(r'\d', b) and re.search(r'[A-Za-z]', b)):
        t = ALIAS.get(b.lower(), '')
        low = {w.lower() for w in re.split(r'[\s/()]+', p['name'])}
        b = t or next((k for k in known if k.lower() in low), '')
    if not b:
        w = short(p['name']).split()[0]
        if re.fullmatch(r'[A-ZА-ЯЁ][A-Za-zА-Яа-яё-]{2,}', w): b = w
    return TWO.get(b, b)

TYPE = re.compile(r'^((?:(?:[А-ЯЁа-яё][а-яё-]*|OLED|QLED|MiniLED|miniLED|RGB|ЖК)\s+)*?(?:[а-яё]+-)?(?:телефон|смартфон|ноутбук(?: 2-в-1)?|телевизор|холодильник(?: side by side)?|машина(?: с вертикальной загрузкой| для отжима)?|шкаф|станция|центрифуга|морозильник|камера))\s+', re.I)
def short(n):
    m = TYPE.match(n); return n[m.end():] if m else n

DIAG = '19 20 22 24 27 28 32 39 40 42 43 48 49 50 55 58 60 65 70 75 77 82 83 85 86 97 98 100 110 115 116'.split()
D = '|'.join(sorted(DIAG, key=len, reverse=True))
def diag_name(n):
    for r in (r'(\d{2,3}(?:\.\d)?)\s?["″”]', rf'(?:UE|QE|LT-|VT-|OLED)({D})(?!\d)', rf'(?<![\w.])({D})(?=[A-Za-zА-Я]|\s|$|/)', rf'(?<![A-Za-z])[A-Z]{{1,5}}-?({D})(?=[A-Z])', rf'(?<!\d)({D})(?!\d)'):
        m = re.search(r, n)
        if m: return m[1]

def facts(p):
    """важные параметры: {ключ: значение}; берутся из характеристик и названия"""
    n, c = p['name'], p['cat']
    s = {k: v for gr in (p.get('spec') or []) for k, v in gr[1] if v}
    G = lambda *k: next((s[x] for x in k if s.get(x) and s[x] not in ('Нет', 'Да')), '')
    yes = lambda k: s.get(k) not in (None, 'Нет', '')
    f = collections.OrderedDict(); put = lambda k, v: f.__setitem__(k, v) if v else None
    if c == 'smartfony':
        m = re.search(r'(\d+)\s?GB\s*/\s*(\d+)\s?(GB|TB)', n, re.I); m2 = re.search(r'\b(\d+)\s?(GB|TB)\b', n, re.I)
        if m: put('ram', m[1] + '\u00a0ГБ'); put('rom', m[2] + ('\u00a0ТБ' if m[3].upper() == 'TB' else '\u00a0ГБ'))
        elif m2: put('rom', m2[1] + ('\u00a0ТБ' if m2[2].upper() == 'TB' else '\u00a0ГБ'))
        par = [x.strip() for y in re.findall(r'\(([^()]*[а-яё][^()]*)\)', n) for x in y.split(',')]
        col = [x for x in par if 'верси' not in x and 'вилка' not in x]; put('color', col[-1].lower() if col else G('Цвет задней крышки'))
        if re.search('международн', n): f['intl'] = 1
        if re.search(r'Dual e-?sim', n, re.I): f['esim2'] = 1
        elif re.search(r'Dual SIM', n, re.I): f['sim2'] = 1
        if re.search(r'\b5G\b', n): f['5g'] = 1
        put('screen', unit(G('Размер экрана'), '″').replace('\u00a0″', '″')); put('res', G('Разрешение экрана')); put('tech', G('Технология экрана')); put('hz', unit(G('Частота обновления экрана'), 'Гц'))
        put('bat', unit(G('Емкость аккумулятора'), 'мА·ч')); put('chg', unit(G('Мощность зарядки'), 'Вт')); put('cam', G('Основной блок камер')); put('front', G('Фронтальная камера'))
        put('cpu', G('Процессор')); put('os', G('Версия ОС на момент выхода', 'Операционная система')); put('ip', G('Пыле- и влагозащита')); put('sd', G('Максимальная емкость карты памяти')); put('w', G('Вес'))
        if re.search('без NFC', n, re.I): f['nfc'] = 'нет'
        elif re.search(r'\bNFC\b', n): f['nfc'] = 'есть'
        elif 'NFC' in s: f['nfc'] = 'есть' if yes('NFC') else 'нет'
    elif c == 'noutbuki':
        put('kind', 'игровой' if re.search('игровой', n, re.I) or s.get('Тип') == 'игровой' else '2-в-1' if re.search(r'2-в-1|2-in-1|flip', n, re.I) else G('Тип'))
        put('cpu', G('Модель процессора', 'Процессор') or (lambda m: 'Apple ' + m[1] if m and 'MacBook' in n else '')(re.search(r'\b(M\d(?: Pro| Max)?)\b', n))); put('cores', G('Суммарное количество ядер'))
        put('ram', unit(G('Объем оперативной памяти', 'Объём памяти'), 'ГБ')); put('ramt', G('Тип оперативной памяти'))
        ssd = unit(G('Емкость накопителя', 'Ёмкость накопителя'), 'ГБ'); put('ssd', {'1024 ГБ': '1\u00a0ТБ', '2048 ГБ': '2\u00a0ТБ'}.get(ssd.replace('\u00a0', ' '), ssd))
        gp = s.get('Модель видеокарты', ''); put('gpu', 'встроенная' if re.search('встро', gp) or (s.get('Дискретная графика') == 'Нет') else gp if gp not in ('Да', 'Нет') else '')
        put('screen', unit(G('Диагональ экрана'), '″').replace('\u00a0″', '″') or (lambda m: m[1] + '″' if m else '')(re.search(r'(\d{2}(?:\.\d)?)"', n)))
        put('res', G('Разрешение экрана')); put('tech', G('Технология экрана')); put('hz', unit(G('Частота матрицы'), 'Гц')); w = num(G('Вес')); put('w', g(round(w / 1000, 2)) + '\u00a0кг' if w and w > 300 else '')
        put('os', s.get('Операционная система')); put('bat', G('Запас энергии')); put('usbc', G('Всего USB Type C')); put('kb', '' if 'Подсветка клавиатуры' not in s else 'есть' if yes('Подсветка клавиатуры') else 'нет'); put('color', G('Цвет корпуса'))
        if 'Заводская «кириллица» на клавишах' in s: f['_ok'] = 1; f['kir'] = 'есть' if yes('Заводская «кириллица» на клавишах') else 'нет'
        if 'LAN' in s: f['lan'] = 'есть' if yes('LAN') else 'нет'
        m = re.search(r'\b(202[4-9])\b', n); put('year', m and m[1])
    elif c == 'televizory':
        d = G('Диагональ экрана') or diag_name(n); put('screen', d and d + '″'); f['_named'] = not G('Диагональ экрана')
        put('tech', next((t for t, r in (('RGB miniLED', r'RGB mini'), ('MiniLED', r'mini\s?LED'), ('OLED', r'\bOLED'), ('QLED', r'QLED'), ('NanoCell', r'NANO\b|NanoCell')) if re.search(r, n, re.I)), '') or G('Тип'))
        put('res', G('Разрешение') or ('8K' if re.search(r'\b8K\b', n) else '4K' if re.search(r'\b4K\b|UHD', n) else '')); put('hz', unit(G('Частота матрицы'), 'Гц'))
        if 'Smart TV' in s: f['smart'] = 'есть' if yes('Smart TV') else 'нет'
        put('os', G('Платформа Smart TV')); put('snd', G('Мощность звуковой системы')); put('hdmi', (G('HDMI') or '').replace('Да ', '')); put('usb', G('USB')); put('tuner', G('ТВ-тюнер')); put('vesa', G('Крепление VESA'))
        put('dims', ' × '.join(x for x in (G('Ширина'), G('Высота (без подставки)')) if x)); f.update({'intl': 1} if 'международн' in n else {})
    elif c == 'holodilniki':
        t = next((t for t, r in (('side by side', 'side by side'), ('мини-холодильник', 'мини-холод'), ('однокамерный', 'однокамерн'), ('четырёхдверный', 'четыр[её]хдверн'), ('многодверный', 'многодверн'), ('трёхкамерный', 'тр[её]хкамерн'), ('морозильник', 'морозильн')) if re.search(r, n, re.I)), '')
        put('kind', t or G('Конструкция')); put('frost', G('Система охлаждения') or ('No Frost' if re.search(r'no\s?frost|\bNF', n, re.I) else '')); f.update({'inv': 1} if re.search('inverter|инвертор', n, re.I) or yes('Инверторная технология') else {})
        put('vol', G('Полезный объём', 'Общий объём')); put('volf', G('Полезный объём морозильной камеры') if G('Полезный объём морозильной камеры') != G('Полезный объём') else ''); put('db', G('Уровень шума')); put('en', G('Класс энергоэффективности')); put('kwh', G('Годовой расход электроэнергии'))
        for k, x in (('h', 'Высота'), ('wd', 'Ширина'), ('dp', 'Глубина')): put(k, unit(G(x), 'см'))
        m = re.search(r'\(([а-яё][а-яё\s-]+)\)', n); put('color', m[1] if m else G('Цвет')); put('ctl', G('Управление')); put('inst', G('Исполнение')); put('w', G('Вес')); f.update({'swap': 1, '_ok': 1} if yes('Перенавешиваемые двери') else {})
    else:
        t = next((t for t, r in (('паровой шкаф', 'паровой шкаф'), ('стирально-сушильная', 'стирально-суш'), ('сушильный шкаф', 'сушильный шкаф'), ('сушильная', 'сушильн'), ('активаторная', 'активаторн'), ('для отжима', 'отжим|центрифуг'), ('с вертикальной загрузкой', 'вертикальн'), ('стиральная', 'стиральн')) if re.search(r, n, re.I)), '')
        put('kind', t or (G('Тип').replace('машина ', '')) ); m = re.search(r'(\d+(?:[.,]\d+)?)\s?(?:kg|кг)', n, re.I); put('load', G('Максимальная загрузка') or (m[1].replace('.', ',') + '\u00a0кг' if m else ''))
        put('spin', unit(G('Максимальная скорость отжима'), 'об/мин')); put('en', G('Класс энергопотребления')); put('ctl', G('Управление')); put('prog', G('Количество программ')); put('water', G('Расход воды за цикл')); f.update({'inv': 1} if re.search('inverter|инвертор', n, re.I) or yes('Инверторная технология') else {})
        for k, x in (('h', 'Высота'), ('wd', 'Ширина'), ('dp', 'Глубина')): put(k, unit(G(x), 'см'))
        put('color', G('Цвет')); put('w', G('Вес')); f.update({'wifi': 1} if re.search(r'wi-?fi', n, re.I) or yes('Сопряжение со смартфоном') else {})
    for k in ('screen', 'w', 'load', 'h', 'wd', 'dp', 'vol', 'volf', 'dims', 'db'):
        if isinstance(f.get(k), str): f[k] = re.sub(r'(\d)(?:\.|, )(\d)', r'\1,\2', f[k])
    return f

L = {  # подписи для строки параметров
    'smartfony': [('screen', 'экран {}'), ('ram', '{} оперативной памяти'), ('rom', '{} встроенной памяти'), ('cpu', 'процессор {}'), ('cam', 'основная камера {}'), ('bat', 'аккумулятор {}'), ('color', 'цвет: {}')],
    'noutbuki': [('screen', 'экран {}'), ('cpu', 'процессор {}'), ('ram', '{} оперативной памяти'), ('ssd', 'накопитель SSD {}'), ('gpu', 'графика: {}'), ('w', 'вес {}'), ('os', 'система: {}')],
    'televizory': [('screen', 'диагональ {}'), ('res', 'разрешение {}'), ('tech', 'экран {}'), ('hz', 'частота {}'), ('smart', 'Smart TV {}'), ('snd', 'звук {}')],
    'holodilniki': [('kind', 'тип: {}'), ('vol', 'объём {}'), ('frost', 'охлаждение: {}'), ('h', 'высота {}'), ('db', 'шум {}'), ('en', 'класс энергопотребления {}'), ('color', 'цвет: {}')],
    'stiralnye_mashiny': [('kind', 'тип: {}'), ('load', 'загрузка {}'), ('spin', 'отжим {}'), ('dp', 'глубина {}'), ('en', 'класс энергопотребления {}'), ('color', 'цвет: {}')],
}
def line(p, f, n=6): return [t.format(f[k]) for k, t in L[p['cat']] if f.get(k)][:n]

def article(p, f):
    """[(подзаголовок, текст)] — что параметры значат на практике"""
    c, o = p['cat'], []; add = lambda h, *t: o.append((h, ' '.join(x for x in t if x))) if any(t) else None
    F = f.get
    if c == 'smartfony':
        rom = F('rom') and num(F('rom')) * (1024 if 'ТБ' in F('rom') else 1); ram = num(F('ram', ''))
        mem = rom and (f'{F("rom")} встроенной памяти ' + ('подойдут для звонков, мессенджеров и небольшого набора приложений: место под фото и видео закончится быстро' if rom <= 64 else 'хватает на приложения и умеренный архив фото, но для частой съёмки видео запас невелик' if rom <= 128 else 'хватает большинству: помещаются приложения, фото за несколько лет и часть видео' if rom <= 256 else 'берут, если много снимают видео, держат игры и музыку в телефоне' if rom <= 512 else 'нужны тем, кто хранит в телефоне большой архив видео и не хочет пользоваться облаком') + '.')
        rm = ram and (f'Оперативной памяти {F("ram")}: ' + ('это минимум, при переключении между приложениями возможны паузы' if ram <= 4 else 'для повседневных задач достаточно' if ram <= 6 else 'приложения дольше остаются открытыми, хватает и для игр' if ram <= 8 else 'запас для игр, съёмки и многих открытых приложений') + '.')
        add('Память', mem, rm, F('sd') and f'Память расширяется картой до {F("sd")}.')
        add('Экран', F('screen') and f'Диагональ {F("screen")}' + (f', разрешение {F("res")}' if F('res') else '') + (f', матрица {F("tech")}' if F('tech') else '') + '.', F('hz') and (f'Частота {F("hz")}: ' + ('лента прокручивается заметно плавнее, чем на 60 Гц.' if (num(F('hz')) or 0) >= 90 else 'обычная для недорогих моделей.')))
        add('Камера и работа без розетки', F('cam') and f'Основная камера: {F("cam")}' + (f', фронтальная: {F("front")}' if F('front') else '') + '.', F('bat') and f'Аккумулятор {F("bat")}' + (f', зарядка до {F("chg")}' if F('chg') else '') + '.')
        add('Процессор и система', F('cpu') and f'Процессор {F("cpu")}' + (f', {F("os")} на момент выхода' if F('os') else '') + '.', F('nfc') and ('Модуль NFC есть, телефоном можно платить на кассе, если это поддерживает ваш банк.' if F('nfc') == 'есть' else 'Модуля NFC нет: оплачивать покупки телефоном не получится.'), F('ip') and f'Защита корпуса {F("ip")}.')
        add('Версия и SIM-карты', F('intl') and 'Это международная версия.', F('esim2') and 'В названии указано Dual eSim. Перед покупкой уточните, есть ли у этой версии лоток для обычной SIM-карты.', F('sim2') and 'Телефон рассчитан на две SIM-карты.', F('5g') and 'Модель поддерживает сети 5G; в 4G она тоже работает.')
    elif c == 'noutbuki':
        cpu, ram = F('cpu', ''), num(F('ram', ''))
        add('Для каких задач', {'игровой': 'Это игровой ноутбук: такие модели берут для игр, монтажа и 3D, они тяжелее и шумнее офисных.', 'ультрабук': 'Это ультрабук: лёгкий корпус для тех, кто носит ноутбук с собой.', '2-в-1': 'Это ноутбук 2-в-1: экран поворачивается, и им можно пользоваться как планшетом.', 'классический': 'Это классический ноутбук для дома, учёбы и офиса.', 'рабочая станция': 'Это рабочая станция для инженерных программ и графики.'}.get(F('kind'), ''),
            F('gpu') == 'встроенная' and 'Графика встроенная: её хватает для документов, браузера и видео, но не для современных игр на высоких настройках.', F('gpu') and F('gpu') != 'встроенная' and f'Видеокарта {F("gpu")}: с ней можно играть и работать с графикой.')
        add('Процессор и память', cpu and f'Процессор {cpu}' + (f', ядер: {F("cores")}' if F('cores') else '') + '.', ram and (f'Оперативной памяти {F("ram")}' + (f' {F("ramt")}' if F('ramt') else '') + ': ' + ('хватит для учёбы и документов, для тяжёлых программ мало' if ram <= 8 else 'комфортный объём для работы и большинства игр' if ram <= 16 else 'запас для монтажа, виртуальных машин и больших проектов') + '.'), F('ssd') and f'Накопитель SSD на {F("ssd")}.')
        res = F('res', ''); add('Экран', F('screen') and f'Диагональ {F("screen")}' + (f', разрешение {res}' if res else '') + (f', матрица {F("tech")}' if F('tech') else '') + '.', F('hz') and (f'Частота {F("hz")}' + (': движение в играх выглядит плавнее.' if (num(F('hz')) or 0) >= 100 else ': для работы и фильмов достаточно.')))
        add('Вес, батарея и разъёмы', F('w') and (f'Весит {F("w")}' + (', удобно носить каждый день.' if num(F('w')) <= 1.5 else ', для переноски подойдёт, но в сумке ощущается.' if num(F('w')) <= 2.1 else ', чаще такой ноутбук стоит на столе.')), F('bat') and f'Батарея {F("bat")}.', F('usbc') and f'Разъёмов USB Type-C: {F("usbc")}.', F('lan') == 'нет' and 'Гнезда для сетевого кабеля нет, понадобится Wi-Fi или переходник.', F('kb') == 'есть' and 'Клавиатура с подсветкой.', F('kir') and ('Кириллица на клавишах есть.' if F('kir') == 'есть' else 'Кириллицы на клавишах нет: понадобятся наклейки или гравировка.'))
        osn = F('os', ''); add('Операционная система', osn == 'без ОС' and 'Ноутбук продаётся без операционной системы: Windows или другую систему нужно установить отдельно. Заложите это в бюджет.', osn and osn != 'без ОС' and f'Система уже установлена: {osn.replace("Mac OS", "macOS")}.')
    elif c == 'televizory':
        d = num(F('screen', '')); res = F('res', '')
        add('Размер экрана', d and f'Диагональ {F("screen")}' + (' (определена по обозначению модели)' if F('_named') else '') + f', это около {round(d * 2.54)} см от угла до угла. ' + ('Такой телевизор ставят на кухню, в детскую или на дачу.' if d <= 28 else 'Размер для кухни, спальни или небольшой комнаты.' if d <= 40 else 'Универсальный размер для спальни и средней гостиной.' if d <= 50 else 'Размер для гостиной: лучше смотреть примерно с двух метров и дальше.' if d <= 65 else 'Очень большой экран: заранее измерьте стену, тумбу и проход, по которому его понесут.'))
        add('Изображение', res and (f'Разрешение {res}. ' + ('На небольшой диагонали для эфирного ТВ этого достаточно.' if '1366' in res else 'Подходит для фильмов и стриминга в высоком качестве.' if re.search('4K|8K|3840', res) else 'Хватает для эфирного ТВ и фильмов в Full HD.')), {'OLED': 'Экран OLED: пиксели светятся сами, поэтому чёрный цвет глубокий, а угол обзора широкий.', 'MiniLED': 'Подсветка MiniLED делится на много зон, поэтому яркие и тёмные участки кадра видны лучше, чем у обычных LED.', 'RGB miniLED': 'Подсветка RGB miniLED использует цветные диоды, это повышает насыщенность цвета.', 'QLED': 'Экран QLED: слой квантовых точек делает цвета насыщеннее, чем у обычных LED.', 'NanoCell': 'Экран NanoCell: фильтр из наночастиц делает цвета чище.', 'LED': 'Экран с обычной LED-подсветкой.'}.get(F('tech'), ''), F('hz') and f'Частота {F("hz")}.')
        add('Smart TV и подключение', F('smart') and ('Smart TV есть' + (f' ({F("os")})' if F('os') else '') + ': онлайн-кинотеатры работают без приставки.' if F('smart') == 'есть' else 'Smart TV нет: для онлайн-кинотеатров понадобится приставка.'), F('hdmi') and f'Разъёмов HDMI: {F("hdmi")}' + (f', USB: {F("usb")}' if F('usb') else '') + '.', F('tuner') and f'Тюнер: {F("tuner")}.')
        add('Звук и установка', F('snd') and f'Мощность звука {F("snd")}.', F('vesa') and f'Крепление VESA {F("vesa")}: под него выбирайте кронштейн.', F('dims') and f'Ширина и высота без подставки: {F("dims")}.')
        add('Версия', F('intl') and 'Это международная версия: перед покупкой уточните язык меню и работу эфирного тюнера.')
    elif c == 'holodilniki':
        add('Тип холодильника', {'side by side': 'Холодильник side by side: холодильная и морозильная камеры стоят рядом, у каждой своя дверь. Ему нужно много места, зато продукты хорошо видны.', 'мини-холодильник': 'Мини-холодильник ставят в офис, гостиничный номер, на дачу или как дополнительный.', 'однокамерный': 'Однокамерный холодильник: одна дверь и простая конструкция. Его берут на дачу, в офис или когда большая морозилка не нужна.', 'четырёхдверный': 'Четыре двери: при открывании холод уходит только из одной части, а широкие продукты помещаются целиком.', 'многодверный': 'Несколько дверей и отделений: удобно разделять продукты, холод меньше теряется при открывании.', 'морозильник': 'Морозильник нужен для долгого хранения заготовок и мяса.'}.get(F('kind'), ''), F('inst') == 'встраиваемый' and 'Модель встраивается в кухонный гарнитур.')
        fr = F('frost', ''); add('Объём и охлаждение', F('vol') and f'Полезный объём {F("vol")}' + (f', из них морозильная камера {F("volf")}' if F('volf') else '') + '.', fr and ('Системы No Frost нет: морозильное отделение нужно время от времени размораживать.' if fr.startswith('без') else 'Есть No Frost: лёд на стенках не намерзает, размораживать вручную не нужно.'), F('inv') and 'Компрессор инверторный: он меняет обороты вместо частых включений, поэтому работает ровнее.')
        db = num(F('db', '')); add('Шум и электричество', db and (f'Уровень шума {F("db")}' + (': тихий, подойдёт для кухни-студии.' if db <= 38 else ': обычный уровень для кухни.' if db <= 42 else ': в комнате, где спят, может мешать.')), F('en') and f'Класс энергопотребления {F("en")}' + (f', расход {F("kwh")}' if F('kwh') else '') + '.')
        add('Размеры и дверь' if F('swap') else 'Размеры', F('h') and F('wd') and f'Высота {F("h")}, ширина {F("wd")}' + (f', глубина {F("dp")}' if F('dp') else '') + '. К размерам ниши добавьте зазор для вентиляции, который указан в инструкции.', F('swap') and 'Дверь можно перевесить на другую сторону.')
    else:
        add('Тип машины', {'стирально-сушильная': 'Стирально-сушильная машина стирает и сушит в одном корпусе. Учтите, что за один раз она сушит меньше белья, чем стирает.', 'сушильная': 'Сушильная машина только сушит бельё, её ставят рядом со стиральной или сверху в колонну.', 'паровой шкаф': 'Паровой шкаф освежает одежду паром на вешалках: убирает запахи и лёгкие складки. Бельё он не стирает.', 'сушильный шкаф': 'Сушильный шкаф сушит вещи на вешалках и полках, без вращения.', 'активаторная': 'Активаторная машина: бельё крутит диск в баке, а не барабан. Она лёгкая, ей не всегда нужен водопровод, поэтому её берут на дачу и в съёмное жильё.', 'для отжима': 'Центрифуга только отжимает бельё, стирать нужно отдельно.', 'с вертикальной загрузкой': 'Вертикальная загрузка: бельё кладут сверху, поэтому перед машиной не нужно место для дверцы.', 'стиральная': 'Стиральная машина для дома.'}.get(F('kind'), ''))
        ld = num(F('load', '')); add('Загрузка и отжим', ld and (f'Загрузка {F("load")}: ' + ('для одного человека или небольших стирок' if ld < 5 else 'для одного или двух человек' if ld < 6.5 else 'для семьи из трёх-четырёх человек' if ld < 8.5 else 'для большой семьи и стирки одеял') + '.'), F('spin') and f'Отжим до {F("spin")}: ' + ('бельё останется влажным, сохнуть будет дольше.' if (num(F('spin')) or 0) < 900 else 'бельё выходит слегка влажным и сохнет быстрее.'), F('prog') and f'Количество программ: {F("prog")}.')
        add('Размеры', F('h') and F('wd') and f'Высота {F("h")}, ширина {F("wd")}' + (f', глубина {F("dp")}' if F('dp') else '') + '.', F('w') and f'Весит {F("w")}.')
        add('Расход и управление', F('en') and f'Класс энергопотребления {F("en")}.', F('water') and f'Расход воды {F("water")} за цикл.', F('ctl') and f'Управление {F("ctl")}.', F('inv') and 'Двигатель инверторный: у него меньше трущихся частей.', F('wifi') and 'Машиной можно управлять со смартфона.')
    return o

ASK = {  # чего нет в данных — о чём спросить продавца: (ключ факта, вопрос)
    'smartfony': [('bat', 'ёмкость аккумулятора и мощность зарядки'), ('nfc', 'есть ли NFC для оплаты'), ('screen', 'диагональ и тип экрана'), ('cam', 'какие камеры установлены'), ('sd', 'можно ли поставить карту памяти'), ('_', 'что лежит в коробке: блок питания, кабель, чехол')],
    'noutbuki': [('cpu', 'модель процессора'), ('ram', 'объём памяти и можно ли её добавить'), ('ssd', 'объём накопителя'), ('gpu', 'какая установлена видеокарта'), ('os', 'есть ли операционная система'), ('screen', 'диагональ и тип матрицы'), ('_', 'нанесена ли кириллица на клавиши')],
    'televizory': [('smart', 'есть ли Smart TV и на какой платформе'), ('res', 'разрешение экрана'), ('hz', 'частоту обновления'), ('hdmi', 'сколько разъёмов HDMI'), ('vesa', 'размер крепления VESA для кронштейна'), ('_', 'расстояние между ножками, если телевизор встанет на тумбу')],
    'holodilniki': [('h', 'высоту, ширину и глубину'), ('vol', 'объём камер'), ('frost', 'есть ли No Frost'), ('db', 'уровень шума'), ('en', 'класс энергопотребления'), ('_', 'в какую сторону открывается дверь и можно ли её перевесить')],
    'stiralnye_mashiny': [('load', 'максимальную загрузку'), ('dp', 'глубину корпуса вместе с дверцей'), ('spin', 'скорость отжима'), ('en', 'класс энергопотребления'), ('_', 'входят ли в цену доставка до двери и подключение')],
}

def model_key(p):
    k = _model_key(p); return k if len(k.split()) > 1 else short(p['name'])
def _model_key(p):
    n = short(p['name'])
    if p['cat'] == 'smartfony':
        n = re.sub(r'\([^()]*\)|\d+\s?GB\s*/\s*\d+\s?(?:GB|TB)|\b\d+\s?(?:GB|TB)\b|международная версия', ' ', n, flags=re.I)
        return re.sub(r'\s+', ' ', n).strip()
    n = re.sub(r'\s*\([^()]*\)\s*$', '', n).strip()
    if p['cat'] == 'televizory':
        d = diag_name(p['name']); return re.sub(r'\s+', ' ', re.sub(rf'(?<!\d){re.escape(d)}(?!\d)["″]?', '§', n)) if d else n
    if p['cat'] in ('holodilniki', 'stiralnye_mashiny'):
        m = re.search(r'^(.*?\d{3,}[A-Za-zА-Я]?)', n); return m[1] if m else n
    m = re.match(r'(.+?)\s+[A-Z0-9]{2,}[A-Z0-9]*-[A-Z0-9-]+(?:\s.*)?$', n); return m[1] if m else n

class Section:
    """общие данные раздела: бренды, варианты, цены"""
    def __init__(self, slug, name, items):
        self.slug, self.name, self.items = slug, name, items
        cnt = collections.Counter(p.get('brand') for p in items)
        known = [b for b, k in cnt.most_common() if b and b.lower() not in ALIAS and not re.search(r'\d', b)]
        self.f = {p['id']: facts(p) for p in items}; self.b = {p['id']: brand(p, known) for p in items}
        self.price = sorted(p['price'] for p in items if p.get('price') is not None)
        self.var = collections.defaultdict(list)
        for p in items: self.var[(self.b[p['id']], model_key(p))].append(p)
        self.by = collections.defaultdict(list)
        for p in items:
            if p.get('price') is not None:
                self.by['b', self.b[p['id']]].append(p)
                if self.peer(p): self.by['p', self.peer(p)].append(p)
    def peer(self, p):
        f = self.f[p['id']]; c = self.slug
        if c == 'televizory': return f.get('screen') and f'{c}|с диагональю {f["screen"]}'
        if c == 'smartfony': return f.get('rom') and f'{c}|с памятью {f["rom"]}'
        if c == 'noutbuki': return (f'{c}|с процессором {f["cpu"]}' if f.get('cpu') else 'noutbuki|игрового класса' if f.get('kind') == 'игровой' else '')
        k = f.get('kind'); return k and f'{c}|того же типа ({k})'

    def build(self, p):
        i, f, b, c = p['id'], self.f[p['id']], self.b[p['id']], self.slug
        one, many, acc, art = CATS[c]; n, sh, pr = p['name'], short(p['name']), p.get('price')
        url = lambda x: f'/p/{c}/{x["id"]}/'
        ls = line(p, f); fem = c == 'stiralnye_mashiny'
        for w, a_, m_ in (('морозильный шкаф', 'морозильный шкаф', 'морозильных шкафов'), ('информационная панель', 'информационную панель', 'информационных панелей')):
            if w in n.lower(): one, acc, many = w, a_, m_
        kind = {'паровой шкаф': 'паровой шкаф для одежды', 'сушильный шкаф': 'сушильный шкаф', 'для отжима': 'машина для отжима', 'с вертикальной загрузкой': 'стиральная машина с вертикальной загрузкой'}.get(f.get('kind'), (f.get('kind') or 'стиральная') + ' машина') if fem else one
        if fem:
            acc = re.sub('ая (?=машина)', 'ую ', kind).replace('машина', 'машину'); many = re.sub('ая (?=машина)', 'ых ', kind).replace('машина', 'машин').replace('сушильный шкаф', 'сушильных шкафов').replace('паровой шкаф', 'паровых шкафов')
        # описание
        bt = f' {b}' if b and b.lower() not in kind else ''
        d1 = pick(p, 'a', f'{n} — {kind}{bt}', f'{cap(kind)}{bt}: модель {sh}', f'{sh} — это {kind}{bt}') + '.'
        d2 = (pick(p, 'b', 'Главное: ', 'Коротко о параметрах: ', 'Основные данные: ') + ', '.join(ls) + '.') if ls else ''
        d3 = f'Цена в каталоге {money(pr)}' if pr is not None else 'Цену нужно уточнить у продавца'
        code = p.get('code'); d3 += f', код товара {code}.' if code else '.'
        war = p.get('warranty'); d4 = f'Гарантия {war.replace("мес.", "месяцев")}.' if war else ''
        d1, d2, d3, d4 = map(tidy, (d1, d2, d3, d4)); desc_html = f'<p>{e(d1)} {e(d2)}</p><p>{e(d3)} {e(d4)}</p>'
        # варианты
        vs = [x for x in self.var[(b, model_key(p))] if x is not p]; vs.sort(key=lambda x: (abs((x.get('price') or 1e9) - (pr or 0)), str(x['id'])))
        vs = vs[:12]; vs.sort(key=lambda x: x.get('price') or 1e9)
        vt = {'smartfony': 'Другие варианты памяти и цвета', 'televizory': 'Эта серия в других размерах', }.get(c, 'Похожие версии этой модели')
        vh = f'<h2>{vt}</h2><ul>' + ''.join(f'<li><a href="{url(x)}">{e(x["name"])}</a>{" — " + money(x["price"]) if x.get("price") is not None else ""}</li>' for x in vs) + '</ul>' if vs else ''
        # сравнение цен
        cmp_ = []
        if pr is not None:
            low = sum(x < pr for x in self.price); share = round(100 * low / len(self.price))
            cmp_.append(f'Это самое недорогое предложение раздела «{self.name}» из {len(self.price)}.' if not low else f'В разделе «{self.name}» {plural(len(self.price))} с ценой, и {share}% из них дешевле этой модели.' if 5 <= share <= 95 else f'Это одно из самых {"доступных" if share < 5 else "дорогих"} предложений раздела «{self.name}»: дешевле {"только " if share < 5 else ""}{low} из {len(self.price)}.')
            bl = [x['price'] for x in self.by['b', b]] if b else []
            if len(bl) > 2: cmp_.append(f'У {b} в этом разделе {plural(len(bl), "модель модели моделей")} ценой от {money(min(bl))} до {money(max(bl))}' + (', эта самая недорогая.' if pr == min(bl) else ', эта самая дорогая.' if pr == max(bl) else f', эта на {sum(x < pr for x in bl) + 1}-м месте от самой недорогой.'))
            pk = self.peer(p); pl = [x['price'] for x in self.by['p', pk]] if pk else []
            if len(pl) > 2:
                med = sorted(pl)[len(pl) // 2]; dif = pr - med
                cmp_.append(f'Среди {many if not fem else "машин"} {pk.split("|")[1]} типичная цена около {money(med)}' + (', эта модель стоит примерно столько же.' if abs(dif) < .02 * med else f', эта модель {"дороже" if dif > 0 else "дешевле"} на {money(abs(dif))}'))
        alt, seen = [], {b}
        if pr is not None:
            pool = [x for x in (self.by['p', self.peer(p)] if self.peer(p) else self.items) if x is not p and x not in vs and x.get('price') is not None]
            for x in sorted(pool, key=lambda x: (abs(x['price'] - pr), str(x['id']))):
                if self.b[x['id']] in seen or abs(x['price'] - pr) > .35 * pr: continue
                seen.add(self.b[x['id']]); alt.append(x)
                if len(alt) == 4: break
            if len(alt) < 3:
                for x in sorted((x for x in self.items if x is not p and x.get('price') is not None and x not in alt and x not in vs), key=lambda x: (abs(x['price'] - pr), str(x['id'])))[:4 - len(alt)]: alt.append(x)
        def diff(x):
            z = x['price'] - pr; return 'та же цена' if abs(z) < .005 else f'{"дороже" if z > 0 else "дешевле"} на {money(abs(z))}'
        ch = '<h2>Цена и с чем сравнить</h2>' + (f'<p>{e(tidy(" ".join(cmp_)))}</p>' if cmp_ else '') + ('<ul>' + ''.join(f'<li><a href="{url(x)}">{e(x["name"])}</a> — {money(x["price"])}, {diff(x)}</li>' for x in alt) + '</ul>' if alt else '') if cmp_ or alt else ''
        # статья
        ar = article(p, f)
        ah = (f'<h2>{e(pick(p, "c", "Что дают характеристики " + sh, "Разбираем " + sh + " по параметрам", sh + ": что важно знать"))}</h2>' + ''.join(f'<h3>{e(h)}</h3><p>{e(tidy(t))}</p>' for h, t in ar)) if ar else ''
        miss = [q for k, q in ASK[c] if not f.get('_ok' if k == '_' else k)][:5]
        if f.get('kind') == 'паровой шкаф': miss = ['на сколько вещей рассчитан шкаф', 'высоту, ширину и глубину', 'какие есть программы', 'мощность']
        qh = '' if not miss else f'<h2>Что уточнить перед покупкой</h2><p>{"В карточке пока нет полных характеристик. " if not p.get("spec") else ""}Спросите у продавца:</p><ul>' + ''.join(f'<li>{e(q)}</li>' for q in miss) + '</ul>' + (f'<p>Подробнее: <a href="/articles/{art}/">{ {"smartfon": "как выбрать смартфон", "noutbuk": "как выбрать ноутбук", "televizor": "как выбрать телевизор", "holodilnik": "как выбрать холодильник"}[art.split("-")[-1]] }</a>.</p>' if art else '')
        # вопросы и ответы
        fq = [(f'Сколько стоит {sh}?', f'{money(pr)} на дату обновления каталога. Точную цену продавец подтвердит после заявки.' if pr is not None else 'Цена уточняется, отправьте заявку, и продавец её назовёт.')]
        if vs and c == 'smartfony':
            cols = sorted({self.f[x['id']].get('color') for x in vs + [p]} - {None}); mems = sorted({self.f[x['id']].get('rom') for x in vs + [p]} - {None}, key=lambda m: num(m) * (1024 if 'ТБ' in m else 1))
            if len(cols) > 1: fq.append((f'В каких цветах есть {model_key(p)}?', 'В каталоге: ' + ', '.join(cols) + '.'))
            if len(mems) > 1: fq.append((f'Сколько памяти бывает у {model_key(p)}?', 'В каталоге есть версии на ' + ', '.join(mems) + '.'))
        elif vs and c == 'televizory':
            ds = sorted({num(self.f[x['id']].get('screen', '')) for x in vs + [p]} - {None})
            if len(ds) > 1: fq.append(('В каких размерах есть эта серия?', 'В каталоге: ' + ', '.join(g(d) + '″' for d in ds) + '.'))
        elif vs: fq.append((f'Какие ещё версии {model_key(p)} есть?', '; '.join(x['name'] + (f' за {money(x["price"])}' if x.get('price') is not None else '') for x in vs[:3]) + '.'))
        if c == 'televizory' and f.get('smart'): fq.append((f'Есть ли Smart TV у {sh}?', 'Да, есть.' if f['smart'] == 'есть' else 'Нет, для онлайн-кинотеатров нужна приставка.'))
        if c == 'noutbuki' and f.get('os'): fq.append((f'Есть ли Windows на {sh}?', 'Нет, ноутбук продаётся без операционной системы.' if f['os'] == 'без ОС' else f'Установлена система: {f["os"].replace("Mac OS", "macOS")}.'))
        if c == 'holodilniki' and f.get('frost'): fq.append((f'Есть ли No Frost у {sh}?', 'Нет, морозильное отделение нужно размораживать.' if f['frost'].startswith('без') else 'Да.'))
        if war: fq.append(('Какая гарантия?', f'{war.replace("мес.", "месяцев")}.'))
        fq.append((f'Как купить {sh} в Беларуси?', 'Добавьте товар в корзину, укажите имя и телефон и отправьте заявку в Telegram. Продавец подтвердит наличие, цену, оплату и доставку.'))
        fq = [(q, tidy(a)) for q, a in fq]
        fh = '<h2>Вопросы и ответы</h2>' + ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in fq)
        # ключевые слова
        mk = model_key(p) if c in ('smartfony',) else sh
        kw = [n, sh, f'{sh} цена', f'{sh} купить', f'{sh} характеристики', f'купить {acc} {b}'.strip() if b else f'купить {acc}', f'{mk} Беларусь', f'{many} {b} цены' if b else f'{many} цены']
        if c == 'televizory' and f.get('screen'): kw.append(f'телевизор {num(f["screen"]):g} дюймов')
        if c == 'smartfony' and f.get('rom'): kw.append(f'{mk} {f["rom"]}'.replace('\u00a0', ' '))
        if c in ('holodilniki', 'stiralnye_mashiny', 'noutbuki') and f.get('kind'): kw.append(f'{kind if fem else f["kind"] if f["kind"] in ("мини-холодильник", "морозильник") else f["kind"] + " " + one} купить')
        kw = list(dict.fromkeys(k.replace('"', '″') for k in kw))
        price_t = money(pr).replace('\u00a0', ' ') if pr is not None else ''
        title = f'{n} — цена {price_t}, купить в Беларуси' if pr is not None else f'{n} — купить в Беларуси, характеристики'
        if len(title) > 95 and pr is not None: title = next((t for t in (f'{n} — цена {price_t}, купить', f'{n} — цена {price_t}') if len(t) <= 95), f'{n} — цена {price_t}')
        dsc = f'{n}' + (f': {price_t}' if price_t else '') + (' ' if price_t else '. ') + (cap(', '.join(ls[:4])).replace('\u00a0', ' ') + '. ' if ls else '') + ('Характеристики, варианты, сравнение цен' if p.get('spec') else 'Фото, варианты, сравнение цен') + ' и ответы на вопросы.'
        dsc = tidy(dsc); ph = p.get('photos') or ([p['thumb']] if p.get('thumb') else [])
        ld = [{'@context': 'https://schema.org', '@type': 'Product', 'name': n, 'image': ph, 'description': ' '.join(x for x in (d1, d2, d4) if x).replace('\u00a0', ' '), 'sku': str(code or i), 'category': self.name, 'url': SITE + url(p),
               **({'brand': {'@type': 'Brand', 'name': b}} if b else {}), **({'color': f['color']} if f.get('color') else {}),
               **({'additionalProperty': [{'@type': 'PropertyValue', 'name': k, 'value': v} for gr in p['spec'] for k, v in gr[1] if v and v != 'Нет'][:25]} if p.get('spec') else {}),
               **({'offers': {'@type': 'Offer', 'url': SITE + url(p), 'priceCurrency': 'BYN', 'price': f'{pr:.2f}', 'itemCondition': 'https://schema.org/NewCondition', 'areaServed': 'BY'}} if pr is not None else {})},
              {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a.replace('\u00a0', ' ')}} for q, a in fq]}]
        about = f'<section id="about" class="about" data-k="{c}:{i}"><h2>Описание</h2>{desc_html}{ah}{vh}{ch}{qh}{fh}</section>'
        alt_t = lambda k: f'{n}, фото {k}'
        imgs = f'<img class="big" src="{e(ph[0])}" alt="{e(alt_t(1))}" width="800" height="800">' if ph else ''
        th = '<div class="th">' + ''.join(f'<img src="{e(x)}" alt="{e(alt_t(k))}" loading="lazy">' for k, x in enumerate(ph, 1)) + '</div>' if len(ph) > 1 else ''
        spec = '<h2>Характеристики</h2><div class="box scroll"><table>' + ''.join((f'<tr class="gh"><th colspan="2">{e(gn)}</th></tr>' if gn else '') + ''.join(f'<tr><th>{e(k)}</th><td>{e(v)}</td></tr>' for k, v in rows) for gn, rows in p['spec']) + '</table></div>' if p.get('spec') else ''
        body = f'<h1>{e(n)}</h1><div class="prod"><div>{imgs}{th}</div><div><div class="box"><div class="mut">Код: {e(code or i)}{" · " + e(b) if b else ""}</div><div class="price">{money(pr) if pr is not None else "Цена уточняется"}</div></div></div></div>{spec}{about}'
        return dict(path=url(p), title=title, desc=dsc, kw=', '.join(kw), body=body, ld=ld, image=ph[0] if ph else '', about=about, price=pr)
