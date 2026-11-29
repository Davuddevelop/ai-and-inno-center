#!/usr/bin/env python3
"""Builds the pages of the "Mexatronika və rəqəmsal istehsal" training as one print-ready HTML file.

Design comes from the course decks (docs/curriculum/src/engine.css and lib.py). Nothing here prints: build.py sends the
HTML to Chromium, then adds the interactive parts (links, bookmarks, form fields) with PyMuPDF.

Interactive slots are written as <span class="fld" data-f="..."> and links as <a data-goto="page-key">. build.py reads their
positions from the rendered page and turns them into real PDF fields and links.
"""
import html as _html
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
CUR = ROOT.parents[0].parent / "curriculum" / "src"        # docs/curriculum/src, the course design system
sys.path.insert(0, str(CUR))
sys.path.insert(0, str(HERE))
import diagrams  # noqa: E402
import lib  # noqa: E402
from lib import B, CALLOUT, CARD, COLS, FLOW, STEPS, TABLE, UL, Raw, fmt, slide  # noqa: E402

OUTDIR = ROOT / "build"
TITLE = "Mexatronika və rəqəmsal istehsal"

# "dark" (navy pages) or "white"; set from --theme in main(). The white pages need the navy version of our logo.
THEME = "dark"
LOGO = "logo-mark.png"


# ------------------------------------------------------------------ small helpers
def attr(s):
    return _html.escape(str(s), quote=True)


def img(name, cls="", style="", alt=""):
    return Raw(f'<img class="ph {cls}" src="../assets/{name}" alt="{attr(alt)}" style="{style}">')


def go(key, text, primary=False, small=False):
    cls = "go" + (" p" if primary else "") + (" sm" if small else "")
    return Raw(f'<a class="{cls}" data-goto="{key}">{lib.esc(text)}</a>')


def fld(kind, name, label, cls="", style="", **data):
    extra = "".join(f' data-{k}="{attr(v)}"' for k, v in data.items())
    return Raw(f'<span class="fld {cls}" style="{style}" data-f="{kind}" data-name="{attr(name)}" data-label="{attr(label)}"{extra}></span>')


def chk(name, label):
    return fld("check", name, label, "chk")


def radio(group, value, label):
    return fld("radio", group, label, "rad", value=value)


def combo(name, label, choices, width=78):
    return fld("combo", name, label, "cmb", f"width:{width}px", choices=",".join(choices))


def text(name, label, height=56, multiline=False, size=19):
    return fld("text", name, label, "txt", f"height:{height}px", multiline="1" if multiline else "0", size=size)


def row_btns(*items):
    return Raw('<div class="btnrow">' + "".join(items) + "</div>")


def crow(name, content):
    return Raw(f'<div class="crow">{chk(name, "Təsdiq: " + re.sub(r"[*`]", "", content)[:60])}<div>{fmt(content)}</div></div>')


def lbadge(c):
    return f'<span class="lb">{c}</span>'


# ------------------------------------------------------------------ page registry
ROOMY = {"m1-match", "m1-order", "m1-loops", "m1-quiz", "m2-trade", "m2-safety", "m2-quiz", "m3-lcheck", "m3-quiz", "m4-scen", "m5-cycle", "key1", "key2"}
PAGES = []      # (key, section label, builder)
PNUM = {}       # key -> 1-based page number, filled before any page is built


def page(key, section):
    def deco(fn):
        PAGES.append((key, section, fn))
        return fn
    return deco


def inner(title, body, kicker="", lede=""):
    return slide(title, body, kicker=kicker, lede=lede).html


# ------------------------------------------------------------------ quiz and key helpers
def quiz(mod, items, key_page):
    blocks = []
    for n, (q, opts) in enumerate(items, 1):
        o = "".join(
            f'<div class="o">{radio(f"{mod}_q{n}", "ABCD"[i], f"{n}-ci sual, variant {chr(65 + i)}")}<span><b>{chr(65 + i)}</b>{fmt(t)}</span></div>'
            for i, t in enumerate(opts))
        blocks.append(f'<div class="q"><div class="qh"><i>{n}</i><span>{fmt(q)}</span></div><div class="qo">{o}</div></div>')
    return Raw('<div class="qs">' + "".join(blocks) + "</div>")


def keytable(headers, rows):
    t = TABLE(headers, rows)
    return Raw(str(t).replace('class="tbl"', 'class="tbl kt"'))


# ================================================================== content
@page("cover", "")
def p_cover():
    html = f'''<div class="inner">
  <div class="kicker">Rəqəmsal istehsal seriyası</div>
  <h1>Mexatronika və rəqəmsal <em>istehsal</em></h1>
  <p class="sub">3D çap · CNC freze · lazer kəsmə</p>
  <div class="meta"><span class="tag a">Təlim materialı</span><span class="tag">İnteraktiv PDF</span></div>
  <div class="mentors"><div class="kicker">Mentorlar</div>
    <p>Tofiq Tağızadə — 9-cu sinif<br>Mələk Məmmədli — 10-cu sinif<br>Hüseyn Bayramov — 9-cu sinif</p></div>
  <p class="foot">AI Innovation Center · Bakı Avropa Liseyi<br>Bakı Rabitə Kolleci ilə əməkdaşlıq</p>
  {row_btns(go("toc", "Təlimə başla", primary=True), go("toc", "Mündəricat"))}
</div>
{img("team.jpg", "abs cv-photo", alt="Şagirdlər elektron qurğu üzərində işləyir")}<div class="cv-fade"></div>
<div class="logos2"><img src="../assets/{LOGO}" alt="AI Innovation Center"><img src="../assets/seal-baku-avropa-liseyi.png" alt="Bakı Avropa Liseyi"></div>'''
    return html, "cover"


@page("toc", "Mündəricat")
def p_toc():
    def span(prefix):
        ks = [k for k in PNUM if k.startswith(prefix)]
        a, b = min(PNUM[k] for k in ks), max(PNUM[k] for k in ks)
        return f"səh. {a}" if a == b else f"səh. {a}–{b}"
    items = [
        ("1", "Mexatronika", "hissələr, sensor – qərar – hərəkət dövrəsi", "m1-parts", span("m1-"), "toc_done_1"),
        ("2", "3D çap", "lay-lay qurulan detal, model hazırlığı, təhlükəsizlik", "m2-flow", span("m2-"), "toc_done_2"),
        ("3", "CNC və lazer", "CAD/CAM axını, qoruyucu qaydalar, lazer kəsmə", "m3-flow", span("m3-"), "toc_done_3"),
        ("4", "Üç üsulun müqayisəsi", "hansı iş üçün hansı texnologiya", "m4-compare", span("m4-"), "toc_done_4"),
        ("5", "H2 Grand Prix", "mexatronikanın canlı tətbiqi", "m5-h2gp", span("m5-"), "toc_done_5"),
        ("6", "Yekun", "nəticə vərəqi və şəxsi plan", "result", span("result") .replace("səh. ", "səh. ") + "–" + str(PNUM["plan"]), "toc_done_6"),
        ("7", "Cavab açarı", "tapşırıq və testlərin cavabları", "key1", span("key"), None),
        ("8", "Lüğət", "əsas terminlər", "gloss", span("gloss"), None),
    ]
    head = '<div class="tocrow h"><span></span><span></span><span></span><span></span><span class="c">Bitirdim</span></div>'
    rows = ""
    for n, t, sub, key, pg, done in items:
        cb = chk(done, f"Bitirdim: {t}") if done else ""
        rows += (f'<div class="tocrow"><span class="n">{n}</span><span class="t"><b>{lib.esc(t)}</b><small>{lib.esc(sub)}</small></span>'
                 f'<span class="pg">{pg}</span><span>{go(key, "Aç", small=True)}</span><span class="c">{cb}</span></div>')
    who = (f'<div class="idrow"><div class="idf"><span>Adın və soyadın</span>{text("name", "Adın və soyadın", 34, size=20)}</div>'
           f'<div class="idf"><span>Sinif</span>{text("sinif", "Sinif", 34, size=20)}</div></div>')
    return inner("Təlimin _xəritəsi_", Raw(head + rows + who), "Mündəricat",
                 "Qutuları işarələ, cavabları seç, xanalara yaz. Doldurduqlarını saxlamaq üçün PDF-i yadda saxla."), "toc"


