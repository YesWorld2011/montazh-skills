"""Прайс-листы А4 для ценников: python3 zhumahan/scripts/pricelists.py"""
import html, pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[2] / "output" / "zhumahan"

def rows(text):
    return [line.split("|") for line in text.strip().splitlines()]

# строка: название | пояснение мелко | код | цена | единица
LISTS = [
 ("price-zamorozka", "Мұздатылған өнімдер", "Замороженные продукты", "#1d6fb8", rows("""
Картошка фри|||1 250|тг/кг
Наггетсы|||2 350|тг/кг
Фарш говяжий|||1 100|тг за 0,5 кг
Фарш из мяса индейки|||655|тг
Картофельные шарики фри|||2 350|тг/кг
Картофельные дольки|||1 350|тг/кг
Крабовые палочки|||380|тг
Тесто слоёное резаное|||820|тг""")),
 ("price-smak", "СемСмак жартылай фабрикаттары", "Полуфабрикаты «Смак»", "#c4471d", rows("""
Тефтели, 1 кг|||2 480|тг
СемСмак котлеттер-тефтельдер, 1 кг|||2 480|тг
СемСмак манты, 1 кг|||2 480|тг
Перец фаршированный СемСмак, 1 кг|||2 420|тг
Пельмени «Смак» мусульманские, 1 кг|||2 120|тг
Тесто «Смак», 0,6 кг|||1 000|тг
СемСмак тауық еті фарш, 1 кг|||1 750|тг
СемСмак сиыр еті фарш, 1 кг|||2 780|тг""")),
 ("price-maslo", "Май және маргарин", "Масло и маргарин", "#b07c00", rows("""
Маргарин «Пампушка», 180 г|||180|тг
Маргарин «Пампушка», 450 г|||420|тг
Деревенское 72%, 180 г|||300|тг
Деревенское 72%, 480 г|||650|тг
Деревенское 82,5%, 180 г|||440|тг
Деревенское 82,5%, 480 г|||870|тг
Деревенское, 740 г|||1 200|тг
Закрома 82%, 180 г|||780|тг
Жайлау 60% облегчённое, 180 г|||270|тг
Жайлау 60%, 450 г|||670|тг
Жайлау 72%, 180 г|||420|тг
Жайлау 72% сливочное, 450 г|||790|тг
Масло к чаю 60%, 230 г|||350|тг
Масло к чаю 60%, 380 г|||530|тг
Крем шоколадный 60%, 230 г|||400|тг
Крем шоколадный 60%, 380 г|||650|тг
Сливочные берега 60%, 180 г|||250|тг
Сливочные берега 60%, 450 г|||620|тг
Пастушье 72,5%, 180 г|||380|тг
Маргарин «Южный», 180 г|||180|тг
Масло «Иртыш» 82,5%, 180 г|||820|тг
Спред «Масленково» крестьянское особое 72,5%, 180 г|||680|тг
Жир кулинарный «3 желания»|||1 780|тг
Сливочное масло АМЗ|||1 500|тг
Сливочное масло «Маслодел»|||1 350|тг
Жир кулинарный «Маслодел»|||1 640|тг
Домашнее масло, солёное и несолёное|||5 700|тг
Масло домашнее, Павлодар|||4 500|тг
Масло «Эмиль»|||6 600|тг""")),
 ("price-tauyq", "Тауық өнімдері", "Куриная продукция", "#b3261e", rows("""
Окорочка|тауық еті|1298|1 680|тг
Голень|жіліншік|1300|1 815|тг
Бедро|жамбас|4592|1 585|тг
Крылья|қанаттар|1302|1 815|тг
Грудинка|төс еті|1304|1 750|тг
Суповой набор|сорпа жинағы|1303|630|тг
Филе куриное|тауық филесі|1305|1 680|тг
Филе утиное|үйрек филесі|1306|1 650|тг
Тушка цыплёнка-бройлера|бройлер-балапанының ұшасы|1301|1 430|тг
Рагу|тауық еті|1372|1 350|тг
Мадрид бедро||4732|3 050|тг
Мадрид крылья||4733|3 520|тг
Мадрид голень||4734|3 450|тг
Печень куриная||4684|700|тг
Желудок куриный||4424|730|тг
Филе куриное на подложке|Мираторг|4856|2 420|тг
Голень на подложке|Мираторг|4735|1 780|тг
Бедро на подложке|Мираторг|4736|1 920|тг
Крылья на подложке|Мираторг|5417|1 860|тг
Сердце «Ардагер»||2854|1 200|тг
Фарш «Бизон»||5140|1 000|тг""")),
 ("price-balyq", "Балық және теңіз өнімдері", "Рыба и морепродукты", "#0b7285", rows("""
Стейк сазана|||3 780|тг/кг
Филе судака|||3 690|тг/кг
Креветки в панцире|||4 000|тг/кг
Креветки «Полярис»|||4 800|тг/кг
Креветки салатные|||4 700|тг/кг
Креветки «Элит»|||3 830|тг/кг
Креветки «Марис»|||7 500|тг/кг
Плавники|||1 500|тг/кг
Минтай|||2 200|тг/кг
Стейк лосося|||8 500|тг/кг
Сёмга красная солёная|||12 800|тг/кг
Сёмга белая солёная|||10 500|тг/кг
Сёмга свежемороженая|||9 500|тг/кг
Филе сазана|||3 500|тг/кг
Пангасиус|||1 890|тг/кг""")),
]

