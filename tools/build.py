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
WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3.9 2.5c.1.2 1.6 2.5 4 3.5 1.5.6 2.1.7 2.8.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.1-1.2l-.5-.3z"/></svg>'

NAV_ITEMS = [
    ("/#ambar", "Hizmetler", None),
    ("/reklam-yonetimi/", "Reklam Yönetimi", "reklam"),
    ("/isler/", "İşler", "isler"),
    ("/blog/", "Blog", "blog"),
    ("/hakkimizda/", "Hakkımızda", "hakkimizda"),
]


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


def layout(*, title, desc, path, body, current=None, schema=(), og_type="website", og_image=None, extra_head="", body_class="", progress=False, robots="index,follow,max-image-preview:large,max-snippet:-1"):
    url = SITE + path
    title, desc = fit_title(title), fit_desc(desc)
    og_image = og_image or f"{SITE}/assets/og.jpg"
    nav = "".join(f'<li><a href="{h}"{AC if c and c == current else ""}>{esc(t)}</a></li>' for h, t, c in NAV_ITEMS)
    sheet = "".join(f'<li><a href="{h}"><span>{i:02d}</span>{esc(t)}</a></li>' for i, (h, t, c) in enumerate(NAV_ITEMS + [("/#kara", "İletişim", None)], 1))
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schema)
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#06080a">
<meta property="og:type" content="{og_type}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="Noah Reklam Ajansı">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og_image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="tr_TR">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{og_image}">
<meta name="geo.region" content="TR-73"><meta name="geo.placename" content="Şırnak">
<link rel="icon" href="/assets/noah-boat.png"><link rel="apple-touch-icon" href="/assets/noah-boat.png">
<link rel="alternate" type="application/rss+xml" title="Noah Seyir Defteri" href="/blog/feed.xml">
<link rel="preload" href="/assets/fonts/archivo-latin-standard-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/fonts.css?v=1">
<link rel="stylesheet" href="/assets/sayfa.css?v={TODAY}">
{ld}{extra_head}
</head>
<body class="{body_class}">
{'<div class="progress" id="progress" aria-hidden="true"></div>' if progress else ''}
<header class="nav mono">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Noah Reklam Ajansı — ana sayfa">{WORDMARK}<span class="tag">Reklam Ajansı · Şırnak</span></a>
    <ul>{nav}</ul>
    <a class="nav-cta" href="https://wa.me/{WA}?text={quote('Merhaba, Noah Reklam Ajansı ile çalışmak istiyorum.')}" target="_blank" rel="noopener" data-wa>Teklif al →</a>
    <button class="burger mono" id="burger" aria-expanded="false" aria-controls="sheet">Menü</button>
  </div>
  <nav class="sheet" id="sheet" aria-label="Menü"><div class="wrap"><ol>{sheet}</ol></div></nav>
</header>
<main id="main">
{body}
</main>
<footer>
  <div class="wrap">
    <div class="f-grid">
      <div><p class="f-big">Rotayı<br>birlikte çizelim.</p><a class="btn red" href="https://wa.me/{WA}?text={quote('Merhaba, Noah Reklam Ajansı ile çalışmak istiyorum.')}" target="_blank" rel="noopener" data-wa>WhatsApp'tan yaz <span class="arr">→</span></a></div>
      <div><h4 class="mono">Hizmetler</h4><ul><li><a href="/reklam-yonetimi/">Reklam yönetimi</a></li><li><a href="/reklam-yonetimi/#meta">Meta reklamları</a></li><li><a href="/reklam-yonetimi/#instagram">Instagram reklamları</a></li><li><a href="/reklam-yonetimi/#tiktok">TikTok reklamları</a></li><li><a href="/reklam-yonetimi/#google">Google Ads</a></li><li><a href="/#ambar">Tüm hizmetler</a></li></ul></div>
      <div><h4 class="mono">Ajans</h4><ul><li><a href="/hakkimizda/">Hakkımızda · İsa Tosun</a></li><li><a href="/isler/">İşler</a></li><li><a href="/blog/">Blog</a></li><li><a href="/blog/feed.xml">RSS</a></li></ul></div>
      <div><h4 class="mono">İletişim</h4><ul><li><a href="tel:+905466328339">0546 632 83 39</a></li><li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a></li><li><a href="{BEHANCE}" target="_blank" rel="noopener me">Behance</a></li><li>Şırnak · Türkiye geneli</li></ul></div>
    </div>
    <div class="f-row mono"><span>© {dt.date.today().year} Noah Reklam Ajansı · Şırnak</span><a href="/yasal/kvkk-aydinlatma/">KVKK Aydınlatma</a><a href="/yasal/cerez-politikasi/">Çerez Politikası</a><a href="/yasal/kunye/">Künye</a><a href="/">noahreklam.com</a></div>
  </div>