@page("dirs", "Proqram")
def p_dirs():
    def card(n, title, txt, image, key):
        return (f'<div class="icard"><img src="../assets/{image}" style="height:118px" alt=""><div class="b"><span class="ct">0{n}</span>'
                f'<h3>{lib.esc(title)}</h3><p>{lib.esc(txt)}</p>{row_btns(go(key, "Moduluna keç", small=True))}</div></div>')
    cards = '<div class="icards c3">' + "".join([
        card(1, "Mexatronika + H2GP", "Sensor, idarəetmə və aktuator bir sistemdə. Kollec proqramı ilə əlaqəli mövzular: elektronika, avtomatika, elektrik maşınları.", "conveyor.jpg", "m1-parts"),
        card(2, "3D çap", "Additiv istehsal: lay-lay qurulan detal. Kollec proqramı ilə əlaqəli mövzular: texniki rəsm, modelləşdirmə, materialşünaslıq.", "printer-user.jpg", "m2-flow"),
        card(3, "CNC və lazer", "Kəsmə, frezeləmə və oyma: materialın dəqiq emalı. Kollec proqramı ilə əlaqəli mövzular: texnoloji proseslər, CAD/CAM, metal emalı.", "vise.jpg", "m3-flow"),
    ]) + "</div>"
    foot = lib.P("Hər üç qrup Bakı Rabitə Kollecinin tədris etdiyi texniki sahələrlə eyni məntiqi izləyir: ölçmə, model, emal və nəzarət.", muted=True)
    return inner("Təlimin üç _istiqaməti_", B(Raw(cards), foot), "Proqram",
                 "Mövzular üç qrupda qurulub: material emalı, additiv istehsal və sistem mühəndisliyi."), ""


# ---------------------------------------------------------------- Modul 1
@page("m1-parts", "Modul 1 · Mexatronika")
def p_m1_parts():
    steps = STEPS(["**Mexaniki konstruksiya** — çərçivə və ötürücülər hərəkəti daşıyır.",
                   "**Sensorlar** — məsafə, mövqe və ya temperaturu ölçüb siqnala çevirir.",
                   "**İdarəetmə bloku** — mikrokontroller siqnalı şərtlə tutuşdurub əmr yaradır.",
                   "**Aktuatorlar** — DC, servo və ya addım mühərriki əmri hərəkətə çevirir.",
                   "**Enerji və əlaqə** — qida mənbəyi, naqillər və mühərrik sürücüsü blokları birləşdirir."], cls="sm")
    callout = CALLOUT("Kollec proqramı ilə əlaqə: elektronika, avtomatika, elektrik maşınları və ölçmə mövzuları məhz bu blokların əsasını təşkil edir.")
    body = Raw(f'<div class="wr" style="width:780px">{steps}{callout}{row_btns(go("m1-match", "Tapşırığa keç", primary=True))}</div>')
    ph = img("conveyor.jpg", "abs", "right:76px;top:126px;width:300px;height:430px", "Konveyer sistemi")
    return inner("Mexatronika: hissələr birlikdə _işləyəndə_", body, "Modul 1 · Mexatronika",
                 "Mexanika, elektronika və proqram bir məqsəd üçün birləşir — ayrı-ayrı hissələrin siyahısı deyil, bir sistem.") + ph, "pr"


@page("m1-match", "Modul 1 · Mexatronika")
def p_m1_match():
    parts = ["Mexaniki konstruksiya", "Sensorlar", "İdarəetmə bloku", "Aktuatorlar", "Enerji və əlaqə"]
    left = "".join(f'<div class="mrow"><span class="n">{i}</span><span>{lib.esc(p)}</span>{combo(f"m1_match_{i}", f"{p}: vəzifənin hərfi", list("ABCDE"))}</div>'
                   for i, p in enumerate(parts, 1))
    funcs = ["Əmri hərəkətə çevirir.", "Qida mənbəyi, naqillər və sürücü bloklarını birləşdirir.", "Məsafəni, mövqeyi və ya temperaturu ölçüb siqnala çevirir.",
             "Çərçivə və ötürücülərlə hərəkəti daşıyır.", "Siqnalı şərtlə tutuşdurub əmr yaradır."]
    right = '<div class="pick">' + "".join(f'<div class="it">{lbadge("ABCDE"[i])}<span>{lib.esc(t)}</span></div>' for i, t in enumerate(funcs)) + "</div>"
    body = B(Raw(f'<div class="twocol even"><div>{left}</div>{right}</div>'), row_btns(go("key1", "Cavabı yoxla", primary=True), go("m1-loop", "Növbəti: dövrə", small=False)))
    return inner("Tapşırıq: hissəni _vəzifəsi_ ilə uyğunlaşdır", body, "Modul 1 · Tapşırıq",
                 "Hər hissə üçün sağdakı siyahıdan düzgün vəzifənin hərfini seç."), ""


@page("m1-loop", "Modul 1 · Mexatronika")
def p_m1_loop():
    steps = STEPS(["**Ölç.** Məsafə sensoru metal detalı görür və bloka siqnal göndərir.",
                   "**Qərar ver.** Mikrokontroller siqnalı şərtlə müqayisə edib sürücüyə əmr verir.",
                   "**Hərəkət et.** Sürücü mühərrikə cərəyan verir; DC mühərrik lentin hərəkətini başladır.",
                   "**Geribildirim al.** İkinci sensor mövqeyi bildirir; nəzarətçi mühərriki dayandırır."], cls="sm")
    callout = CALLOUT("Əsas fərq: açıq dövrə nəticəni ölçmür; qapalı dövrə geribildirimlə işini düzəldə bilir.")
    body = B(steps, callout, row_btns(go("m1-order", "Tapşırığa keç", primary=True)))
    ph = img("sensor.jpg", "abs", "left:76px;top:126px;width:420px;height:500px", "Konveyerdə metal detalı görən sensor")
    return inner("Bir dövrə: sensor, qərar, _hərəkət_", body, "Bir dövrə") + ph, "pl"


@page("m1-order", "Modul 1 · Mexatronika")
def p_m1_order():
    cards = ["Sürücü mühərrikə cərəyan verir; lent hərəkətə başlayır.", "Mikrokontroller siqnalı şərtlə müqayisə edir və əmr verir.",
             "İkinci sensor mövqeyi bildirir; mühərrik dayanır.", "Sensor metal detalı görür və siqnal göndərir."]
    left = '<div class="pick">' + "".join(f'<div class="it">{lbadge("ABCD"[i])}<span>{lib.esc(t)}</span></div>' for i, t in enumerate(cards)) + "</div>"
    right = "".join(f'<div class="mrow"><span class="n">{i}</span><span>{i}-ci addım</span>{combo(f"m1_order_{i}", f"{i}-ci addım: hərf", list("ABCD"))}</div>' for i in range(1, 5))
    body = B(Raw(f'<div class="twocol even"><div>{left}</div><div>{right}</div></div>'), row_btns(go("key1", "Cavabı yoxla", primary=True), go("m1-diagram", "Növbəti: açıq və qapalı dövrə")))
    return inner("Tapşırıq: dövrənin _sırasını_ qur", body, "Modul 1 · Tapşırıq",
                 "Addımlar qarışıqdır. Hər sıra nömrəsi üçün uyğun addımın hərfini seç."), ""


