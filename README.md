# noahreklam.com

Statik site (GitHub Pages + Cloudflare).

## Yeni blog yazısı
1. `icerik/blog/` içine `yazi-adi.md` ekle. Üst künye:
   ```
   ---
   title: Başlık
   slug: url-adi
   date: 2026-11-09
   category: Reklam Yönetimi
   excerpt: Kartta görünen kısa özet.
   description: Google'da görünecek açıklama (150-160 karakter).
   keywords: anahtar, kelimeler
   ---
   Markdown metin…
   ```
2. `python3 tools/build.py` (gerekirse `pip install markdown`)
3. commit + push. Blog listesi, kategori sayfaları, kapak görseli, RSS, sitemap ve ana sayfadaki son yazılar otomatik güncellenir.

## Özel sayfalar
`icerik/sayfalar/*.html` — ilk satırda `<!--META {...} -->` künyesi. `<details data-faq>` blokları otomatik FAQ şemasına dönüşür.

## SEO / GEO (yapay zekâ arama) altyapısı
`tools/build.py` her çalıştığında otomatik üretir:
- **Yazı başına paylaşım görseli** `assets/og/<slug>.jpg` (1200×630; başlık değişince yenilenir)
- **llms.txt / llms-full.txt** — ChatGPT, Perplexity, Claude, Gemini gibi motorlar için ajans özeti ve tüm yazıların tam metni
- **Ana sayfanın statik metni** — işler, yazılar ve sorular HTML'e basılır (JS çalıştırmayan botlar da görür).
- **JSON-LD varlık grafiği** — Organization (`/#organization`), Person (`/hakkimizda/#isa-tosun`), WebSite, BlogPosting, FAQ, Breadcrumb
- **404.html**, sitemap, RSS
`robots.txt` yapay zekâ botlarına açıkça izin verir. Cloudflare'de "AI botlarını engelle" ayarı kapalı olmalı.

## Yasal metinler (KVKK, çerez, künye)
- Metinler `icerik/sayfalar/yasal-*.html`, yayındaki adresleri `/yasal/...`.
- Ajansın resmî bilgileri `icerik/kunye.json` içinde. Boş alan sitede hiç görünmez.

## Tasarım (Aralık 2026, renkli sürüm)
- Ana sayfa `icerik/anasayfa.html`, FAQ ve ajans şeması `icerik/anasayfa-sema.json`. `index.html` elle değiştirilmez, `tools/build.py` üretir.
- `assets/noah.css` + `noah.js` bütün sayfalarda; `ana.css` + `ana.js` ana sayfada; `sayfa.css` + `sayfa.js` alt sayfalarda.
- Eski (gemi temalı) tasarım git geçmişinde `bb059c0` kaydında durur.

## Yeni iş ekleme
`assets/isler.js` tek kaynaktır, ana sayfa ve `/isler/` buradan beslenir.
1. Filmi Google Drive'a yükle, "bağlantıya sahip herkes görüntüleyebilir" yap. Bağlantıdaki kimliği `d` alanına yaz.
2. Kapağı `assets/ana/d/<i>.webp` (640 px yükseklik), küçük resmi `assets/ana/k/<i>.webp` (150 px), en/boy oranını `ORAN` listesine ekle.
3. Her film için sessiz kısa önizleme `assets/ana/v/<i>.mp4` (396x704, 3-4 sn) ekle. Yeni markaysa `M` ve `DUNYA` listelerine satır aç. Film listesi boş marka sayfada görünmez (Paxito böyle bekliyor).
4. `python3 tools/build.py`, sonra commit + push.
Drive oynatıcısı Google çerezi bırakır; film, ziyaretçi izin vermeden yüklenmez (`noah_film` kaydı). Bu davranış değişirse çerez politikası ve KVKK metni de güncellenmeli.
