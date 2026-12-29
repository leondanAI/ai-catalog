#!/usr/bin/env python3
"""
Generate static news article pages from Supabase for all active languages.
EN  → /news/[slug].html
ES  → /es/news/[slug].html
... etc.

Run: python3 scripts/generate-news-pages.py
Then: python3 scripts/generate-news-snapshot.py
Then: python3 scripts/generate-sitemap.py
"""

import urllib.request, json, os, html as htmlmod, re
from datetime import datetime
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
from nav_i18n import bake as bake_nav, bake_footer
_snapshot = importlib.import_module('generate-news-snapshot')
_lang_pages = importlib.import_module('generate-lang-pages')

SB_URL   = 'https://lbjdwkvkkndvofysyssy.supabase.co'
SB_KEY   = 'sb_publishable_tdDKX99tgBeQxM5OjDK_NQ_yQVavNUG'
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE_URL = 'https://aitoolfit.ai'

ACTIVE_LANGS = ['en', 'es', 'de', 'ru', 'ua', 'he', 'fr', 'pt']
RTL_LANGS    = {'he'}

LANG_LABELS = {
    'en': 'English', 'es': 'Español', 'de': 'Deutsch',
    'ru': 'Русский', 'ua': 'Українська', 'he': 'עברית',
    'fr': 'Français', 'pt': 'Português',
}

# Сколько «похожих статей» ставим на каждую страницу.
# Раньше блок брал [:2] от начала списка категории — все статьи категории
# ссылались на одни и те же две, поэтому среднее число входящих внутренних
# ссылок на новостную страницу было 0.9, а 100% новостей имели ≤1 ссылки.
# Теперь выбор идёт скользящим окном от позиции самой статьи, поэтому
# входящие ссылки распределяются равномерно: ~RELATED_COUNT на каждую.
RELATED_COUNT = 6

RELATED_TITLE = {
    'en': 'Related articles', 'es': 'Artículos relacionados', 'de': 'Ähnliche Artikel',
    'ru': 'Похожие статьи',   'ua': 'Схожі статті',           'he': 'כתבות קשורות',
    'fr': 'Articles liés',    'pt': 'Artigos relacionados',
}

CAT_COLORS = {
    'tools':      '#2dd4a0',
    'models':     '#7c6af7',
    'business':   '#f5a623',
    'research':   '#4aaef5',
    'regulation': '#f56565',
}

TITLE_LIMIT = 60          # Google обрезает примерно здесь
BRAND       = ' — AItoolFit'


def fit_title(title, limit=TITLE_LIMIT, brand=BRAND):
    """Уложить заголовок новости в лимит выдачи, сохранив бренд.

    Заголовки новостей в БД длинные (в среднем 93 символа, максимум 162) —
    с брендом они гарантированно обрезались Google на полуслове.
    Стратегия: сначала пробуем отрезать пояснительную часть после тире или
    двоеточия (обычно это подзаголовок), затем — обрезка по границе слова.
    """
    base = (title or '').strip()
    if len(base) + len(brand) <= limit:
        return base + brand

    # Отрезаем подзаголовок только если «голова» сама по себе достаточно
    # информативна (заполняет хотя бы 75% строки выдачи). Иначе «Claude Opus 5»
    # съело бы 25 символов из 60 — обрезанный полный заголовок полезнее.
    # Порог именно высокий ещё и потому, что короткая «голова» — это обычно
    # непереводимое название продукта («Notion Developer Platform 3.5»), и тогда
    # все 8 языковых версий получают один и тот же английский заголовок.
    min_head = int(limit * 0.75)
    for sep in (' — ', ' – ', ' -- ', ': ', ' - ', ' | '):
        if sep in base:
            head = base.split(sep)[0].strip()
            if min_head <= len(head) + len(brand) <= limit:
                return head + brand

    avail = limit - len(brand) - 1          # место под многоточие
    if avail <= 0:
        return base[:limit]
    words, out = base.split(), ''
    for w in words:
        if len(out) + len(w) + 1 > avail:
            break
        out = (out + ' ' + w).strip()
    if not out:                              # одно очень длинное слово
        out = base[:avail]
    return out + '…' + brand