@page("m1-diagram", "Modul 1 · Mexatronika")
def p_m1_diagram():
    def row(svg, title, text):
        return f'<div class="lrow"><div class="dgw">{svg}</div><div><h3>{title}</h3><p>{text}</p></div></div>'
    body = B(Raw(row(diagrams.loops(False), "Açıq dövrə", "Əmr verilir, nəticə ölçülmür. Məsələn, mühərrik həmişə eyni müddət işləyir; lentin nə qədər getdiyi yoxlanılmır.")
                 + row(diagrams.loops(True), "Qapalı dövrə", "Nəticə ölçülür və əmr buna görə düzəldilir. Məsələn, mövqe sensoru lentin vəziyyətini bildirir, nəzarətçi mühərriki dayandırır.")),
             row_btns(go("m1-loops", "Tapşırığa keç", primary=True)))
    return inner("Açıq və qapalı dövrə: _sxemdə_", body, "Modul 1 · Sxem", "Fərq bir şeydədir: geribildirim sensoru nəticəni ölçüb nəzarətçiyə qaytarır."), ""


@page("m1-loops", "Modul 1 · Mexatronika")
def p_m1_loops():
    sc = ["Fan açılır və həmişə eyni sürətlə fırlanır; otağın temperaturu ölçülmür.",
          "Termostat otağın temperaturunu ölçür və lazım olan temperatura çatanda qızdırıcını söndürür.",
          "Konveyer mühərriki 5 saniyə işləyib dayanır; detalın harada olduğu yoxlanılmır."]
    rows = '<div class="sit h"><span>Hansı dövrədir?</span><span>Açıq</span><span>Qapalı</span></div>'
    for i, t in enumerate(sc, 1):
        rows += (f'<div class="sit"><span>{i}. {lib.esc(t)}</span><div class="c">{radio(f"m1_loop_{i}", "acik", f"{i}-ci hal: açıq dövrə")}</div>'
                 f'<div class="c">{radio(f"m1_loop_{i}", "qapali", f"{i}-ci hal: qapalı dövrə")}</div></div>')
    body = B(Raw(rows), row_btns(go("key1", "Cavabı yoxla", primary=True), go("m1-quiz", "Növbəti: özünü yoxla")))
    return inner("Tapşırıq: açıq, yoxsa _qapalı_ dövrə?", body, "Modul 1 · Tapşırıq", "Hər vəziyyətdə nəticənin ölçülüb-ölçülmədiyinə bax."), ""


@page("m1-quiz", "Modul 1 · Mexatronika")
def p_m1_quiz():
    items = [("Mikrokontrollerin dövrədəki rolu nədir?", ["Hərəkəti yaradır.", "Detalın ölçüsünü ölçür.", "Qidanı təmin edir.", "Siqnalı şərtlə müqayisə edib əmr verir."]),
             ("Aşağıdakılardan hansı aktuatordur?", ["Məsafə sensoru", "Naqil", "Servo mühərrik", "Mikrokontroller"]),
             ("Qapalı dövrəni açıq dövrədən fərqləndirən nədir?", ["Geribildirim sensoru nəticəni ölçür.", "Daha çox mühərrik var.", "Elektrik enerjisi lazım deyil.", "Yalnız 3D çapda istifadə olunur."])]
    body = B(quiz("m1", items, "key1"), row_btns(go("key1", "Cavabı yoxla", primary=True), go("m2-flow", "Modul 2: 3D çap")))
    return inner("Özünü yoxla: _Modul 1_", body, "Modul 1 · Test"), ""


# ---------------------------------------------------------------- Modul 2
@page("m2-flow", "Modul 2 · 3D çap")
def p_m2_flow():
    steps = STEPS(["**CAD modeli.** 3D forma çəkilir və çap üçün ixrac olunur.", "**Slicer.** Model laylara bölünür; support və daxili doldurma seçilir.",
                   "**G-code.** Oxlar, ekstruder və temperatur üçün əmrlər yaranır.", "**Çap.** Ekstruder filamenti qızdırılmış nozzldan keçirir; laylar birləşir."], cls="sm")
    callout = CALLOUT("Lay qalınlığı, temperatur və sürət ölçüyə, səthə və layların birləşməsinə təsir edir. Profil printerə və filamentə uyğun olmalıdır. Ölçü dəqiqliyi üçün sınaq çapı faydalıdır.", title="NIST qeydi")
    body = Raw(f'<div class="wr">{steps}{callout}{row_btns(go("m2-prep", "Növbəti: modeli hazırla", primary=True))}</div>')
    ph = img("print-nozzle.jpg", "abs", "right:76px;top:126px;width:380px;height:500px", "Çap zamanı nozzle və layları")
    return inner("3D çap: lay-lay _qurulan detal_", body, "Modul 2 · 3D çap") + ph, "pr"


@page("m2-prep", "Modul 2 · 3D çap")
def p_m2_prep():
    items = UL(["**İstiqamət.** Modelin platformadakı vəziyyəti support sayını və çap vaxtını dəyişir; laylar üzrə möhkəmlik də eyni olmaya bilər.",
                "**Support.** Havada qalan overhang-i saxlayır; əlavə material və vaxt sərf edir, çapdan sonra çıxarılır.",
                "**Lay və doldurma.** Nazik lay səthi yaxşılaşdırır, amma vaxtı artıra bilər; divar sayı və infill sərfiyyata təsir edir.",
                "**Önizləmə.** Layları gözdən keçir, birləşmə boşluğunu sınaqla müəyyən et; universal tolerans yoxdur."], cls="sm")
    callout = CALLOUT("İsti nozzle və platforma yanıq yarada bilər. Hərəkətli başlıqdan uzaq dur; çap emissiyaları üçün havalandırma təmin et.", kind="warn", title="Təhlükəsizlik")
    body = Raw(f'<div class="wr" style="width:760px">{items}{callout}{row_btns(go("m2-visual", "Növbəti: şəkillərlə", primary=True))}</div>')
    ph = img("slicer.jpg", "abs", "right:76px;top:126px;width:330px;height:470px", "Slicer proqramında dişli çarx modeli")
    return inner("Çapdan əvvəl modeli _ağıllı hazırla_", body, "Modul 2 · 3D çap") + ph, "pr"


@page("m2-visual", "Modul 2 · 3D çap")
def p_m2_visual():
    def panel(title, svg, a, b):
        return (f'<div class="pnl"><div class="hd">{title}</div><div class="dgw">{svg}</div>'
                f'<div class="caps"><div><b>{a[0]}</b>{a[1]}</div><div><b>{b[0]}</b>{b[1]}</div></div></div>')
    two = ('<div class="twocol even">'
           + panel("Lay qalınlığı", diagrams.layers(), ("Qalın lay", "Çap sürətli gedir, əyri səthdə pillələr görünür."), ("Nazik lay", "Səth hamar olur, amma çap daha uzun çəkir."))
           + panel("Daxili doldurma (infill)", diagrams.infill(), ("Az doldurma", "Detal yüngül olur; material və vaxt qənaət edilir."), ("Çox doldurma", "Detal adətən daha möhkəm olur; material və vaxt artır."))
           + "</div>")
    body = B(Raw(two), row_btns(go("m2-trade", "Tapşırığa keç", primary=True)))
    return inner("Şəkildə: _lay qalınlığı_ və doldurma", body, "Modul 2 · Şəkillə izah",
                 "Solda eyni maili divar iki cür çap olunub; qırıq xətt modelin istədiyi səthdir."), ""