</footer>
<a class="wa" href="https://wa.me/{WA}?text={quote('Merhaba, Noah Reklam Ajansı ile çalışmak istiyorum.')}" target="_blank" rel="noopener" aria-label="WhatsApp ile yaz" data-wa>{WA_ICON}</a>
<script src="/assets/sayfa.js?v={TODAY}" defer></script>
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
PERSON_REF = {"@type": "Person", "@id": PERSON_ID, "name": "İsa Tosun", "url": SITE + "/hakkimizda/", "image": f"{SITE}/assets/isa.webp",
              "jobTitle": "Kurucu, Noah Reklam Ajansı · Görsel İletişim Tasarımcısı", "sameAs": [BEHANCE]}


# ---------- paylaşım görselleri (1200×630 JPG, yazı başına) ----------
FONT_DIR = ROOT / "tools/fonts"


def og_url(slug):
    return f"{SITE}/assets/og/{slug}.jpg"


def og_image(slug, title, category):
    import hashlib
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return
    out = ROOT / f"assets/og/{slug}.jpg"
    stamp = ROOT / "assets/og/.hash.json"
    hashes = json.loads(stamp.read_text()) if stamp.exists() else {}
    h = hashlib.md5(f"v3|{title}|{category}".encode()).hexdigest()[:10]
    if out.exists() and hashes.get(slug) == h:
        return
    W, H = 1200, 630
    rnd = random.Random(slug)
    im = Image.new("RGB", (W, H), "#06080a")
    d = ImageDraw.Draw(im)
    horizon = H * .66
    for x in range(0, W, 75):
        d.line([(x, 0), (x, horizon)], fill=(17, 19, 21))
    sx, sy, sr = rnd.uniform(.55, .88) * W, horizon - 4, rnd.uniform(44, 70)
    d.pieslice([sx - sr, sy - sr, sx + sr, sy + sr], 180, 360, fill=(40, 14, 11))
    d.arc([sx - sr, sy - sr, sx + sr, sy + sr], 180, 360, fill="#e23b2b", width=3)
    n = rnd.randint(12, 18)
    red_i = rnd.randrange(2, n)
    for i in range(n):
        y0 = horizon + (i / n) ** 1.6 * (H - horizon + 40)
        amp = 3 + (i / n) * rnd.uniform(12, 30)
        f1, f2, ph = rnd.uniform(.003, .008), rnd.uniform(.009, .02), rnd.uniform(0, 6.28)
        pts = [(x, y0 + math.sin(x * f1 + ph) * amp + math.sin(x * f2 + ph * 2) * amp * .35) for x in range(0, W + 31, 30)]
        g = int(40 + (i / n) * 120)
        d.line(pts, fill="#e23b2b" if i == red_i else (g, g - 3, g - 8), width=3 if i == red_i else 2)
    d.line([(0, horizon), (W, horizon)], fill=(90, 88, 84), width=1)
    black = ImageFont.truetype(str(FONT_DIR / "Inter-Black.otf"), 58)
    med = ImageFont.truetype(str(FONT_DIR / "Inter-Medium.otf"), 22)
    d.text((64, 56), "NOAH  ·  SEYİR DEFTERİ", font=med, fill="#ede8df")
    d.text((64, 92), category.replace("i", "İ").replace("ı", "I").upper(), font=med, fill="#e23b2b")
    words, lines, cur = title.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=black) > W - 128 and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    size = 58
    while len(lines) > 4 and size > 40:
        size -= 6
        black = ImageFont.truetype(str(FONT_DIR / "Inter-Black.otf"), size)
        words, lines, cur = title.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=black) > W - 128 and cur:
                lines.append(cur); cur = w
            else:
                cur = t
        lines.append(cur)
    lines = lines[:4]
    y = 150
    for ln in lines:
        d.text((64, y), ln, font=black, fill="#ede8df")
        y += int(size * 1.12)
    d.text((64, H - 56), "noahreklam.com  ·  İsa Tosun", font=med, fill="#ede8df")
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, "JPEG", quality=82, optimize=True, progressive=True)
    hashes[slug] = h
    stamp.write_text(json.dumps(hashes, ensure_ascii=False, indent=0, sort_keys=True))