CSS = """*{margin:0;padding:0;box-sizing:border-box}
body{width:1240px;height:1754px;display:flex;flex-direction:column;font-family:'Montserrat','Noto Sans','DejaVu Sans',sans-serif;background:#fff;color:#151515}
header{background:var(--c);color:#fff;text-align:center;padding:30px 30px 32px}
.shop{font-size:30px;font-weight:600}
h1{font-size:58px;font-weight:800;line-height:1.15;margin:10px 0 4px}
h2{font-size:36px;font-weight:500}
main{flex:1;display:flex;flex-direction:column;padding:18px 40px 30px;min-height:0}
.r{flex:1;display:flex;align-items:center;gap:20px;border-bottom:2px solid #ddd;padding:0 14px;min-height:0}
.r:nth-child(even){background:#f3f3f3}
.n{flex:1;font-size:var(--f);font-weight:600;line-height:1.15}
.n small{display:block;font-size:.66em;font-weight:500;color:#555}
.k{width:110px;font-size:24px;color:#777;text-align:center}
.p{font-size:calc(var(--f)*1.3);font-weight:800;white-space:nowrap;text-align:right;color:var(--c)}
.k+.p{min-width:190px}
.p i{font-style:normal;font-size:.55em;font-weight:600;margin-left:8px;color:#333}
"""

def page_html(kz, ru, color, items):
    n = len(items)
    size = 48 if n <= 10 else 40 if n <= 17 else 30
    body = ""
    for name, note, code, price, unit in items:
        e = html.escape
        body += (f'<div class="r"><div class="n">{e(name)}' + (f"<small>{e(note)}</small>" if note else "")
                 + "</div>" + (f'<div class="k">{e(code)}</div>' if code else "")
                 + f'<div class="p">{e(price)}<i>{e(unit)}</i></div></div>')
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>'
            f'<body style="--c:{color};--f:{size}px"><header><div class="shop">«Жұмахан» супермаркеті</div>'
            f'<h1>{kz}</h1><h2>{ru}</h2></header><main>{body}</main>')

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    page = browser.new_page(viewport={"width": 1240, "height": 1754}, device_scale_factor=2)
    for name, kz, ru, color, items in LISTS:
        page.set_content(page_html(kz, ru, color, items))
        page.evaluate("document.fonts.ready")
        over = page.evaluate("document.documentElement.scrollHeight")
        page.screenshot(path=str(OUT / f"{name}.jpg"), type="jpeg", quality=92)
        print(name, len(items), over)
    browser.close()
