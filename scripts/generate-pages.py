#!/usr/bin/env python3
"""
Generate static HTML tool pages from Supabase tools table.
Run: python3 scripts/generate-pages.py
"""

import urllib.request, json, os, re
import ai_for_links
import prices_links

# Verified starting price (USD/month) for paid tools whose `users` field carries
# no price. Fill with real, checked prices only; a paid tool left out simply
# omits schema `offers` rather than assert a guessed price. Keep in sync with the
# same map in generate-lang-tool-pages.py.
# Needed: beautiful-ai, clearscope, copy-ai, frase, jasper, motion, surferseo,
#         synthesis, tableau-ai, tickeron
PAID_PRICES = {
    # 'beautiful-ai': '12',
}

# Load SEO overrides — unified from all 3 source files
def _load_seo_overrides():
    base = os.path.dirname(__file__)
    overrides = {}
    # seo_all_languages.json: {lang: [{slug, title, meta}]}
    try:
        with open(os.path.join(base, 'seo_all_languages.json'), encoding='utf-8') as f:
            raw = re.sub(r'//[^\n]*', '', f.read())
        for lang, entries in json.loads(raw).items():
            overrides[lang] = {e['slug']: e for e in entries}
    except Exception:
        pass
    # seo_fr_pt.json + seo_missing_tools.json: {lang: [...]}
    for extra in ('seo_fr_pt.json', 'seo_missing_tools.json'):
        try:
            with open(os.path.join(base, extra), encoding='utf-8') as f:
                raw = re.sub(r'//[^\n]*', '', f.read())
            for lang, entries in json.loads(raw).items():
                if lang not in overrides:
                    overrides[lang] = {}
                for e in entries:
                    overrides[lang].setdefault(e['slug'], e)
        except Exception:
            pass
    # seo_titles_meta.json: legacy EN list [{slug, title, meta}]
    try:
        with open(os.path.join(base, 'seo_titles_meta.json'), encoding='utf-8') as f:
            raw = re.sub(r'//[^\n]*', '', f.read())
        en_legacy = {e['slug']: e for e in json.loads(raw)}
        if 'en' not in overrides:
            overrides['en'] = en_legacy
        else:
            # seo_all_languages.json takes priority, fill gaps from legacy
            for slug, item in en_legacy.items():
                overrides['en'].setdefault(slug, item)
    except Exception:
        pass
    return overrides

SEO_OVERRIDES = _load_seo_overrides()