# ---------- kapak görselleri (her yazıya özgü, slug'dan tohumlanmış deniz çizgileri) ----------
def cover_svg(slug, title=""):
    rnd = random.Random(slug)
    W, H = 1600, 900
    hue_red = "#e23b2b"
    sun_x, sun_y, sun_r = rnd.uniform(.15, .85) * W, rnd.uniform(.18, .42) * H, rnd.uniform(60, 150)
    horizon = rnd.uniform(.5, .62) * H
    lines = []
    n = rnd.randint(16, 26)
    red_i = rnd.randrange(3, n)
    for i in range(n):
        y0 = horizon + (i / n) ** 1.6 * (H - horizon + 60)
        amp = 4 + (i / n) * rnd.uniform(18, 46)
        f1, f2 = rnd.uniform(.002, .006), rnd.uniform(.007, .015)
        ph = rnd.uniform(0, 6.28)
        pts = []
        for x in range(0, W + 41, 40):
            y = y0 + math.sin(x * f1 + ph) * amp + math.sin(x * f2 + ph * 2) * amp * .35
            pts.append(f"{x},{y:.1f}")
        op = .18 + (i / n) * .55
        col = hue_red if i == red_i else f"rgba(237,232,223,{op:.2f})"
        sw = 3 if i == red_i else 1.4
        lines.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="{sw}"/>')
    rays = "".join(f'<line x1="{sun_x:.0f}" y1="{sun_y:.0f}" x2="{sun_x + math.cos(a) * sun_r * 2.6:.0f}" y2="{sun_y + math.sin(a) * sun_r * 2.6:.0f}" stroke="rgba(237,232,223,.08)" stroke-width="1"/>' for a in [k * math.pi / 12 for k in range(24)])
    ark_x = rnd.uniform(.2, .8) * W
    ark = f'<g transform="translate({ark_x:.0f},{horizon - 6:.0f})" fill="#06080a" stroke="rgba(237,232,223,.55)" stroke-width="1.5"><path d="M-70 0 L70 0 L52 22 L-52 22 Z"/><rect x="-30" y="-18" width="60" height="18"/><path d="M-30 -18 L0 -30 L30 -18" fill="none"/></g>'
    grid = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{horizon:.0f}" stroke="rgba(237,232,223,.04)"/>' for x in range(0, W, 100))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{esc(title)}">
<rect width="{W}" height="{H}" fill="#06080a"/>{grid}{rays}
<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{sun_r:.0f}" fill="none" stroke="{hue_red}" stroke-width="2"/>
<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{sun_r * .62:.0f}" fill="rgba(226,59,43,.12)"/>
<line x1="0" y1="{horizon:.0f}" x2="{W}" y2="{horizon:.0f}" stroke="rgba(237,232,223,.35)"/>
{ark}{"".join(lines)}
</svg>'''


# ---------- blog ----------
KAPTAN_MD = """
<div class="kaptan" markdown="1">
<img src="/assets/isa.webp" alt="İsa Tosun — Noah Reklam Ajansı kurucusu" width="96" height="96" loading="lazy">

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
    return f'''<a class="card{' big' if big else ''}" href="{p['url']}">
  <div class="cv"><img src="{p['url']}kapak.svg" alt="" loading="lazy" width="1600" height="900"></div>
  <div class="tx"><div class="meta mono"><b>{esc(p['category'])}</b><span>{tr_date(p['date'])} · {p['minutes']} dk</span></div>
  <{h}>{esc(p['title'])}</{h}><p>{esc(p['excerpt'])}</p><span class="rd mono">Oku <i></i></span></div>
</a>'''


def cats_bar(cats, current=None):
    items = [f'<li><a href="/blog/"{AC if current is None else ""}>Tümü</a></li>']
    for slug, (name, n) in cats.items():
        items.append(f'<li><a href="/blog/kategori/{slug}/"{AC if current == slug else ""}>{esc(name)} <span style="opacity:.55">{n}</span></a></li>')
    return f'''<div class="b-tools"><div class="wrap"><ul class="cats" aria-label="Kategoriler">{"".join(items)}</ul>
<label class="search"><span class="mono" style="position:absolute;left:-9999px">Blogda ara</span><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="5.5" fill="none" stroke="currentColor"/><path d="M11 11l4 4" stroke="currentColor"/></svg><input type="search" id="q" placeholder="Yazılarda ara…" autocomplete="off"></label></div></div>'''


def pager(base, page, pages):
    if pages <= 1:
        return '<div class="pager"></div>'
    href = lambda n: base if n == 1 else f"{base}sayfa/{n}/"
    nums = "".join(f'<span aria-current="page">{n}</span>' if n == page else f'<a href="{href(n)}">{n}</a>' for n in range(1, pages + 1))
    prev = f'<a class="btn ghost" href="{href(page - 1)}">← Önceki</a>' if page > 1 else "<span></span>"
    nxt = f'<a class="btn ghost" href="{href(page + 1)}">Sonraki →</a>' if page < pages else "<span></span>"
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
            toc = '<nav class="toc" aria-label="İçindekiler"><details><summary class="mono">İçindekiler · ' + str(len(p["toc"])) + ' başlık</summary><ol>' + "".join(f'<li><a href="#{i}">{esc(n)}</a></li>' for i, n in p["toc"]) + "</ol></details></nav>"
        share_url = SITE + p["url"]
        more = ('<section class="more"><div class="wrap"><div class="sec-head"><p class="eyebrow mono"><span>Defterden <b>diğer kayıtlar</b></span></p></div><div class="related-posts">' + "".join(card(q, h="h3") for q in rel) + '</div></div></section>') if rel else ""
        body = f'''<article>
