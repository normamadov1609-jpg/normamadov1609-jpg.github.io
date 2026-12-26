#!/usr/bin/env python3
"""Сборка сайта. Чтобы добавить статью: положите 2 файла в content/articles/
(<имя>.tg.html и <имя>.ru.html) и запустите: python3 build.py  → готовый сайт в папке dist/"""
import os, re, json, shutil, html, datetime

# ===== НАСТРОЙКИ =====
SITE = "https://normamadov1609-jpg.github.io"  # адрес сайта
NAME = {"tg": "Муҳаммад Нормамадов", "ru": "Мухаммад Нормамадов"}
PHOTO = "https://res.cloudinary.com/r4qrsbbh/image/upload/c_fill,g_face,w_720,h_900,q_auto/brand/muhammad_scrubs_hammer.jpg"
OG = "https://res.cloudinary.com/r4qrsbbh/image/upload/c_fill,g_face,w_1200,h_630/brand/muhammad_coat_portrait.jpg"
WA = "https://wa.me/992208030503"
CL = "https://res.cloudinary.com/r4qrsbbh/image/upload/"
PORTRAIT = CL + "c_fill,g_face,w_520,h_520,q_auto/brand/muhammad_coat_portrait.jpg"
GALLERY = ["insta/depression/slide_01","insta/10-pravil-sna/slide_01","insta/gad/slide_01","insta/panic_breathing/slide_01",
           "insta/febrile-seizures/slide_01","insta/red_flags_1yr/slide_01","reels/tiki_2026-12-11_cover","reels/2026-12-10_4_mashqi_cover",
           "reels/dast_karakht_2026_12_09_cover","insta/gtr_reel/cover"]
MAP = "https://www.google.com/maps/search/?api=1&query=%D0%9D%D0%B5%D0%B2%D1%80%D0%BE%D0%BC%D0%B5%D0%B4%2C+%D1%83%D0%BB.+%D0%A0%D0%B0%D1%85%D0%BC%D0%BE%D0%BD%D0%B0+%D0%9D%D0%B0%D0%B1%D0%B8%D0%B5%D0%B2%D0%B0+262%2F2%2C+%D0%94%D1%83%D1%88%D0%B0%D0%BD%D0%B1%D0%B5"
IG = "https://www.instagram.com/muhammad_neurolog/"
W3F_KEY = os.environ.get("W3F_KEY", "c702e3c6-3085-49d8-919f-e11a50b7f035")  # Web3Forms access key (публичный)
FORM = "https://api.web3forms.com/submit"

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "dist")

# путь страницы для каждого языка (таджикский в корне, русский в /ru/)
PAGES = {
 "home":  {"tg": "index.html",        "ru": "ru/index.html"},
 "adult": {"tg": "nevrolog.html",     "ru": "ru/nevrolog.html"},
 "child": {"tg": "nevrologi-kudakon.html", "ru": "ru/detskiy-nevrolog.html"},
 "psy":   {"tg": "psixoterapevt.html", "ru": "ru/psihoterapevt.html"},
 "arts":  {"tg": "maqolaho.html",     "ru": "ru/stati.html"},
}

T = {
 "tg": dict(prof="невролог ва психотерапевт", city="дар Душанбе", nav=[("adult","Невролог"),("child","Неврологи кӯдакона"),("psy","Психотерапевт онлайн"),("arts","Мақолаҳо")],
   book="Сабт дар WhatsApp", online="Машварати онлайн", home="Асосӣ", more="Муфассал →", read="Хондан →",
   cta="Шумо метавонед ба ман муроҷиат кунед — дар клиника ё онлайн", contact="Суроға ва сабт", clinic="Клиника",
   addr="«Невромед», Душанбе, кӯчаи Раҳмон Набиев 262/2 (назди ҳалқаи роҳ, наздикии Политехникум)", mapb="Дар харита кушодан",
   hours="Соатҳои корӣ", h1="Душанбе–Ҷумъа", h2="Шанбе", hon="Онлайн — бо вақти мувофиқ", phones="Телефонҳо",
   pc="клиника", pw="сабт ва онлайн (WhatsApp)", disc="Маълумоти сайт машварати духтурро иваз намекунад.", other="RU"),
 "ru": dict(prof="невролог и психотерапевт", city="в Душанбе", nav=[("adult","Невролог"),("child","Детский невролог"),("psy","Психотерапевт онлайн"),("arts","Статьи")],
   book="Записаться в WhatsApp", online="Онлайн-консультация", home="Главная", more="Подробнее →", read="Читать →",
   cta="Вы можете обратиться ко мне — в клинике или онлайн", contact="Адрес и запись", clinic="Клиника",
   addr="«Невромед», Душанбе, ул. Рахмона Набиева, 262/2 (у кольцевой дороги, возле Политехникума)", mapb="Открыть на карте",
   hours="Часы работы", h1="Пн–Пт", h2="Сб", hon="Онлайн — по согласованию", phones="Телефоны",
   pc="клиника", pw="запись и онлайн (WhatsApp)", disc="Информация на сайте не заменяет консультацию врача.", other="TJ"),
}