# Compare links: tool slug → (compare_page_slug, other_tool_name)
TOOL_COMPARE = {
    # Chat
    'chatgpt':                  ('chatgpt-vs-claude',               'Claude'),
    'claude':                   ('chatgpt-vs-claude',               'ChatGPT'),
    'gemini':                   ('gemini-vs-chatgpt',               'ChatGPT'),
    'deepseek':                 ('deepseek-vs-chatgpt',             'ChatGPT'),
    'microsoft-copilot':        ('microsoft-copilot-vs-chatgpt',    'ChatGPT'),
    'meta-ai':                  ('meta-ai-vs-chatgpt',              'ChatGPT'),
    'grok':                     ('grok-vs-chatgpt',                 'ChatGPT'),
    'mistral-le-chat':          ('mistral-le-chat-vs-chatgpt',      'ChatGPT'),
    'character-ai':             ('character-ai-vs-chatgpt',         'ChatGPT'),
    # Agents
    'microsoft-copilot-studio': ('copilot-studio-vs-manus',         'Manus'),
    'manus':                    ('copilot-studio-vs-manus',         'Copilot Studio'),
    'n8n':                      ('n8n-vs-copilot-studio',           'Copilot Studio'),
    'make':                     ('make-vs-n8n',                     'n8n'),
    'lindy':                    ('lindy-vs-copilot-studio',         'Copilot Studio'),
    'relevance-ai':             ('relevance-ai-vs-copilot-studio',  'Copilot Studio'),
    'devin':                    ('devin-vs-copilot-studio',         'Copilot Studio'),
    # Code
    'cursor':                   ('cursor-vs-copilot',               'GitHub Copilot'),
    'github-copilot':           ('cursor-vs-copilot',               'Cursor'),
    'windsurf':                 ('windsurf-vs-cursor',              'Cursor'),
    'claude-code':              ('claude-code-vs-github-copilot',   'GitHub Copilot'),
    'replit':                   ('replit-vs-github-copilot',        'GitHub Copilot'),
    'bolt-new':                 ('bolt-new-vs-cursor',              'Cursor'),
    'v0-by-vercel':             ('v0-by-vercel-vs-cursor',          'Cursor'),
    'cline':                    ('cline-vs-github-copilot',         'GitHub Copilot'),
    'aider':                    ('aider-vs-github-copilot',         'GitHub Copilot'),
    # Writing
    'deepl':                    ('deepl-vs-grammarly',              'Grammarly'),
    'grammarly':                ('deepl-vs-grammarly',              'DeepL'),
    'quillbot':                 ('quillbot-vs-grammarly',           'Grammarly'),
    'jasper':                   ('jasper-vs-writesonic',            'Writesonic'),
    'writesonic':               ('writesonic-vs-grammarly',         'Grammarly'),
    'hemingway-editor':         ('hemingway-editor-vs-grammarly',   'Grammarly'),
    # Marketing
    'semrush':                  ('semrush-vs-copy-ai',              'Copy.ai'),
    'copy-ai':                  ('semrush-vs-copy-ai',              'Semrush'),
    'surferseo':                ('surferseo-vs-semrush',            'Semrush'),
    'frase':                    ('frase-vs-semrush',                'Semrush'),
    'clearscope':               ('clearscope-vs-surferseo',         'SurferSEO'),
    # Image
    'midjourney':               ('midjourney-vs-stable-diffusion',  'Stable Diffusion'),
    'stable-diffusion':         ('midjourney-vs-stable-diffusion',  'Midjourney'),
    'flux':                     ('midjourney-vs-flux',              'Midjourney'),
    'ideogram':                 ('ideogram-vs-midjourney',          'Midjourney'),
    'adobe-firefly':            ('adobe-firefly-vs-midjourney',     'Midjourney'),
    'recraft-ai':               ('recraft-ai-vs-midjourney',        'Midjourney'),
    'leonardo-ai':              ('leonardo-ai-vs-midjourney',       'Midjourney'),
    # Video
    'capcut':                   ('capcut-vs-kling-ai',              'Kling AI'),
    'kling-ai':                 ('kling-vs-runway',                 'Runway'),
    'runway':                   ('runway-vs-capcut',                'CapCut'),
    'heygen':                   ('heygen-vs-synthesia',             'Synthesia'),
    'synthesia':                ('heygen-vs-synthesia',             'HeyGen'),
    'pika':                     ('pika-vs-kling-ai',                'Kling AI'),
    'luma-ai':                  ('luma-ai-vs-runway',               'Runway'),
    'google-veo-3':             ('google-veo-3-vs-runway',          'Runway'),
    # Design
    'canva-ai':                 ('canva-ai-vs-figma-ai',            'Figma AI'),
    'figma-ai':                 ('figma-ai-vs-canva-ai',            'Canva AI'),
    'framer-ai':                ('framer-ai-vs-canva-ai',           'Canva AI'),
    'looka':                    ('looka-vs-canva-ai',               'Canva AI'),
    'uizard':                   ('uizard-vs-figma-ai',              'Figma AI'),
    'uxpilot':                  ('uxpilot-vs-figma-ai',             'Figma AI'),
    'relume':                   ('relume-vs-framer-ai',             'Framer AI'),
    'whimsical-ai':             ('whimsical-ai-vs-figma-ai',        'Figma AI'),
    # Voice
    'speechify':                ('speechify-vs-elevenlabs',         'ElevenLabs'),
    'elevenlabs':               ('speechify-vs-elevenlabs',         'Speechify'),
    'murf-ai':                  ('elevenlabs-vs-murf-ai',           'ElevenLabs'),
    'playht':                   ('elevenlabs-vs-playht',            'ElevenLabs'),
    'descript':                 ('descript-vs-adobe-podcast',       'Adobe Podcast'),
    'adobe-podcast':            ('descript-vs-adobe-podcast',       'Descript'),
    'suno':                     ('suno-vs-udio',                    'Udio'),
    'udio':                     ('suno-vs-udio',                    'Suno'),
    # Productivity
    'notion-ai':                ('notion-ai-vs-zapier-ai',          'Zapier AI'),
    'zapier-ai':                ('zapier-ai-vs-make',               'Make'),
    'gamma':                    ('gamma-vs-notion-ai',              'Notion AI'),
    'otter-ai':                 ('otter-ai-vs-fireflies-ai',        'Fireflies.ai'),
    'fireflies-ai':             ('otter-ai-vs-fireflies-ai',        'Otter.ai'),
    'motion':                   ('motion-vs-reclaim-ai',            'Reclaim.ai'),
    'reclaim-ai':               ('motion-vs-reclaim-ai',            'Motion'),
    # Research
    'perplexity':               ('perplexity-vs-notebooklm',        'Gemini Notebook (NotebookLM)'),
    'notebooklm':               ('perplexity-vs-notebooklm',        'Perplexity'),
    'elicit':                   ('elicit-vs-consensus',             'Consensus'),
    'consensus':                ('consensus-vs-perplexity',         'Perplexity'),
    'humata':                   ('notebooklm-vs-humata',            'Gemini Notebook (NotebookLM)'),
    'scite':                    ('scite-vs-semantic-scholar',       'Semantic Scholar'),
    'semantic-scholar':         ('scite-vs-semantic-scholar',       'Scite'),
    # Data
    'looker-studio':            ('looker-studio-vs-tableau-ai',     'Tableau AI'),
    'tableau-ai':               ('looker-studio-vs-tableau-ai',     'Data Studio (Looker Studio)'),
    'julius-ai':                ('julius-ai-vs-looker-studio',      'Data Studio (Looker Studio)'),
    'hex':                      ('hex-vs-looker-studio',            'Data Studio (Looker Studio)'),
    'rows':                     ('rows-vs-hex',                     'Hex'),
    'retool-ai':                ('retool-ai-vs-looker-studio',      'Data Studio (Looker Studio)'),
    # No-Code
    'bubble':                   ('bubble-vs-webflow',               'Webflow'),
    'webflow':                  ('bubble-vs-webflow',               'Bubble'),
    'lovable':                  ('lovable-vs-bubble',               'Bubble'),
    'flutterflow':              ('flutterflow-vs-bubble',           'Bubble'),
    'glide':                    ('glide-vs-bubble',                 'Bubble'),
    'softr':                    ('softr-vs-bubble',                 'Bubble'),
    # Education
    'photomath':                ('photomath-vs-duolingo-max',       'Duolingo Max'),
    'duolingo-max':             ('duolingo-max-vs-khanmigo',        'Khanmigo'),
    'khanmigo':                 ('khanmigo-vs-photomath',           'Photomath'),
    'youlearn':                 ('youlearn-vs-notebooklm',          'Gemini Notebook (NotebookLM)'),
    'synthesis':                ('synthesis-vs-khanmigo',           'Khanmigo'),
    # Presentations
    'beautiful-ai':             ('beautiful-ai-vs-pitch',           'Pitch'),
    'pitch':                    ('gamma-vs-pitch',                  'Gamma'),
    'prezi':                    ('gamma-vs-prezi',                  'Gamma'),
    'slidesgo':                 ('slidesgo-vs-gamma',               'Gamma'),
    # Business & Investment
    'tradingview':              ('tradingview-vs-fiscal-ai',        'Fiscal.ai'),
    'fiscal-ai':              ('fiscal-ai-vs-koyfin',             'Koyfin'),
    'koyfin':                   ('koyfin-vs-tradingview',           'TradingView'),
}
# Ссылка «Сравнить» — из общего списка пар (compare_links.py); словарь выше — только предпочтения
import compare_links as _cl, sbread as _sb
TOOL_COMPARE = _cl.tool_compare_map({r['slug']: r['name'] for r in _sb.get('tools?lang=eq.en&published=eq.true&select=slug,name')}, TOOL_COMPARE)