<header class="post-hero"><div class="wrap">
  <ol class="crumbs mono" aria-label="Konum"><li><a href="/">Ana sayfa</a></li><li><a href="/blog/">Blog</a></li><li><a href="/blog/kategori/{p['cat_slug']}/">{esc(p['category'])}</a></li></ol>
  <h1>{esc(p['title'])}</h1>
  <div class="post-meta mono"><span class="au"><img src="/assets/isa.webp" alt="İsa Tosun" width="34" height="34">İsa Tosun</span><time datetime="{p['date']}">{tr_date(p['date'])}</time>{f'<span>Güncellendi: <time datetime="{p["updated"]}">{tr_date(p["updated"])}</time></span>' if p["updated"] != p["date"] else ''}<span>{p['minutes']} dk okuma</span><a href="/blog/kategori/{p['cat_slug']}/" style="color:var(--signal);text-decoration:none">{esc(p['category'])}</a></div>
</div>
<div class="wrap"><div class="post-cover"><img src="kapak.svg" alt="" width="1600" height="900" style="width:100%;height:100%;object-fit:cover"></div></div>
</header>
<div class="wrap">{toc}<div class="prose">{p['html']}</div>
<div class="author"><img src="/assets/isa.webp" alt="İsa Tosun" width="72" height="72" loading="lazy"><div><span class="mono" style="color:var(--signal)">Yazan</span><br><b><a href="/hakkimizda/" rel="author" style="color:inherit">İsa Tosun</a></b><p>Noah Reklam Ajansı'nın kurucusu, görsel iletişim tasarımcısı. Strateji, tasarım ve dijital pazarlamayı tek bir rotada birleştiriyor. <a href="{BEHANCE}" target="_blank" rel="noopener">Behance portfolyosu →</a></p></div></div>
<div class="share"><span class="mono">Paylaş</span><a href="https://wa.me/?text={quote(p['title'] + ' ' + share_url)}" target="_blank" rel="noopener">WhatsApp</a><a href="https://www.linkedin.com/sharing/share-offsite/?url={quote(share_url)}" target="_blank" rel="noopener">LinkedIn</a><a href="https://twitter.com/intent/tweet?url={quote(share_url)}&text={quote(p['title'])}" target="_blank" rel="noopener">X</a><button type="button" data-copy="{share_url}">Linki kopyala</button></div>
</div>
</article>
<section class="post-cta dark"><div class="wrap">
  <p class="eyebrow mono"><span>Seyir defterinden <b>sahaya</b></span></p>
  <h2 class="h2"><span class="serif">Okuduğun şeyi markanda deneyelim mi?</span>Rotayı birlikte çizelim.</h2>
  <div style="display:flex;flex-wrap:wrap;gap:12px"><a class="btn red" href="https://wa.me/{WA}?text={quote((f"Merhaba, {p['place_den']} yazıyorum. Instagram reklamı / sosyal medya yönetimi için bilgi almak istiyorum." if p.get('place') else 'Merhaba, blogdaki “' + p['title'] + '” yazısını okudum. Markam için konuşmak istiyorum.'))}" target="_blank" rel="noopener" data-wa>WhatsApp'tan yaz <span class="arr">→</span></a><a class="btn ghost" href="/reklam-yonetimi/">Reklam yönetimi</a><a class="btn ghost" href="/isler/">İşlerimiz</a></div>
</div></section>
{more}'''''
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
        write(f"blog/{p['slug']}/index.html", layout(title=p.get("seo_title") or f"{p['title']} | Noah Blog", desc=p["description"], path=p["url"], body=body, current="blog", schema=schema, og_type="article", og_image=og_url(p["slug"]), extra_head=head, progress=True))
        og_image(p["slug"], p["title"], p["category"])
        write(f"blog/{p['slug']}/kapak.svg", cover_svg(p["slug"], p["title"]))

    # liste sayfaları (tüm + kategori), sayfalı
    def listing(subset, base, title, h1, lede, current_cat, crumbs, desc):
        pages = max(1, math.ceil(len(subset) / PER_PAGE))
        for n in range(1, pages + 1):
            chunk = subset[(n - 1) * PER_PAGE: n * PER_PAGE]
            first_big = n == 1 and current_cat is None
            cards = "".join(card(p, big=(first_big and i == 0)) for i, p in enumerate(chunk))
            path = base if n == 1 else f"{base}sayfa/{n}/"
            t = title if n == 1 else f"{title} — Sayfa {n}"
            body = f'''<section class="b-hero"><div class="wrap"><div style="display:grid;gap:20px">
