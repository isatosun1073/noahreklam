#!/usr/bin/env python3
"""Noah Reklam — statik sayfa üretici.

Kullanım:  python3 tools/build.py
Girdi:     icerik/blog/*.md            (blog yazıları, üstte --- ile ayrılmış künye)
           icerik/sayfalar/*.html      (özel sayfalar, ilk satır <!--META {...json...}-->)
Çıktı:     blog/…, <sayfa>/index.html, sitemap.xml, ana sayfadaki son yazılar listesi

Yeni yazı: icerik/blog/ içine bir .md dosyası ekle → bu script'i çalıştır → commit + push.
"""
import json, math, random, re, html, datetime as dt, shutil
from pathlib import Path

try:
    import markdown
except ImportError:  # pip install markdown --break-system-packages
    raise SystemExit("markdown paketi gerekli: pip install markdown")

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://noahreklam.com"
WA = "905466328339"
PER_PAGE = 12
CITY = "Şırnak"
BEHANCE = "https://www.behance.net/isatosunn"
ORG_ID = SITE + "/#organization"
PERSON_ID = SITE + "/hakkimizda/#isa-tosun"
WEBSITE_ID = SITE + "/#website"
GUNEYDOGU = ["Şırnak", "Mardin", "Siirt", "Batman", "Diyarbakır", "Şanlıurfa", "Gaziantep", "Adıyaman", "Kilis"]
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
TODAY = dt.date.today().isoformat()
AC = ' aria-current="page"'

esc = lambda s: html.escape(str(s), quote=True)
TR = str.maketrans({"ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g", "ı": "i", "İ": "i", "ö": "o", "Ö": "o", "ş": "s", "Ş": "s", "ü": "u", "Ü": "u", "â": "a", "î": "i", "û": "u"})


def slugify(s, sep="-"):
    s = str(s).translate(TR).lower()
    s = re.sub(r"[^a-z0-9]+", sep, s).strip(sep)
    return s or "bolum"


def tr_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {AYLAR[d.month - 1]} {d.year}"


WORDMARK = '<svg viewBox="-0.02 -0.02 8.09 2.04" role="img" aria-label="NOAH"><path fill="currentColor" fill-rule="evenodd" d="M0 2h.36V.66L1.24 2h.36V0h-.36v1.34L.36 0H0Z M1.95 1a1 1 0 1 0 2 0a1 1 0 1 0-2 0Z M2.21 1a.74.74 0 1 0 1.48 0a.74.74 0 1 0-1.48 0Z M4.3 2h.4l.16-.5h.68l.16.5h.4L5.38 0h-.36Z M4.99 1.18h.42L5.2.55Z M6.45 2h.36v-.84h.88V2h.36V0h-.36v.84h-.88V0h-.36Z"/><path d="M2.45 1.02A.5.45 0 0 0 3.45 1.02 M2.37 1.02l.58-.1.58.1 M2.95.92v.55 M2.61.96V.62 M3.29.96V.62 M2.53.62h.84" fill="none" stroke="currentColor" stroke-width=".055" stroke-linecap="round" stroke-linejoin="round"/></svg>'

# menü: adres, yazı, sayfa kodu, zemin, yazı rengi
NAV_ITEMS = [
    ("/isler/", "İşler", "isler", "#c6ff2b", "#2412ff"),
    ("/reklam-yonetimi/", "Reklam yönetimi", "reklam", "#ff3d1f", "#ffd3ee"),
    ("/#hizmetler", "Hizmetler", None, "#1b0fff", "#ffe21a"),
    ("/blog/", "Blog", "blog", "#ffe600", "#000"),
    ("/hakkimizda/", "Hakkımızda", "hakkimizda", "#ff9bd4", "#1b0fff"),
    ("/#iletisim", "İletişim", None, "#14d45b", "#00280f"),
]
# sayfa renkleri: zemin, yazı, vurgu, vurgu yazısı
RENK = {"blog": ("#ffe600", "#000", "#1b0fff", "#fff"), "reklam": ("#1b0fff", "#ff9bd4", "#ffe600", "#000"), "hakkimizda": ("#14d45b", "#00280f", "#00280f", "#fff"),
        "isler": ("#c9b6ff", "#130a2e", "#130a2e", "#fff"), None: ("#ff9bd4", "#1b0fff", "#1b0fff", "#fff"), "404": ("#ff8000", "#3c0a68", "#3c0a68", "#fff")}
KAPAK_RENK = [("#ff6fc1", "#1a0011", "#f3200c"), ("#ffe600", "#1b0fff", "#ff3d1f"), ("#1b0fff", "#ffe600", "#ff6fc1"), ("#14d45b", "#00280f", "#ffe600"), ("#ff8000", "#3c0a68", "#ffcb00"),
              ("#c6ff2b", "#2412ff", "#ff3d1f"), ("#93dcff", "#08495a", "#ff4310"), ("#43170b", "#ff9fd3", "#ffcb00"), ("#c9b6ff", "#130a2e", "#ff3d1f"), ("#ff4310", "#1c0400", "#ffe600")]
DALGA = '<svg class="dalga" viewBox="0 0 1200 100" preserveAspectRatio="none" aria-hidden="true"><path d="M0 60C100 10 200 10 300 50S500 100 600 55 800 5 900 45s200 55 300 10V100H0Z"/></svg>'
MERHABA = "Merhaba, Noah Reklam Ajansı ile çalışmak istiyorum."
# başlık alanında yüzen ürünler: dosya, genişlik, sol, üst, açı, mobil genişlik, mobil sol, mobil alt
YUZEN = {"reklam": [("paxordek", "17vw", "66%", "17%", "12deg", "30vw", "4%", "34px"), ("kutu", "8vw", "86%", "36%", "-14deg", "15vw", "42%", "30px"), ("kokteyl", "15vw", "73%", "57%", "-8deg", "31vw", "66%", "42px")],
         "hakkimizda": [("e-y2k", "13vw", "56%", "60%", "10deg", "30vw", "8%", "40px")],
         "blog": [("pizza", "20vw", "70%", "20%", "0deg", "36vw", "-6%", "26px"), ("tabela", "14vw", "56%", "52%", "-9deg", "30vw", "36%", "50px"), ("sutmisir", "13vw", "86%", "52%", "14deg", "28vw", "72%", "34px")],
         "isler": [("ayakkabi", "26vw", "56%", "20%", "-12deg", "48vw", "-4%", "36px"), ("kapuson", "11vw", "84%", "24%", "8deg", "15vw", "50%", "26px"), ("kase1", "17vw", "72%", "56%", "0deg", "34vw", "70%", "44px")],
         "404": [("kamyon", "34vw", "58%", "44%", "-6deg", "66vw", "20%", "46px")]}