@page("m2-trade", "Modul 2 · 3D çap")
def p_m2_trade():
    sets = ["Lay qalınlığını azaldırsan.", "Lay qalınlığını artırırsan.", "Daxili doldurmanı (infill) artırırsan.", "Modeli elə çevirirsən ki, havada qalan hissələr (overhang) azalır."]
    left = "".join(f'<div class="mrow"><span class="n">{i}</span><span>{lib.esc(t)}</span>{combo(f"m2_trade_{i}", f"{i}-ci dəyişiklik: nəticənin hərfi", list("ABCD"))}</div>' for i, t in enumerate(sets, 1))
    effs = ["Daha az support lazım olur; vaxt və material qənaət edilir.", "Səth daha hamar olur, amma çap daha uzun çəkir.",
            "Material və vaxt sərfiyyatı artır; detal adətən daha möhkəm olur.", "Çap daha sürətli gedir, amma səth daha kobud olur."]
    right = '<div class="pick">' + "".join(f'<div class="it">{lbadge("ABCD"[i])}<span>{lib.esc(t)}</span></div>' for i, t in enumerate(effs)) + "</div>"
    body = B(Raw(f'<div class="twocol even"><div>{left}</div>{right}</div>'), row_btns(go("key2", "Cavabı yoxla", primary=True), go("m2-safety", "Növbəti: təhlükəsizlik")))
    return inner("Tapşırıq: ayarı _nəticəsi_ ilə uyğunlaşdır", body, "Modul 2 · Tapşırıq",
                 "Hər dəyişiklik üçün sağdakı siyahıdan ən uyğun nəticənin hərfini seç."), ""


@page("m2-safety", "Modul 2 · 3D çap")
def p_m2_safety():
    rows = ["Nozzle və platforma isti ola bilər: çap zamanı və dərhal sonra onlara toxunmuram.", "Hərəkətli başlıqdan uzaq durur, əlimi çap sahəsinə uzatmıram.",
            "Otağın havalandırılmasını təmin edirəm (çap emissiyaları üçün).", "Çap gedərkən printeri mentorun qaydalarına uyğun izləyirəm.",
            "Detalı platforma soyuyandan sonra, uyğun alətlə çıxarıram.", "Mentorun tələb etdiyi qoruyucu vasitələrdən (məsələn, gözlükdən) istifadə edirəm."]
    body = B(Raw('<div class="crows">' + "".join(crow(f"m2_safe_{i}", t) for i, t in enumerate(rows, 1)) + "</div>"),
             row_btns(go("m2-quiz", "Növbəti: özünü yoxla", primary=True)))
    return inner("3D çap _təhlükəsizliyi_", body, "Modul 2 · Yoxlama siyahısı", "Hər qaydanı oxu və özün üçün təsdiqlə: qutunu işarələ."), ""


@page("m2-quiz", "Modul 2 · 3D çap")
def p_m2_quiz():
    items = [("Slicer nə edir?", ["Modeli çəkir.", "Filamenti qızdırır.", "Modeli laylara bölür; support və daxili doldurma onda seçilir.", "Çapdan sonra detalı cilalayır."]),
             ("G-code nədir?", ["Maşın üçün hərəkət və temperatur əmrləri.", "3D model faylı.", "Filament növü.", "Havalandırma sistemi."]),
             ("Nazik lay qalınlığı seçəndə adətən nə baş verir?", ["Çap həmişə sürətlənir.", "Support lazım olmur.", "Material filamentdən metala dəyişir.", "Səth yaxşılaşa bilər, amma çap vaxtı artır."])]
    body = B(quiz("m2", items, "key2"), row_btns(go("key2", "Cavabı yoxla", primary=True), go("m3-flow", "Modul 3: CNC və lazer")))
    return inner("Özünü yoxla: _Modul 2_", body, "Modul 2 · Test"), ""


# ---------------------------------------------------------------- Modul 3
@page("m3-flow", "Modul 3 · CNC və lazer")
def p_m3_flow():
    def c(n, t, d, image):
        return f'<div class="icard"><img src="../assets/{image}" style="height:112px" alt=""><div class="b"><span class="ct">0{n}</span><h3>{lib.esc(t)}</h3><p>{lib.esc(d)}</p></div></div>'
    cards = '<div class="icards c4">' + "".join([
        c(1, "CAD.", "Detal çəkilir; xammalın forması və ölçüsü ilə müqayisə olunur.", "cnc-cad.jpg"),
        c(2, "CAM.", "Kəsici yol və ya vektor kontur seçilir; alət toqquşması yoxlanılır.", "cnc-cam.jpg"),
        c(3, "Qurulum.", "Pəstah dəzgaha bərkidilir; koordinat sıfırı və alət hündürlüyü təyin olunur.", "vise.jpg"),
        c(4, "Emal.", "Frez materialı çıxarır; lazer kontur üzrə kəsir və ya səthi oyur.", "cnc-cut.jpg")]) + "</div>"
    foot = CALLOUT("Kollec proqramı ilə əlaqə: texniki rəsm, CAD/CAM, texnoloji proseslər və metal emalı mövzuları bu axının əsasını təşkil edir.")
    return inner("CNC və lazer: modeldən _emala_", B(Raw(cards), foot, row_btns(go("m3-cnc", "Növbəti: CNC təhlükəsizliyi", primary=True))), "Modul 3 · CNC və lazer",
                 "Hər iki texnologiya eyni rəqəmsal axını izləyir — fərq kəsici alətin iş üsulundadır."), ""


@page("m3-cnc", "Modul 3 · CNC və lazer")
def p_m3_cnc():
    items = UL(["**Qoruyucu qapaq bağlı.** Hərəkət edən hissələrə toxunma riskini azaldır; bloklamanı keçmə.",
                "**Pəstah və alət etibarlı sıxılır.** Boş hissə fırlanan alətdə yerindən çıxıb təhlükə yarada bilər.",
                "**Təlimli operator.** İşdən əvvəl qoruyucunu, alət yolunu və təcili dayandırma düyməsini yoxlayır.",
                "**Hərəkətdə ölçmə və təmizləmə yoxdur.** Əl, geyim və saç fırlanan hissələrdən uzaq qalmalıdır.",
                "**Enerji izolyasiyası.** Təmizləmə və texniki xidmətdən əvvəl dəzgah tam dayandırılır."], cls="sm")
    body = Raw(f'<div class="wr" style="width:800px">{items}{row_btns(go("m3-sit", "Tapşırığa keç", primary=True))}</div>')
    ph = img("estop.jpg", "abs", "right:76px;top:126px;width:250px;height:500px", "Təcili dayandırma düyməsi")
    return inner("CNC-də ilk qayda: qoruyucu və _məsafə_", body, "Modul 3 · CNC təhlükəsizliyi") + ph, "pr wide"