def sb_get(path):
    req = urllib.request.Request(
        f'{SB_URL}/rest/v1/{path}',
        headers={'apikey': SB_KEY, 'Authorization': f'Bearer {SB_KEY}'}
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

def fetch_news(lang):
    fields = 'id,slug,title,summary,body,date,source,source_url,category,cat_label,cat_color,image_url'
    # Все новости, постранично. Раньше стоял limit=100: на 101-й новости самая
    # старая статья выпадала из выборки и её страница удалялась как «сирота».
    import sbread
    return sbread.get(f'news?lang=eq.{lang}&published=eq.true&order=date.desc,slug.asc&select={fields}')

# Дата — на языке страницы, той же функцией, что в ленте новостей.
format_date = _snapshot.format_date

HOME = {'en': 'Home', 'es': 'Inicio', 'de': 'Startseite', 'ru': 'Главная',
        'ua': 'Головна', 'he': 'ראשי', 'fr': 'Accueil', 'pt': 'Início'}
NEWS = {'en': 'News', 'es': 'Noticias', 'de': 'Neuigkeiten', 'ru': 'Новости',
        'ua': 'Новини', 'he': 'חדשות', 'fr': 'Actualités', 'pt': 'Notícias'}


def localize(html, lang):
    """Меню и подвал на языке страницы: раньше подвал всех новостей был английским."""
    html = bake_footer(bake_nav(html, lang), lang)
    head, sep, foot = html.partition('<footer')
    return head + sep + _lang_pages.translate_footer(foot, lang) if sep else html


# Индексируем только свежие новости. За 3 месяца (авг–ноя 2026) 1 240 страниц
# новостей дали в Google 7 показов, а 1,4 тыс. адресов сайта висели в «обнаружено,
# не проиндексировано»: Google обходит ~36 страниц в день и тратил обход на архив.
# Старые статьи остаются на сайте и в ленте, ссылки с них работают (follow), но
# из индекса и из sitemap.xml уходят (generate-sitemap.py пропускает noindex).
NEWS_INDEX_DAYS = 60


def robots_meta(date_str):
    import datetime
    try:
        age = (datetime.date.today() - datetime.date.fromisoformat(str(date_str)[:10])).days
    except ValueError:
        age = 0
    return 'noindex, follow' if age > NEWS_INDEX_DAYS else 'max-image-preview:large'


def truncate_meta(text, max_len=155):
    text = re.sub(r'<[^>]+>', '', text or '')
    if len(text) <= max_len:
        return text
    return text[:max_len - 1].rsplit(' ', 1)[0] + '…'

def esc(s):
    return htmlmod.escape(str(s or ''), quote=True)

def page_url(lang, slug):
    if lang == 'en':
        return f'{SITE_URL}/news/{slug}.html'
    return f'{SITE_URL}/{lang}/news/{slug}.html'

def nav_prefix(lang):
    return f'/{lang}' if lang != 'en' else ''

def generate_page(article, lang, all_articles_for_lang, all_slugs_by_lang):
    slug      = article['slug']
    title     = article.get('title', '')
    summary   = article.get('summary', '')
    body      = article.get('body') or f'<p>{htmlmod.escape(summary)}</p>'
    # Ссылки на карточки и сравнения пишутся в тексте один раз, как в EN
    # (href="/tools/x.html"); здесь они получают префикс языка страницы.
    body      = re.sub(r'href="/(tools|compare|news|ai-for|best)/', rf'href="{nav_prefix(lang)}/\1/', body)
    date_str  = format_date(article.get('date', ''), lang)
    source    = article.get('source', '')
    # Название источника — ссылка на первоисточник, если он записан.
    _src_url  = article.get('source_url') or ''
    source_html = (f'<a href="{esc(_src_url)}" target="_blank" rel="noopener" style="color:inherit;text-decoration:underline">{esc(source)}</a>'
                   if _src_url.startswith('http') else esc(source))
    category  = article.get('category', 'tools')
    cat_label = article.get('cat_label') or category.title()
    cat_color = article.get('cat_color') or CAT_COLORS.get(category, '#7c6af7')
    image_url = article.get('image_url', '')

    meta_desc = truncate_meta(summary)
    canonical = page_url(lang, slug)
    base      = nav_prefix(lang)
    is_rtl    = lang in RTL_LANGS
    dir_attr  = ' dir="rtl"' if is_rtl else ''
    html_lang = 'uk' if lang == 'ua' else lang  # valid ISO 639-1 code (path /ua/ stays unchanged)

    # hreflang links — only for languages that have this slug
    hreflang_lines = []
    for l in ACTIVE_LANGS:
        if slug in all_slugs_by_lang.get(l, set()):
            hl = 'uk' if l == 'ua' else l  # valid ISO 639-1 code for Ukrainian
            hreflang_lines.append(f'<link rel="alternate" hreflang="{hl}" href="{page_url(l, slug)}">')
    hreflang_lines.append(f'<link rel="alternate" hreflang="x-default" href="{page_url("en", slug)}">')
    hreflang_html = '\n'.join(hreflang_lines)

    # Related articles: скользящее окно, чтобы входящие ссылки легли равномерно.
    # Сначала — своя категория, начиная со следующей за собой позиции (по кругу).
    # Если категория маленькая (research/regulation — 2–3 статьи), добираем из
    # общего списка, тоже со сдвигом от собственной позиции.
    same_cat = [a for a in all_articles_for_lang if a.get('category') == category]
    others   = [a for a in all_articles_for_lang if a.get('category') != category]

    def window(pool, start, count):
        if not pool:
            return []
        return [pool[(start + 1 + i) % len(pool)] for i in range(min(count, len(pool)))]

    try:
        own_i = next(i for i, a in enumerate(same_cat) if a['slug'] == slug)
    except StopIteration:
        own_i = 0
    related = [a for a in window(same_cat, own_i, RELATED_COUNT) if a['slug'] != slug]

    if len(related) < RELATED_COUNT and others:
        global_i = next((i for i, a in enumerate(all_articles_for_lang) if a['slug'] == slug), 0)
        chosen = {a['slug'] for a in related}
        for a in window(others, global_i % len(others), len(others)):
            if len(related) >= RELATED_COUNT:
                break
            if a['slug'] != slug and a['slug'] not in chosen:
                related.append(a)
                chosen.add(a['slug'])
    related_html = ''
    if related:
        cards = ''
        for r in related:
            rc = r.get('cat_color') or CAT_COLORS.get(r.get('category', 'tools'), '#7c6af7')
            rl = r.get('cat_label') or r.get('category', '').title()
            r_url = page_url(lang, r['slug'])
            cards += f'''
      <a class="related-card" href="{r_url}">
        <div class="related-cat" style="color:{rc}">{esc(rl)}</div>
        <div class="related-name">{esc(r.get("title",""))}</div>
        <div class="related-date">{esc(format_date(r.get("date",""), lang))}</div>
      </a>'''
        related_html = f'''
    <hr class="article-divider">
    <div class="related-title">{RELATED_TITLE.get(lang, RELATED_TITLE['en'])}</div>
    <div class="related-grid">{cards}
    </div>'''

    # Обложка. image_url — JPG (его понимают все соцсети); рядом лежит WebP
    # того же имени — для страницы он вдвое легче. Размеры заданы заранее,
    # чтобы при загрузке текст не прыгал.
    image_html = ''
    if image_url:
        webp = re.sub(r'\.(jpe?g|png)$', '.webp', image_url)
        local_webp = os.path.join(os.path.dirname(__file__), '..', webp.replace(SITE_URL + '/', ''))
        webp_tag = f'<source srcset="{esc(webp)}" type="image/webp">' if webp != image_url and os.path.exists(local_webp) else ''
        image_html = (f'\n  <picture>{webp_tag}<img src="{esc(image_url)}" width="1280" height="720" '
                      f'fetchpriority="high" style="width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;'
                      f'border-radius:10px;margin-bottom:1.5rem" alt="{esc(title)}"></picture>')

    title_short = title[:50] + ('…' if len(title) > 50 else '')
    seo_title  = fit_title(title)

    # og:image / twitter:image — без картинки ссылка в соцсетях и мессенджерах
    # разворачивается голым текстом. У большинства новостей своего image_url нет,
    # поэтому запасной вариант — общая картинка сайта.
    og_image = image_url if image_url and image_url.startswith('http') else f'{SITE_URL}/og-image.png'

    schema = json.dumps({
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "headline": title,
        "description": meta_desc,
        "datePublished": article.get('date', ''),
        "inLanguage": html_lang,
        "publisher": {"@type": "Organization", "name": "AItoolFit", "url": SITE_URL},
        "mainEntityOfPage": canonical,
        # Своя обложка ≥1200 px — условие для крупной карточки в Google Discover.
        **({"image": [og_image]} if image_url else {})
    }, ensure_ascii=False)

    return f'''<!DOCTYPE html>
<html lang="{html_lang}"{dir_attr}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(seo_title)}</title>
<meta name="description" content="{esc(meta_desc)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="{robots_meta(article.get('date', ''))}">
{hreflang_html}
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="apple-touch-icon" href="/favicon-192.png">
<meta property="og:type" content="article">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(meta_desc)}">
<meta property="og:site_name" content="AItoolFit">
<meta property="og:image" content="{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(meta_desc)}">
<meta name="twitter:image" content="{og_image}">
<script type="application/ld+json">{schema}</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-WW59K11Y2Z"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-WW59K11Y2Z");</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500&family=Space+Grotesk:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/style.css">
<style>
  .article-wrap{{max-width:720px;margin:0 auto;padding:2rem 1.5rem 4rem}}
  .article-title{{font-family:var(--font-display);font-size:clamp(22px,4vw,34px);font-weight:600;line-height:1.25;margin-bottom:1.25rem}}
  .article-meta{{display:flex;align-items:center;gap:1rem;font-size:13px;color:var(--text3);margin-bottom:2rem;flex-wrap:wrap}}
  .article-meta-dot{{opacity:.4}}
  .article-body{{font-size:15.5px;line-height:1.75;color:var(--text2)}}
  .article-body p{{margin-bottom:1.25rem}}
  .article-body h2{{font-family:var(--font-display);font-size:20px;font-weight:600;color:var(--text);margin:2rem 0 .75rem}}
  .article-body h3{{font-family:var(--font-display);font-size:16px;font-weight:500;color:var(--text);margin:1.5rem 0 .5rem}}
  .article-body strong{{color:var(--text);font-weight:500}}
  .article-body a{{color:var(--accent);text-decoration:underline;text-underline-offset:2px}}
  .article-divider{{border:none;border-top:1px solid var(--border);margin:2.5rem 0}}
  .related-title{{font-family:var(--font-display);font-size:16px;font-weight:600;margin-bottom:1.25rem}}
  .related-grid{{display:grid;grid-template-columns:1fr 1fr;gap:1rem}}
  .related-card{{background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius);padding:1rem;transition:border-color .15s,background .15s;display:block}}
  .related-card:hover{{border-color:var(--border2);background:var(--bg3)}}
  .related-cat{{font-size:11px;font-weight:500;margin-bottom:.5rem}}
  .related-name{{font-family:var(--font-display);font-size:13px;font-weight:500;line-height:1.4;color:var(--text)}}
  .related-date{{font-size:11px;color:var(--text3);margin-top:.5rem}}
  .breadcrumb{{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--text3);margin-bottom:2rem;flex-wrap:wrap}}
  .breadcrumb a{{color:var(--text3);transition:color .15s}}
  .breadcrumb a:hover{{color:var(--text)}}
  .news-tag{{display:inline-flex;align-items:center;font-size:11px;font-weight:500;padding:2px 10px;border-radius:20px}}
  @media(max-width:600px){{.related-grid{{grid-template-columns:1fr}}}}
</style>
</head>
<body>

<header class="site-header">
  <div class="header-inner">
    <a href="{base}/" class="logo"><svg class="logo-mark" width="26" height="26" viewBox="0 0 26 26"><rect width="26" height="26" rx="7" fill="#7c6af7"/><text x="13" y="18" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif" font-weight="700" font-size="14">AI</text></svg>AItoolFit</a>
    <nav class="nav-links">
      <a href="{base}/" class="nav-link" data-i18n="nav.home">Find AI</a>
      <a href="{base}/directory.html" class="nav-link" data-i18n="nav.directory">Best AI Tools</a>
      <a href="{base}/ai-for.html"    class="nav-link" data-i18n="nav.aifor">AI for…</a>
      <a href="{base}/compare.html" class="nav-link" data-i18n="nav.compare">Compare</a>
      <a href="{base}/news.html" class="nav-link active" data-i18n="nav.news">News</a>
    </nav>
    <div class="lang-picker">
      <button class="lang-btn" id="langBtn" onclick="toggleLangMenu()">&#127468;&#127463; EN <span style="opacity:.5;font-size:10px">&#9660;</span></button>
      <div class="lang-menu" id="langMenu"></div>
    </div>
    <button class="btn-hamburger" onclick="toggleMenu()">&#9776;</button>
  </div>
  <nav class="mobile-menu" id="mobileMenu">
    <a href="{base}/" class="nav-link" data-i18n="nav.home">Find AI</a>
    <a href="{base}/directory.html" class="nav-link" data-i18n="nav.directory">Best AI Tools</a>
    <a href="{base}/ai-for.html"    class="nav-link" data-i18n="nav.aifor">AI for…</a>
    <a href="{base}/compare.html" class="nav-link" data-i18n="nav.compare">Compare</a>
    <a href="{base}/news.html" class="nav-link" data-i18n="nav.news">News</a>
  </nav>
</header>

<div class="article-wrap">
  <nav class="breadcrumb">
    <a href="{base}/">{HOME[lang]}</a> <span>&#8250;</span>
    <a href="{base}/news.html">{NEWS[lang]}</a> <span>&#8250;</span>
    <a href="{base}/news.html">{esc(cat_label)}</a> <span>&#8250;</span>
    <span>{esc(title_short)}</span>
  </nav>{image_html}
  <h1 class="article-title">{esc(title)}</h1>
  <div class="article-meta">
    <span class="news-tag" style="background:{cat_color}22;color:{cat_color};border:1px solid {cat_color}44">{esc(cat_label)}</span>
    <span>{esc(date_str)}</span><span class="article-meta-dot">&middot;</span><span>{source_html}</span>
  </div>
  <div class="article-body">
    {body}
  </div>{related_html}
</div>

<footer class="site-footer">
  <div class="footer-inner" style="grid-template-columns:1.4fr 1fr 1fr 1fr;gap:36px">
    <div>
      <div class="logo"><svg class="logo-mark" width="26" height="26" viewBox="0 0 26 26"><rect width="26" height="26" rx="7" fill="#7c6af7"/><text x="13" y="18" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif" font-weight="700" font-size="14">AI</text></svg>AItoolFit</div>
      <p class="footer-desc">Your AI tool finder.<br>Updated daily.</p>
    </div>
    <div>
      <div class="footer-col-title">PRODUCT</div>
      <div class="footer-col-links">
        <a href="{base}/">Find AI</a>
        <a href="{base}/directory.html">Best AI Tools</a>
        <a href="{base}/compare.html">Compare</a>
        <a href="{base}/news.html">News</a>
        <a href="{base}/newsletter.html">Newsletter</a>
      </div>
    </div>
    <div>
      <div class="footer-col-title">NEWS CATEGORIES</div>
      <div class="footer-col-links">
        <a href="{base}/news.html#models">Models</a>
        <a href="{base}/news.html#tools">Tools</a>
        <a href="{base}/news.html#business">Business</a>
        <a href="{base}/news.html#research">Research</a>
        <a href="{base}/news.html#regulation">Regulation</a>
      </div>
    </div>
    <div>
      <div class="footer-col-title">LANGUAGES</div>
      <div class="footer-col-links">
        <a href="/">&#127468;&#127463; English</a>
        <a href="/es/">&#127466;&#127480; Espa&ntilde;ol</a>
        <a href="/de/">&#127465;&#127466; Deutsch</a>
        <a href="/ru/">&#127479;&#127482; &#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;</a>
        <a href="/ua/">&#127482;&#127462; &#1059;&#1082;&#1088;&#1072;&#1111;&#1085;&#1089;&#1100;&#1082;&#1072;</a>
        <a href="/he/">&#127470;&#127473; &#1506;&#1489;&#1512;&#1497;&#1514;</a>
        <a href="/fr/">&#127467;&#127479; Fran&ccedil;ais</a>
        <a href="/pt/">&#127463;&#127479; Portugu&ecirc;s</a>
      </div>
    </div>
  </div>
  <div style="text-align:center;font-size:12px;color:rgba(255,255,255,0.45);padding:16px 1.5rem;margin-top:1.5rem;border-top:1px solid rgba(255,255,255,0.08)">
    Built by humans, curated with AI. No paid placements — recommendations ranked by relevance and community reviews.
  </div>
  <div class="footer-bottom" style="flex-direction:column;gap:6px;align-items:flex-start">
    <div style="display:flex;justify-content:space-between;width:100%;flex-wrap:wrap;gap:8px">
      <div style="display:flex;gap:16px;font-size:12px"><a href="{base}/privacy.html" style="color:var(--text3)">Privacy</a><a href="{base}/terms.html" style="color:var(--text3)">Terms</a><a href="{base}/contact.html" style="color:var(--text3)">Contact</a></div>
      <span style="font-size:12px;color:var(--text3)">&copy; 2026 AItoolFit.ai</span>
    </div>
    <span style="font-size:11px;color:var(--text3);opacity:0.6">Made with &hearts; by Leondan &amp; Claude</span>
  </div>
</footer>

<script>localStorage.setItem("lang","{lang}");</script>
<script src="/js/i18n.js"></script>
<script src="/js/main.js"></script>
</body>
</html>'''

def main():
    print('Fetching news from Supabase for all languages...')

    # Fetch all languages first to build slug sets for hreflang
    all_articles = {}
    for lang in ACTIVE_LANGS:
        articles = fetch_news(lang)
        all_articles[lang] = articles
        print(f'  {lang}: {len(articles)} articles')

    # Build slug sets per language for hreflang
    all_slugs_by_lang = {lang: {a['slug'] for a in arts} for lang, arts in all_articles.items()}

    total = 0
    skipped = 0
    removed = 0          # осиротевшие страницы, удалённые после снятия с публикации

    for lang in ACTIVE_LANGS:
        articles = all_articles[lang]

        # Determine output directory
        if lang == 'en':
            news_dir = os.path.join(ROOT_DIR, 'news')
        else:
            news_dir = os.path.join(ROOT_DIR, lang, 'news')
        os.makedirs(news_dir, exist_ok=True)

        lang_count = 0
        for article in articles:
            slug = article.get('slug', '')
            if not slug:
                skipped += 1
                continue
            if not article.get('body'):
                skipped += 1
                continue

            html = generate_page(article, lang, articles, all_slugs_by_lang)
            path = os.path.join(news_dir, f'{slug}.html')
            with open(path, 'w', encoding='utf-8') as f:
                f.write(localize(html, lang))
            lang_count += 1
            total += 1

        # Удалить страницы, которым больше ничего не соответствует в базе.
        # Генератор только писал файлы и никогда их не убирал, поэтому снятая
        # с публикации новость продолжала лежать на диске, отдаваться по своему
        # URL и попадать в sitemap. Именно так восемь страниц про несуществующую
        # версию Kling пережили снятие с публикации.
        wanted = {f"{a.get('slug','')}.html" for a in articles
                  if a.get('slug') and a.get('body')}
        for fname in os.listdir(news_dir):
            if fname.endswith('.html') and not fname.startswith('_') and fname not in wanted:
                # Переадресацию из generate-redirects.py не трогаем — она не сирота
                with open(os.path.join(news_dir, fname), encoding='utf-8', errors='ignore') as f:
                    if 'http-equiv="refresh"' in f.read(600):
                        continue
                os.remove(os.path.join(news_dir, fname))
                removed += 1
                print(f'    − удалена осиротевшая страница: {lang}/{fname}')

        print(f'  ✓ {lang}: {lang_count} pages → {"news/" if lang == "en" else lang+"/news/"}')

    print(f'\nDone — {total} pages generated, {skipped} skipped (no slug or no body)'
          f'{f", {removed} orphaned removed" if removed else ""}.')
    print('Next: python3 scripts/generate-news-snapshot.py && python3 scripts/generate-sitemap.py')

if __name__ == '__main__':
    main()