<ol class="crumbs mono" aria-label="Konum">{"".join(f'<li><a href="{u}">{esc(nm)}</a></li>' for nm, u in crumbs)}</ol>
<h1 class="h1"><span class="serif">Seyir defteri.</span>{h1}</h1></div>
<p class="lede">{lede}</p></div></section>
{cats_bar(cats, current_cat)}
<div class="wrap"><div class="grid" id="grid">{cards or '<p class="empty">Henüz yazı yok.</p>'}</div><p class="empty mono" id="none" hidden>Bu aramayla eşleşen yazı yok.</p>{pager(base, n, pages)}</div>'''
            schema = [{"@context": "https://schema.org", "@type": "Blog" if current_cat is None else "CollectionPage", **({"@id": SITE + "/blog/#blog"} if current_cat is None and n == 1 else {}), "name": t, "url": SITE + path, "inLanguage": "tr-TR", "description": desc,
                       "publisher": ORG_REF, "isPartOf": {"@id": WEBSITE_ID},
                       **({"blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": SITE + p["url"], "datePublished": p["date"]} for p in chunk]} if current_cat is None else {})},
                      crumbs_ld(crumbs)]
            write(path.lstrip("/") + "index.html", layout(title=t, desc=desc, path=path, body=body, current="blog", schema=schema))
        return pages

    listing(posts, "/blog/", "Blog | Sosyal Medya, Reklam ve Marka Yazıları — Noah Reklam Ajansı", "Gemiden notlar.",
            "Sosyal medya, Meta, Instagram, TikTok ve Google reklamları, marka kimliği ve içerik stratejisi üzerine sahadan öğrendiklerimiz.", None,
            [("Ana sayfa", "/"), ("Blog", "/blog/")],
            "Noah Reklam Ajansı blogu: sosyal medya yönetimi, Meta ve Instagram reklamları, TikTok, Google Ads, marka kimliği ve içerik stratejisi üzerine rehberler.")
    kat_file = ROOT / "icerik/kategoriler.json"
    KAT = json.loads(kat_file.read_text(encoding="utf-8")) if kat_file.exists() else {}
    for cs, (cname, _) in cats.items():
        sub = [p for p in posts if p["cat_slug"] == cs]
        k = KAT.get(cs, {})
        listing(sub, f"/blog/kategori/{cs}/", k.get("title", f"{cname} Yazıları | Noah Blog"), esc(cname) + ".",
                k.get("lede", f"{esc(cname)} üzerine yazdığımız tüm kayıtlar."), cs,
                [("Ana sayfa", "/"), ("Blog", "/blog/"), (cname, f"/blog/kategori/{cs}/")],
                k.get("description", f"Noah Reklam Ajansı blogunda {cname} kategorisindeki yazılar: rehberler, örnekler ve sahadan notlar."))

    # arama verisi, RSS
    write("blog/posts.json", json.dumps([{"u": p["url"], "t": p["title"], "x": p["excerpt"], "c": p["category"], "d": tr_date(p["date"]), "m": p["minutes"], "k": p.get("keywords", "")} for p in posts], ensure_ascii=False))
    items = "".join(f"<item><title>{esc(p['title'])}</title><link>{SITE}{p['url']}</link><guid>{SITE}{p['url']}</guid><pubDate>{dt.datetime.fromisoformat(p['date']).strftime('%a, %d %b %Y 09:00:00 +0300')}</pubDate><category>{esc(p['category'])}</category><description>{esc(p['excerpt'])}</description></item>" for p in posts[:50])
    write("blog/feed.xml", f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Noah Seyir Defteri</title><link>{SITE}/blog/</link><description>Noah Reklam Ajansı blogu</description><language>tr</language>{items}</channel></rss>')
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
        rel_html = ('<section class="sec" style="padding-top:0"><div class="wrap"><div class="sec-head"><div style="display:grid;gap:20px"><p class="eyebrow mono"><span>Seyir <b>defterinden</b></span></p><h2 class="h2"><span class="serif">Okumadan geçme.</span>Reklam üzerine yazılar</h2></div><a class="btn ghost" href="/blog/" style="justify-self:start">Tüm yazılar <span class="arr">→</span></a></div><div class="related-posts">' + "".join(card(p, h="h3") for p in rel) + '</div></div></section>') if rel else ""
        body = body.replace("<!--RELATED-->", rel_html).replace("<!--KUNYE-->", kunye_html()).replace("<!--BASVURU-->", basvuru_html())
        meta["schema"] = meta.get("schema", []) + faq_ld(body) + ([crumbs_ld(meta["breadcrumbs"])] if meta.get("breadcrumbs") else [])
        write(path.lstrip("/") + "index.html", layout(title=meta["title"], desc=meta["description"], path=path, body=body, current=meta.get("current"), schema=meta.get("schema", []), body_class=meta.get("body_class", "")))
        pages.append(meta)
    return pages


# ---------- ana sayfadaki son yazılar ----------
def inject_home(posts, works=()):
    idx = ROOT / "index.html"
    s = idx.read_text(encoding="utf-8")
    latest = posts[:4]
    data = [{"slug": p["slug"], "date": dt.date.fromisoformat(p["date"]).strftime("%d.%m.%Y"), "min": f"{p['minutes']} dk", "tag": p["category"], "t": p["title"], "x": p["excerpt"], **({"feature": True} if i == 0 else {})} for i, p in enumerate(latest)]
    new = "/*POSTS*/const POSTS=" + json.dumps(data, ensure_ascii=False) + ";/*/POSTS*/"
    s2, n = re.subn(r"/\*POSTS\*/.*?/\*/POSTS\*/", lambda _: new, s, flags=re.S)
    if n != 1:
        raise SystemExit("index.html içinde /*POSTS*/ işareti bulunamadı")
    s2 = _fill(prerender_home(s2, posts), "isler", works_block(list(works), 6))
    idx.write_text(s2, encoding="utf-8")


def sitemap(posts, cats, pages, works=()):
    urls = [("/", TODAY, "1.0")] + [(p["path"], p.get("updated", TODAY), "0.2" if p["path"].startswith("/yasal/") else "0.9") for p in pages] + [("/blog/", posts[0]["date"] if posts else TODAY, "0.8")]
    urls += [("/isler/", works[0]["date"] if works else TODAY, "0.9")] + [(w["url"], w["date"], "0.8") for w in works]
    urls += [(f"/blog/kategori/{c}/", TODAY, "0.5") for c in cats]
    urls += [(p["url"], p["updated"], "0.7") for p in posts]
    body = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>" for u, d, pr in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')


# ---------- ana sayfa: JS ile basılan bölümlerin statik kopyası (botlar ve yapay zekâ tarayıcıları JS çalıştırmaz) ----------
def _js_array(src, name):
    import subprocess
    m = re.search(r"const " + name + r"=(\[.*?\]);\n", src, re.S)
    if not m:
        return None
    try:
        r = subprocess.run(["node", "-e", f"process.stdout.write(JSON.stringify({m.group(1)}))"], capture_output=True, text=True, timeout=20)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except Exception:
        return None


def _fill(src, key, html_):
    pat = re.compile(r"<!--S:" + key + r"-->.*?<!--E:" + key + r"-->", re.S)
    if not pat.search(src):
        raise SystemExit(f"index.html içinde <!--S:{key}--> işareti yok")
    return pat.sub(lambda _: f"<!--S:{key}-->{html_}<!--E:{key}-->", src)


def prerender_home(s, posts):
    serv = _js_array(s, "SERVICES")
    if serv:
        parts = []
        for i, x in enumerate(serv):
            lis = "".join(f"<li>{t}</li>" for t in x["t"])
            link = f'<a class="btn" href="{x["link"]}" style="margin-top:16px">Detaylı incele <span class="arr">→</span></a>' if x.get("link") else ""
            parts.append(f'<div class="cargo" data-k="{i}"><button aria-expanded="false" aria-controls="cd{i}" id="cb{i}"><span class="code">{x["c"]}</span><span class="name">{x["n"]}</span><span class="short">{x["s"]}</span><span class="plus" aria-hidden="true">+</span></button><div class="detail" id="cd{i}" role="region" aria-labelledby="cb{i}"><div><div class="din"><span></span><p>{x["d"]}</p><ul>{lis}</ul>{link}</div></div></div></div>')
        s = _fill(s, "manifest", "".join(parts))
    h = "".join(f'<a class="entry" href="{p["url"]}"><div class="meta mono"><span>{esc(p["category"])}</span><span>{tr_date(p["date"])} · {p["minutes"]} dk</span></div><h3>{esc(p["title"])}</h3><p>{esc(p["excerpt"])}</p><span class="read mono">Oku <i></i> →</span></a>' for p in posts[:4])
    s = _fill(s, "log", h)
    return s


# ---------- yapay zekâ arama motorları için özet dosyalar (llms.txt) ----------
def build_llms(posts, cats, pages):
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
        f"- [Ana sayfa]({SITE}/): Hizmetler, yapılan işler, çalışma süreci, sık sorulan sorular, iletişim",
    ]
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


# ---------- işler (portfolyo): icerik/isler/*.md + assets/isler/<slug>/ ----------
WORK_CSS = '<link rel="stylesheet" href="/assets/isler.css?v=1">'


def load_works():
    out = []
    for f in sorted((ROOT / "icerik/isler").glob("*.md")):
        if f.name.startswith("_"):
            continue
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", f.read_text(encoding="utf-8"), re.S)
        if not m:
            raise SystemExit(f"{f.name}: künye (---) eksik")
        w = {a.strip(): b.strip() for a, b in (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)}
        for k in ("title", "date", "category", "excerpt", "cover"):
            if not w.get(k):
                raise SystemExit(f"{f.name}: '{k}' alanı eksik")
        w["slug"] = w.get("slug") or slugify(f.stem)
        w["dir"] = f"/assets/isler/{w['slug']}/"
        w["url"] = f"/isler/{w['slug']}/"
        w["media"] = [x.strip() for x in w.get("media", "").split(",") if x.strip()]
        for x in [w["cover"]] + w["media"]:
            if not (ROOT / w["dir"].lstrip("/") / x).exists():
                raise SystemExit(f"{f.name}: {w['dir']}{x} dosyası yok")
        w["html"] = markdown.markdown(m.group(2).strip(), extensions=["extra", "sane_lists"])
        out.append(w)
    return sorted(out, key=lambda w: (w["date"], w["slug"]), reverse=True)


def img_tag(w, name, alt, extra=""):
    from PIL import Image
    with Image.open(ROOT / w["dir"].lstrip("/") / name) as im:
        a, b = im.size
    return f'<img src="{w["dir"]}{name}" alt="{esc(alt)}" width="{a}" height="{b}" {extra}>'


def work_card(w, h="h3"):
    meta = f'<b>{esc(w["category"])}</b><span>{w["date"][:4]}</span>'
    return f'<a class="work" href="{w["url"]}"><div class="work-cv">{img_tag(w, w["cover"], w["title"], 'loading="lazy"')}</div><div class="work-tx"><div class="work-meta mono">{meta}</div><{h}>{esc(w["title"])}</{h}><p>{esc(w["excerpt"])}</p></div></a>'


def works_block(works, limit=None):
    beh = f'<a class="btn" href="{BEHANCE}" target="_blank" rel="noopener me">Behance\'te gör <span class="arr">→</span></a>'
    if not works:
        return f'<div class="work-empty"><p>İşlerimizin portfolyosu Behance\'te.</p>{beh}</div>'
    tum = '<a class="btn" href="/isler/">Tüm işler <span class="arr">→</span></a>' if limit else ""
    return f'<div class="works">{"".join(work_card(w, "h3" if limit else "h2") for w in works[:limit])}</div><div class="work-btns">{tum}{beh}</div>'


def build_works():
    works = load_works()
    out = ROOT / "isler"
    if out.exists():
        shutil.rmtree(out)
    cta = f'<section class="cta-band dark"><div class="wrap"><p class="eyebrow mono"><span>Sıradaki <b>iş</b></span></p><h2 class="h2"><span class="serif">Seninki de burada dursun.</span>Markan için konuşalım.</h2><div style="display:flex;flex-wrap:wrap;gap:12px"><a class="btn red" href="https://wa.me/{WA}?text={quote("Merhaba, işlerinizi gördüm. Markam için konuşmak istiyorum.")}" target="_blank" rel="noopener" data-wa>WhatsApp\'tan yaz <span class="arr">→</span></a></div></div></section>'
    desc = "Noah Reklam Ajansı portfolyosu: marka kimliği, sosyal medya, reklam, video ve web sitesi işleri."
    body = f'<section class="b-hero"><div class="wrap"><div style="display:grid;gap:20px"><ol class="crumbs mono" aria-label="Konum"><li><a href="/">Ana sayfa</a></li><li>İşler</li></ol><h1 class="h1"><span class="serif">Suya indirdiklerimiz.</span>İşler.</h1></div><p class="lede">Tasarladığımız kimlikler, videolar, kampanyalar ve siteler.</p></div></section><section class="sec"><div class="wrap">{works_block(works)}</div></section>{cta}'
    schema = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "İşler — Noah Reklam Ajansı", "url": SITE + "/isler/", "inLanguage": "tr-TR", "description": desc, "publisher": ORG_REF, "isPartOf": {"@id": WEBSITE_ID}}, crumbs_ld([("Ana sayfa", "/"), ("İşler", "/isler/")])]
    write("isler/index.html", layout(title="İşler | Noah Reklam Ajansı Portfolyo", desc=desc, path="/isler/", body=body, current="isler", schema=schema, extra_head=WORK_CSS))
    for i, w in enumerate(works):
        media = ""
        for x in w["media"]:
            if x.lower().endswith((".mp4", ".webm")):
                media += f'<video src="{w["dir"]}{x}" poster="{w["dir"]}{w["cover"]}" controls playsinline preload="metadata"></video>'
            else:
                media += img_tag(w, x, w["title"], 'loading="lazy"')
        info = "".join(f"<div><dt class=\"mono\">{a}</dt><dd>{esc(b)}</dd></div>" for a, b in (("Müşteri", w.get("client")), ("Yıl", w["date"][:4]), ("Yapılan iş", w.get("services") or w["category"])) if b)
        site = f'<p><a class="btn" href="{esc(w["link"])}" target="_blank" rel="noopener">Yayında gör <span class="arr">→</span></a></p>' if w.get("link") else ""
        nxt = works[(i + 1) % len(works)]
        nx = f'<section class="sec"><div class="wrap"><p class="eyebrow mono"><span>Sıradaki <b>iş</b></span></p><div class="works" style="margin-top:24px">{work_card(nxt, "h2")}</div></div></section>' if nxt is not w else ""
        cover = "" if w["media"] and w["media"][0].lower().endswith((".mp4", ".webm")) else img_tag(w, w["cover"], w["title"], 'fetchpriority="high"')
        body = f'<article><section class="b-hero"><div class="wrap"><div style="display:grid;gap:20px"><ol class="crumbs mono" aria-label="Konum"><li><a href="/">Ana sayfa</a></li><li><a href="/isler/">İşler</a></li></ol><h1 class="h2"><span class="serif">{esc(w["category"])}</span>{esc(w["title"])}</h1></div><p class="lede">{esc(w["excerpt"])}</p></div></section><div class="wrap work-page"><dl class="work-info">{info}</dl><div class="work-media">{cover}{media}</div><div class="prose yasal">{w["html"]}{site}</div></div></article>{nx}{cta}'
        from PIL import Image, ImageOps
        og = ROOT / f"assets/og/is-{w['slug']}.jpg"
        if not og.exists():
            with Image.open(ROOT / w["dir"].lstrip("/") / w["cover"]) as im:
                ImageOps.fit(im.convert("RGB"), (1200, 630)).save(og, quality=86)
        schema = [{"@context": "https://schema.org", "@type": "CreativeWork", "name": w["title"], "description": w["excerpt"], "url": SITE + w["url"], "image": SITE + w["dir"] + w["cover"], "dateCreated": w["date"], "genre": w["category"], "inLanguage": "tr-TR", "creator": ORG_REF}, crumbs_ld([("Ana sayfa", "/"), ("İşler", "/isler/"), (w["title"], w["url"])])]
        write(f"isler/{w['slug']}/index.html", layout(title=f"{w['title']} | Noah İşler", desc=w["excerpt"], path=w["url"], body=body, current="isler", schema=schema, og_image=f"{SITE}/assets/og/is-{w['slug']}.jpg", extra_head=WORK_CSS))
    return works


def build_404():
    body = ('<section class="b-hero"><div class="wrap"><div style="display:grid;gap:20px">'
            '<p class="eyebrow mono"><span>Hata <b>404</b></span></p>'
            '<h1 class="h1"><span class="serif">Rotadan çıktık.</span>Bu sayfa bulunamadı.</h1></div>'
            '<p class="lede">Aradığın sayfa taşınmış ya da hiç var olmamış olabilir. Aşağıdan devam edebilirsin.</p>'
            '<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:24px"><a class="btn red" href="/">Ana sayfa <span class="arr">→</span></a>'
            '<a class="btn ghost" href="/blog/">Blog</a><a class="btn ghost" href="/reklam-yonetimi/">Reklam yönetimi</a><a class="btn ghost" href="/hakkimizda/">Hakkımızda</a></div>'
            '</div></section>')
    write("404.html", layout(title="Sayfa bulunamadı | Noah Reklam Ajansı", desc="Aradığın sayfa bulunamadı.", path="/404.html", body=body, robots="noindex,follow"))


if __name__ == "__main__":
    posts, cats = build_blog()
    pages = build_pages(posts)
    works = build_works()
    inject_home(posts, works)
    sitemap(posts, cats, pages, works)
    build_llms(posts, cats, pages)
    build_404()
    print(f"✓ {len(posts)} yazı, {len(cats)} kategori, {len(pages)} özel sayfa, {len(works)} iş üretildi.")