@page("m3-sit", "Modul 3 · CNC və lazer")
def p_m3_sit():
    cases = ["Operator qoruyucu qapağı bağlayır və işdən əvvəl təcili dayandırma düyməsini yoxlayır.",
             "Maşın işləyərkən operator ölçü alır və əli ilə yonqarı təmizləyir.",
             "Pəstah və alət etibarlı sıxılıb; təmizləmədən əvvəl dəzgah tam dayandırılıb.",
             "Qoruyucu qapağın bloklaması yan keçilir ki, iş daha tez getsin."]
    rows = '<div class="sit h"><span>Vəziyyət</span><span>Təhlükəsiz</span><span>Təhlükəli</span></div>'
    for i, t in enumerate(cases, 1):
        rows += (f'<div class="sit"><span>{i}. {lib.esc(t)}</span><div class="c">{radio(f"m3_sit_{i}", "safe", f"{i}-ci vəziyyət: təhlükəsiz")}</div>'
                 f'<div class="c">{radio(f"m3_sit_{i}", "unsafe", f"{i}-ci vəziyyət: təhlükəli")}</div></div>')
    body = B(Raw(rows), row_btns(go("key3", "Cavabı yoxla", primary=True), go("m3-laser", "Növbəti: lazer kəsmə")))
    return inner("Tapşırıq: _təhlükəsiz_ yoxsa təhlükəli?", body, "Modul 3 · Tapşırıq", "Hər vəziyyəti oxu və bir cavab seç."), ""


@page("m3-laser", "Modul 3 · CNC və lazer")
def p_m3_laser():
    steps = STEPS(["**Fokus.** Linza şüanı kiçik nöqtəyə cəmləyir; düzgün fokus kəsiyin keyfiyyətinə təsir edir.",
                   "**Lokal istilik.** Şüa materialı əridir və ya buxarlandırır; güc və sürət materiala uyğun seçilir.",
                   "**Kəsmə və oyma.** Vektor xətti materialı ayırır, raster doldurma səthi nişanlayır.",
                   "**Kəsiyin eni.** Şüanın götürdüyü dar zolaq kerf deyilir; ölçü hesabında nəzərə alınır."], cls="sm")
    safety = CALLOUT("Materialı təsdiqlənmiş siyahı və SDS ilə yoxla. PVC/vinil kəsmə: təhlükəli xlorid buxarı və maşın korroziyası riski. Tüstü mənbədən çıxarılmalıdır; filtr qulluq edilməlidir. Qapaq və interlock bağlı qalır; kəsim nəzarətsiz buraxılmır.", kind="warn", title="Təhlükəsizlik")
    banner = img("laser-banner.jpg", "", "width:1128px;height:140px")
    body = B(banner, Raw(f'<div class="twocol">{steps}{safety}</div>'), row_btns(go("m3-kerf", "Növbəti: kerf", primary=True)))
    return inner("Lazer kəsmə: _fokuslanmış şüa_", body, "Modul 3 · Lazer kəsmə"), ""


@page("m3-kerf", "Modul 3 · CNC və lazer")
def p_m3_kerf():
    left = f'<div class="pnl"><div class="hd">Kəsik: yan görünüş</div><div class="dgw">{diagrams.kerf_section()}</div><div class="caps" style="grid-template-columns:1fr"><div>Şüa materialı nazik bir zolaq boyunca götürür. Bu zolağın eni <b style="display:inline">kerf</b> adlanır.</div></div></div>'
    right = f'<div class="pnl"><div class="hd">Üstdən görünüş: kontur və kerf</div><div class="dgw">{diagrams.kerf_effect()}</div><div class="caps" style="grid-template-columns:1fr"><div>Qırıq xətt çəkdiyin konturdur. Rəngli zolaq şüanın götürdüyü kerf zolağıdır; o, xəttin ortasındadır.</div></div></div>'
    qs = ["Hissənin xarici ölçüsü necə olur?", "Hissədəki deşiyin ölçüsü necə olur?"]
    rows = ('<div class="twocol even">' + "".join(
        f'<div class="mrow kq"><span class="n">{i}</span><span>{lib.esc(t)}</span>{combo(f"m3_kerf_{i}", f"{i}-ci sual: hərf", list("AB"))}</div>'
        for i, t in enumerate(qs, 1)) + "</div>")
    legend = f'<div class="btnrow" style="gap:24px;font-size:19px"><span>{lbadge("A")} bir az kiçik</span><span>{lbadge("B")} bir az böyük</span></div>'
    body = B(Raw(f'<div class="twocol even">{left}{right}</div>'), Raw(legend), Raw(rows), row_btns(go("key3", "Cavabı yoxla", primary=True), go("m3-lcheck", "Növbəti: yoxlama siyahısı")))
    return inner("Kerf: kəsik _nə qədər_ yer tutur?", body, "Modul 3 · Lazer kəsmə",
                 "Tutaq ki, şüa çəkdiyin xəttin üstü ilə gedir və kerf nəzərə alınmayıb."), "kerf"


@page("m3-lcheck", "Modul 3 · CNC və lazer")
def p_m3_lcheck():
    rows = ["Material təsdiqlənmiş siyahıdadır və təhlükəsizlik məlumat vərəqəsi (SDS) ilə yoxlanıb.", "Material PVC/vinil deyil (təhlükəli xlorid buxarı və maşın korroziyası riski).",
            "Tüstü məcburi çıxarış və ya filtr vasitəsilə çəkilir; filtrin qulluğu vaxtındadır.", "Qapaq və interlock bağlıdır.",
            "Güc və sürət materiala uyğun seçilib (mentorun cədvəlinə görə).", "Kəsim zamanı maşını nəzarətsiz buraxmıram."]
    body = B(Raw('<div class="crows">' + "".join(crow(f"m3_laser_{i}", t) for i, t in enumerate(rows, 1)) + "</div>"),
             row_btns(go("m3-quiz", "Növbəti: özünü yoxla", primary=True)))
    return inner("Lazerə _material qoymazdan_ əvvəl", body, "Modul 3 · Yoxlama siyahısı", "Kəsimi başlamazdan əvvəl bunları bir-bir yoxla."), ""


@page("m3-quiz", "Modul 3 · CNC və lazer")
def p_m3_quiz():
    items = [("CAM mərhələsində nə edilir?", ["Xammal alınır.", "Kəsici yol və ya vektor kontur seçilir, alət toqquşması yoxlanılır.", "Dəzgah yağlanır.", "Hazır detal rənglənir."]),
             ("CNC maşını işləyərkən ən düzgün davranış hansıdır?", ["Əllə yonqarı təmizləmək.", "Ölçü almaq.", "Bloklamanı keçmək.", "Qoruyucunu bağlı saxlayıb məsafədə qalmaq."]),
             ("Hansı material kəsiləndə təhlükəli xlorid buxarı yarana bilər?", ["Karton", "Faner", "PVC/vinil", "Akril"])]
    body = B(quiz("m3", items, "key3"), row_btns(go("key3", "Cavabı yoxla", primary=True), go("m4-compare", "Modul 4: müqayisə")))
    return inner("Özünü yoxla: _Modul 3_", body, "Modul 3 · Test"), ""