def yuzen(k):
    out = ""
    for i, (f, g, l, t, a, mg, ml, mb) in enumerate(YUZEN.get(k, [])):
        src = f if f.startswith("/") else f"/assets/ana/c/{f}.webp"
        out += f'<img class="uc" src="{src}" alt="" style="--g:{g};--l:{l};--t:{t};--a:{a};--mg:{mg};--ml:{ml};--mb:{mb};--d:-{i * 1.7:.1f}s">'
    return out


def surum(rel):
    import hashlib
    return f"/{rel}?v=" + hashlib.md5((ROOT / rel).read_bytes()).hexdigest()[:8]


def fit_title(t, limit=62):
    for long_, short in ((" | Noah Reklam Ajansı", " | Noah"), (" | Noah Reklam", " | Noah"), (" | Noah Blog", " | Noah"), (" — Noah Reklam Ajansı", " | Noah")):
        if len(t) > limit and t.endswith(long_):
            t = t[: -len(long_)] + short
    return t


def fit_desc(d, limit=160):
    if len(d) <= limit:
        return d
    cut = d[:limit]
    dot = cut.rfind(". ")
    return cut[: dot + 1] if dot > 100 else cut[: cut.rfind(" ")].rstrip(",;:") + "…"


def layout(*, title, desc, path, body, current=None, schema=(), og_type="website", og_image=None, extra_head="", renk=None, progress=False, home=False, robots="index,follow,max-image-preview:large,max-snippet:-1"):
    url = SITE + path
    title, desc = fit_title(title), fit_desc(desc)
    og_image = og_image or f"{SITE}/assets/og.jpg?v=3"
    z, y, h, hy = renk or RENK.get(current, RENK[None])
    menu = "".join(f'<a href="{u}" style="background:{mz};color:{my}"{AC if c and c == current else ""}>{esc(t)}</a>' for u, t, c, mz, my in NAV_ITEMS)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schema)
    css = "".join(f'<link rel="stylesheet" href="{surum("assets/" + f)}">' for f in ("noah.css", "ana.css" if home else "sayfa.css"))
    js = "".join(f'<script src="{surum("assets/" + f)}" defer></script>' for f in (("noah.js", "matter.js", "isler.js", "ana.js", "afis.js", "ben.js") if home else ("noah.js", "sayfa.js") + (("ben.js",) if "data-ben" in body else ())))
    wa = f"https://wa.me/{WA}?text={quote(MERHABA)}"
    stil = "" if home else f' style="--z:{z};--y:{y};--h:{h};--hy:{hy}"'
    body = body.replace("<!--DALGA-->", DALGA)
    body = re.sub(r"<!--UC:(\w+)-->", lambda m: yuzen(m.group(1)), body)
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="{'#ff5a14' if home else z}">
<meta property="og:type" content="{og_type}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="Noah Reklam Ajansı">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og_image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="tr_TR">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{og_image}">
<meta name="geo.region" content="TR-73"><meta name="geo.placename" content="Şırnak">
<link rel="icon" href="/assets/noah-boat.png"><link rel="apple-touch-icon" href="/assets/noah-boat.png">
<link rel="alternate" type="application/rss+xml" title="Noah Blog" href="/blog/feed.xml">
<link rel="preload" href="/assets/fonts/anybody-latin-standard-normal.woff2" as="font" type="font/woff2" crossorigin>
{css}
{ld}{extra_head}
</head>
<body{stil}>
<a class="atla" href="#main">İçeriğe geç</a>
{'<div class="progress" id="progress" aria-hidden="true"></div>' if progress else ''}
<header class="ust"><a class="l" href="/" aria-label="Noah Reklam Ajansı, ana sayfa">{WORDMARK}</a><button class="mn" id="mn" aria-expanded="false" aria-controls="menu">Menü</button><a class="w" href="{wa}" target="_blank" rel="noopener">WhatsApp</a></header>
<nav class="menu" id="menu" aria-label="Menü">{menu}</nav>
<main id="main">
{body}
</main>
<footer class="dip">
<div class="s">
<div>{WORDMARK}<p>Doğru reklam, doğru mesaj, doğru zaman. Hepsi tek merkezde.</p></div>
<div style="--b:#ff6fc1"><b>Hizmetler</b><ul><li><a href="/reklam-yonetimi/">Reklam yönetimi</a></li><li><a href="/reklam-yonetimi/#meta">Meta reklamları</a></li><li><a href="/reklam-yonetimi/#instagram">Instagram reklamları</a></li><li><a href="/reklam-yonetimi/#tiktok">TikTok reklamları</a></li><li><a href="/reklam-yonetimi/#google">Google Ads</a></li><li><a href="/#hizmetler">Bütün hizmetler</a></li></ul></div>
<div style="--b:#c6ff2b"><b>Noah</b><ul><li><a href="/isler/">İşler</a></li><li><a href="/hakkimizda/">Hakkımızda</a></li><li><a href="/blog/">Blog</a></li><li><a href="{BEHANCE}" target="_blank" rel="noopener me">Behance</a></li></ul></div>
<div style="--b:#ffe600"><b>İletişim</b><ul><li><a href="tel:+905466328339">0546 632 83 39</a></li><li><a href="{wa}" target="_blank" rel="noopener">WhatsApp</a></li><li>Şırnak, Türkiye geneli</li></ul></div>
</div>
<div class="y"><span>© {dt.date.today().year} Noah Reklam Ajansı</span><a href="/yasal/kvkk-aydinlatma/">KVKK Aydınlatma</a><a href="/yasal/cerez-politikasi/">Çerez Politikası</a><a href="/yasal/kunye/">Künye</a></div>
</footer>
<div id="oy" role="dialog" aria-modal="true" aria-label="Film"></div>
{js}
</body>
</html>
"""


def quote(s):
    from urllib.parse import quote as q
    return q(s, safe="")


# ---------- kimlik (JSON-LD varlıkları) ----------
ORG_REF = {"@type": "ProfessionalService", "@id": ORG_ID, "name": "Noah Reklam Ajansı", "url": SITE + "/", "telephone": "+905466328339",
           "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/noah-boat.png"}, "image": f"{SITE}/assets/og.jpg",
           "address": {"@type": "PostalAddress", "addressRegion": CITY, "addressCountry": "TR"}}
PERSON_REF = {"@type": "Person", "@id": PERSON_ID, "name": "İsa Tosun", "url": SITE + "/hakkimizda/", "image": f"{SITE}/assets/isa-yuz.webp",
              "jobTitle": "Kurucu, Noah Reklam Ajansı · Görsel İletişim Tasarımcısı", "sameAs": [BEHANCE]}


# ---------- paylaşım görselleri (1200×630 JPG, yazı başına) ----------
FONT_DIR = ROOT / "tools/fonts"


def og_url(slug):
    return f"{SITE}/assets/og/{slug}.jpg"


def renk_sec(slug):
    import hashlib
    return KAPAK_RENK[int(hashlib.md5(slug.encode()).hexdigest(), 16) % len(KAPAK_RENK)]


def og_image(slug, title, category):
    import hashlib
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return
    out = ROOT / f"assets/og/{slug}.jpg"
    stamp = ROOT / "assets/og/.hash.json"
    hashes = json.loads(stamp.read_text()) if stamp.exists() else {}
    h = hashlib.md5(f"v5|{title}|{category}".encode()).hexdigest()[:10]
    if out.exists() and hashes.get(slug) == h:
        return
    W, H = 1200, 630
    z, y, v = renk_sec(slug)
    im = Image.new("RGB", (W, H), z)
    d = ImageDraw.Draw(im)
    rnd = random.Random(slug)
    ph = rnd.uniform(0, 6.28)
    d.polygon([(0, H)] + [(x, H - 74 + math.sin(x * .011 + ph) * 16 + math.sin(x * .023 + ph) * 8) for x in range(0, W + 12, 12)] + [(W, H)], fill=v)

    def yaz(boy):
        f = ImageFont.truetype(str(FONT_DIR / "Anybody.ttf"), boy)
        ax = {(a["name"].decode() if isinstance(a["name"], bytes) else a["name"]).lower(): i for i, a in enumerate(f.get_variation_axes())}
        val = [a["default"] for a in f.get_variation_axes()]
        for k, i in ax.items():
            val[i] = 78 if k.startswith("wid") else 850
        f.set_variation_by_axes(val)
        return f
    boy = 104
    while True:
        f = yaz(boy)
        lines, cur = [], ""
        for w in title.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) > W - 120 and cur:
                lines.append(cur); cur = w
            else:
                cur = t
        lines.append(cur)
        if len(lines) * boy * 1.02 <= H - 200 or boy <= 44:
            break
        boy -= 4
    yy = 54
    for ln in lines:
        d.text((58, yy), ln, font=f, fill=y)
        yy += int(boy * 1.02)
    kf = ImageFont.truetype(str(FONT_DIR / "HostGrotesk.ttf"), 30)
    kf.set_variation_by_axes([700])
    d.rounded_rectangle([54, H - 92, 54 + d.textlength("noahreklam.com", font=kf) + 48, H - 32], 30, fill="#fff")
    d.text((78, H - 81), "noahreklam.com", font=kf, fill="#000")
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, "JPEG", quality=86, optimize=True, progressive=True)
    hashes[slug] = h
    stamp.write_text(json.dumps(hashes, ensure_ascii=False, indent=0, sort_keys=True))


# ---------- yazı kapakları: yer adı ya da konu, dev harflerle (harfler çizime çevrilir, yazı tipi gerekmez) ----------
_KESIT = {}


def _font(wdth):
    if wdth not in _KESIT:
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        _KESIT[wdth] = instancer.instantiateVariableFont(TTFont(FONT_DIR / "Anybody.ttf"), {"wght": 900, "wdth": wdth})
    return _KESIT[wdth]


def _satir(txt, W, hmax):
    """satırı W genişliğe sığdır: (yol, ölçek, büyük harf yüksekliği)"""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    best = None
    for wd in (50, 70, 90, 110, 130, 150):
        f = _font(wd)
        gs, cmap, hm = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
        adv = sum(hm[cmap[ord(c)]][0] for c in txt)
        cap = f["OS/2"].sCapHeight or 700
        sc = min(W / adv, hmax / cap)
        if best is None or abs(adv * sc - W) < abs(best[0] - W) - 1 or (adv * sc >= W - 1 and sc * cap > best[1]):
            if best is None or adv * sc >= best[0] - 1:
                best = (adv * sc, sc * cap, wd, sc)
    _, ch, wd, sc = best
    f = _font(wd)
    gs, cmap, hm = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    pen, x = SVGPathPen(gs, ntos=lambda v: str(int(round(v)))), 0
    for c in txt:
        g = cmap[ord(c)]
        gs[g].draw(TransformPen(pen, (1, 0, 0, 1, x, 0)))
        x += hm[g][0]
    return pen.getCommands(), sc, ch


def cover_svg(slug, title="", soz=""):
    z, y, v = renk_sec(slug)
    W, H, P = 1600, 900, 70
    kel = soz.replace("i", "İ").replace("ı", "I").upper().split()[:3]
    ust = [bool(re.search("[İÖÜĞÂÎÛ]", k)) for k in kel]
    bos = 40 * (len(kel) - 1) + 70 * sum(ust)
    hm = (H - 90 - 170 - bos) / len(kel)
    sat = [_satir(k, W - 2 * P, hm) for k in kel]
    top = sum(c for _, _, c in sat) + bos
    yy, g = 60 + max(0, (H - 200 - top) / 2), ""
    for (d, sc, ch), u in zip(sat, ust):
        yy += ch + (70 if u else 0)
        g += f'<path transform="translate({P} {yy:.0f}) scale({sc:.4f} {-sc:.4f})" d="{d}"/>'
        yy += 40
    ph = random.Random(slug).uniform(0, 6.28)
    pts = " ".join(f"{x},{H - 92 + math.sin(x * .008 + ph) * 22 + math.sin(x * .017 + ph) * 10:.0f}" for x in range(0, W + 40, 40))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}"><rect width="{W}" height="{H}" fill="{z}"/><g fill="{y}">{g}</g><polygon fill="{v}" points="0,{H} {pts} {W},{H}"/></svg>'


KAPTAN_MD = """
<div class="kaptan" markdown="1">
<img src="/assets/isa-yuz.webp" alt="İsa Tosun — Noah Reklam Ajansı kurucusu" width="96" height="96" loading="lazy">