SB_URL  = 'https://lbjdwkvkkndvofysyssy.supabase.co'
SB_ANON = 'sb_publishable_tdDKX99tgBeQxM5OjDK_NQ_yQVavNUG'
OUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'tools')

# Карточки, снятые с публикации как дубли: старый слаг → актуальный.
# Их URL уже проиндексированы, поэтому страницу не удаляем, а превращаем
# в переход с canonical на выжившую карточку.
REDIRECTS = {
    'recraft': 'recraft-ai',   # одно имя, один сайт, две карточки
    'finchat': 'fiscal-ai',    # старый слаг до ребрендинга FinChat → Fiscal.ai
}


def redirect_page(old, new, lang='en'):
    prefix = '' if lang == 'en' else f'/{lang}'
    target = f'https://aitoolfit.ai{prefix}/tools/{new}.html'
    html_lang = 'uk' if lang == 'ua' else lang
    rtl = ' dir="rtl"' if lang == 'he' else ''
    return (
        f'<!DOCTYPE html>\n<html lang="{html_lang}"{rtl}>\n<head>\n'
        f'<meta charset="utf-8">\n'
        f'<meta name="robots" content="noindex, follow">\n'
        f'<link rel="canonical" href="{target}">\n'
        f'<meta http-equiv="refresh" content="0; url={target}">\n'
        f'<title>Moved — AItoolFit</title>\n</head>\n<body>\n'
        f'<p>This page has moved to <a href="{target}">{target}</a>.</p>\n'
        f'</body>\n</html>\n')

CATEGORY_LABELS = {
    'chat':          'AI Chat & Assistants',
    'agents':        'AI Agents & Automation',
    'code':          'AI for Development',
    'writing':       'Text & Copywriting',
    'marketing':     'Marketing & SEO',
    'image':         'Image Generation',
    'video':         'Video Generation',
    'design':        'Design & UI/UX',
    'voice':         'Voice & Audio',
    'productivity':  'Productivity',
    'research':      'Research',
    'data':          'Data & Analytics',
    'nocode':        'No-Code App Builders',
    'education':     'Education & Learning',
    'presentations': 'Presentations & Slides',
}

CATEGORY_ICONS = {
    'chat': '💬', 'agents': '🤖', 'code': '💻', 'writing': '✍️',
    'marketing': '📈', 'image': '🎨', 'video': '🎬', 'design': '🖌️',
    'voice': '🎙️', 'productivity': '⚡', 'research': '🔬',
    'data': '📊', 'nocode': '🏗️', 'education': '🎓', 'presentations': '🖥️',
}

BADGE_LABELS = {'free': 'Free', 'freemium': 'Freemium', 'paid': 'Paid'}

ACTIVE_NON_EN_LANGS = ['es', 'de', 'ru', 'ua', 'he', 'fr', 'pt']