# ---------------------------------------------------------------- Modul 4
@page("m4-compare", "Modul 4 · Müqayisə")
def p_m4_compare():
    def c(ct, t, d, image):
        return f'<div class="icard"><img src="../assets/{image}" style="height:150px" alt=""><div class="b"><span class="ct">{ct}</span><h3>{lib.esc(t)}</h3><p>{lib.esc(d)}</p></div></div>'
    cards = '<div class="icards c3">' + "".join([
        c("MATERİAL ƏLAVƏ OLUNUR", "3D çap", "Filament lay-lay əlavə olunur; mürəkkəb həndəsə asan qurulur. Lay istiqaməti möhkəmliyə, support isə vaxta təsir edir.", "part-printed.jpg"),
        c("MATERİAL QOPARILIR", "CNC freze", "Fırlanan frez xammaldan material çıxarır. Dəqiqlik alətə, bərkitməyə və dəzgahın vəziyyətinə bağlıdır.", "part-cnc.jpg"),
        c("MATERİAL KONTUR ÜZRƏ AYRILIR", "Lazer kəsmə", "Şüa materialı kontur üzrə kəsir və ya səthi oyur. Kerf eni və material uyğunluğu nəzərə alınmalıdır.", "part-laser.jpg")]) + "</div>"
    return inner("Üç yanaşma, _bir məqsəd_", B(Raw(cards), row_btns(go("m4-scen", "Tapşırığa keç", primary=True))), "Modul 4 · Müqayisə",
                 "Əsas fərq: material əlavə olunur, qoparılır, yoxsa kontur üzrə ayrılır?"), ""


@page("m4-scen", "Modul 4 · Müqayisə")
def p_m4_scen():
    sc = ["Daxili boşluqları olan mürəkkəb plastik dişli çarx prototipi.", "Alüminium plitədə dəqiq cibli kanallar və dəliklər.",
          "Taxta lövhədən kontur üzrə kəsilən yapboz hissələr.", "Düz lövhənin səthində naxışın oyulması."]
    legend = '<div class="btnrow" style="gap:22px">' + "".join(f'<span style="display:inline-flex;gap:10px;align-items:center;font-size:21px">{lbadge(c)}{n}</span>' for c, n in zip("ABC", ["3D çap", "CNC freze", "Lazer kəsmə"])) + "</div>"
    rows = "".join(f'<div class="mrow" style="grid-template-columns:46px 1fr 90px"><span class="n">{i}</span><span>{lib.esc(t)}</span>{combo(f"m4_scen_{i}", f"{i}-ci hal: üsulun hərfi", list("ABC"), 80)}</div>' for i, t in enumerate(sc, 1))
    body = B(Raw(legend), Raw(f'<div>{rows}</div>'), row_btns(go("key3", "Cavabı yoxla", primary=True), go("m5-h2gp", "Modul 5: H2 Grand Prix")))
    return inner("Tapşırıq: hansı _üsul_ uyğundur?", body, "Modul 4 · Tapşırıq", "Hər vəziyyət üçün ən uyğun üsulun hərfini seç."), ""


# ---------------------------------------------------------------- Modul 5
@page("m5-h2gp", "Modul 5 · Tətbiq")
def p_m5_h2gp():
    paras = UL(["H2GP komandaları hidrogen yanacaq-elementli maşını dizayn edib, qurub sınaqdan keçirir və yarışır.",
                "PEM yanacaq elementi hidrogendən elektrik yaradır; nəticədə su və istilik əmələ gəlir.",
                "Bu layihə mexatronikanın canlı tətbiqidir: sensor, idarəetmə, enerji və mexanika bir maşında birləşir."], cls="sm")
    cyc = FLOW([("Sınaq", "maşını sına"), ("Ölçmə", "nəticəni ölç"), ("Sazlama", "dəyişiklik et"), ("Yenidən sınaq", "yoxla")], ["", "", ""], highlight=3, tight=True)
    callout = CALLOUT("Kollec proqramı ilə əlaqə: elektrik maşınları, avtomatika, elektronika və materialşünaslıq mövzuları bu layihədə birləşir.")
    body = Raw(f'<div class="wr" style="width:720px;gap:10px">{paras}<div class="hd" style="margin:2px 0 -2px">Mühəndislik dövrü</div>{cyc}{callout}'
               f'{row_btns(go("m5-cycle", "Tapşırığa keç", primary=True))}</div>')
    ph = img("h2gp-car.jpg", "abs", "right:76px;top:126px;width:380px;height:372px", "H2GP yarış maşını")
    cap = '<p style="position:absolute;right:76px;top:508px;width:380px;font-size:17px;line-height:1.4;color:var(--muted)">Yarış maşını — mexatronika və istehsal qərarlarının canlı sınağı.</p>'
    return inner("Mexatronika və _H2 Grand Prix_", body, "Modul 5 · Tətbiq") + ph + cap, "pr wide"


@page("m5-cycle", "Modul 5 · Tətbiq")
def p_m5_cycle():
    rows = [("Layihə", "Layihənin adı", "m5_name", 44), ("1 · Sınaq", "Nəyi sınayacağam?", "m5_test", 56), ("2 · Ölçmə", "Nəyi və necə ölçəcəyəm?", "m5_measure", 56),
            ("3 · Sazlama", "Nəyi dəyişəcəyəm?", "m5_tune", 56), ("4 · Yenidən sınaq", "Uğuru necə bilərəm?", "m5_retest", 56)]
    body = Raw("".join(f'<div class="trow"><div class="tl2"><b>{lib.esc(a)}</b>{lib.esc(b)}</div>{text(n, b, h, multiline=h > 50)}</div>' for a, b, n, h in rows)
               + str(row_btns(go("result", "Növbəti: nəticə vərəqi", primary=True))))
    return inner("Öz _mühəndislik dövrünü_ yaz", body, "Modul 5 · Tapşırıq",
                 "Bir mexatronik və ya istehsal layihəsi seç və dövrün hər addımını bir-iki cümlə ilə yaz."), ""


# ---------------------------------------------------------------- Yekun
@page("result", "Yekun")
def p_result():
    head = '<div class="sit h" style="grid-template-columns:150px 1fr 1fr 1fr"><span>Modul</span><span>1-ci sual</span><span>2-ci sual</span><span>3-cü sual</span></div>'
    rows = ""
    for m, name in (("m1", "Modul 1"), ("m2", "Modul 2"), ("m3", "Modul 3")):
        cells = "".join(f'<div class="c">{chk(f"res_{m}_{q}", f"{name}, {q}-ci sual: düz cavab verdim")}<span>düz</span></div>' for q in (1, 2, 3))
        rows += f'<div class="sit" style="grid-template-columns:150px 1fr 1fr 1fr"><span>{name}</span>{cells}</div>'
    left = (f'<div class="hd">Test cavablarını yoxla</div>{head}{rows}'
            f'<div class="trow" style="grid-template-columns:260px 110px;margin-top:16px"><div class="tl2">Düz cavab sayı (9-dan)</div>{text("res_total", "Düz cavab sayı", 46, size=22)}</div>')
    right = ('<div class="hd">Nəticəni oxu</div>' + str(B(
        CARD("8–9 düzgün", "Növbəti mərhələyə hazırsan. Növbəti səhifədə şəxsi planını yaz.", "çox yaxşı", hl=True, sm=True),
        CARD("5–7 düzgün", "Səhv etdiyin suallara cavab açarından bax və həmin mövzuya qayıt.", "yaxşı yoldasan", sm=True),
        CARD("0–4 düzgün", "Modul tapşırıqlarını yenidən et və mentora sual ver. Bu normaldır: mövzu yenidir.", "yenidən cəhd et", sm=True))))
    back = row_btns(go("m1-parts", "Modul 1", small=True), go("m2-flow", "Modul 2", small=True), go("m3-flow", "Modul 3", small=True),
                    go("key1", "Cavab açarı", small=True), go("plan", "Növbəti: plan", primary=True))
    return inner("_Nəticə_ vərəqi", B(Raw(f'<div class="twocol even"><div>{left}</div><div class="res-r">{right}</div></div>'), back), "Yekun"), ""