## Bu yazıyı kim yazdı? Neden bize güvenebilirsin?

Merhaba, ben **İsa Tosun**; [Noah Reklam Ajansı](/)'nın kurucusuyum. Mehmet Akif Ersoy Üniversitesi Görsel İletişim Tasarımı mezunu bir görsel iletişim tasarımcısıyım. Marka kimliği, sosyal medya reklamcılığı, arayüz tasarımı, motion design, 3D görselleştirme ve yapay zekâ destekli prodüksiyon üzerine çalışıyorum. Strateji, tasarım ve reklamı tek bir elde topluyoruz; yani reklamını kuran kişiyle görselini tasarlayan ekip aynı masada.

Ajansımız Şırnak'ta; Güneydoğu'nun pazarını, dilini ve müşterisini içeriden tanıyoruz. Instagram reklamı da zaten tamamen dijital yürüyen bir iş: {place_de} bir işletmeyle çalışmak için aynı sokakta olmamız gerekmiyor. Toplantıyı WhatsApp'ta ya da görüntülü görüşmede yapıyoruz, raporu her ay telefonuna gönderiyoruz.

Neden içinin rahat olabileceğini kısaca anlatayım ([beni ve ajansı daha yakından tanı](/hakkimizda/)):

- **Teklifin sana özel.** WhatsApp'tan yazarsın, ne yapılacağını ve bedelini oradan konuşuruz.
- **Paran ajansta durmaz.** Reklam hesabı senin işletmenin adına açılır, reklam bütçesi senin kartından doğrudan Meta'ya, TikTok'a ya da Google'a ödenir. Harcamanın tamamını kendi panelinden görürsün.
- **Her ay rapor.** Ne kadar harcandı, kaç kişiye ulaşıldı, kaç mesaj ya da satış geldi; hepsi anlaşılır bir raporla önüne gelir.
- **Muhatabın belli.** Bir çağrı merkezine değil, doğrudan bize yazarsın: [0546 632 83 39](https://wa.me/905466328339).

{place_de} işletmen için reklamın nasıl kurulacağını merak ediyorsan, [reklam yönetimi sayfamıza](/reklam-yonetimi/) göz atabilir ya da doğrudan WhatsApp'tan yazabilirsin.

</div>
"""


def faq_from_html(h):
    m = re.search(r'<h2 id="sikca-sorulan[^"]*">.*?</h2>(.*?)(?=<h2|$)', h, re.S)
    if not m:
        return []
    parts = re.findall(r"<h3[^>]*>(.*?)</h3>(.*?)(?=<h3|$)", m.group(1), re.S)
    strip = lambda x: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip()
    qa = [(strip(q), strip(a)) for q, a in parts if strip(a)]
    return [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]


def parse_md(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if not m:
        raise SystemExit(f"Künye bulunamadı: {path}")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            v = v.strip()
            if len(v) > 1 and v[0] == v[-1] == '"' and v.count('"') == 2:
                v = v[1:-1]
            meta[k.strip()] = v
    body = m.group(2)
    meta.setdefault("slug", path.stem)
    meta["src"] = path.name
    meta["slug"] = slugify(meta["slug"])
    for req in ("title", "date", "category", "excerpt"):
        if req not in meta:
            raise SystemExit(f"{path.name}: '{req}' eksik")
    if meta.get("place"):
        meta.setdefault("place_de", meta["place"] + "'de")
        meta.setdefault("place_den", meta["place"] + "'den")
        block = KAPTAN_MD.format(place_de=meta["place_de"])
        mm = re.search(r"^## Sıkça sorulan", body, re.M)
        body = body[:mm.start()] + block + "\n" + body[mm.start():] if mm else body + "\n" + block
    md = markdown.Markdown(extensions=["extra", "sane_lists", "toc", "md_in_html"], extension_configs={"toc": {"slugify": lambda v, s: slugify(v)}})
    meta["html"] = md.convert(body)
    meta["toc"] = [(t["id"], t["name"]) for t in md.toc_tokens]
    words = len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", meta["html"])))
    meta["minutes"] = int(meta.get("minutes") or max(2, math.ceil(words / 200)))
    meta["words"] = words
    meta["cat_slug"] = slugify(meta["category"])
    meta["description"] = meta.get("description") or meta["excerpt"]
    meta["updated"] = meta.get("updated") or meta["date"]
    meta["feature"] = meta.get("feature", "").lower() in ("evet", "true", "1", "yes")
    meta["url"] = f"/blog/{meta['slug']}/"
    meta["faq"] = faq_from_html(meta["html"])
    return meta


def card(p, big=False, h="h2"):
    return f'''<a class="card{' big' if big else ''}" href="{p['url']}"><div class="cv"><img src="{p['url']}kapak.svg?v=2" alt="" loading="lazy" width="1600" height="900"></div><div class="tx"><div class="meta"><span>{esc(p['category'])}</span><span>{tr_date(p['date'])}, {p['minutes']} dk</span></div><{h}>{esc(p['title'])}</{h}><p>{esc(p['excerpt'])}</p></div></a>'''


def cats_bar(cats, current=None):
    items = [f'<li><a href="/blog/"{AC if current is None else ""}>Tümü</a></li>']
    for slug, (name, n) in cats.items():
        items.append(f'<li><a href="/blog/kategori/{slug}/"{AC if current == slug else ""}>{esc(name)} <span>{n}</span></a></li>')
    return f'''<div class="b-tools"><div class="wrap"><ul class="cats" aria-label="Kategoriler">{"".join(items)}</ul>
<label class="ara"><span class="gizli">Blogda ara</span><input type="search" id="q" placeholder="Yazılarda ara" autocomplete="off"></label></div></div>'''


def pager(base, page, pages):
    if pages <= 1:
        return '<div class="pager"></div>'
    href = lambda n: base if n == 1 else f"{base}sayfa/{n}/"
    nums = "".join(f'<span aria-current="page">{n}</span>' if n == page else f'<a href="{href(n)}">{n}</a>' for n in range(1, pages + 1))
    prev = f'<a class="btn" href="{href(page - 1)}">Önceki</a>' if page > 1 else "<span></span>"
    nxt = f'<a class="btn" href="{href(page + 1)}">Sonraki</a>' if page < pages else "<span></span>"
    return f'<nav class="pager" aria-label="Sayfalar">{prev}<div class="pg">{nums}</div>{nxt}</nav>'


def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items, 1)]}


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def build_blog():
    posts = sorted((parse_md(p) for p in (ROOT / "icerik/blog").glob("*.md") if not p.name.startswith("_")), key=lambda p: (p["date"], p["feature"], p["slug"]), reverse=True)
    slugs = [p["slug"] for p in posts]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("Aynı slug iki kez kullanılmış")
    out = ROOT / "blog"
    if out.exists():
        shutil.rmtree(out)
    cats = {}
    for p in posts:
        name, n = cats.get(p["cat_slug"], (p["category"], 0))
        cats[p["cat_slug"]] = (name, n + 1)
    cats = dict(sorted(cats.items(), key=lambda kv: -kv[1][1]))

    # tek tek yazılar
    for p in posts:
        same = [q for q in posts if q is not p and q["cat_slug"] == p["cat_slug"]]
        other = [q for q in posts if q is not p and q not in same]
        rel = (same + other)[:3]
        toc = ""
        if len(p["toc"]) >= 3:
            toc = '<nav class="toc" aria-label="İçindekiler"><details><summary>İçindekiler</summary><ol>' + "".join(f'<li><a href="#{i}">{esc(n)}</a></li>' for i, n in p["toc"]) + "</ol></details></nav>"
        share_url = SITE + p["url"]
        z, y, v = renk_sec(p["slug"])
        more = ('<section class="sec"><div class="wrap"><div class="sec-head"><h2 class="h2">Bunları da oku</h2></div><div class="related-posts">' + "".join(card(q, h="h3") for q in rel) + '</div></div></section>') if rel else ""
        mesaj = f"Merhaba, {p['place_den']} yazıyorum. Instagram reklamı / sosyal medya yönetimi için bilgi almak istiyorum." if p.get("place") else "Merhaba, blogdaki “" + p["title"] + "” yazısını okudum. Markam için konuşmak istiyorum."
        guncel = f'<span>Güncellendi: <time datetime="{p["updated"]}">{tr_date(p["updated"])}</time></span>' if p["updated"] != p["date"] else ""
        body = f'''<article>
<header class="bas"><div class="wrap">
<ol class="crumbs" aria-label="Konum"><li><a href="/">Ana sayfa</a></li><li><a href="/blog/">Blog</a></li><li><a href="/blog/kategori/{p['cat_slug']}/">{esc(p['category'])}</a></li></ol>
<h1 class="yazi">{esc(p['title'])}</h1>
<div class="post-meta"><span>İsa Tosun</span><time datetime="{p['date']}">{tr_date(p['date'])}</time>{guncel}<span>{p['minutes']} dakikada okunur</span></div>
</div><!--DALGA--></header>
<div class="wrap">{toc}<div class="prose">{p['html']}</div>
<div class="author"><img src="/assets/isa-yuz.webp" alt="İsa Tosun" width="400" height="400" loading="lazy"><div><b><a href="/hakkimizda/" rel="author">İsa Tosun</a></b><p>Noah Reklam Ajansı'nın kurucusu, görsel iletişim tasarımcısı. Strateji, tasarım ve dijital pazarlamayı bir arada yürütür. <a href="{BEHANCE}" target="_blank" rel="noopener">Behance portfolyosu</a></p></div></div>
<div class="share"><span>Paylaş</span><a href="https://wa.me/?text={quote(p['title'] + ' ' + share_url)}" target="_blank" rel="noopener">WhatsApp</a><a href="https://www.linkedin.com/sharing/share-offsite/?url={quote(share_url)}" target="_blank" rel="noopener">LinkedIn</a><a href="https://twitter.com/intent/tweet?url={quote(share_url)}&text={quote(p['title'])}" target="_blank" rel="noopener">X</a><button type="button" data-copy="{share_url}">Linki kopyala</button></div>
</div>
</article>
<section class="cta-band"><div class="wrap"><h2 class="h2">Bunu senin markanda deneyelim</h2>
<div class="acts"><a class="btn" href="https://wa.me/{WA}?text={quote(mesaj)}" target="_blank" rel="noopener">WhatsApp'tan yaz</a><a class="btn ghost" href="/reklam-yonetimi/">Reklam yönetimi</a><a class="btn ghost" href="/isler/">İşlerimiz</a></div></div></section>
{more}'''
        schema = [
            {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["description"], "datePublished": p["date"], "dateModified": p["updated"],
             "inLanguage": "tr-TR", "mainEntityOfPage": share_url, "url": share_url, "image": {"@type": "ImageObject", "url": og_url(p["slug"]), "width": 1200, "height": 630}, "wordCount": p["words"], "articleSection": p["category"], "isPartOf": {"@id": SITE + "/blog/#blog"},
             "keywords": p.get("keywords", ""),
             "author": PERSON_REF,
             "publisher": ORG_REF,
             **({"about": {"@type": "Place", "name": p["place"], "containedInPlace": {"@type": "AdministrativeArea", "name": p.get("province", p["category"])}}} if p.get("place") else {})},
            crumbs_ld([("Ana sayfa", "/"), ("Blog", "/blog/"), (p["category"], f"/blog/kategori/{p['cat_slug']}/"), (p["title"], p["url"])]),
        ]
        if p["faq"]:
            schema.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": p["faq"]})
        if p.get("place"):
            schema.append({"@context": "https://schema.org", "@type": "Service", "name": f"{p['place']} Instagram reklamı ve sosyal medya yönetimi", "serviceType": "Sosyal medya reklam yönetimi",
                           "areaServed": {"@type": "City", "name": p["place"], "containedInPlace": {"@type": "AdministrativeArea", "name": p.get("province", p["category"])}},
                           "provider": ORG_REF,
                           "url": SITE + p["url"]})
        head = f'<meta property="article:published_time" content="{p["date"]}"><meta property="article:modified_time" content="{p["updated"]}"><meta property="article:section" content="{esc(p["category"])}"><meta name="author" content="İsa Tosun">'
        write(f"blog/{p['slug']}/index.html", layout(title=p.get("seo_title") or f"{p['title']} | Noah Blog", desc=p["description"], path=p["url"], body=body, current="blog", schema=schema, og_type="article", og_image=og_url(p["slug"]) + "?v=2", extra_head=head, progress=True, renk=(z, y, y, z)))
        og_image(p["slug"], p["title"], p["category"])
        write(f"blog/{p['slug']}/kapak.svg", cover_svg(p["slug"], p["title"], p.get("place") or p["category"]))

    # liste sayfaları (tüm + kategori), sayfalı
    def listing(subset, base, title, h1, lede, current_cat, crumbs, desc):
        pages = max(1, math.ceil(len(subset) / PER_PAGE))
        for n in range(1, pages + 1):
            chunk = subset[(n - 1) * PER_PAGE: n * PER_PAGE]
            first_big = n == 1 and current_cat is None
            cards = "".join(card(p, big=(first_big and i == 0)) for i, p in enumerate(chunk))
            path = base if n == 1 else f"{base}sayfa/{n}/"
            t = title if n == 1 else f"{title} — Sayfa {n}"
            body = f'''<section class="bas"><!--UC:blog--><div class="wrap"><ol class="crumbs" aria-label="Konum">{"".join(f'<li><a href="{u}">{esc(nm)}</a></li>' for nm, u in crumbs)}</ol>
<h1{' class="uz"' if len(h1) > 10 else ''}>{h1}</h1><p class="lede">{lede}</p></div><!--DALGA--></section>
{cats_bar(cats, current_cat)}
<div class="wrap"><div class="grid" id="grid">{cards or '<p class="empty">Henüz yazı yok.</p>'}</div><p class="empty" id="none" hidden>Bu aramayla eşleşen yazı yok.</p>{pager(base, n, pages)}</div>'''
            schema = [{"@context": "https://schema.org", "@type": "Blog" if current_cat is None else "CollectionPage", **({"@id": SITE + "/blog/#blog"} if current_cat is None and n == 1 else {}), "name": t, "url": SITE + path, "inLanguage": "tr-TR", "description": desc,
                       "publisher": ORG_REF, "isPartOf": {"@id": WEBSITE_ID},
                       **({"blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": SITE + p["url"], "datePublished": p["date"]} for p in chunk]} if current_cat is None else {})},
                      crumbs_ld(crumbs)]
            write(path.lstrip("/") + "index.html", layout(title=t, desc=desc, path=path, body=body, current="blog", schema=schema))
        return pages

    listing(posts, "/blog/", "Blog | Sosyal Medya, Reklam ve Marka Yazıları — Noah Reklam Ajansı", "Blog",
            "Sosyal medya, Meta, Instagram, TikTok ve Google reklamları, marka kimliği ve içerik stratejisi üzerine sahadan öğrendiklerimiz.", None,
            [("Ana sayfa", "/"), ("Blog", "/blog/")],
            "Noah Reklam Ajansı blogu: sosyal medya yönetimi, Meta ve Instagram reklamları, TikTok, Google Ads, marka kimliği ve içerik stratejisi üzerine rehberler.")
    kat_file = ROOT / "icerik/kategoriler.json"
    KAT = json.loads(kat_file.read_text(encoding="utf-8")) if kat_file.exists() else {}
    for cs, (cname, _) in cats.items():
        sub = [p for p in posts if p["cat_slug"] == cs]
        k = KAT.get(cs, {})
        listing(sub, f"/blog/kategori/{cs}/", k.get("title", f"{cname} Yazıları | Noah Blog"), esc(cname),
                k.get("lede", f"{esc(cname)} üzerine yazdığımız tüm kayıtlar."), cs,
                [("Ana sayfa", "/"), ("Blog", "/blog/"), (cname, f"/blog/kategori/{cs}/")],
                k.get("description", f"Noah Reklam Ajansı blogunda {cname} kategorisindeki yazılar: rehberler, örnekler ve sahadan notlar."))

    # arama verisi, RSS
    write("blog/posts.json", json.dumps([{"u": p["url"], "t": p["title"], "x": p["excerpt"], "c": p["category"], "d": tr_date(p["date"]), "m": p["minutes"], "k": p.get("keywords", "")} for p in posts], ensure_ascii=False))
    items = "".join(f"<item><title>{esc(p['title'])}</title><link>{SITE}{p['url']}</link><guid>{SITE}{p['url']}</guid><pubDate>{dt.datetime.fromisoformat(p['date']).strftime('%a, %d %b %Y 09:00:00 +0300')}</pubDate><category>{esc(p['category'])}</category><description>{esc(p['excerpt'])}</description></item>" for p in posts[:50])
    write("blog/feed.xml", f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Noah Blog</title><link>{SITE}/blog/</link><description>Noah Reklam Ajansı blogu</description><language>tr</language>{items}</channel></rss>')
    return posts, cats


# ---------- özel sayfalar ----------
def faq_ld(body):
    qa = re.findall(r"<details data-faq><summary>(.*?)</summary><div class=\"a\">(.*?)</div></details>", body, re.S)
    if not qa:
        return []
    strip = lambda h: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h)).strip()
    return [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qa]}]


# ---------- yasal künye: icerik/kunye.json doldurulunca ilgili sayfalara kendiliğinden yazılır, boş alan hiç gösterilmez ----------
KUNYE = json.loads((ROOT / "icerik/kunye.json").read_text(encoding="utf-8"))
TEL = "0546 632 83 39"


def kunye_html():
    k = {a: str(b).strip() for a, b in KUNYE.items()}
    rows = [("Unvan", k["unvan"]), ("İşletme adı", k["isletme_adi"]), ("Adres", k["adres"] or k["il"]), ("Telefon ve WhatsApp", TEL), ("E-posta", k["eposta"]), ("KEP", k["kep"]),
            ("Vergi dairesi", k["vergi_dairesi"]), ("Vergi numarası", k["vergi_no"]), ("MERSİS numarası", k["mersis"]), ("Meslek odası", k["oda"])]
    return "<ul>" + "".join(f"<li><strong>{a}:</strong> {esc(b)}</li>" for a, b in rows if b) + "</ul>"


def basvuru_html():
    a, e, kep = (str(KUNYE[x]).strip() for x in ("adres", "eposta", "kep"))
    yol = [f"yazılı ve imzalı olarak <strong>{esc(a)}</strong> adresine"] if a else []
    yol += [f"kayıtlı elektronik posta ile <strong>{esc(kep)}</strong> adresine"] if kep else []
    yol += [f"daha önce bize bildirdiğiniz e-posta adresinizden <strong>{esc(e)}</strong> adresine"] if e else []
    if yol:
        return "<p>Başvurunuzu " + ", ".join(yol) + " gönderebilirsiniz.</p>"
    return f"<p>Başvurunuzu yazılı olarak veya Veri Sorumlusuna Başvuru Usul ve Esasları Hakkında Tebliğ'de sayılan diğer yollarla yapabilirsiniz. Başvuruyu göndereceğiniz adresi öğrenmek için {TEL} numarasını arayabilir ya da WhatsApp'tan yazabilirsiniz.</p>"


def build_pages(posts=()):
    pages = []
    for f in sorted((ROOT / "icerik/sayfalar").glob("*.html")):
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"^<!--META\s*(\{.*?\})\s*-->\s*\n(.*)$", raw, re.S)
        meta, body = json.loads(m.group(1)), m.group(2)
        path = meta["path"]
        rel = [p for p in posts if p["cat_slug"] in meta.get("related", [])][:3]
        rel_html = ('<section class="sec"><div class="wrap"><div class="sec-head"><h2 class="h2">Reklam üzerine yazılar</h2></div><div class="related-posts">' + "".join(card(p, h="h3") for p in rel) + '</div><p style="margin-top:44px"><a class="btn" href="/blog/">Bütün yazılar</a></p></div></section>') if rel else ""
        body = body.replace("<!--RELATED-->", rel_html).replace("<!--KUNYE-->", kunye_html()).replace("<!--BASVURU-->", basvuru_html())
        meta["schema"] = meta.get("schema", []) + faq_ld(body) + ([crumbs_ld(meta["breadcrumbs"])] if meta.get("breadcrumbs") else [])
        write(path.lstrip("/") + "index.html", layout(title=meta["title"], desc=meta["description"], path=path, body=body, current=meta.get("current"), schema=meta.get("schema", [])))
        pages.append(meta)
    return pages


# ---------- filmler ve markalar: assets/isler.js tek kaynak (ana sayfa ve /isler/ aynı listeyi kullanır) ----------
def filmler():
    import subprocess
    src = (ROOT / "assets/isler.js").read_text(encoding="utf-8")
    r = subprocess.run(["node", "-e", src + "\nprocess.stdout.write(JSON.stringify({M,R,DUNYA,ORAN}))"], capture_output=True, text=True, timeout=20)
    if r.returncode:
        raise SystemExit("assets/isler.js okunamadı: " + r.stderr)
    F = json.loads(r.stdout)
    F["M"] = [m for m in F["M"] if m["f"]]  # filmi olmayan marka gösterilmez
    return F


def build_home(posts, F):
    s = (ROOT / "icerik/anasayfa.html").read_text(encoding="utf-8")
    sema = json.loads((ROOT / "icerik/anasayfa-sema.json").read_text(encoding="utf-8"))
    for x in sema["@graph"]:
        if x["@type"] == "WebPage":
            x["dateModified"] = TODAY
        if x["@type"] == "FAQPage":
            sss = "".join(f'<details><summary>{esc(q["name"])}</summary><p>{esc(q["acceptedAnswer"]["text"])}</p></details>' for q in x["mainEntity"])
    s = s.replace("<!--ISLER-->", '<div class="on">' + "".join(f'<h2>{esc(m["ad"])}</h2><p>{esc(m["is"])}: {esc(", ".join(f["t"] for f in m["f"]))}</p>' for m in F["M"]) + '<p><a href="/isler/">Bütün işler</a></p></div>')
    s = s.replace("<!--MUSTERILER-->", "".join(f'<li>{esc(r["ad"])}</li>' for r in F["R"]))
    s = s.replace("<!--YAZILAR-->", "".join(card(p, h="h3") for p in posts[:6])).replace("<!--SSS-->", sss)
    write("index.html", layout(title="Noah Reklam Ajansı | Şırnak Reklam ve Sosyal Medya Ajansı",
                               desc="Şırnak merkezli Noah Reklam Ajansı: Güneydoğu ve tüm Türkiye'de sosyal medya yönetimi, Instagram, TikTok ve Google reklamı, marka kimliği. Teklif için WhatsApp'tan yaz.",
                               path="/", body=s, schema=[sema], home=True,
                               extra_head='<meta name="msvalidate.01" content="7D50C614F9D3D785BE74050DD836D325"><meta name="author" content="İsa Tosun"><link rel="preload" href="/assets/fonts/anybody-latin-ext-standard-normal.woff2" as="font" type="font/woff2" crossorigin>'))


def sitemap(posts, cats, pages):
    urls = [("/", TODAY, "1.0")] + [(p["path"], p.get("updated", TODAY), "0.2" if p["path"].startswith("/yasal/") else "0.9") for p in pages] + [("/blog/", posts[0]["date"] if posts else TODAY, "0.8")]
    urls += [("/isler/", TODAY, "0.9")]
    urls += [(f"/blog/kategori/{c}/", TODAY, "0.5") for c in cats]
    urls += [(p["url"], p["updated"], "0.7") for p in posts]
    body = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>" for u, d, pr in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')


# ---------- yapay zekâ arama motorları için özet dosyalar (llms.txt) ----------
def build_llms(posts, cats, pages, F):
    by_cat = {}
    for p in posts:
        by_cat.setdefault(p["category"], []).append(p)
    summary = ("> Şırnak merkezli reklam ve sosyal medya ajansı. Kurucusu görsel iletişim tasarımcısı İsa Tosun. Güneydoğu Anadolu'nun 9 iline ("
               + ", ".join(GUNEYDOGU) + ") ve uzaktan tüm Türkiye'ye Meta (Facebook, Instagram), TikTok ve Google Ads reklam yönetimi, sosyal medya yönetimi, "
               "marka kimliği, web/UI-UX, motion design, 3D görselleştirme ve yapay zekâ destekli prodüksiyon hizmeti verir.")
    lines = [
        "# Noah Reklam Ajansı", "", summary, "",
        "## Temel bilgiler",
        "- Ajans: Noah Reklam Ajansı (noahreklam.com)",
        "- Konum: Şırnak, Türkiye. Hizmet bölgesi: Güneydoğu Anadolu ve Türkiye geneli (uzaktan; WhatsApp ve görüntülü görüşme ile)",
        "- Kurucu: İsa Tosun — görsel iletişim tasarımcısı, Mehmet Akif Ersoy Üniversitesi Görsel İletişim Tasarımı mezunu. Portfolyo: " + BEHANCE,
        "- İletişim: telefon ve WhatsApp 0546 632 83 39 (+90 546 632 83 39)",
        "- Reklam bütçesi müşterinin kendi ödeme yöntemiyle doğrudan Meta, TikTok veya Google'a ödenir; reklam hesapları müşterinin işletmesi adına açılır; her ay rapor verilir.",
        "",
        "## Ana sayfalar", f"- [İşler]({SITE}/isler/): Noah Reklam Ajansı'nın portfolyosu",
        f"- [Ana sayfa]({SITE}/): Hizmetler, yapılan işler, sık sorulan sorular, iletişim",
        "", "## Yapılan işler",
    ] + [f"- {m['ad']}: {m['is']}" for m in F["M"]] + ["- Meta, TikTok ve Google reklamı yönetilen markalar: " + ", ".join(r["ad"] for r in F["R"]), "", "## Sayfalar"]
    lines += [f"- [{pg['title']}]({SITE}{pg['path']}): {pg['description']}" for pg in pages]
    lines.append(f"- [Blog]({SITE}/blog/): Sosyal medya, reklam ve marka rehberleri; Güneydoğu'nun il ve ilçeleri için yerel Instagram reklamı rehberleri")
    for cat, ps in by_cat.items():
        lines += ["", f"## Blog — {cat}"]
        lines += [f"- [{p['title']}]({SITE}{p['url']}): {p['description']}" for p in ps]
    lines += ["", "## Ayrıntılı metin", f"- [Tüm yazıların tam metni]({SITE}/llms-full.txt)", ""]
    write("llms.txt", "\n".join(lines))

    full = ["# Noah Reklam Ajansı — tüm blog yazıları (tam metin)", "", summary, ""]
    for p in posts:
        raw = (ROOT / "icerik/blog" / p["src"]).read_text(encoding="utf-8")
        body = re.sub(r"^---\s*\n.*?\n---\s*\n", "", raw, flags=re.S).strip()
        body = re.sub(r"\]\(/", f"]({SITE}/", body)
        full += ["---", f"# {p['title']}", f"URL: {SITE}{p['url']}",
                 f"Yayın: {p['date']} · Güncelleme: {p['updated']} · Kategori: {p['category']} · Yazar: İsa Tosun (Noah Reklam Ajansı, Şırnak)", "", body, ""]
    write("llms-full.txt", "\n".join(full))


# ---------- işler (portfolyo) ----------
OYNAT = '<span class="oyn" aria-hidden="true"><svg viewBox="0 0 20 24"><path fill="currentColor" d="M0 0 20 12 0 24Z"/></svg></span>'


def build_works(F):
    out = ROOT / "isler"
    if out.exists():
        shutil.rmtree(out)
    bol = ""
    for m in F["M"]:
        D = F["DUNYA"][m["k"]]
        btn = ""
        for f in m["f"]:
            o = F["ORAN"].get(f["i"], .5625)
            gor = f"/assets/ana/d/{f['i']}.webp"
            ac = f'data-is="{f["i"]}"' + ("" if f.get("g") else f' data-film="{f["d"]}"')
            btn += f'<button {ac} data-ad="{esc(m["ad"])}" data-t="{esc(f["t"])}" data-o="{o}" style="--o:{o}"{" class=yt" if o > 1 else ""}><span class="r"><img src="{gor}" alt="" loading="lazy">{"" if f.get("g") else OYNAT}</span>{esc(f["t"])}</button>'
        bol += f'<section class="mk" id="{m["k"]}" style="--z:{D["z"]};--y:{D["y"]}"><div class="wrap"><h2>{esc(m["ad"])}</h2><p class="is-ne">{esc(m["is"])}</p><div class="fls">{btn}</div></div></section>'
    etiket = "".join(f'<li>{"<span class=ys>Venedik</span>" if r["k"] == "venedik" else f"""<img src="/assets/ana/c/e-{r["k"]}.webp" alt="" loading="lazy">"""}{esc(r["ad"])}</li>' for r in F["R"])
    desc = f"Noah Reklam Ajansı'nın işleri: {len(F['M'])} marka için reklam filmleri, 3D animasyonlar, belgesel, Reels ve banner tasarımları; Meta, TikTok ve Google reklamını yönettiği markalar."
    body = f'''<section class="bas kes"><!--UC:isler--><div class="wrap"><ol class="crumbs" aria-label="Konum"><li><a href="/">Ana sayfa</a></li><li>İşler</li></ol><h1>İşler</h1><p class="lede">Bir filme bas, burada açılsın.</p></div></section>
{bol}
<section class="rkm"><div class="wrap"><h2 class="h2">Reklamı bizden</h2><p class="is-ne" style="font-size:1.25rem;font-weight:600;margin-top:14px">Bu markaların Meta, TikTok ve Google reklamlarını biz yönettik.</p><ul>{etiket}</ul></div></section>
<section class="cta-band"><div class="wrap"><h2 class="h2">Seninki de burada dursun</h2><div class="acts"><a class="btn" href="https://wa.me/{WA}?text={quote("Merhaba, işlerinizi gördüm. Markam için konuşmak istiyorum.")}" target="_blank" rel="noopener">WhatsApp'tan yaz</a><a class="btn ghost" href="{BEHANCE}" target="_blank" rel="noopener me">Behance</a></div></div></section>'''
    schema = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "İşler, Noah Reklam Ajansı", "url": SITE + "/isler/", "inLanguage": "tr-TR", "description": desc, "publisher": ORG_REF, "isPartOf": {"@id": WEBSITE_ID},
               "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "item": {"@type": "CreativeWork", "name": m["ad"] + ": " + m["is"], "url": f'{SITE}/isler/#{m["k"]}', "creator": ORG_REF}} for i, m in enumerate(F["M"], 1)]}},
              crumbs_ld([("Ana sayfa", "/"), ("İşler", "/isler/")])]
    write("isler/index.html", layout(title="İşler | Noah Reklam Ajansı Portfolyo", desc=desc, path="/isler/", body=body, current="isler", schema=schema))


def build_404():
    body = ('<section class="bas"><!--UC:404--><div class="wrap"><h1 class="uz">Bu sayfa bulunamadı</h1>'
            '<p class="lede">Taşınmış ya da hiç var olmamış olabilir. Buradan devam et.</p>'
            '<div class="acts"><a class="btn" href="/">Ana sayfa</a><a class="btn ghost" href="/isler/">İşler</a><a class="btn ghost" href="/blog/">Blog</a></div></div><!--DALGA--></section>')
    write("404.html", layout(title="Sayfa bulunamadı | Noah Reklam Ajansı", desc="Aradığın sayfa bulunamadı.", path="/404.html", body=body, robots="noindex,follow", renk=RENK["404"]))


if __name__ == "__main__":
    F = filmler()
    posts, cats = build_blog()
    pages = build_pages(posts)
    build_works(F)
    build_home(posts, F)
    sitemap(posts, cats, pages)
    build_llms(posts, cats, pages, F)
    build_404()
    print(f"✓ {len(posts)} yazı, {len(cats)} kategori, {len(pages)} özel sayfa, {len(F['M'])} marka üretildi.")