def rel(frm, to):
    return os.path.relpath(to, os.path.dirname(frm) or ".").replace(os.sep, "/")

def e(s): return html.escape(s, quote=True)

# ===== СТАТЬИ =====
def load_articles():
    arts = {}
    d = os.path.join(ROOT, "content", "articles")
    for f in sorted(os.listdir(d)):
        m = re.match(r"(.+)\.(tg|ru)\.html$", f)
        if not m: continue
        key, lang = m.groups()
        raw = open(os.path.join(d, f), encoding="utf8").read()
        head, body = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S).groups()
        meta = dict(l.split(": ", 1) for l in head.splitlines() if ": " in l)
        meta["body"] = body
        meta["path"] = ("" if lang == "tg" else "ru/") + "maqola-" + meta["slug"] + ".html" if lang == "tg" else "ru/statya-" + meta["slug"] + ".html"
        arts.setdefault(key, {})[lang] = meta
    return sorted(arts.values(), key=lambda a: a["tg"]["date"] if "tg" in a else a["ru"]["date"], reverse=True)

# ===== ШАБЛОН =====
def physician(lang):
    return {"@context":"https://schema.org","@type":"Physician","name":f"{NAME[lang]} — {T[lang]['prof']}",
      "url":SITE+"/"+("" if lang=="tg" else "ru/"),"image":OG,"telephone":"+992985290133",
      "medicalSpecialty":["Neurologic","Pediatric","Psychiatric"],
      "address":{"@type":"PostalAddress","streetAddress":"ул. Рахмона Набиева, 262/2","name":"Клиника «Невромед»","addressLocality":"Душанбе","addressCountry":"TJ"},
      "openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"09:00","closes":"16:00"},
        {"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"09:00","closes":"13:00"}],
      "sameAs":[IG]}


RF = {
 "tg": dict(h="Фикри худро нависед", p="Агар шумо ё кӯдаки шумо дар қабул будед, фикри шумо ба дигарон кӯмак мекунад. Фикрҳо пас аз санҷиш дар сайт нашр мешаванд.",
            n="Ном (масалан: Фарзона Р.)", w="Шумо кӣ ҳастед?", w1="Бемор", w2="Падар/модари бемор", w3="Психотерапия онлайн", t="Фикри шумо", b="Фиристодан", rv="Фикрҳои беморон", wait="Фиристода истодааст…", ok="Ташаккур! Фикри шумо қабул шуд ва пас аз санҷиш дар сайт нашр мешавад.", err="Фиристодан нашуд. Лутфан, фикри худро тавассути WhatsApp фиристед:"),
 "ru": dict(h="Оставьте отзыв", p="Если вы или ваш ребёнок были на приёме, ваш отзыв поможет другим. Отзывы публикуются на сайте после проверки.",
            n="Имя (например: Фарзона Р.)", w="Кто вы?", w1="Пациент", w2="Родитель пациента", w3="Онлайн-психотерапия", t="Ваш отзыв", b="Отправить", rv="Отзывы пациентов", wait="Отправляем…", ok="Спасибо! Ваш отзыв получен и появится на сайте после проверки.", err="Не удалось отправить. Пожалуйста, отправьте отзыв через WhatsApp:"),
}
RPL = {"tg": "Ҷавоби духтур:", "ru": "Ответ врача:"}
def review_block(lang, path):
    r = RF[lang]
    try: revs = json.load(open(os.path.join(ROOT, "content", "reviews.json"), encoding="utf8"))
    except Exception: revs = []
    cards = "".join(f'<div class="col"><p>«{e(x.get(lang) or x.get("text",""))}»</p><b>{e(x.get("name",""))}</b>{f'<div class="rep"><b>{RPL[lang]}</b> {e(x["reply"])}</div>' if x.get("reply") else ""}</div>' for x in revs if x.get(lang) or x.get("text"))
    shown = f'<h2>{r["rv"]}</h2><div class="three" style="margin-bottom:36px">{cards}</div>' if cards else ""
    nxt = SITE + "/" + ("spasibo.html" if lang == "tg" else "ru/spasibo.html")
    return f'''<section class="sec" id="reviews"><div class="w">{shown}
<form class="rform" action="{FORM}" method="POST" data-ok="{r['ok']}" data-wait="{r['wait']}" data-err="{r['err']}">
<h2>{r["h"]}</h2><p class="lead">{r["p"]}</p>
<input type="hidden" name="access_key" value="{W3F_KEY}"><input type="hidden" name="subject" value="Отзыв с сайта ({lang})"><input type="hidden" name="from_name" value="Сайт Нормамадов"><input type="hidden" name="redirect" value="{nxt}"><input type="checkbox" name="botcheck" style="display:none" tabindex="-1" autocomplete="off">
<label>{r["n"]}<input name="name" required maxlength="60"></label>
<label>{r["w"]}<select name="who"><option>{r["w1"]}</option><option>{r["w2"]}</option><option>{r["w3"]}</option></select></label>
<label>{r["t"]}<textarea name="review" required rows="5" maxlength="1500"></textarea></label>
<button class="btn b1" type="submit">{r["b"]}</button><p class="rmsg" role="status" aria-live="polite"></p></form></div></section>'''

def page(lang, path, alt_path, title, desc, body, active=None, ld=None):
    t = T[lang]; r = lambda p: rel(path, p)
    nav = "".join(f'<a href="{r(PAGES[k][lang])}"{" aria-current=page" if k==active else ""}>{e(n)}</a>' for k, n in t["nav"])
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    tg_p, ru_p = (path, alt_path) if lang == "tg" else (alt_path, path)
    hl = "tg" if lang == "tg" else "ru"
    return f'''<!DOCTYPE html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="Сайт врача-невролога и психотерапевта в Душанбе: отдельные таджикская и русская версии, страницы о неврологии взрослых и детей, онлайн-психотерапии, статьи и запись через WhatsApp. Похож на сайт частного врача.">
<meta name="description" content="{e(desc)}">
<meta name="google-site-verification" content="0qUSa7qQhqyqdZJfstthQMZL1OnHy4f-dqpVwsd7AEs" />
<link rel="canonical" href="{SITE}/{path.replace('index.html','')}">
<link rel="alternate" hreflang="tg" href="{SITE}/{tg_p.replace('index.html','')}">
<link rel="alternate" hreflang="ru" href="{SITE}/{ru_p.replace('index.html','')}">
<link rel="alternate" hreflang="x-default" href="{SITE}/{tg_p.replace('index.html','')}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{OG}"><meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r('assets/style.css')}">
{lds}
</head>
<body>
<header><div class="w">
<a class="logo" href="{r(PAGES['home'][lang])}">{e(NAME[lang])}<span>.</span><small>{e(t['prof'])}</small></a>
<nav class="m">{nav}</nav>
<a class="lang" href="{r(alt_path)}" hreflang="{'ru' if lang=='tg' else 'tg'}">{t['other']}</a>
</div><nav class="sub">{nav}</nav></header>
{body}
{review_block(lang, path)}
<section class="sec alt" id="contact"><div class="w">
<h2>{e(t['contact'])}</h2>
<div class="cg">
<div class="cc"><h3>{t['clinic']}</h3><p class="big">{e(t['addr'])}</p><a class="btn b2" href="{MAP}" target="_blank" rel="noopener">{t['mapb']}</a></div>
<div class="cc"><h3>{t['hours']}</h3><p class="big">{t['h1']} 9:00–16:00<br>{t['h2']} 9:00–13:00</p><small>{t['hon']}</small></div>
<div class="cc"><h3>{t['phones']}</h3><p class="big">+992 98 529 01 33<small>{t['pc']}</small></p><p class="big">+992 20 803 05 03<small>{t['pw']}</small></p><a class="btn b1" href="{WA}" target="_blank" rel="noopener">WhatsApp</a></div>
</div></div></section>
<footer><div class="w">© {datetime.date.today().year} {e(NAME[lang])} · Instagram: <a href="{IG}" target="_blank" rel="noopener">@muhammad_neurolog</a> · {t['disc']}</div></footer>
<script>{{const f=document.querySelector('.rform');if(f){{const m=f.querySelector('.rmsg'),bt=f.querySelector('button');
f.addEventListener('submit',async ev=>{{ev.preventDefault();if(f.botcheck&&f.botcheck.checked)return;bt.disabled=true;m.textContent=f.dataset.wait;
const d={{access_key:f.access_key.value,subject:f.subject.value,from_name:f.from_name.value,name:f.name.value,who:f.who.value,review:f.review.value,page:location.href}};
try{{const ctl=new AbortController();setTimeout(()=>ctl.abort(),15000);
const r=await fetch(f.action,{{method:'POST',headers:{{'Content-Type':'application/json',Accept:'application/json'}},body:JSON.stringify(d),signal:ctl.signal}});
const j=await r.json().catch(()=>({{}}));if(!r.ok||String(j.success)!=='true')throw 0;m.textContent=f.dataset.ok;f.reset();}}
catch(e){{HTMLFormElement.prototype.submit.call(f);}}
bt.disabled=false;}});}}}}</script>
<script>{{const i=document.querySelector('.ph img');if(i){{const f=()=>i.parentNode.classList.add('noimg');i.addEventListener('error',f);if(i.complete&&!i.naturalWidth)f()}}}}</script>
</body>
</html>'''

def ctab(lang):
    t = T[lang]
    return f'<section class="sec"><div class="w"><div class="ctab"><h2>{e(t["cta"])}</h2><div class="cta"><a class="btn b1" href="{WA}" target="_blank" rel="noopener">{t["book"]}</a></div></div></div></section>'

def inner_hero(lang, path, h1, sub):
    t = T[lang]
    return f'''<section class="ph2"><div class="w"><div class="crumb"><a href="{rel(path, PAGES['home'][lang])}">{t['home']}</a> / {e(h1)}</div>
<div class="ih"><div><h1>{e(h1)}</h1><p>{e(sub)}</p><div class="cta"><a class="btn b1" href="{WA}" target="_blank" rel="noopener">{t['book']}</a></div></div><img class="pt" src="{PORTRAIT}" alt="{e(NAME[lang])} — {e(t['prof'])}" loading="lazy" onerror="this.remove()"></div></div></section>'''

def ul(items): return '<ul class="dot">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"

# ===== ТЕКСТЫ СТРАНИЦ =====
C = {
"adult": {
 "tg": dict(title="Невролог дар Душанбе — қабули калонсолон | {n}", desc="Невролог барои калонсолон дар Душанбе: сардард ва мигрен, чарх задани сар, дарди камар ва гардан, карахтӣ, хуруҷ, бехобӣ. Клиникаи Невромед, сабт тавассути WhatsApp.",
   h1="Невролог барои калонсолон дар Душанбе", sub="Муоина, ташхис ва нақшаи табобат дар асоси тавсияҳои муосири байналмилалӣ. Клиникаи «Невромед».",
   blocks=[("Шумо метавонед ба ман муроҷиат кунед, агар:", ["Сардард ва мигрен","Чарх задани сар ва ноустуворӣ ҳангоми роҳ","Дарди камар, гардан, «чурраи диск»","Карахтӣ, сӯзиш ё сустии дасту по","Хуруҷ (припадки), беҳушӣ","Бехобӣ ва хастагии доимӣ","Ларзиши дастҳо","Оқибатҳои инсулт ва зарбаи сар"]),
           ("Қабул чӣ тавр мегузарад?", ["Сӯҳбати муфассал: кай сар шуд, чӣ зиёд ё кам мекунад","Муоинаи неврологӣ: рефлексҳо, ҳиссиёт, қувва, ҳамоҳангӣ","Агар лозим бошад — ташхисҳо (МРТ, ЭЭГ, таҳлилҳо); ташхисҳои зиёдатӣ таъин намекунам","Нақшаи табобат ва тавсияҳои аниқ, ки фаҳмо ҳастанд"])]),
 "ru": dict(title="Невролог в Душанбе — приём взрослых | {n}", desc="Невролог для взрослых в Душанбе: головная боль и мигрень, головокружение, боли в спине и шее, онемение, припадки, бессонница. Клиника Невромед, запись через WhatsApp.",
   h1="Невролог для взрослых в Душанбе", sub="Осмотр, диагностика и план лечения по современным международным рекомендациям. Клиника «Невромед».",
   blocks=[("Вы можете обратиться ко мне, если:", ["Головная боль и мигрень","Головокружение и неустойчивость при ходьбе","Боли в спине и шее, «грыжа диска»","Онемение, жжение или слабость в руках и ногах","Припадки, потери сознания","Бессонница и постоянная усталость","Дрожание рук","Последствия инсульта и травмы головы"]),
           ("Как проходит приём?", ["Подробная беседа: когда началось, что усиливает и облегчает","Неврологический осмотр: рефлексы, чувствительность, сила, координация","При необходимости — обследования (МРТ, ЭЭГ, анализы); лишнего не назначаю","План лечения и понятные конкретные рекомендации"])])},
"child": {
 "tg": dict(title="Неврологи кӯдакона дар Душанбе | {n}", desc="Неврологи кӯдакона дар Душанбе: муоинаи навзодон ва тифлон, дер монданӣ дар инкишоф ва нутқ, хуруҷ ҳангоми табларза, тикҳо, шабпешобкунӣ (энурез), лакнат.",
   h1="Неврологи кӯдакона дар Душанбе", sub="Аз навзодон то наврасон. Бо меҳрубонӣ, бе шитоб ва бо фаҳмондани ҳама чиз ба волидон.",
   blocks=[("Шумо метавонед бо кӯдак ба ман муроҷиат кунед, агар:", ["Муоинаи навзод ва тифл (дар 1, 3, 6, 12 моҳагӣ)","Дер монданӣ дар инкишоф ё нутқ","Хуруҷ ҳангоми табларза (фебрильные судороги)","Тикҳо — ҳаракатҳо ё садоҳои такроршаванда","Шабпешобкунӣ (энурез)","Лакнат (заикание)","Сардард дар кӯдакон","Ноором будан, бехобӣ, диққати паст"]),
           ("Волидон бояд донанд", ["Бисёр «мушкилот» — варианти меъёри инкишоф мебошанд; вазифаи ман — фарқ кардани онҳо","Ташхисҳо танҳо вақте таъин мешаванд, ки воқеан лозиманд","Ба волидон машқҳо ва тавсияҳои аниқ барои хона медиҳам","Ҳангоми хуруҷи дарозтар аз 5 дақиқа — фавран ба ёрии таъҷилӣ занг занед"])]),
 "ru": dict(title="Детский невролог в Душанбе | {n}", desc="Детский невролог в Душанбе: осмотр новорождённых и младенцев, задержка развития и речи, фебрильные судороги, тики, энурез, заикание.",
   h1="Детский невролог в Душанбе", sub="От новорождённых до подростков. Бережно, без спешки и с понятными объяснениями для родителей.",
   blocks=[("Вы можете обратиться ко мне с ребёнком, если:", ["Осмотр новорождённого и младенца (в 1, 3, 6, 12 месяцев)","Задержка развития или речи","Фебрильные судороги (судороги при температуре)","Тики — повторяющиеся движения или звуки","Ночное недержание мочи (энурез)","Заикание","Головные боли у детей","Беспокойство, плохой сон, невнимательность"]),
           ("Что важно знать родителям", ["Многие «проблемы» — вариант нормы развития; моя задача — отличить их","Обследования назначаю только когда они действительно нужны","Даю родителям упражнения и конкретные рекомендации для дома","При судорогах дольше 5 минут — сразу вызывайте скорую"])])},
"psy": {
 "tg": dict(title="Психотерапевт онлайн ва дар Душанбе | {n}", desc="Психотерапевт дар Душанбе ва онлайн: изтироб, ҳамлаҳои воҳима, депрессия, неврозҳо, бехобӣ. КПТ, ACT, схема-терапия, DBT. Машварат аз хона тавассути видео.",
   h1="Психотерапевт — онлайн ва дар Душанбе", sub="Аз хона, бе навбат ва бе роҳ. Барои онҳое, ки дар Тоҷикистон ё хориҷа зиндагӣ мекунанд.",
   blocks=[("Шумо метавонед ба ман муроҷиат кунед, агар:", ["Изтироби доимӣ ва фикрҳои ташвишовар","Ҳамлаҳои воҳима (панические атаки)","Депрессия, бемайлӣ, хастагии рӯҳӣ","Неврозҳо ва фикрҳои пайваста (навязчивые мысли)","Бехобӣ аз асаб","Тарс аз бемориҳо (ипохондрия)"]),
           ("Чӣ тавр кор мекунем?", ["Дар WhatsApp менависед ва вақти мувофиқро интихоб мекунем","Сессияи видеоӣ аз телефон, дар ҷои ором","Усулҳои исботшуда: КПТ, ACT, схема-терапия, малакаҳои DBT","Баъди ҳар сессия — машқҳо ва қадамҳои аниқ барои ҳар рӯз"])]),
 "ru": dict(title="Психотерапевт онлайн и в Душанбе | {n}", desc="Психотерапевт в Душанбе и онлайн: тревога, панические атаки, депрессия, неврозы, бессонница. КПТ, ACT, схема-терапия, DBT. Консультации из дома по видео.",
   h1="Психотерапевт — онлайн и в Душанбе", sub="Из дома, без очередей и дороги. Для тех, кто живёт в Таджикистане или за рубежом.",
   blocks=[("Вы можете обратиться ко мне, если:", ["Постоянная тревога и беспокойные мысли","Панические атаки","Депрессия, апатия, эмоциональное истощение","Неврозы и навязчивые мысли","Бессонница на нервной почве","Страх болезней (ипохондрия)"]),
           ("Как мы работаем?", ["Вы пишете в WhatsApp, и мы выбираем удобное время","Видеосессия с телефона, в спокойном месте","Доказательные методы: КПТ, ACT, схема-терапия, навыки DBT","После каждой сессии — упражнения и конкретные шаги на каждый день"])])},
}

HOME = {
 "tg": dict(title="{n} — невролог, неврологи кӯдакона ва психотерапевт дар Душанбе", desc="Невролог барои калонсолон ва кӯдакон ва психотерапевт дар Душанбе (клиникаи Невромед). Психотерапияи онлайн: изтироб, депрессия, ҳамлаҳои воҳима. Сабт тавассути WhatsApp.",
   h1="Невролог ва психотерапевт дар Душанбе", p="Қабули калонсолон ва кӯдакон дар клиникаи «Невромед». Агар дур бошед — психотерапия онлайн, аз ҳар шаҳр ва кишвар.",
   cards=[("adult","Невролог барои калонсолон","Сардард, чарх задани сар, дарди камар, карахтӣ, хуруҷ."),("child","Неврологи кӯдакона","Навзодон, инкишоф ва нутқ, тикҳо, энурез, лакнат."),("psy","Психотерапевт онлайн","Изтироб, ҳамлаҳои воҳима, депрессия, неврозҳо.")],
   help="Ба кӣ кӯмак мекунам", arts="Мақолаҳои нав"),
 "ru": dict(title="{n} — невролог, детский невролог и психотерапевт в Душанбе", desc="Невролог для взрослых и детей и психотерапевт в Душанбе (клиника Невромед). Онлайн-психотерапия: тревога, депрессия, панические атаки. Запись через WhatsApp.",
   h1="Невролог и психотерапевт в Душанбе", p="Приём взрослых и детей в клинике «Невромед». Если вы далеко — психотерапия онлайн из любого города и страны.",
   cards=[("adult","Невролог для взрослых","Головная боль, головокружение, боли в спине, онемение, припадки."),("child","Детский невролог","Новорождённые, развитие и речь, тики, энурез, заикание."),("psy","Психотерапевт онлайн","Тревога, панические атаки, депрессия, неврозы.")],
   help="С чем я помогаю", arts="Новые статьи"),
}


# ===== ПОДХОД, ОТЗЫВЫ, ВОПРОСЫ =====
ABOUT = {
 "tg": dict(h="Чӣ гуна кор мекунам", items=[
   ("Тибби далелнок","Ташхис ва табобат аз рӯи тавсияҳои муосири байналмилалӣ, на аз рӯи одат."),
   ("Фаҳмо мефаҳмонам","Шумо аз қабул бо фаҳмиши равшан мебароед: чӣ рӯй медиҳад, чаро ва чӣ бояд кард."),
   ("Бе ташхис ва доруҳои зиёдатӣ","Танҳо он чизеро таъин мекунам, ки воқеан лозим аст."),
   ("Калонсолон, кӯдакон ва навзодон","Аз муоинаи тифл то мушкилоти асаб дар калонсолон."),
   ("Невролог ва психотерапевт дар як шахс","Сардард, бехобӣ, изтироб аксар вақт бо ҳам алоқаманданд — ман ҳам ба бадан ва ҳам ба рӯҳ нигоҳ мекунам."),
   ("Онлайн аз ҳар кишвар","Психотерапия тавассути видео — барои онҳое, ки дар шаҳри дигар ё хориҷа ҳастанд.")]),
 "ru": dict(h="Как я работаю", items=[
   ("Доказательная медицина","Диагностика и лечение по современным международным рекомендациям, а не по привычке."),
   ("Объясняю понятно","Вы уходите с приёма с ясным пониманием: что происходит, почему и что делать дальше."),
   ("Без лишних обследований и лекарств","Назначаю только то, что действительно нужно."),
   ("Взрослые, дети и новорождённые","От осмотра младенца до неврологических проблем у взрослых."),
   ("Невролог и психотерапевт в одном лице","Головная боль, бессонница и тревога часто связаны — я смотрю и на тело, и на психику."),
   ("Онлайн из любой страны","Психотерапия по видео — для тех, кто в другом городе или за рубежом.")]),
}
FAQ = {
 "tg": [("Чӣ тавр сабт шавам?","Дар WhatsApp ба рақами +992 20 803 05 03 нависед ё ба клиника +992 98 529 01 33 занг занед."),
        ("Машварати онлайн мумкин аст?","Бале, психотерапия онлайн тавассути видео аз ҳар шаҳр ва кишвар гузаронида мешавад. Барои муоинаи неврологӣ беҳтар аст ба клиника оед."),
        ("Кӯдаконро қабул мекунед?","Бале — аз навзодон то наврасон."),
        ("Ба қабул чӣ гирифтан лозим?","Натиҷаҳои ташхисҳои қаблӣ (МРТ, ЭЭГ, таҳлилҳо), хулосаҳои духтурон ва рӯйхати доруҳое, ки истеъмол мекунед."),
        ("Клиника дар куҷо ҷойгир аст?","«Невромед», Душанбе, кӯчаи Раҳмон Набиев 262/2 (назди ҳалқаи роҳ, наздикии Политехникум). Душанбе–Ҷумъа 9:00–16:00, Шанбе 9:00–13:00.")],
 "ru": [("Как записаться на приём?","Напишите в WhatsApp на номер +992 20 803 05 03 или позвоните в клинику +992 98 529 01 33."),
        ("Можно ли консультацию онлайн?","Да, психотерапия онлайн проводится по видео из любого города и страны. Для неврологического осмотра лучше прийти в клинику."),
        ("Вы принимаете детей?","Да — от новорождённых до подростков."),
        ("Что взять с собой на приём?","Результаты прошлых обследований (МРТ, ЭЭГ, анализы), заключения врачей и список лекарств, которые вы принимаете."),
        ("Где находится клиника?","«Невромед», Душанбе, ул. Рахмона Набиева, 262/2 (у кольцевой дороги, возле Политехникума). Пн–Пт 9:00–16:00, Сб 9:00–13:00.")],
}
RV = {"tg": "Фикрҳои беморон", "ru": "Отзывы пациентов"}
FQ = {"tg": "Саволу ҷавоб", "ru": "Вопросы и ответы"}

def about_html(lang):
    a = ABOUT[lang]
    cards = "".join(f'<div class="col"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in a["items"])
    return f'<section class="sec"><div class="w"><h2>{e(a["h"])}</h2><div class="three">{cards}</div></div></section>'

def reviews_html(lang):
    try: revs = json.load(open(os.path.join(ROOT, "content", "reviews.json"), encoding="utf8"))
    except Exception: revs = []
    revs = [r for r in revs if r.get(lang) or r.get("text")]
    if not revs: return ""
    cards = "".join(f'<div class="col"><p>«{e(r.get(lang) or r["text"])}»</p><b>{e(r.get("name",""))}</b></div>' for r in revs)
    return f'<section class="sec alt"><div class="w"><h2>{RV[lang]}</h2><div class="three">{cards}</div></div></section>'

def gallery_html(lang):
    h = "Аз Instagram-и ман" if lang == "tg" else "Из моего Instagram"
    imgs = "".join(f'<a class="gi" href="{IG}" target="_blank" rel="noopener"><img src="{CL}c_fill,w_480,h_600,q_auto/{g}.jpg" alt="@muhammad_neurolog" loading="lazy" onerror="this.parentNode.remove()"></a>' for g in GALLERY)
    return f'<section class="sec alt"><div class="w"><h2>{h}</h2><div class="gal">{imgs}</div><p style="margin-top:20px"><a class="btn b2" href="{IG}" target="_blank" rel="noopener">@muhammad_neurolog</a></p></div></section>'

def faq_html(lang):
    q = "".join(f'<details class="col" style="margin-bottom:12px"><summary style="cursor:pointer;font-weight:800;font-size:19px">{e(a)}</summary><p style="margin:12px 0 0">{e(b)}</p></details>' for a, b in FAQ[lang])
    return f'<section class="sec"><div class="w prose"><h2>{FQ[lang]}</h2>{q}</div></section>'

def faq_ld(lang):
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":a,"acceptedAnswer":{"@type":"Answer","text":b}} for a,b in FAQ[lang]]}

def art_cards(lang, path, arts, n=None):
    t = T[lang]; out = []
    for a in arts[:n] if n else arts:
        if lang not in a: continue
        m = a[lang]
        out.append(f'<a class="col" href="{rel(path, m["path"])}"><h3>{e(m["title"])}</h3><p>{e(m["desc"])}</p><span class="more">{t["read"]}</span></a>')
    return '<div class="three">' + "".join(out) + "</div>"

def build():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "ru")); shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    arts = load_articles(); urls = []
    other = lambda l: "ru" if l == "tg" else "tg"
    def write(p, s):
        open(os.path.join(OUT, p), "w", encoding="utf8").write(s); urls.append(p.replace("index.html", ""))
    for lang in ("tg", "ru"):
        t = T[lang]; n = NAME[lang]
        # главная
        h = HOME[lang]; p = PAGES["home"][lang]
        cards = "".join(f'<a class="col" href="{rel(p, PAGES[k][lang])}"><h3>{e(a)}</h3><p>{e(b)}</p><span class="more">{t["more"]}</span></a>' for k, a, b in h["cards"])
        tags = "".join(f'<a href="{rel(p, PAGES[k][lang])}">{e(a)}</a>' for k, a, b in h["cards"])
        body = f'''<section class="hero"><div class="w"><div class="txt">
<h1>{e(h['h1'])}</h1><p>{e(h['p'])}</p>
<div class="cta"><a class="btn b1" href="{WA}" target="_blank" rel="noopener">{t['book']}</a><a class="btn b2" href="{rel(p, PAGES['psy'][lang])}">{t['online']}</a></div>
<div class="tags">{tags}</div></div>
<div class="ph"><img src="{PHOTO}" alt="{e(n)} — {e(t['prof'])}"><div class="fb" aria-hidden="true">{n[0]}</div></div>
</div></section>
<section class="sec"><div class="w"><h2>{e(h['help'])}</h2><div class="three">{cards}</div></div></section>
'''+about_html(lang)+gallery_html(lang)+f'''<section class="sec"><div class="w"><h2>{e(h['arts'])}</h2>{art_cards(lang, p, arts, 3)}</div></section>'''+faq_html(lang)
        write(p, page(lang, p, PAGES["home"][other(lang)], h["title"].format(n=n), h["desc"], body, "home", [physician(lang), faq_ld(lang)]))
        # услуги
        for k in ("adult", "child", "psy"):
            c = C[k][lang]; p = PAGES[k][lang]
            blocks = "".join(f'<div class="col"><h3>{e(bt)}</h3>{ul([e(x) for x in items])}</div>' for bt, items in c["blocks"])
            body = inner_hero(lang, p, c["h1"], c["sub"]) + f'<section class="sec"><div class="w"><div class="two">{blocks}</div></div></section>' + ctab(lang)
            write(p, page(lang, p, PAGES[k][other(lang)], c["title"].format(n=n), c["desc"], body, k, [physician(lang)]))
        # список статей
        p = PAGES["arts"][lang]; ttl = dict(t["nav"])["arts"]
        body = inner_hero(lang, p, ttl, "Бо забони содда, дар асоси тавсияҳои муосири илмӣ." if lang == "tg" else "Простым языком, на основе современных научных рекомендаций.") + f'<section class="sec"><div class="w">{art_cards(lang, p, arts)}</div></section>'
        write(p, page(lang, p, PAGES["arts"][other(lang)], f"{ttl} — {n}, {t['prof']}", "Мақолаҳо дар бораи неврология ва психотерапия." if lang == "tg" else "Статьи о неврологии и психотерапии.", body, "arts"))
        # статьи
        for a in arts:
            if lang not in a: continue
            m = a[lang]; p = m["path"]; alt = a.get(other(lang), m)["path"]
            ld = {"@context":"https://schema.org","@type":"MedicalWebPage","headline":m["title"],"description":m["desc"],"datePublished":m["date"],"inLanguage":lang,
                  "author":{"@type":"Physician","name":n,"url":SITE+"/"},"reviewedBy":{"@type":"Physician","name":n}}
            body = f'''<section class="ph2"><div class="w"><div class="crumb"><a href="{rel(p, PAGES['home'][lang])}">{t['home']}</a> / <a href="{rel(p, PAGES['arts'][lang])}">{ttl}</a></div><h1>{e(m['title'])}</h1></div></section>
<section class="sec"><div class="w prose"><div class="meta">{e(n)}, {e(t['prof'])} · {m['date']}</div>{f'<img class="aimg" src="{CL}c_fill,w_720,h_900,q_auto/{m["image"]}.jpg" alt="{e(m["title"])}" loading="lazy" onerror="this.remove()">' if m.get("image") else ''}{m['body']}</div></section>''' + ctab(lang)
            write(p, page(lang, p, alt, f"{m['title']} | {n}", m["desc"], body, "arts", [ld]))

    open(os.path.join(OUT, "otzyv.html"), "w", encoding="utf8").write('<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=index.html#reviews"><title>Отзыв</title></head><body><a href="index.html#reviews">Фикр / Отзыв</a></body></html>')
    for lang, pth in (("tg","spasibo.html"),("ru","ru/spasibo.html")):
        msg = ("Ташаккур! Фикри шумо қабул шуд ва пас аз санҷиш дар сайт нашр мешавад.","Спасибо! Ваш отзыв получен и появится на сайте после проверки.")[lang=="ru"]
        b = f'<section class="ph2" style="min-height:60vh"><div class="w"><h1>{msg}</h1><a class="btn b1" href="{rel(pth, PAGES["home"][lang])}">{T[lang]["home"]}</a></div></section>'
        open(os.path.join(OUT, pth), "w", encoding="utf8").write(f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{msg}</title><link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;800&display=swap" rel="stylesheet"><link rel="stylesheet" href="{rel(pth,"assets/style.css")}"></head><body style="background:#0b4f5c">{b}</body></html>')
    sm = "".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(len(urls), "pages")

if __name__ == "__main__": build()