@page("plan", "Yekun")
def p_plan():
    outs = ["Mexatronik sistemin 5 hissəsini sadalaya bilirəm.", "Sensor, qərar, hərəkət və geribildirim dövrəsini izah edə bilirəm.",
            "3D çap axınını (CAD, slicer, G-code, çap) izah edə bilirəm.", "CNC və lazerdə CAD/CAM axınını və əsas təhlükəsizlik qaydalarını bilirəm.",
            "Üç üsulu müqayisə edib vəziyyətə uyğun olanı seçə bilirəm.", "H2GP layihəsini mexatronikanın tətbiqi kimi izah edə bilirəm."]
    left = '<div class="hd">Bacardıqlarım</div><div class="crows">' + "".join(crow(f"can_{i}", t) for i, t in enumerate(outs, 1)) + "</div>"
    fields = [("Ən maraqlı istiqamət", "plan_dir", 46), ("İlk kiçik layihə ideyam (bir cümlə)", "plan_idea", 66), ("Nəyi hələ öyrənməliyəm?", "plan_learn", 66), ("Mentora sualım", "plan_q", 66)]
    right = '<div class="hd">Mənim planım</div>' + "".join(f'<div style="margin-bottom:12px"><div style="font-size:19px;color:var(--muted);margin-bottom:5px">{lib.esc(l)}</div>{text(n, l, h, multiline=h > 50)}</div>' for l, n, h in fields)
    body = B(Raw(f'<div class="twocol even"><div>{left}</div><div>{right}</div></div>'), row_btns(go("thanks", "Bitir", primary=True), go("toc", "Mündəricat")))
    return inner("Mənim _planım_", body, "Yekun"), ""


# ---------------------------------------------------------------- Cavab açarı
@page("key1", "Cavab açarı")
def p_key1():
    a = keytable(["Tapşırıq", "Cavab", "Niyə"], [
        ["Hissə və vəzifə", "1 D · 2 C · 3 E · 4 A · 5 B", "Mexanika hərəkəti daşıyır; sensor ölçür; idarəetmə qərar verir; aktuator hərəkətə çevirir; enerji bloku hamısını qidalandırır."],
        ["Dövrənin sırası", "1 D · 2 B · 3 A · 4 C", "Ölç, qərar ver, hərəkət et, geribildirim al."],
        ["Açıq və qapalı", "1 açıq · 2 qapalı · 3 açıq", "Termostat nəticəni ölçür və düzəldir. Fan və zaman ilə dayanan konveyer nəticəni yoxlamır."]])
    b = keytable(["Test", "Cavab", "Niyə"], [
        ["1-ci sual", "D", "Mikrokontroller siqnalı şərtlə tutuşdurub əmr yaradır. Hərəkəti aktuator yaradır, ölçməni sensor edir."],
        ["2-ci sual", "C", "Aktuator əmri hərəkətə çevirir: DC, servo və ya addım mühərriki."],
        ["3-cü sual", "A", "Qapalı dövrədə sensor nəticəni ölçür və idarəetmə buna görə düzəliş edir."]])
    return inner("Cavab açarı: _Modul 1_", B(a, b, row_btns(go("m1-parts", "Moduluna qayıt", small=True), go("result", "Nəticə vərəqi", small=True))), "Cavab açarı"), ""


@page("key2", "Cavab açarı")
def p_key2():
    a = keytable(["Tapşırıq", "Cavab", "Niyə"], [
        ["Ayar və nəticə", "1 B · 2 D · 3 C · 4 A", "Nazik lay səthi yaxşılaşdırır, vaxtı artırır. Qalın lay sürətli, amma kobuddur. Daha çox infill daha çox material və vaxt aparır. Overhang azalanda support azalır."]])
    b = keytable(["Test", "Cavab", "Niyə"], [
        ["1-ci sual", "C", "Slicer modeli laylara bölür; support və daxili doldurma onda seçilir."],
        ["2-ci sual", "A", "G-code oxlar, ekstruder və temperatur üçün əmrlərdən ibarətdir."],
        ["3-cü sual", "D", "Nazik lay səthi yaxşılaşdırır, amma vaxtı artıra bilər."]])
    c = lib.P("Təhlükəsizlik siyahısında «düzgün» və ya «səhv» yoxdur: hər qayda sənin üçün öhdəlikdir. Hamısını işarələyə bilmirsənsə, mentordan soruş.", muted=True)
    return inner("Cavab açarı: _Modul 2_", B(a, b, c, row_btns(go("m2-flow", "Moduluna qayıt", small=True), go("result", "Nəticə vərəqi", small=True))), "Cavab açarı"), ""


@page("key3", "Cavab açarı")
def p_key3():
    a = keytable(["Tapşırıq", "Cavab", "Niyə"], [
        ["Təhlükəsiz, yoxsa təhlükəli", "1 təhlükəsiz · 2 təhlükəli · 3 təhlükəsiz · 4 təhlükəli", "Qoruyucu və dayandırma yoxlanır; hərəkətdə ölçmə, təmizləmə və bloklamanı yan keçmək qadağandır."],
        ["Hansı üsul", "1 A · 2 B · 3 C · 4 C", "Mürəkkəb daxili forma: 3D çap. Metaldan dəqiq cib: CNC. Kontur kəsmə və səthə oyma: lazer."],
        ["Kerf", "1 A · 2 B", "Şüa konturun xəttinin üstü ilə gedəndə o zolaqdakı material itir: xarici ölçü bir az kiçilir, deşik isə bir az böyüyür."]])
    b = keytable(["Test", "Cavab", "Niyə"], [
        ["1-ci sual", "B", "CAM-da kəsici yol və ya vektor kontur seçilir; alət toqquşması yoxlanılır."],
        ["2-ci sual", "D", "Qoruyucu bağlı qalır; əl, geyim və saç fırlanan hissələrdən uzaq tutulur."],
        ["3-cü sual", "C", "PVC/vinil kəsiləndə təhlükəli xlorid buxarı yarana və maşın korroziyaya uğraya bilər."]])
    return inner("Cavab açarı: _Modul 3 və 4_", B(a, b, row_btns(go("m3-flow", "Modul 3", small=True), go("m4-compare", "Modul 4", small=True), go("result", "Nəticə vərəqi", small=True))), "Cavab açarı"), ""


# ---------------------------------------------------------------- Lüğət
@page("gloss", "Lüğət")
def p_gloss():
    terms = [("CAD", "Detalın 3D modelinin kompüterdə çəkilməsi."), ("CAM", "Modeldən kəsici yolun və ya kontur əmrlərinin hazırlanması."),
             ("G-code", "Maşına hərəkət, sürət və temperatur əmrlərini verən kod."), ("Slicer", "3D modeli laylara bölüb çap parametrlərini seçən proqram."),
             ("Support", "Havada qalan hissəni saxlayan müvəqqəti dayaq."), ("Infill", "Detalın daxili doldurulma şəbəkəsi; möhkəmliyə və sərfiyyata təsir edir."),
             ("Overhang", "Altında dayağı olmayan, havada qalan hissə."), ("Nozzle", "Filamentin qızdırılıb keçdiyi çap başlığı ucluğu."),
             ("Filament", "3D printerin istifadə etdiyi plastik sap."), ("Ekstruder", "Filamenti nozzla itələyən mexanizm."),
             ("Kerf", "Lazer şüasının götürdüyü dar zolaq; kəsiyin eni."), ("Interlock", "Qapaq açılanda maşını dayandıran təhlükəsizlik bloklaması."),
             ("SDS", "Materialın təhlükəsizlik məlumat vərəqəsi."), ("Aktuator", "Əmri hərəkətə çevirən element, məsələn, mühərrik."),
             ("Mikrokontroller", "Siqnalı oxuyub əmr yaradan kiçik idarəetmə çipi."), ("Geribildirim", "Nəticənin ölçülüb idarəetməyə qaytarılması."),
             ("PEM yanacaq elementi", "Hidrogendən elektrik, su və istilik yaradan element."), ("H2GP", "H2 Grand Prix: hidrogen yanacaq elementli maşın yarışı.")]
    half = len(terms) // 2
    a, b = (keytable(["Termin", "Mənası"], [[t, d] for t, d in terms[:half]]), keytable(["Termin", "Mənası"], [[t, d] for t, d in terms[half:]]))
    return inner("_Lüğət_", Raw(f'<div class="twocol even gl">{a}{b}</div>'), "Lüğət"), ""