def fetch_tools():
    req = urllib.request.Request(
        f'{SB_URL}/rest/v1/tools?lang=eq.en&order=name.asc&limit=200&select=*',
        headers={'apikey': SB_ANON, 'Authorization': f'Bearer {SB_ANON}'}
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

def build_meta_desc(name, description, badge, best_for):
    """Build a unique meta description under 155 chars, always ending on a complete sentence."""
    badge_lbl  = {'free': 'Free', 'freemium': 'Freemium', 'paid': 'Paid'}.get(badge, '')
    short_desc = (description or '').split('\n\n')[0].strip()
    suffix = f' {badge_lbl}. Pros, cons & alternatives →'
    prefix = f'{name} 2026 — '
    available = 155 - len(prefix) - len(suffix)
    if len(short_desc) > available:
        # Try to find the last complete sentence that fits
        truncated = short_desc[:available]
        last_period = max(truncated.rfind('. '), truncated.rfind('! '), truncated.rfind('? '))
        if last_period > 30:
            short_desc = short_desc[:last_period + 1]
        else:
            # No sentence boundary — cut at last word, add ellipsis
            short_desc = truncated.rsplit(' ', 1)[0].rstrip('.,;:') + '...'
    return f'{prefix}{short_desc}{suffix}'

def fetch_ratings():
    """Fetch all approved comments and return {slug: {avg, count}}."""
    req = urllib.request.Request(
        f'{SB_URL}/rest/v1/comments?approved=eq.true&select=tool_slug,rating&limit=10000',
        headers={'apikey': SB_ANON, 'Authorization': f'Bearer {SB_ANON}'}
    )
    with urllib.request.urlopen(req) as r:
        rows = json.loads(r.read())
    ratings = {}
    for row in rows:
        slug = row['tool_slug']
        if slug not in ratings:
            ratings[slug] = []
        ratings[slug].append(row['rating'])
    return {
        slug: {
            'avg':   round(sum(vals) / len(vals), 1),
            'count': len(vals)
        }
        for slug, vals in ratings.items()
    }

def esc(s):
    return str(s or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')

def also_consider(tools, current):
    """Pick up to 3 tools from same category, excluding current."""
    same = [t for t in tools if t['category'] == current['category'] and t['slug'] != current['slug']]
    return same[:3]

def build_jsonld(name, desc, url, badge, slug, rating_data, last_updated='', users='', editorial=None):
    schema = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": name,
        "description": desc[:200],
        "applicationCategory": "AIApplication",
        "operatingSystem": "Web",
        "url": url,
        "publisher": {
            "@type": "Organization",
            "name": "aitoolfit",
            "url": "https://aitoolfit.ai"
        }
    }
    # Offer: free tier (0) for free/freemium; a verified price for paid (parsed
    # from the maintained `users` string, else PAID_PRICES). Never assert an
    # empty or guessed price — paid tools without one simply omit offers.
    price = None
    if badge in ('free', 'freemium'):
        price = "0"
    elif badge == 'paid':
        m = re.search(r'\$([0-9]+(?:\.[0-9]{1,2})?)', users or '')
        if m:
            price = m.group(1)
        elif slug in PAID_PRICES:
            price = PAID_PRICES[slug]
    if price is not None:
        schema["offers"] = {"@type": "Offer", "price": price, "priceCurrency": "USD"}
    if rating_data and slug in rating_data:
        r = rating_data[slug]
        schema["aggregateRating"] = {
            "@type": "AggregateRating",
            "ratingValue": str(r['avg']),
            "reviewCount": r['count'],
            "bestRating": "5",
            "worstRating": "1"
        }
    # Editorial review — AItoolFit's own assessment; only when a real score exists.
    try:
        ed = float(editorial) if editorial not in (None, '') else 0.0
    except (TypeError, ValueError):
        ed = 0.0
    if ed > 0:
        schema["review"] = {
            "@type": "Review",
            "author": {"@type": "Organization", "name": "AItoolFit"},
            "reviewRating": {"@type": "Rating", "ratingValue": str(ed), "bestRating": "5", "worstRating": "1"}
        }
    if last_updated:
        schema["dateModified"] = str(last_updated)[:10]
    return json.dumps(schema, ensure_ascii=False)

def render_page(tool, all_tools, rating_data=None):
    slug      = tool['slug']
    name      = tool['name']
    url       = tool['url']
    domain    = tool['domain'] or ''
    category  = tool['category']
    badge     = tool['badge']
    users     = tool['users'] or ''
    best_for  = tool['best_for'] or ''
    desc      = tool.get('description_long') or tool.get('description') or ''
    short_desc = tool.get('description') or ''  # always short version for meta
    last_updated = tool.get('last_updated') or ''
    _seo = SEO_OVERRIDES.get('en', {}).get(slug, {})
    page_title = _seo.get('title') or f'{name} Review 2026 — Pros, Cons & Alternatives | AItoolFit'
    meta_desc  = _seo.get('meta') or build_meta_desc(name, short_desc, badge, best_for)
    pros      = tool.get('pros') or []
    cons      = tool.get('cons') or []
    choose_if = tool.get('choose_if') or []
    faq_items = tool.get('faq') or []

    cat_label = CATEGORY_LABELS.get(category, category.title())
    cat_icon  = CATEGORY_ICONS.get(category, '🤖')
    is_price  = bool(users and (users.startswith('Free') or users.startswith('from $')))
    badge_lbl = users if (badge == 'paid' and is_price) else BADGE_LABELS.get(badge, badge.title())

    pros_html = '\n'.join(f'        <li>{esc(p)}</li>' for p in pros)
    cons_html = '\n'.join(f'        <li>{esc(p)}</li>' for p in cons)

    # Choose if section
    if choose_if:
        ci_items = '\n'.join(
            f'<li style="display:flex;gap:6px;align-items:flex-start;font-size:14px;color:var(--text2);line-height:1.6;margin-bottom:8px">'
            f'<span style="min-width:0;word-break:break-word">{esc(b)}</span></li>'
            for b in choose_if
        )
        choose_if_html = (
            f'<div style="margin-top:2rem">'
            f'<h2 style="font-family:var(--font-display);font-size:20px;font-weight:700;margin-bottom:1rem">Choose {esc(name)} if…</h2>'
            f'<div style="background:var(--bg2);border:1px solid rgba(124,106,247,0.25);border-radius:14px;padding:1.25rem">'
            f'<ul style="list-style:none;padding:0;margin:0">{ci_items}</ul>'
            f'</div></div>'
        )
    else:
        choose_if_html = ''

    # FAQ section
    if faq_items:
        faq_rows = ''
        for item in faq_items:
            faq_rows += (
                f'<div style="background:var(--bg2);padding:1.25rem;border-bottom:1px solid var(--border)" '
                f'itemscope itemprop="mainEntity" itemtype="https://schema.org/Question">'
                f'<div style="font-family:var(--font-display);font-size:15px;font-weight:600;margin-bottom:0.5rem" itemprop="name">{esc(item.get("q",""))}</div>'
                f'<div style="font-size:14px;color:var(--text2);line-height:1.65" itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer">'
                f'<span itemprop="text">{esc(item.get("a",""))}</span></div></div>'
            )
        faq_html = (
            f'<div style="margin-top:2rem">'
            f'<h2 style="font-family:var(--font-display);font-size:20px;font-weight:700;margin-bottom:1rem">Frequently Asked Questions</h2>'
            f'<div style="border:1px solid var(--border);border-radius:14px;overflow:hidden" itemscope itemtype="https://schema.org/FAQPage">'
            f'{faq_rows}</div></div>'
        )
    else:
        faq_html = ''

    also = also_consider(all_tools, tool)
    also_html = ''
    for a in also:
        also_html += f'''    <a class="also-card" href="/tools/{esc(a['slug'])}.html">
      <div class="also-card-name">{esc(a['name'])}</div>
      <div class="also-card-desc">{esc(a['best_for'] or '')}</div>
    </a>\n'''

    users_chip = f'<span class="tool-meta-chip">👥 {esc(users)}</span>' if (users and not is_price) else ''
    best_for_line = f'<div class="tool-best-for"><strong>Best for:</strong> {esc(best_for)}</div>' if best_for else ''

    _cmp = TOOL_COMPARE.get(slug)
    compare_strip = ''
    compare_footer = ''
    if _cmp:
        cmp_slug, cmp_other = _cmp
        compare_strip = (
            f'<a href="/compare/{esc(cmp_slug)}.html" class="compare-strip">'
            f'⚖️ Compare {esc(name)} vs {esc(cmp_other)}'
            f'</a>'
        )
        compare_footer = (
            f'<div>'
            f'<div class="footer-col-title">Compare</div>'
            f'<div class="footer-col-links">'
            f'<a href="/compare/{esc(cmp_slug)}.html">{esc(name)} vs {esc(cmp_other)}</a>'
            f'<a href="/compare.html">All comparisons</a>'
            f'</div>'
            f'</div>'
        )

    hreflang_block = '\n'.join(
        [f'<link rel="alternate" hreflang="x-default" href="https://aitoolfit.ai/tools/{esc(slug)}.html">',
         f'<link rel="alternate" hreflang="en" href="https://aitoolfit.ai/tools/{esc(slug)}.html">'] +
        [f'<link rel="alternate" hreflang="{"uk" if l == "ua" else l}" href="https://aitoolfit.ai/{l}/tools/{esc(slug)}.html">' for l in ACTIVE_NON_EN_LANGS]
    )

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(page_title)}</title>
<meta name="description" content="{esc(meta_desc)}">
<link rel="canonical" href="https://aitoolfit.ai/tools/{esc(slug)}.html">
{hreflang_block}
<meta property="og:title" content="{esc(page_title)}">
<meta property="og:description" content="{esc(meta_desc)}">
<meta property="og:url" content="https://aitoolfit.ai/tools/{esc(slug)}.html">
<meta property="og:image" content="https://aitoolfit.ai/og-image.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="AItoolFit">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(page_title)}">
<meta name="twitter:description" content="{esc(meta_desc)}">
<meta name="twitter:image" content="https://aitoolfit.ai/og-image.png">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-WW59K11Y2Z"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-WW59K11Y2Z");</script>
<script type="application/ld+json">
{build_jsonld(name, desc, url, badge, slug, rating_data, last_updated, users, tool.get('rating'))}
</script>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500&family=Space+Grotesk:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/style.css">
<style>
.tool-page {{ max-width: 800px; margin: 0 auto; padding: 2rem 1.5rem 4rem; }}
.breadcrumb {{ display: flex; align-items: center; gap: 6px; font-size: 13px; color: var(--text3); margin-bottom: 2rem; flex-wrap: wrap; }}
.breadcrumb a {{ color: var(--text3); transition: color 0.15s; }}
.breadcrumb a:hover {{ color: var(--text); }}
.breadcrumb-sep {{ font-size: 11px; }}
.tool-hero {{ display: flex; align-items: flex-start; gap: 20px; margin-bottom: 1.5rem; }}
.tool-hero-avatar {{ width: 72px; height: 72px; border-radius: 18px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; font-family: var(--font-display); font-size: 26px; font-weight: 700; border: 1px solid var(--border); }}
.tool-hero-info {{ flex: 1; }}
.tool-hero-top {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 8px; }}
.tool-hero-name {{ font-family: var(--font-display); font-size: clamp(24px, 4vw, 36px); font-weight: 700; }}
.btn-visit {{ display: inline-flex; align-items: center; gap: 6px; background: var(--accent); color: #fff; border-radius: 10px; padding: 11px 24px; font-family: var(--font-display); font-size: 14px; font-weight: 600; transition: background 0.15s, transform 0.1s; white-space: nowrap; flex-shrink: 0; }}
.btn-visit:hover {{ background: var(--accent2); transform: translateY(-1px); }}
.tool-hero-meta {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
.tool-meta-chip {{ display: inline-flex; align-items: center; gap: 5px; background: var(--bg3); border: 1px solid var(--border); border-radius: 20px; padding: 4px 12px; font-size: 12px; color: var(--text2); }}
.tool-meta-chip.badge-paid {{ background: rgba(239,68,68,0.12); color: #f87171; border-color: rgba(239,68,68,0.25); }}
.tool-meta-chip.badge-free {{ background: rgba(45,212,160,0.12); color: var(--green); border-color: rgba(45,212,160,0.2); }}
.tool-meta-chip.badge-freemium {{ background: rgba(124,106,247,0.12); color: #a89cf7; border-color: rgba(124,106,247,0.2); }}
.tool-action-bar {{ display:flex; align-items:center; justify-content:space-between; background:var(--bg2); border:1px solid var(--border); border-radius:8px; padding:10px 16px; margin-top:16px; margin-bottom:1.5rem; min-height:42px; flex-wrap:wrap; gap:8px; }}
.compare-strip {{ display:inline-flex; align-items:center; gap:5px; font-size:13px; font-weight:600; color:var(--accent); text-decoration:none; white-space:nowrap; }}
.compare-strip:hover {{ text-decoration:underline; }}
.tool-best-for {{ font-size: 14px; color: var(--text); background: rgba(124,106,247,0.08); border-left: 3px solid var(--accent); padding: 10px 14px; border-radius: 6px; margin-top: 14px; line-height: 1.5; }}
.tool-best-for strong {{ color: var(--accent); font-weight: 600; }}
[dir="rtl"] .tool-best-for {{ border-left: none; border-right: 3px solid var(--accent); }}
.tool-desc-block {{ margin-bottom: 2rem; }}
.tool-desc-block h2 {{ font-family: var(--font-display); font-size: 11px; font-weight: 600; margin-bottom: 0.75rem; color: var(--text2); text-transform: uppercase; letter-spacing: 0.05em; }}
.tool-desc {{ font-size: 15px; color: var(--text2); line-height: 1.75; }}
.pros-cons {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 2rem; }}
.pc-box {{ background: var(--bg2); border: 1px solid var(--border); border-radius: 14px; padding: 1.25rem; }}
.pc-box.pros {{ border-color: rgba(45,212,160,0.2); }}
.pc-box.cons {{ border-color: rgba(245,101,101,0.2); }}
.pc-title {{ font-family: var(--font-display); font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 1rem; }}
.pc-box.pros .pc-title {{ color: #2dd4a0; }}
.pc-box.cons .pc-title {{ color: #f56565; }}
.pc-list {{ list-style: none; display: flex; flex-direction: column; gap: 10px; }}
.pc-list li {{ display: flex; align-items: flex-start; gap: 8px; font-size: 13px; color: var(--text2); line-height: 1.5; }}
.pc-list li::before {{ flex-shrink: 0; font-size: 13px; }}
.pc-box.pros .pc-list li::before {{ content: '✅'; }}
.pc-box.cons .pc-list li::before {{ content: '❌'; }}
.section-title-sm {{ font-family: var(--font-display); font-size: 18px; font-weight: 600; margin-bottom: 1rem; }}
.also-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 2.5rem; }}
.also-card {{ background: var(--bg2); border: 1px solid var(--border); border-radius: 12px; padding: 1rem; text-decoration: none; transition: border-color 0.15s; }}
.also-card:hover {{ border-color: var(--border2); }}
.also-card-name {{ font-family: var(--font-display); font-size: 14px; font-weight: 600; color: var(--text); margin-bottom: 4px; }}
.also-card-desc {{ font-size: 12px; color: var(--text3); line-height: 1.4; }}
.comments-section {{ margin-top: 1rem; }}
.comment-form {{ background: var(--bg2); border: 1px solid var(--border); border-radius: 14px; padding: 1.5rem; margin-bottom: 2rem; }}
.comment-form h3 {{ font-family: var(--font-display); font-size: 16px; font-weight: 600; margin-bottom: 1.25rem; }}
.star-picker {{ display: flex; gap: 6px; margin-bottom: 1.25rem; }}
.star-picker span {{ font-size: 28px; cursor: pointer; color: var(--bg3); filter: brightness(2); transition: color 0.1s; }}
.star-picker span.active, .star-picker span:hover {{ color: #f59e0b; }}
.form-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }}
.form-input {{ width: 100%; background: var(--bg3); border: 1px solid var(--border); border-radius: 8px; padding: 10px 14px; color: var(--text); font-family: var(--font); font-size: 14px; outline: none; transition: border-color 0.2s; }}
.form-input:focus {{ border-color: var(--accent); }}
.form-input::placeholder {{ color: var(--text3); }}
textarea.form-input {{ resize: vertical; min-height: 90px; }}
.form-note {{ font-size: 12px; color: var(--text3); margin-bottom: 1rem; }}
.btn-submit {{ background: var(--accent); color: #fff; border: none; border-radius: 8px; padding: 10px 24px; font-family: var(--font-display); font-size: 14px; font-weight: 600; cursor: pointer; transition: background 0.15s; }}
.btn-submit:hover {{ background: var(--accent2); }}
.comment-list {{ display: flex; flex-direction: column; gap: 12px; }}
.comment-card {{ background: var(--bg2); border: 1px solid var(--border); border-radius: 12px; padding: 1.1rem 1.25rem; }}
.comment-header {{ display: flex; align-items: center; gap: 10px; margin-bottom: 8px; flex-wrap: wrap; }}
.comment-author {{ font-weight: 500; font-size: 14px; }}
.comment-stars {{ display: flex; gap: 2px; }}
.comment-date {{ font-size: 12px; color: var(--text3); margin-left: auto; }}
.comment-text {{ font-size: 14px; color: var(--text2); line-height: 1.6; }}
.no-comments {{ font-size: 14px; color: var(--text3); text-align: center; padding: 2rem; }}
@media (max-width: 600px) {{
  .pros-cons {{ grid-template-columns: 1fr; }}
  .also-grid {{ grid-template-columns: 1fr 1fr; }}
  .tool-hero {{ flex-direction: column; gap: 14px; }}
  .form-row {{ grid-template-columns: 1fr; }}
  .tool-hero-top {{ flex-direction: column; }}
}}
</style>
</head>
<body>

<header class="site-header">
  <div class="header-inner">
    <a href="/" class="logo"><svg class="logo-mark" width="26" height="26" viewBox="0 0 26 26"><rect width="26" height="26" rx="7" fill="#7c6af7"/><text x="13" y="18" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif" font-weight="700" font-size="14">AI</text></svg>aitoolfit</a>
    <nav class="nav-links">
      <a href="/"               class="nav-link" data-nav="index.html"      data-i18n="nav.home">Find AI</a>
      <a href="/directory.html"  class="nav-link" data-nav="directory.html"  data-i18n="nav.directory">AI Catalog</a>
      <a href="/ai-for.html"     class="nav-link" data-nav="ai-for.html"  data-i18n="nav.aifor">AI for…</a>
      <a href="/compare.html"    class="nav-link" data-nav="compare.html"    data-i18n="nav.compare">Compare</a>
      <a href="/news.html"       class="nav-link" data-nav="news.html"       data-i18n="nav.news">News</a>
      <a href="/newsletter.html" class="nav-link" data-nav="newsletter.html" data-i18n="nav.newsletter">Newsletter</a>
    </nav>
    <div class="lang-picker">
      <button class="lang-btn" id="langBtn" onclick="toggleLangMenu()">🇬🇧 EN <span style="opacity:.5;font-size:10px" id="langArrow">▾</span></button>
      <div class="lang-menu" id="langMenu"></div>
    </div>
    <button class="btn-hamburger" onclick="toggleMenu()">&#9776;</button>
  </div>
  <nav class="mobile-menu" id="mobileMenu">
    <a href="/"               class="nav-link" data-i18n="nav.home">Find AI</a>
    <a href="/directory.html"  class="nav-link" data-i18n="nav.directory">AI Catalog</a>
    <a href="/ai-for.html"     class="nav-link" data-i18n="nav.aifor">AI for…</a>
    <a href="/compare.html"    class="nav-link" data-i18n="nav.compare">Compare</a>
    <a href="/news.html"       class="nav-link" data-i18n="nav.news">News</a>
    <a href="/newsletter.html" class="nav-link" data-i18n="nav.newsletter">Newsletter</a>
  </nav>
</header>

<div class="tool-page">

  <nav class="breadcrumb">
    <a href="/">Home</a>
    <span class="breadcrumb-sep">›</span>
    <a href="/directory.html">Directory</a>
    <span class="breadcrumb-sep">›</span>
    <a href="/best/{esc(category)}.html">{esc(cat_label)}</a>
    <span class="breadcrumb-sep">›</span>
    <span>{esc(name)}</span>
  </nav>

  <div class="tool-hero">
    <div class="tool-hero-avatar" style="background:#fff;overflow:hidden;padding:6px">
      <img src="https://www.google.com/s2/favicons?domain={esc(domain)}&sz=128" alt="{esc(name)} logo" width="60" height="60" style="width:100%;height:100%;object-fit:contain;border-radius:10px">
    </div>
    <div class="tool-hero-info">
      <div class="tool-hero-top">
        <h1 class="tool-hero-name">{esc(name)}</h1>
        <a class="btn-visit" href="{esc(url)}" target="_blank" rel="noopener">Visit {esc(name)} →</a>
      </div>
      <div class="tool-hero-meta">
        <span class="tool-meta-chip">{cat_icon} {esc(cat_label)}</span>
        <span class="tool-meta-chip{' badge-paid' if badge == 'paid' else (' badge-free' if badge == 'free' else ' badge-freemium')}">{esc(badge_lbl)}</span>
        {users_chip}
      </div>
      {best_for_line}
    </div>
  </div>
  <div class="tool-action-bar">
    <div id="ratingDisplay" style="display:flex;align-items:center;gap:5px;min-height:22px"></div>
    {compare_strip}
  </div>

  <div class="tool-desc-block">
    <h2>About {esc(name)}</h2>
    <div class="tool-desc">{''.join(f'<p style="margin-top:1rem">{esc(p.strip())}</p>' for p in desc.split(chr(10)+chr(10)) if p.strip())}</div>
    {f'<div class="tool-updated" style="margin-top:12px;font-size:13px;color:var(--text3)">Last updated: {esc(str(last_updated)[:10])}</div>' if last_updated else ''}
  </div>

  <div class="pros-cons">
    <div class="pc-box pros">
      <div class="pc-title">Advantages</div>
      <ul class="pc-list">
{pros_html}
      </ul>
    </div>
    <div class="pc-box cons">
      <div class="pc-title">Disadvantages</div>
      <ul class="pc-list">
{cons_html}
      </ul>
    </div>
  </div>

  {prices_links.tool_link('en', slug, name)}{choose_if_html}
  {faq_html}

  {ai_for_links.block('en', slug)}<div class="section-title-sm">Also consider</div>
  <div class="also-grid">
{also_html}  </div>

  <div class="comments-section">
    <div class="section-title-sm">User Reviews</div>
    <div class="comment-form">
      <h3>Leave a Review</h3>
      <div class="star-picker" id="starPicker">
        <span data-v="1">★</span><span data-v="2">★</span><span data-v="3">★</span><span data-v="4">★</span><span data-v="5">★</span>
      </div>
      <input type="hidden" id="ratingVal" value="0">
      <div class="form-row">
        <input class="form-input" type="text" id="authorName" placeholder="Your name" maxlength="60">
        <input class="form-input" type="email" id="authorEmail" placeholder="Email (not published)" maxlength="120">
      </div>
      <textarea class="form-input" id="commentText" placeholder="Share your experience with {esc(name)}…" style="margin-bottom:10px"></textarea>
      <p class="form-note">Reviews are published after moderation. We don&#39;t share your email.</p>
      <button class="btn-submit" onclick="submitComment()">Submit Review</button>
      <div id="formMsg" style="margin-top:10px;font-size:13px;display:none"></div>
    </div>
    <div class="comment-list" id="commentList">
      <div class="no-comments">No reviews yet — be the first to share your experience.</div>
    </div>
  </div>

</div>

<footer class="site-footer">
  <div class="footer-inner">
    <div>
      <div class="logo"><svg class="logo-mark" width="26" height="26" viewBox="0 0 26 26"><rect width="26" height="26" rx="7" fill="#7c6af7"/><text x="13" y="18" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif" font-weight="700" font-size="14">AI</text></svg>aitoolfit</div>
      <p class="footer-desc">Best AI tools catalog in one place. 100+ services, up-to-date news and free browser utilities.</p>
    </div>
    <div>
      <div class="footer-col-title">Navigation</div>
      <div class="footer-col-links">
        <a href="/directory.html">Directory</a>
        <a href="/news.html">News</a>
        <a href="/compare.html">Compare</a>
        <a href="/newsletter.html">Newsletter</a>
      </div>
    </div>
    <div>
      <div class="footer-col-title">Categories</div>
      <div class="footer-col-links">
        <a href="/best/chat.html">AI Chat</a>
        <a href="/best/code.html">Development</a>
        <a href="/best/image.html">Image Gen</a>
        <a href="/best/video.html">Video Gen</a>
        <a href="/best/voice.html">Voice &amp; Audio</a>
        <a href="/directory.html" style="color:var(--accent);margin-top:4px">More categories →</a>
      </div>
    </div>
    {compare_footer}
  </div>
  <div class="footer-bottom">
    <span>Made with ♥ by Leondan & Claude · Updated daily</span>
    <span>© 2026 aitoolfit</span>
  </div>
</footer>

<script src="/js/i18n.js"></script>
<script src="/js/main.js"></script>
<script>
const picker = document.getElementById('starPicker');
const ratingVal = document.getElementById('ratingVal');
picker.querySelectorAll('span').forEach(s => {{
  s.addEventListener('mouseover', () => highlight(+s.dataset.v));
  s.addEventListener('mouseout',  () => highlight(+ratingVal.value));
  s.addEventListener('click',     () => {{ ratingVal.value = s.dataset.v; highlight(+s.dataset.v); }});
}});
function highlight(n) {{
  picker.querySelectorAll('span').forEach(s => s.classList.toggle('active', +s.dataset.v <= n));
}}
const SB_URL  = 'https://lbjdwkvkkndvofysyssy.supabase.co';
const SB_ANON = 'sb_publishable_tdDKX99tgBeQxM5OjDK_NQ_yQVavNUG';
const TOOL_SLUG = '{esc(slug)}';
async function submitComment() {{
  const name   = document.getElementById('authorName').value.trim();
  const email  = document.getElementById('authorEmail').value.trim();
  const text   = document.getElementById('commentText').value.trim();
  const rating = +document.getElementById('ratingVal').value;
  if (!name || !text) {{ showMsg('Please enter your name and review.', '#f56565'); return; }}
  if (rating < 1)     {{ showMsg('Please select a star rating.', '#f56565'); return; }}
  const btn = document.querySelector('.btn-submit');
  btn.disabled = true; btn.textContent = 'Submitting…';
  try {{
    const r = await fetch(`${{SB_URL}}/rest/v1/comments`, {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json', 'apikey': SB_ANON, 'Authorization': `Bearer ${{SB_ANON}}` }},
      body: JSON.stringify({{ tool_slug: TOOL_SLUG, author_name: name, author_email: email || null, content: text, rating, approved: false }})
    }});
    if (!r.ok) throw new Error(await r.text());
    showMsg('Thank you! Your review will appear after moderation.', '#2dd4a0');
    document.getElementById('authorName').value = '';
    document.getElementById('authorEmail').value = '';
    document.getElementById('commentText').value = '';
    ratingVal.value = 0; highlight(0);
  }} catch(e) {{ showMsg('Error: ' + e.message, '#f56565'); }}
  finally {{ btn.disabled = false; btn.textContent = 'Submit Review'; }}
}}
function showMsg(text, color) {{
  const el = document.getElementById('formMsg');
  el.textContent = text; el.style.color = color; el.style.display = 'block';
}}
function renderRating(avg, count) {{
  const full  = Math.round(avg);
  const stars = '<span style="color:#f59e0b;font-size:14px;letter-spacing:1px">' + '★'.repeat(full) + '</span>' +
                '<span style="color:#555;font-size:14px;letter-spacing:1px">'   + '★'.repeat(5-full) + '</span>';
  document.getElementById('ratingDisplay').innerHTML =
    stars +
    '<span style="font-size:13px;font-weight:600;color:#f0f0f0;margin-left:4px">' + avg.toFixed(1) + '</span>' +
    '<span style="font-size:12px;color:var(--text3);margin-left:4px">(' + count + ' review' + (count!==1?'s':'') + ')</span>';
  // Inject aggregateRating into existing JSON-LD schema
  try {{
    const el = document.querySelector('script[type="application/ld+json"]');
    if (el) {{
      const schema = JSON.parse(el.textContent);
      schema.aggregateRating = {{"@type":"AggregateRating","ratingValue":avg.toFixed(1),"reviewCount":count,"bestRating":"5","worstRating":"1"}};
      el.textContent = JSON.stringify(schema);
    }}
  }} catch(_) {{}}
}}
async function loadComments() {{
  try {{
    const r = await fetch(`${{SB_URL}}/rest/v1/comments?tool_slug=eq.${{TOOL_SLUG}}&approved=eq.true&order=created_at.desc`, {{
      headers: {{ 'apikey': SB_ANON, 'Authorization': `Bearer ${{SB_ANON}}` }}
    }});
    const rows = await r.json();
    if (rows.length) {{
      const avg = rows.reduce((s,c) => s + c.rating, 0) / rows.length;
      renderRating(avg, rows.length);
      const list = document.getElementById('commentList');
      list.innerHTML = rows.map(c => `
        <div class="comment-card">
          <div class="comment-header">
            <span class="comment-author">${{esc(c.author_name)}}</span>
            <span class="comment-stars">${{'★'.repeat(c.rating)}}${{('☆').repeat(5-c.rating)}}</span>
            <span class="comment-date">${{new Date(c.created_at).toLocaleDateString('en-GB',{{year:'numeric',month:'short',day:'numeric'}})}}</span>
          </div>
          <div class="comment-text">${{esc(c.content)}}</div>
        </div>`).join('');
    }}
  }} catch(_) {{}}
}}
function esc(s){{ return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }}
loadComments();
</script>
</body>
</html>'''

def main():
    print('Fetching tools from Supabase…')
    tools = fetch_tools()
    print(f'Got {len(tools)} tools')

    print('Fetching ratings from Supabase…')
    ratings = fetch_ratings()
    print(f'Got ratings for {len(ratings)} tools')

    os.makedirs(OUT_DIR, exist_ok=True)
    generated = []

    for tool in tools:
        slug = tool['slug']
        html = render_page(tool, tools, ratings)
        path = os.path.join(OUT_DIR, f'{slug}.html')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        generated.append(slug)
        print(f'  ✓ tools/{slug}.html')

    # Слаги, снятые с публикации как дубли. Их адреса уже в индексе, поэтому
    # вместо 404 оставляем страницу с canonical и переходом на актуальную.
    for old, new in REDIRECTS.items():
        if new not in generated:
            continue
        with open(os.path.join(OUT_DIR, f'{old}.html'), 'w', encoding='utf-8') as f:
            f.write(redirect_page(old, new))
        print(f'  → tools/{old}.html — редирект на {new}')

    # Страницы инструментов, снятых с публикации, раньше оставались на диске
    # и в sitemap: генератор только писал файлы и никогда их не убирал.
    # То же самое уже ловили в новостях — см. generate-news-pages.py.
    wanted = {f'{s}.html' for s in generated} | {f'{o}.html' for o in REDIRECTS}
    # Страницы снятых инструментов («чем заменить») — полноценные страницы из
    # generate-retired-pages.py, по содержимому их не отличить; список — его же.
    with open(os.path.join(os.path.dirname(__file__), 'retired_tools.json'), encoding='utf-8') as f:
        wanted |= {f'{r[0]}.html' for r in json.load(f)}
    removed = 0
    for fname in os.listdir(OUT_DIR):
        if fname.endswith('.html') and not fname.startswith('_') and fname not in wanted:
            # Переадресацию из generate-redirects.py не трогаем — она не сирота
            with open(os.path.join(OUT_DIR, fname), encoding='utf-8', errors='ignore') as f:
                if 'http-equiv="refresh"' in f.read(600):
                    continue
            os.remove(os.path.join(OUT_DIR, fname))
            removed += 1
            print(f'  − удалена осиротевшая страница: tools/{fname}')

    print(f'\nDone — {len(generated)} pages generated, {removed} orphaned removed.')

if __name__ == '__main__':
    main()