@page("thanks", "Bağlanış")
def p_thanks():
    html = f'''<div class="inner">
  <div class="kicker">Bağlanış</div>
  <h1>Təşəkkürlər!</h1>
  <p class="sub">Suallarınızı gözləyirik.</p>
  <p class="foot">AI Innovation Center · Bakı Avropa Liseyi<br>Bakı Rabitə Kolleci ilə əməkdaşlıq</p>
  <div style="margin-top:30px">{row_btns(go("toc", "Mündəricata qayıt", primary=True), go("result", "Nəticə vərəqi"))}</div>
</div>
{img("team.jpg", "abs cv-photo", alt="Şagirdlər elektron qurğu üzərində işləyir")}<div class="cv-fade tf"></div>
<div class="logos2"><img src="../assets/{LOGO}" alt="AI Innovation Center"><img src="../assets/seal-baku-avropa-liseyi.png" alt="Bakı Avropa Liseyi"></div>'''
    return html, "thanks"


# ================================================================== bookmarks
BOOKMARKS = [
    (1, "Başlıq", "cover"), (1, "Mündəricat", "toc"), (1, "Proqram", "dirs"),
    (1, "Modul 1 · Mexatronika", "m1-parts"), (2, "Hissələr", "m1-parts"), (2, "Tapşırıq: hissə və vəzifə", "m1-match"), (2, "Bir dövrə", "m1-loop"),
    (2, "Tapşırıq: dövrənin sırası", "m1-order"), (2, "Açıq və qapalı dövrə: sxem", "m1-diagram"), (2, "Tapşırıq: açıq, yoxsa qapalı", "m1-loops"), (2, "Özünü yoxla", "m1-quiz"),
    (1, "Modul 2 · 3D çap", "m2-flow"), (2, "Lay-lay qurulan detal", "m2-flow"), (2, "Modeli hazırla", "m2-prep"), (2, "Şəkildə: lay və doldurma", "m2-visual"), (2, "Tapşırıq: ayar və nəticə", "m2-trade"),
    (2, "Təhlükəsizlik", "m2-safety"), (2, "Özünü yoxla", "m2-quiz"),
    (1, "Modul 3 · CNC və lazer", "m3-flow"), (2, "Modeldən emala", "m3-flow"), (2, "CNC təhlükəsizliyi", "m3-cnc"), (2, "Tapşırıq: təhlükəsiz, yoxsa təhlükəli", "m3-sit"),
    (2, "Lazer kəsmə", "m3-laser"), (2, "Kerf", "m3-kerf"), (2, "Lazer yoxlama siyahısı", "m3-lcheck"), (2, "Özünü yoxla", "m3-quiz"),
    (1, "Modul 4 · Müqayisə", "m4-compare"), (2, "Üç yanaşma", "m4-compare"), (2, "Tapşırıq: hansı üsul", "m4-scen"),
    (1, "Modul 5 · H2 Grand Prix", "m5-h2gp"), (2, "Mühəndislik dövrü", "m5-cycle"),
    (1, "Yekun", "result"), (2, "Nəticə vərəqi", "result"), (2, "Mənim planım", "plan"),
    (1, "Cavab açarı", "key1"), (2, "Modul 1", "key1"), (2, "Modul 2", "key2"), (2, "Modul 3 və 4", "key3"),
    (1, "Lüğət", "gloss"), (1, "Təşəkkürlər", "thanks"),
]


# ================================================================== assemble
def chrome(i, n, key, section, prev_key, next_key):
    pg = f"{i:02d} / {n:02d}"
    top = (f'<div class="chrome top pc"><span><b>AI &amp; Innovation Center</b></span><span class="mid">{lib.esc(TITLE)}</span>'
           f'<span class="logos"><img src="../assets/{LOGO}" alt=""><img src="../assets/seal-baku-avropa-liseyi.png" alt=""></span></div><div class="rule pc"></div>')
    nav = ""
    if i > 1:
        nav = f'<span class="nav">{go(prev_key, "Geri", small=True)}{go("toc", "Mündəricat", small=True)}{go(next_key, "İrəli", small=True) if next_key else ""}</span>'
    bottom = f'<div class="chrome bottom pc"><span>{lib.esc(section)}</span>{nav}<span class="pg">{pg}</span></div>'
    bar = f'<div class="progress pc" style="width:{(i - 1) / (n - 1) * 100:.2f}%;transition:none"></div>'
    return top + bottom + bar


def main():
    global THEME, LOGO
    if "--theme" in sys.argv:
        THEME = sys.argv[sys.argv.index("--theme") + 1]
    assert THEME in ("dark", "white"), THEME
    LOGO = "logo-mark-navy.png" if THEME == "white" else "logo-mark.png"
    suffix = "-white" if THEME == "white" else ""
    OUTDIR.mkdir(exist_ok=True)
    for i, (key, _, _) in enumerate(PAGES, 1):
        PNUM[key] = i
    n = len(PAGES)
    sections = []
    for i, (key, section, fn) in enumerate(PAGES, 1):
        body, cls = fn()
        if key in ROOMY:
            cls = (cls + " roomy").strip()
        prev_key = PAGES[i - 2][0] if i > 1 else None
        next_key = PAGES[i][0] if i < n else None
        ch = "" if key in ("cover", "thanks") and False else chrome(i, n, key, section, prev_key, next_key)
        sections.append(f'<section class="slide std active {cls}" id="p-{key}" data-key="{key}" data-section="{attr(section)}">{body}{ch}</section>')
    fonts = (CUR / "fonts.css").read_text().replace("url(fonts/", f"url({(CUR.parent / 'slides' / 'fonts').as_uri()}/")
    css = (CUR / "engine.css").read_text() + "\n" + (HERE / "telim.css").read_text()
    if THEME == "white":
        css += "\n" + (HERE / "theme-white.css").read_text()
    doc = f'''<!doctype html>
<html lang="az"><head><meta charset="utf-8"><title>{lib.esc(TITLE)} | Təlim materialı</title>
<style>{fonts}
{css}</style></head>
<body class="print telim theme-{THEME}"><div class="deck"><div class="stage">
{chr(10).join(sections)}
</div></div></body></html>'''
    (OUTDIR / f"telim{suffix}.html").write_text(doc, encoding="utf-8")
    (OUTDIR / "pages.json").write_text(json.dumps({
        "pages": [{"key": k, "section": s, "n": PNUM[k]} for k, s, _ in PAGES],
        "bookmarks": [[lvl, t, PNUM[k]] for lvl, t, k in BOOKMARKS],
        "title": TITLE,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"built {n} pages ({THEME}) -> {OUTDIR / f'telim{suffix}.html'}")


if __name__ == "__main__":
    main()
