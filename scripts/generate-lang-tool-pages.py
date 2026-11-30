#!/usr/bin/env python3
"""
Generate translated tool detail pages for all languages.
Reads from tool_translations table (slug + lang rows).

Usage:
  python3 scripts/generate-lang-tool-pages.py           # all languages
  python3 scripts/generate-lang-tool-pages.py ru        # one language
  python3 scripts/generate-lang-tool-pages.py ru es fr  # multiple
"""

import urllib.request, json, os, sys, re
import ai_for_links
import prices_links

# Карточки, снятые с публикации как дубли: старый слаг → актуальный.
# Список продублирован в generate-pages.py — при правке менять оба файла.
REDIRECTS = {
    'recraft': 'recraft-ai',   # одно имя, один сайт, две карточки
    'finchat': 'fiscal-ai',    # старый слаг до ребрендинга FinChat → Fiscal.ai
}


def redirect_page(old, new, lang='en'):
    """Страница-переход: адрес уже в индексе, поэтому не 404, а canonical."""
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

SB_URL  = 'https://lbjdwkvkkndvofysyssy.supabase.co'
SB_ANON = 'sb_publishable_tdDKX99tgBeQxM5OjDK_NQ_yQVavNUG'

# Localized title templates per language
TITLE_TEMPLATES = {
    'ru': lambda n: f'{n} 2026 — Обзор, плюсы и минусы, цены | AItoolFit',
    'es': lambda n: f'{n} 2026 — Ventajas, Desventajas y Precios | AItoolFit',
    'de': lambda n: f'{n} 2026 — Vor- und Nachteile, Preise | AItoolFit',
    'ua': lambda n: f'{n} 2026 — Огляд, плюси та мінуси, ціни | AItoolFit',
    'he': lambda n: f'{n} 2026 — יתרונות, חסרונות ומחירים | AItoolFit',
    'fr': lambda n: f'{n} 2026 — Avantages, Inconvénients et Prix | AItoolFit',
    'pt': lambda n: f'{n} 2026 — Vantagens, Desvantagens e Preços | AItoolFit',
}

def _load_seo_overrides():
    base = os.path.dirname(__file__)
    overrides = {}
    for fname in ('seo_all_languages.json', 'seo_fr_pt.json', 'seo_missing_tools.json'):
        try:
            with open(os.path.join(base, fname), encoding='utf-8') as f:
                raw = re.sub(r'//[^\n]*', '', f.read())
            for lang, entries in json.loads(raw).items():
                if lang not in overrides:
                    overrides[lang] = {}
                for e in entries:
                    # First file wins — higher quality hand-crafted content takes priority
                    overrides[lang].setdefault(e['slug'], e)
        except Exception:
            pass
    return overrides

SEO_OVERRIDES = _load_seo_overrides()


_CMP_NAMES = None
def _tool_compare_map(preferred):
    """Ссылка «Сравнить» — из общего списка пар (compare_links.py), ручной словарь — только предпочтения."""
    global _CMP_NAMES
    import compare_links, sbread
    if _CMP_NAMES is None:
        _CMP_NAMES = {r['slug']: r['name'] for r in sbread.get('tools?lang=eq.en&published=eq.true&select=slug,name')}
    return compare_links.tool_compare_map(_CMP_NAMES, preferred)

# Название в местной письменности (scripts/local_names.json): люди ищут «семраш»,
# «סמראש», «прези», а у нас было только латиницей — Search Console 2026-10-25
# показал такие запросы без единого совпадения. Добавляем один раз: в <title>,
# если влезает, иначе в начало описания.
try:
    with open(os.path.join(os.path.dirname(__file__), 'local_names.json'), encoding='utf-8') as _f:
        LOCAL_NAMES = json.load(_f)
except Exception:
    LOCAL_NAMES = {}


def add_local_name(lang, slug, name, title, meta):
    local = (LOCAL_NAMES.get(slug) or {}).get(lang)
    if not local or local.lower() in (title + meta).lower():
        return title, meta
    if title.startswith(name) and len(title) + len(local) + 3 <= 70:
        return title.replace(name, f'{name} ({local})', 1), meta
    # Длину проверяем у готовой строки: префикс «Имя (местное):» раньше не
    # учитывался, и описание Magnific (formerly Freepik) выходило за 180 символов.
    new = (f'{name} ({local}){meta[len(name):]}' if meta.startswith(name)
           else f'{name} ({local}): {meta}')
    return (title, new) if len(new) <= 160 else (title, meta)
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CATEGORY_ORDER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'category_order.json'), encoding='utf-8'))
BASE_URL = 'https://aitoolfit.ai'

LANG_FLAGS = {
    'ru': '🇷🇺', 'es': '🇪🇸', 'fr': '🇫🇷', 'pt': '🇧🇷',
    'de': '🇩🇪', 'ua': '🇺🇦', 'he': '🇮🇱',
}
LANG_LABELS = {
    'ua': 'UA',
}

LANGUAGES = {
    'ru': {
        'nav': {'home':'Главная','dir':'Каталог','aifor':'ИИ для…','news':'Новости','tools':'Инструменты','compare':'Сравнение','nl':'Рассылка'},
        'ui':  {'about':'О сервисе','pros':'Преимущества','cons':'Недостатки','also':'Также рассмотрите',
                'reviews':'Отзывы пользователей','leave':'Оставить отзыв','name_ph':'Ваше имя',
                'email_ph':'Email (не публикуется)','text_ph':'Расскажите о вашем опыте с',
                'note':'Отзывы публикуются после модерации. Email не передаётся третьим лицам.',
                'submit':'Отправить отзыв','no_reviews':'Пока нет отзывов — будьте первым!',
                'visit':'Перейти на','footer_desc':'Лучший каталог ИИ-инструментов. 100+ сервисов, актуальные новости и бесплатные утилиты.',
                'footer_nav':'Навигация','footer_cats':'Категории','made':'Сделано с ♥ Leondan & Claude · Обновляется ежедневно',
                'err_name':'Пожалуйста, введите имя и текст отзыва.','err_rating':'Пожалуйста, выберите оценку.',
                'best_for':'Подходит для','submitting':'Отправка…','thanks':'Спасибо! Ваш отзыв появится после модерации.','err':'Ошибка: '},
        'cats': {'chat':'ИИ-чат','code':'Разработка','image':'Генерация изображений','video':'Генерация видео','voice':'Голос и аудио'},
        'date_locale': 'ru-RU',
    },
    'es': {
        'nav': {'home':'Inicio','dir':'Directorio','aifor':'IA para…','news':'Noticias','tools':'Herramientas','compare':'Comparar','nl':'Boletín'},
        'ui':  {'about':'Acerca de','pros':'Ventajas','cons':'Desventajas','also':'También considera',
                'reviews':'Reseñas de usuarios','leave':'Dejar una reseña','name_ph':'Tu nombre',
                'email_ph':'Email (no publicado)','text_ph':'Comparte tu experiencia con',
                'note':'Las reseñas se publican tras moderación. No compartimos tu email.',
                'submit':'Enviar reseña','no_reviews':'Sin reseñas aún — ¡sé el primero!',
                'visit':'Visitar','footer_desc':'El mejor catálogo de herramientas IA. 100+ servicios, noticias y utilidades gratuitas.',
                'footer_nav':'Navegación','footer_cats':'Categorías','made':'Hecho con ♥ por Leondan & Claude · Actualizado diariamente',
                'err_name':'Por favor ingresa tu nombre y reseña.','err_rating':'Por favor selecciona una calificación.',
                'best_for':'Ideal para','submitting':'Enviando…','thanks':'¡Gracias! Tu reseña aparecerá tras la moderación.','err':'Error: '},
        'cats': {'chat':'IA Chat','code':'Desarrollo','image':'Generación de imágenes','video':'Generación de vídeo','voice':'Voz y audio'},
        'date_locale': 'es-ES',
    },
    'de': {
        'nav': {'home':'Startseite','dir':'Verzeichnis','aifor':'KI für…','news':'Neuigkeiten','tools':'Werkzeuge','compare':'Vergleichen','nl':'Newsletter'},
        'ui':  {'about':'Über','pros':'Vorteile','cons':'Nachteile','also':'Auch erwägen',
                'reviews':'Nutzerbewertungen','leave':'Bewertung abgeben','name_ph':'Ihr Name',
                'email_ph':'E-Mail (nicht veröffentlicht)','text_ph':'Teilen Sie Ihre Erfahrung mit',
                'note':'Bewertungen werden nach Moderation veröffentlicht. Wir teilen Ihre E-Mail nicht.',
                'submit':'Bewertung senden','no_reviews':'Noch keine Bewertungen — seien Sie der Erste!',
                'visit':'Besuchen','footer_desc':'Das beste KI-Tool-Verzeichnis. 100+ Dienste, Nachrichten und kostenlose Hilfsprogramme.',
                'footer_nav':'Navigation','footer_cats':'Kategorien','made':'Mit ♥ von Leondan & Claude · Täglich aktualisiert',
                'err_name':'Bitte geben Sie Ihren Namen und Ihre Bewertung ein.','err_rating':'Bitte wählen Sie eine Bewertung.',
                'best_for':'Ideal für','submitting':'Wird gesendet…','thanks':'Danke! Ihre Bewertung erscheint nach der Moderation.','err':'Fehler: '},
        'cats': {'chat':'KI-Chat','code':'Entwicklung','image':'Bildgenerierung','video':'Videogenerierung','voice':'Stimme & Audio'},
        'date_locale': 'de-DE',
    },
    'ua': {
        'nav': {'home':'Головна','dir':'Каталог','aifor':'ШІ для…','news':'Новини','tools':'Інструменти','compare':'Порівняння','nl':'Розсилка'},
        'ui':  {'about':'Про сервіс','pros':'Переваги','cons':'Недоліки','also':'Також розгляньте',
                'reviews':'Відгуки користувачів','leave':'Залишити відгук','name_ph':'Ваше ім\'я',
                'email_ph':'Email (не публікується)','text_ph':'Розкажіть про ваш досвід з',
                'note':'Відгуки публікуються після модерації. Email не передається третім особам.',
                'submit':'Надіслати відгук','no_reviews':'Поки немає відгуків — будьте першим!',
                'visit':'Перейти на','footer_desc':'Найкращий каталог ШІ-інструментів. 100+ сервісів, новини та безкоштовні утиліти.',
                'footer_nav':'Навігація','footer_cats':'Категорії','made':'Зроблено з ♥ Leondan & Claude · Оновлюється щодня',
                'err_name':'Будь ласка, введіть ім\'я та текст відгуку.','err_rating':'Будь ласка, оберіть оцінку.',
                'best_for':'Підходить для','submitting':'Надсилання…','thanks':'Дякуємо! Ваш відгук з\'явиться після модерації.','err':'Помилка: '},
        'cats': {'chat':'ШІ-чат','code':'Розробка','image':'Генерація зображень','video':'Генерація відео','voice':'Голос і аудіо'},
        'date_locale': 'uk-UA',
    },
    'he': {
        'nav': {'home':'דף הבית','dir':'ספריה','aifor':'AI ל…','news':'חדשות','tools':'כלים','compare':'השוואה','nl':'ניוזלטר'},
        'ui':  {'about':'אודות','pros':'יתרונות','cons':'חסרונות','also':'שקול גם',
                'reviews':'ביקורות משתמשים','leave':'השאר ביקורת','name_ph':'שמך',
                'email_ph':'אימייל (לא מפורסם)','text_ph':'שתף את החוויה שלך עם',
                'note':'ביקורות מתפרסמות לאחר אישור. לא נשתף את האימייל שלך.',
                'submit':'שלח ביקורת','no_reviews':'אין ביקורות עדיין — היה הראשון!',
                'visit':'בקר ב','footer_desc':'קטלוג כלי הבינה המלאכותית הטוב ביותר. 100+ שירותים, חדשות וכלי עזר חינמיים.',
                'footer_nav':'ניווט','footer_cats':'קטגוריות','made':'נעשה עם ♥ ו-Claude · מתעדכן באופן קבוע',
                'err_name':'נא הכנס שם וביקורת.','err_rating':'נא בחר דירוג.',
                'best_for':'הכי מתאים ל','submitting':'שולח…','thanks':'תודה! הביקורת שלך תופיע לאחר אישור.','err':'שגיאה: '},
        'cats': {'chat':'צ\'אט AI','code':'פיתוח','image':'יצירת תמונות','video':'יצירת וידאו','voice':'קול ואודיו'},
        'date_locale': 'he-IL',
    },
    'fr': {
        'nav': {'home':'Accueil','dir':'Répertoire','aifor':'IA pour…','news':'Actualités','tools':'Outils','compare':'Comparer','nl':'Newsletter'},
        'ui':  {'about':'À propos','pros':'Avantages','cons':'Inconvénients','also':'Considérez aussi',
                'reviews':'Avis des utilisateurs','leave':'Laisser un avis','name_ph':'Votre nom',
                'email_ph':'Email (non publié)','text_ph':'Partagez votre expérience avec',
                'note':'Les avis sont publiés après modération. Nous ne partageons pas votre email.',
                'submit':'Envoyer l\'avis','no_reviews':'Pas encore d\'avis — soyez le premier !',
                'visit':'Visiter','footer_desc':'Le meilleur répertoire d\'outils IA. 100+ services, actualités et utilitaires gratuits.',
                'footer_nav':'Navigation','footer_cats':'Catégories','made':'Fait avec ♥ par Leondan & Claude · Mis à jour quotidiennement',
                'err_name':'Veuillez entrer votre nom et avis.','err_rating':'Veuillez sélectionner une note.',
                'best_for':'Idéal pour','submitting':'Envoi…','thanks':'Merci ! Votre avis apparaîtra après modération.','err':'Erreur : '},
        'cats': {'chat':'IA Chat','code':'Développement','image':'Génération d\'images','video':'Génération de vidéo','voice':'Voix et audio'},
        'date_locale': 'fr-FR',
    },
    'pt': {
        'nav': {'home':'Início','dir':'Diretório','aifor':'IA para…','news':'Notícias','tools':'Ferramentas','compare':'Comparar','nl':'Newsletter'},
        'ui':  {'about':'Sobre','pros':'Vantagens','cons':'Desvantagens','also':'Considere também',
                'reviews':'Avaliações dos usuários','leave':'Deixar avaliação','name_ph':'Seu nome',
                'email_ph':'Email (não publicado)','text_ph':'Compartilhe sua experiência com',
                'note':'As avaliações são publicadas após moderação. Não compartilhamos seu email.',
                'submit':'Enviar avaliação','no_reviews':'Sem avaliações ainda — seja o primeiro!',
                'visit':'Visitar','footer_desc':'O melhor diretório de ferramentas de IA. 100+ serviços, notícias e utilitários gratuitos.',
                'footer_nav':'Navegação','footer_cats':'Categorias','made':'Feito com ♥ por Leondan & Claude · Atualizado diariamente',
                'err_name':'Por favor insira seu nome e avaliação.','err_rating':'Por favor selecione uma nota.',
                'best_for':'Ideal para','submitting':'Enviando…','thanks':'Obrigado! Sua avaliação aparecerá após moderação.','err':'Erro: '},
        'cats': {'chat':'IA Chat','code':'Desenvolvimento','image':'Geração de imagens','video':'Geração de vídeo','voice':'Voz e áudio'},
        'date_locale': 'pt-BR',
    },
}

CATEGORY_LABELS = {
    'ru': {'chat':'ИИ-чат и ассистенты','agents':'ИИ-агенты и автоматизация','code':'ИИ для разработки','writing':'Текст и копирайтинг','marketing':'Маркетинг и SEO','image':'Генерация изображений','video':'Генерация видео','design':'Дизайн и UI/UX','voice':'Голос и аудио','productivity':'Продуктивность','research':'Исследования','data':'Данные и аналитика','nocode':'Конструкторы без кода','education':'Образование','presentations':'Презентации'},
    'es': {'chat':'IA Chat y Asistentes','agents':'Agentes IA','code':'IA para Desarrollo','writing':'Texto y Copywriting','marketing':'Marketing y SEO','image':'Generación de Imágenes','video':'Generación de Vídeo','design':'Diseño y UI/UX','voice':'Voz y Audio','productivity':'Productividad','research':'Investigación','data':'Datos y Analítica','nocode':'Sin Código','education':'Educación','presentations':'Presentaciones'},
    'de': {'chat':'KI-Chat','agents':'KI-Agenten','code':'KI Entwicklung','writing':'Text & Copywriting','marketing':'Marketing & SEO','image':'Bildgenerierung','video':'Videogenerierung','design':'Design & UI/UX','voice':'Stimme & Audio','productivity':'Produktivität','research':'Forschung','data':'Daten','nocode':'No-Code','education':'Bildung','presentations':'Präsentationen'},
    'ua': {'chat':'ШІ-чат','agents':'ШІ-агенти','code':'ШІ для розробки','writing':'Текст та копірайтинг','marketing':'Маркетинг та SEO','image':'Генерація зображень','video':'Генерація відео','design':'Дизайн та UI/UX','voice':'Голос та аудіо','productivity':'Продуктивність','research':'Дослідження','data':'Дані','nocode':'Без коду','education':'Освіта','presentations':'Презентації'},
    'he': {'chat':'צ\'אט AI','agents':'סוכני AI','code':'AI לפיתוח','writing':'כתיבה','marketing':'שיווק וSEO','image':'יצירת תמונות','video':'יצירת וידאו','design':'עיצוב','voice':'קול ואודיו','productivity':'פרודוקטיביות','research':'מחקר','data':'נתונים','nocode':'ללא קוד','education':'חינוך','presentations':'מצגות'},
    'fr': {'chat':'IA Chat et Assistants','agents':'Agents IA','code':'IA pour le Développement','writing':'Texte et Copywriting','marketing':'Marketing et SEO','image':'Génération d\'images','video':'Génération de vidéo','design':'Design et UI/UX','voice':'Voix et Audio','productivity':'Productivité','research':'Recherche','data':'Données et Analytique','nocode':'Sans Code','education':'Éducation','presentations':'Présentations'},
    'pt': {'chat':'IA Chat e Assistentes','agents':'Agentes de IA','code':'IA para Desenvolvimento','writing':'Texto e Copywriting','marketing':'Marketing e SEO','image':'Geração de imagens','video':'Geração de vídeo','design':'Design e UI/UX','voice':'Voz e Áudio','productivity':'Produtividade','research':'Pesquisa','data':'Dados e Análise','nocode':'Sem Código','education':'Educação','presentations':'Apresentações'},
}

BADGE_LABELS = {
    'ru': {'free':'Бесплатно','freemium':'Freemium','paid':'Платно'},
    'es': {'free':'Gratis','freemium':'Freemium','paid':'De pago'},
    'de': {'free':'Kostenlos','freemium':'Freemium','paid':'Kostenpflichtig'},
    'ua': {'free':'Безкоштовно','freemium':'Freemium','paid':'Платно'},
    'he': {'free':'חינמי','freemium':'Freemium','paid':'בתשלום'},
}

CATEGORY_ICONS = {
    'chat':'💬','agents':'🤖','code':'💻','writing':'✍️','marketing':'📈',
    'image':'🎨','video':'🎬','design':'🖌️','voice':'🎙️','productivity':'⚡',
    'research':'🔬','data':'📊','nocode':'🏗️','education':'🎓','presentations':'🖥️',
}

RTL_LANGS = {'he'}

ACTIVE_NON_EN_LANGS = ['es', 'de', 'ru', 'ua', 'he', 'fr', 'pt']

# Verified starting price (USD/month) for paid tools whose `users` field carries
# no price. Fill with real, checked prices only — a paid tool left out of this map
# simply omits schema `offers` rather than assert a guessed price.
# Needed: beautiful-ai, clearscope, copy-ai, frase, jasper, motion, surferseo,
#         synthesis, tableau-ai, tickeron
PAID_PRICES = {
    # 'beautiful-ai': '12',
}

def sb_get(path):
    req = urllib.request.Request(
        f'{SB_URL}/rest/v1/{path}',
        headers={'apikey': SB_ANON, 'Authorization': f'Bearer {SB_ANON}'}
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

def fetch_tools():
    return sb_get('tools?lang=eq.en&order=name.asc&limit=200&select=slug,name,url,domain,category,badge,users,best_for,description,description_long,pros,cons,choose_if,faq,last_updated,rating')

def fetch_translations(lang):
    rows = sb_get(f'tools?lang=eq.{lang}&select=slug,best_for,description,description_long,pros,cons,choose_if,faq&limit=500')
    return {r['slug']: r for r in rows}

def fetch_ratings():
    rows = sb_get('comments?approved=eq.true&select=tool_slug,rating&limit=10000')
    ratings = {}
    for row in rows:
        ratings.setdefault(row['tool_slug'], []).append(row['rating'])
    return {s: {'avg': round(sum(v)/len(v), 1), 'count': len(v)} for s, v in ratings.items()}

def esc(s):
    return str(s or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')

def js_str(s):
    """Строка интерфейса внутри '…' в скрипте: апостроф в ua и fr («ім'я», «l'avis») ломал весь скрипт отзывов."""
    return s.replace('\\', '\\\\').replace("'", "\\'")

def render_page(tool, all_tools, lang, L, trans, ratings):
    slug     = tool['slug']
    name     = tool['name']
    url      = tool['url']
    last_updated = tool.get('last_updated') or ''
    domain   = tool['domain'] or ''
    category = tool['category']
    badge    = tool['badge']
    users    = tool['users'] or ''

    t = trans.get(slug, {})
    best_for = t.get('best_for') or tool.get('best_for') or ''
    desc     = t.get('description_long') or t.get('description') or tool.get('description_long') or tool.get('description') or ''
    pros     = t.get('pros') or tool.get('pros') or []
    cons     = t.get('cons') or tool.get('cons') or []
    choose_if = t.get('choose_if') or tool.get('choose_if') or []
    faq_items = t.get('faq') or tool.get('faq') or []

    cat_label  = CATEGORY_LABELS.get(lang, {}).get(category, category.title())
    cat_icon   = CATEGORY_ICONS.get(category, '🤖')
    badge_lbl  = BADGE_LABELS.get(lang, {}).get(badge, badge.title())
    is_price   = bool(users and (users.startswith('Free') or users.startswith('from $')))
    if badge == 'paid' and is_price:
        FROM = {'ru':'от','es':'desde','de':'ab','ua':'від','he':'מ-','fr':'dès','pt':'a partir de'}
        MO   = {'ru':'/мес','es':'/mes','de':'/Mo.','ua':'/міс','he':"/חו'",'fr':'/mois','pt':'/mês'}
        FREE = {'ru':'Бесплатно','es':'Gratis','de':'Kostenlos','ua':'Безкоштовно','he':'חינם','fr':'Gratuit','pt':'Grátis'}
        import re as _re
        m = _re.search(r'from \$(\d+(?:\.\d+)?)', users)
        if m:
            amt = m.group(1)
            f, mo = FROM.get(lang, 'from'), MO.get(lang, '/mo')
            badge_lbl = f'{FREE.get(lang,"Free")} / {f} ${amt}{mo}' if users.startswith('Free /') else f'{f} ${amt}{mo}'
    ui         = L['ui']
    nav        = L['nav']
    cats       = L['cats']
    dir_attr   = ' dir="rtl"' if lang in RTL_LANGS else ''
    html_lang  = 'uk' if lang == 'ua' else lang
    arrow      = '←' if lang in RTL_LANGS else '→'
    date_locale = L['date_locale']

    raw_desc = (t.get("description") or tool.get("description") or "").split('\n\n')[0].strip()
    prefix_len = len(f'{name} 2026 — ')
    available = 155 - prefix_len
    if len(raw_desc) > available:
        truncated = raw_desc[:available]
        last_period = max(truncated.rfind('. '), truncated.rfind('! '), truncated.rfind('? '))
        if last_period > 30:
            raw_desc = raw_desc[:last_period + 1]
        else:
            raw_desc = truncated.rsplit(' ', 1)[0].rstrip('.,;:') + '...'
    _seo = SEO_OVERRIDES.get(lang, {}).get(slug, {})
    _meta_raw  = _seo.get('meta') or f'{name} 2026 — {raw_desc}'
    meta_desc  = _meta_raw[:157] + '...' if len(_meta_raw) > 160 else _meta_raw
    page_title = _seo.get('title') or TITLE_TEMPLATES.get(lang, lambda n: f'{n} 2026 | AItoolFit')(name)
    page_title, meta_desc = add_local_name(lang, slug, name, page_title, meta_desc)

    pros_html = '\n'.join(f'        <li>{esc(p)}</li>' for p in pros)
    cons_html = '\n'.join(f'        <li>{esc(p)}</li>' for p in cons)

    CHOOSE_IF_TITLE = {
        'en': 'Choose {name} if…',
        'ru': 'Выберите {name} если…',
        'es': 'Elige {name} si…',
        'de': '{name} wählen wenn…',
        'ua': 'Оберіть {name} якщо…',
        'he': 'בחרו ב-{name} אם…',
        'fr': 'Choisir {name} si…',
        'pt': 'Escolha {name} se…',
    }
    FAQ_TITLE = {
        'en': 'Frequently Asked Questions',
        'ru': 'Частые вопросы',
        'es': 'Preguntas frecuentes',
        'de': 'Häufig gestellte Fragen',
        'ua': 'Часті запитання',
        'he': 'שאלות נפוצות',
        'fr': 'Questions fréquemment posées',
        'pt': 'Perguntas frequentes',
    }
    choose_if_label = CHOOSE_IF_TITLE.get(lang, CHOOSE_IF_TITLE['en']).format(name=esc(name))
    faq_label = FAQ_TITLE.get(lang, FAQ_TITLE['en'])

    if choose_if:
        ci_items = '\n'.join(
            f'<li style="display:flex;gap:6px;align-items:flex-start;font-size:14px;color:var(--text2);line-height:1.6;margin-bottom:8px">'
            f'<span style="min-width:0;word-break:break-word">{esc(b)}</span></li>'
            for b in choose_if
        )
        choose_if_html = (
            f'<div style="margin-top:2rem">'
            f'<h2 style="font-family:var(--font-display);font-size:20px;font-weight:700;margin-bottom:1rem">{choose_if_label}</h2>'
            f'<div style="background:var(--bg2);border:1px solid rgba(124,106,247,0.25);border-radius:14px;padding:1.25rem">'
            f'<ul style="list-style:none;padding:0;margin:0">{ci_items}</ul>'
            f'</div></div>'
        )
    else:
        choose_if_html = ''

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
            f'<h2 style="font-family:var(--font-display);font-size:20px;font-weight:700;margin-bottom:1rem">{faq_label}</h2>'
            f'<div style="border:1px solid var(--border);border-radius:14px;overflow:hidden" itemscope itemtype="https://schema.org/FAQPage">'
            f'{faq_rows}</div></div>'
        )
    else:
        faq_html = ''

    # Лидеры категории по category_order.json, описание — на языке страницы
    # (до 2026-11-01 брались первые три по алфавиту с английским best_for).
    order = CATEGORY_ORDER.get(category, [])
    also = sorted((a for a in all_tools if a['category'] == category and a['slug'] != slug),
                  key=lambda a: order.index(a['slug']) if a['slug'] in order else len(order))[:3]
    also_html = ''.join(
        f'    <a class="also-card" href="/{lang}/tools/{esc(a["slug"])}.html">\n'
        f'      <div class="also-card-name">{esc(a["name"])}</div>\n'
        f'      <div class="also-card-desc">{esc(trans.get(a["slug"], {}).get("best_for") or a.get("best_for") or "")}</div>\n'
        f'    </a>\n' for a in also
    )

    users_chip = f'<span class="tool-meta-chip">👥 {esc(users)}</span>' if (users and not is_price) else ''
    best_for_label = LANGUAGES[lang]['ui']['best_for']
    best_for_line = f'<div class="tool-best-for"><strong>{best_for_label}:</strong> {esc(best_for)}</div>' if best_for else ''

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
        'fiscal-ai':                ('fiscal-ai-vs-koyfin',             'Koyfin'),
        'koyfin':                   ('koyfin-vs-tradingview',           'TradingView'),
        'tickeron':                 ('tickeron-vs-tradingview',         'TradingView'),
        'uptrends-ai':              ('uptrends-ai-vs-koyfin',           'Koyfin'),
        # Dev tools (batch 4)
        'amazon-q-developer':       ('amazon-q-developer-vs-github-copilot', 'GitHub Copilot'),
        'continue-dev':             ('continue-dev-vs-github-copilot',  'GitHub Copilot'),
        'opencode':                 ('opencode-vs-claude-code',          'Claude Code'),
        'zed':                      ('zed-vs-cursor',                   'Cursor'),
        # Image generation (batch 4)
        'comfyui':                  ('comfyui-vs-stable-diffusion',     'Stable Diffusion'),
        'krea-ai':                  ('krea-ai-vs-midjourney',           'Midjourney'),
        'nano-banana':              ('nano-banana-vs-leonardo-ai',      'Leonardo AI'),
        'chatgpt-images':           ('chatgpt-images-vs-adobe-firefly', 'Adobe Firefly'),
        'claude-design':            ('claude-design-vs-figma-ai',       'Figma AI'),
        'google-stitch':            ('google-stitch-vs-figma-ai',       'Figma AI'),
        'remove-bg':                ('remove-bg-vs-canva-ai',           'Canva AI'),
        'adcreative-ai':            ('adcreative-ai-vs-canva-ai',       'Canva AI'),
        # Video (batch 4)
        'seedance-2-0':             ('seedance-vs-runway',              'Runway'),
        # Audio (batch 4)
        'whisper':                  ('whisper-vs-otter-ai',             'Otter.ai'),
        # Data & Agents (batch 4)
        'akkio':                    ('akkio-vs-julius-ai',              'Julius AI'),
        'autogpt':                  ('autogpt-vs-manus',                'Manus'),
        # Education (batch 4)
        'coursera-coach':           ('coursera-coach-vs-khanmigo',      'Khanmigo'),
        'socratic-by-google':       ('socratic-vs-khanmigo',            'Khanmigo'),
    }
    TOOL_COMPARE = _tool_compare_map(TOOL_COMPARE)
    COMPARE_LABELS = {
        'ru': ('📊 Как сравнивается {}?', 'Все сравнения'),
        'es': ('📊 ¿Cómo se compara {}?', 'Ver todas'),
        'de': ('📊 Wie schneidet {} ab?', 'Alle Vergleiche'),
        'ua': ('📊 Як порівнюється {}?', 'Всі порівняння'),
        'he': ('📊 כיצד {} משתווה?', 'כל ההשוואות'),
        'fr': ('📊 Comment se compare {} ?', 'Toutes les comparaisons'),
        'pt': ('📊 Como se compara {}?', 'Todas as comparações'),
    }
    _cmp = TOOL_COMPARE.get(slug)
    compare_strip = ''
    compare_footer = ''
    if _cmp:
        cmp_slug, cmp_other = _cmp
        lbl_q, lbl_all = COMPARE_LABELS.get(lang, ('📊 Compare {}', 'All comparisons'))
        base = f'/{lang}'
        cmp_word = {'ru':'Сравнить','es':'Comparar','de':'Vergleichen','ua':'Порівняти','he':'להשוות','fr':'Comparer','pt':'Comparar'}.get(lang,'Compare')
        compare_strip = (
            f'<a href="{base}/compare/{esc(cmp_slug)}.html" class="compare-strip">'
            f'⚖️ {cmp_word} {esc(name)} vs {esc(cmp_other)}'
            f'</a>'
        )
        compare_footer = (
            f'<div>'
            f'<div class="footer-col-title">Compare</div>'
            f'<div class="footer-col-links">'
            f'<a href="{base}/compare/{esc(cmp_slug)}.html">{esc(name)} vs {esc(cmp_other)}</a>'
            f'<a href="{base}/compare.html">{lbl_all}</a>'
            f'</div>'
            f'</div>'
        )

    r = ratings.get(slug)
    jsonld_rating = f',"aggregateRating":{{"@type":"AggregateRating","ratingValue":"{r["avg"]}","reviewCount":{r["count"]},"bestRating":"5","worstRating":"1"}}' if r else ''

    # Editorial review — AItoolFit's own assessment; emitted only when a real
    # editorial score exists in tools.rating (never a fabricated value).
    _ed = tool.get('rating')
    try:
        _ed = float(_ed) if _ed not in (None, '') else 0.0
    except (TypeError, ValueError):
        _ed = 0.0
    jsonld_review = (
        ',"review":{"@type":"Review","author":{"@type":"Organization","name":"AItoolFit"},'
        f'"reviewRating":{{"@type":"Rating","ratingValue":"{_ed}","bestRating":"5","worstRating":"1"}}}}'
    ) if _ed > 0 else ''

    # Offer — free tier (price 0) for free/freemium; a verified starting price for
    # paid tools (parsed from the maintained `users` string, else PAID_PRICES).
    # Paid tools without a verified price omit offers rather than guess.
    _price = None
    if badge in ('free', 'freemium'):
        _price = '0'
    elif badge == 'paid':
        _m = re.search(r'\$([0-9]+(?:\.[0-9]{1,2})?)', users or '')
        if _m:
            _price = _m.group(1)
        elif slug in PAID_PRICES:
            _price = PAID_PRICES[slug]
    jsonld_offer = (
        f',"offers":{{"@type":"Offer","price":"{_price}","priceCurrency":"USD"}}'
    ) if _price is not None else ''

    # Freshness signal: dateModified in schema + a visible "Last updated" line (SEO)
    _upd_iso = str(last_updated)[:10]
    jsonld_date = f',"dateModified":"{_upd_iso}"' if _upd_iso else ''
    _UPD_LABEL = {'en':'Last updated','ru':'Обновлено','es':'Actualizado','de':'Aktualisiert','ua':'Оновлено','he':'עודכן','fr':'Mis à jour','pt':'Atualizado'}
    updated_line = f'<div class="tool-updated" style="margin-top:12px;font-size:13px;color:var(--text3)">{_UPD_LABEL.get(lang,"Last updated")}: {esc(_upd_iso)}</div>' if _upd_iso else ''

    desc_html = ''.join(
        f'<p style="margin-top:1rem">{esc(p.strip())}</p>'
        for p in desc.split('\n\n') if p.strip()
    ) or f'<p>{esc(desc)}</p>'

    hreflang_block = '\n'.join(
        [f'<link rel="alternate" hreflang="x-default" href="{BASE_URL}/tools/{esc(slug)}.html">',
         f'<link rel="alternate" hreflang="en" href="{BASE_URL}/tools/{esc(slug)}.html">'] +
        [f'<link rel="alternate" hreflang="{"uk" if l == "ua" else l}" href="{BASE_URL}/{l}/tools/{esc(slug)}.html">' for l in ACTIVE_NON_EN_LANGS]
    )

    return f'''<!DOCTYPE html>
<html lang="{html_lang}"{dir_attr}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(page_title)}</title>
<meta name="description" content="{esc(meta_desc)}">
<link rel="canonical" href="{BASE_URL}/{lang}/tools/{esc(slug)}.html">
{hreflang_block}
<meta property="og:title" content="{esc(page_title)}">
<meta property="og:description" content="{esc(meta_desc)}">
<meta property="og:url" content="{BASE_URL}/{lang}/tools/{esc(slug)}.html">
<meta property="og:type" content="article">
<meta property="og:site_name" content="AItoolFit">
<meta property="og:image" content="{BASE_URL}/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(page_title)}">
<meta name="twitter:description" content="{esc(meta_desc)}">
<meta name="twitter:image" content="{BASE_URL}/og-image.png">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-WW59K11Y2Z"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-WW59K11Y2Z");</script>
<script>localStorage.setItem("lang","{lang}");</script>
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"SoftwareApplication","name":"{esc(name)}","applicationCategory":"AIApplication","operatingSystem":"Web","url":"{esc(url)}"{jsonld_offer}{jsonld_rating}{jsonld_review}{jsonld_date}}}
</script>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500&family=Space+Grotesk:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/style.css">
<style>
.tool-page{{max-width:800px;margin:0 auto;padding:2rem 1.5rem 4rem}}
.breadcrumb{{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--text3);margin-bottom:2rem;flex-wrap:wrap}}
.breadcrumb a{{color:var(--text3);transition:color .15s}}.breadcrumb a:hover{{color:var(--text)}}
.tool-hero{{display:flex;align-items:flex-start;gap:20px;margin-bottom:1.5rem}}
.tool-hero-avatar{{width:72px;height:72px;border-radius:18px;flex-shrink:0;border:1px solid var(--border);overflow:hidden;padding:6px;background:#fff}}
.tool-hero-info{{flex:1}}
.tool-hero-top{{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:8px}}
.tool-hero-name{{font-family:var(--font-display);font-size:clamp(24px,4vw,36px);font-weight:700}}
.btn-visit{{display:inline-flex;align-items:center;gap:6px;background:var(--accent);color:#fff;border-radius:10px;padding:11px 24px;font-family:var(--font-display);font-size:14px;font-weight:600;white-space:nowrap;flex-shrink:0;transition:background .15s}}
.btn-visit:hover{{background:var(--accent2)}}
.tool-hero-meta{{display:flex;align-items:center;gap:8px;flex-wrap:wrap}}
.tool-meta-chip{{display:inline-flex;align-items:center;gap:5px;background:var(--bg3);border:1px solid var(--border);border-radius:20px;padding:4px 12px;font-size:12px;color:var(--text2)}}
.tool-meta-chip.badge-paid{{background:rgba(239,68,68,0.12);color:#f87171;border-color:rgba(239,68,68,0.25)}}
.tool-meta-chip.badge-free{{background:rgba(45,212,160,0.12);color:var(--green);border-color:rgba(45,212,160,0.2)}}
.tool-meta-chip.badge-freemium{{background:rgba(124,106,247,0.12);color:#a89cf7;border-color:rgba(124,106,247,0.2)}}
.tool-action-bar{{display:flex;align-items:center;justify-content:space-between;background:var(--bg2);border:1px solid var(--border);border-radius:8px;padding:10px 16px;margin-top:16px;margin-bottom:1.5rem;min-height:42px;flex-wrap:wrap;gap:8px}}.compare-strip{{display:inline-flex;align-items:center;gap:5px;font-size:13px;font-weight:600;color:var(--accent);text-decoration:none;white-space:nowrap}}.compare-strip:hover{{text-decoration:underline}}
.compare-strip:hover{{text-decoration:underline}}

.tool-best-for{{font-size:14px;color:var(--text);background:rgba(124,106,247,0.08);border-left:3px solid var(--accent);padding:10px 14px;border-radius:6px;margin-top:14px;line-height:1.5}}
.tool-best-for strong{{color:var(--accent);font-weight:600}}
[dir="rtl"] .tool-best-for{{border-left:none;border-right:3px solid var(--accent)}}
.tool-desc-block{{margin-bottom:2rem}}
.tool-desc-block h2{{font-size:11px;font-weight:600;margin-bottom:.75rem;color:var(--text2);text-transform:uppercase;letter-spacing:.05em}}
.tool-desc{{font-size:15px;color:var(--text2);line-height:1.75}}
.pros-cons{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:2rem}}
.pc-box{{background:var(--bg2);border:1px solid var(--border);border-radius:14px;padding:1.25rem}}
.pc-box.pros{{border-color:rgba(45,212,160,.2)}}.pc-box.cons{{border-color:rgba(245,101,101,.2)}}
.pc-title{{font-size:13px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;margin-bottom:1rem}}
.pc-box.pros .pc-title{{color:#2dd4a0}}.pc-box.cons .pc-title{{color:#f56565}}
.pc-list{{list-style:none;display:flex;flex-direction:column;gap:10px}}
.pc-list li{{display:flex;align-items:flex-start;gap:8px;font-size:13px;color:var(--text2);line-height:1.5}}
.pc-list li::before{{flex-shrink:0;font-size:13px}}
.pc-box.pros .pc-list li::before{{content:'✅'}}.pc-box.cons .pc-list li::before{{content:'❌'}}
.section-title-sm{{font-family:var(--font-display);font-size:18px;font-weight:600;margin-bottom:1rem}}
.also-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:2.5rem}}
.also-card{{background:var(--bg2);border:1px solid var(--border);border-radius:12px;padding:1rem;text-decoration:none;transition:border-color .15s}}
.also-card:hover{{border-color:var(--border2)}}
.also-card-name{{font-family:var(--font-display);font-size:14px;font-weight:600;color:var(--text);margin-bottom:4px}}
.also-card-desc{{font-size:12px;color:var(--text3);line-height:1.4}}
.comments-section{{margin-top:1rem}}
.comment-form{{background:var(--bg2);border:1px solid var(--border);border-radius:14px;padding:1.5rem;margin-bottom:2rem}}
.comment-form h3{{font-family:var(--font-display);font-size:16px;font-weight:600;margin-bottom:1.25rem}}
.star-picker{{display:flex;gap:6px;margin-bottom:1.25rem}}
.star-picker span{{font-size:28px;cursor:pointer;color:var(--bg3);filter:brightness(2);transition:color .1s}}
.star-picker span.active,.star-picker span:hover{{color:#f59e0b}}
.form-row{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px}}
.form-input{{width:100%;background:var(--bg3);border:1px solid var(--border);border-radius:8px;padding:10px 14px;color:var(--text);font-size:14px;outline:none;transition:border-color .2s}}
.form-input:focus{{border-color:var(--accent)}}.form-input::placeholder{{color:var(--text3)}}
textarea.form-input{{resize:vertical;min-height:90px}}
.form-note{{font-size:12px;color:var(--text3);margin-bottom:1rem}}
.btn-submit{{background:var(--accent);color:#fff;border:none;border-radius:8px;padding:10px 24px;font-size:14px;font-weight:600;cursor:pointer;transition:background .15s}}
.btn-submit:hover{{background:var(--accent2)}}
.comment-list{{display:flex;flex-direction:column;gap:12px}}
.comment-card{{background:var(--bg2);border:1px solid var(--border);border-radius:12px;padding:1.1rem 1.25rem}}
.comment-header{{display:flex;align-items:center;gap:10px;margin-bottom:8px;flex-wrap:wrap}}
.comment-author{{font-weight:500;font-size:14px}}
.comment-date{{font-size:12px;color:var(--text3);margin-left:auto}}
.comment-text{{font-size:14px;color:var(--text2);line-height:1.6}}
.no-comments{{font-size:14px;color:var(--text3);text-align:center;padding:2rem}}
@media(max-width:600px){{.pros-cons{{grid-template-columns:1fr}}.also-grid{{grid-template-columns:1fr 1fr}}.tool-hero{{flex-direction:column}}.form-row{{grid-template-columns:1fr}}.tool-hero-top{{flex-direction:column}}}}
</style>
</head>
<body>
<header class="site-header">
  <div class="header-inner">
    <a href="/{lang}/" class="logo"><svg class="logo-mark" width="26" height="26" viewBox="0 0 26 26"><rect width="26" height="26" rx="7" fill="#7c6af7"/><text x="13" y="18" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif" font-weight="700" font-size="14">AI</text></svg>aitoolfit</a>
    <nav class="nav-links">
      <a href="/{lang}/"               class="nav-link" data-nav="index.html"      data-i18n="nav.home">{nav['home']}</a>
      <a href="/{lang}/directory.html"  class="nav-link active" data-nav="directory.html"  data-i18n="nav.directory">{nav['dir']}</a>
      <a href="/{lang}/ai-for.html"     class="nav-link" data-nav="ai-for.html"  data-i18n="nav.aifor">{nav['aifor']}</a>
      <a href="/{lang}/compare.html"    class="nav-link" data-nav="compare.html"    data-i18n="nav.compare">{nav['compare']}</a>
      <a href="/{lang}/news.html"       class="nav-link" data-nav="news.html"       data-i18n="nav.news">{nav['news']}</a>
      <a href="/{lang}/newsletter.html" class="nav-link" data-nav="newsletter.html" data-i18n="nav.newsletter">{nav['nl']}</a>
    </nav>
    <div class="lang-picker">
      <button class="lang-btn" id="langBtn" onclick="toggleLangMenu()">{LANG_FLAGS.get(lang,'🌐')} {LANG_LABELS.get(lang,lang.upper())} <span style="opacity:.5;font-size:10px">▾</span></button>
      <div class="lang-menu" id="langMenu"></div>
    </div>
    <button class="btn-hamburger" onclick="toggleMenu()">&#9776;</button>
  </div>
  <nav class="mobile-menu" id="mobileMenu">
    <a href="/{lang}/"               class="nav-link" data-i18n="nav.home">{nav['home']}</a>
    <a href="/{lang}/directory.html"  class="nav-link" data-i18n="nav.directory">{nav['dir']}</a>
    <a href="/{lang}/ai-for.html"     class="nav-link" data-i18n="nav.aifor">{nav['aifor']}</a>
    <a href="/{lang}/compare.html"    class="nav-link" data-i18n="nav.compare">{nav['compare']}</a>
    <a href="/{lang}/news.html"       class="nav-link" data-i18n="nav.news">{nav['news']}</a>
    <a href="/{lang}/newsletter.html" class="nav-link" data-i18n="nav.newsletter">{nav['nl']}</a>
  </nav>
</header>
<div class="tool-page">
  <nav class="breadcrumb">
    <a href="/{lang}/">{nav['home']}</a> <span>›</span>
    <a href="/{lang}/directory.html">{nav['dir']}</a> <span>›</span>
    <a href="/{lang}/best/{esc(category)}.html">{esc(cat_label)}</a> <span>›</span>
    <span>{esc(name)}</span>
  </nav>
  <div class="tool-hero">
    <div class="tool-hero-avatar">
      <img src="https://www.google.com/s2/favicons?domain={esc(domain)}&sz=128" alt="{esc(name)}" width="60" height="60" style="width:100%;height:100%;object-fit:contain;border-radius:10px">
    </div>
    <div class="tool-hero-info">
      <div class="tool-hero-top">
        <h1 class="tool-hero-name">{esc(name)}</h1>
        <a class="btn-visit" href="{esc(url)}" target="_blank" rel="noopener">{ui['visit']} {esc(name)} {arrow}</a>
      </div>
      <div class="tool-hero-meta">
        <span class="tool-meta-chip">{cat_icon} {esc(cat_label)}</span>
        <span class="tool-meta-chip badge-{badge}">{esc(badge_lbl)}</span>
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
    <h2>{ui['about']} {esc(name)}</h2>
    <div class="tool-desc">{desc_html}</div>
    {updated_line}
  </div>
  <div class="pros-cons">
    <div class="pc-box pros"><div class="pc-title">{ui['pros']}</div><ul class="pc-list">{pros_html}</ul></div>
    <div class="pc-box cons"><div class="pc-title">{ui['cons']}</div><ul class="pc-list">{cons_html}</ul></div>
  </div>
  <div style="text-align:center;margin:1.5rem 0">
    <a class="btn-visit" href="{esc(url)}" target="_blank" rel="noopener">{ui['visit']} {esc(name)} {arrow}</a>
  </div>
  {prices_links.tool_link(lang, slug, name)}{choose_if_html}
  {faq_html}
  {ai_for_links.block(lang, slug)}<div class="section-title-sm">{ui['also']}</div>
  <div class="also-grid">{also_html}</div>
  <div class="comments-section">
    <div class="section-title-sm">{ui['reviews']}</div>
    <div class="comment-form">
      <h3>{ui['leave']}</h3>
      <div class="star-picker" id="starPicker">
        <span data-v="1">★</span><span data-v="2">★</span><span data-v="3">★</span><span data-v="4">★</span><span data-v="5">★</span>
      </div>
      <input type="hidden" id="ratingVal" value="0">
      <div class="form-row">
        <input class="form-input" type="text" id="authorName" placeholder="{ui['name_ph']}" maxlength="60">
        <input class="form-input" type="email" id="authorEmail" placeholder="{ui['email_ph']}" maxlength="120">
      </div>
      <textarea class="form-input" id="commentText" placeholder="{ui['text_ph']} {esc(name)}…" style="margin-bottom:10px"></textarea>
      <p class="form-note">{ui['note']}</p>
      <button class="btn-submit" onclick="submitComment()">{ui['submit']}</button>
      <div id="formMsg" style="margin-top:10px;font-size:13px;display:none"></div>
    </div>
    <div class="comment-list" id="commentList"><div class="no-comments">{ui['no_reviews']}</div></div>
  </div>
</div>
<footer class="site-footer">
  <div class="footer-inner">
    <div>
      <div class="logo"><svg class="logo-mark" width="26" height="26" viewBox="0 0 26 26"><rect width="26" height="26" rx="7" fill="#7c6af7"/><text x="13" y="18" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif" font-weight="700" font-size="14">AI</text></svg>aitoolfit</div>
      <p class="footer-desc">{ui['footer_desc']}</p>
    </div>
    <div>
      <div class="footer-col-title">{ui['footer_nav']}</div>
      <div class="footer-col-links">
        <a href="/{lang}/directory.html">{nav['dir']}</a>
        <a href="/{lang}/news.html">{nav['news']}</a>
        <a href="/{lang}/compare.html">{nav['compare']}</a>
        <a href="/{lang}/newsletter.html">{nav['nl']}</a>
      </div>
    </div>
    <div>
      <div class="footer-col-title">{ui['footer_cats']}</div>
      <div class="footer-col-links">
        <a href="/{lang}/best/chat.html">{cats['chat']}</a>
        <a href="/{lang}/best/code.html">{cats['code']}</a>
        <a href="/{lang}/best/image.html">{cats['image']}</a>
        <a href="/{lang}/best/video.html">{cats['video']}</a>
        <a href="/{lang}/best/voice.html">{cats['voice']}</a>
        <a href="/{lang}/directory.html" style="color:var(--accent);margin-top:4px">More →</a>
      </div>
    </div>
    {compare_footer}
  </div>
  <div class="footer-bottom"><span>{ui['made']}</span><span>© 2026 aitoolfit</span></div>
</footer>
<script src="/js/i18n.js"></script>
<script src="/js/main.js"></script>
<script>
const picker=document.getElementById('starPicker'),ratingVal=document.getElementById('ratingVal');
picker.querySelectorAll('span').forEach(s=>{{
  s.addEventListener('mouseover',()=>highlight(+s.dataset.v));
  s.addEventListener('mouseout',()=>highlight(+ratingVal.value));
  s.addEventListener('click',()=>{{ratingVal.value=s.dataset.v;highlight(+s.dataset.v);}});
}});
function highlight(n){{picker.querySelectorAll('span').forEach(s=>s.classList.toggle('active',+s.dataset.v<=n));}}
const SB_URL='https://lbjdwkvkkndvofysyssy.supabase.co',SB_ANON='sb_publishable_tdDKX99tgBeQxM5OjDK_NQ_yQVavNUG',TOOL_SLUG='{esc(slug)}';
async function submitComment(){{
  const name=document.getElementById('authorName').value.trim(),email=document.getElementById('authorEmail').value.trim(),
        text=document.getElementById('commentText').value.trim(),rating=+document.getElementById('ratingVal').value;
  if(!name||!text){{showMsg('{js_str(ui["err_name"])}','#f56565');return;}}
  if(rating<1){{showMsg('{js_str(ui["err_rating"])}','#f56565');return;}}
  const btn=document.querySelector('.btn-submit');btn.disabled=true;btn.textContent='{js_str(ui["submitting"])}';
  try{{
    const r=await fetch(`${{SB_URL}}/rest/v1/comments`,{{method:'POST',
      headers:{{'Content-Type':'application/json','apikey':SB_ANON,'Authorization':`Bearer ${{SB_ANON}}`}},
      body:JSON.stringify({{tool_slug:TOOL_SLUG,author_name:name,author_email:email||null,content:text,rating,approved:false}})}});
    if(!r.ok)throw new Error(await r.text());
    showMsg('{js_str(ui["thanks"])}','#2dd4a0');
    ['authorName','authorEmail','commentText'].forEach(id=>document.getElementById(id).value='');
    ratingVal.value=0;highlight(0);
  }}catch(e){{showMsg('{js_str(ui["err"])}'+e.message,'#f56565');}}
  finally{{btn.disabled=false;btn.textContent='{js_str(ui["submit"])}';}}
}}
function showMsg(t,c){{const el=document.getElementById('formMsg');el.textContent=t;el.style.color=c;el.style.display='block';}}
async function loadComments(){{
  try{{
    const r=await fetch(`${{SB_URL}}/rest/v1/comments?tool_slug=eq.${{TOOL_SLUG}}&approved=eq.true&order=created_at.desc`,
      {{headers:{{'apikey':SB_ANON,'Authorization':`Bearer ${{SB_ANON}}`}}}});
    const rows=await r.json();
    if(rows.length){{
      const avg=rows.reduce((s,c)=>s+c.rating,0)/rows.length,full=Math.round(avg);
      document.getElementById('ratingDisplay').innerHTML=
        '<span style="color:#f59e0b;font-size:14px">'+'★'.repeat(full)+'</span>'+
        '<span style="color:#555;font-size:14px">'+'★'.repeat(5-full)+'</span>'+
        '<span style="font-size:13px;font-weight:600;color:#f0f0f0;margin-left:4px">'+avg.toFixed(1)+'</span>'+
        '<span style="font-size:12px;color:var(--text3);margin-left:4px">('+rows.length+')</span>';
      document.getElementById('commentList').innerHTML=rows.map(c=>`
        <div class="comment-card">
          <div class="comment-header">
            <span class="comment-author">${{esc(c.author_name)}}</span>
            <span style="color:#f59e0b">${{'★'.repeat(c.rating)}}</span>
            <span class="comment-date">${{new Date(c.created_at).toLocaleDateString('{date_locale}',{{year:'numeric',month:'short',day:'numeric'}})}}</span>
          </div>
          <div class="comment-text">${{esc(c.content)}}</div>
        </div>`).join('');
    }}
  }}catch(_){{}}
}}
function esc(s){{return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}}
loadComments();
</script>
</body>
</html>'''

def main():
    target_langs = sys.argv[1:] if len(sys.argv) > 1 else list(LANGUAGES.keys())
    invalid = [l for l in target_langs if l not in LANGUAGES]
    if invalid:
        print(f'Unknown languages: {invalid}'); sys.exit(1)

    print('Fetching tools…')
    tools = fetch_tools()
    print(f'  {len(tools)} tools')

    print('Fetching ratings…')
    ratings = fetch_ratings()

    for lang in target_langs:
        print(f'\nGenerating /{lang}/tools/ …')
        trans = fetch_translations(lang)
        print(f'  {len(trans)} translations found')

        out_dir = os.path.join(ROOT_DIR, lang, 'tools')
        os.makedirs(out_dir, exist_ok=True)

        for tool in tools:
            html = render_page(tool, tools, lang, LANGUAGES[lang], trans, ratings)
            with open(os.path.join(out_dir, f'{tool["slug"]}.html'), 'w', encoding='utf-8') as f:
                f.write(html)

        # Дубли, снятые с публикации: адрес уже в индексе, поэтому вместо
        # удаления оставляем переход на выжившую карточку. См. generate-pages.py.
        slugs = {t['slug'] for t in tools}
        for old, new in REDIRECTS.items():
            if new not in slugs:
                continue
            with open(os.path.join(out_dir, f'{old}.html'), 'w', encoding='utf-8') as f:
                f.write(redirect_page(old, new, lang))

        # Снятый с публикации инструмент раньше продолжал жить страницей
        # на каждом языке — генератор их не удалял. См. generate-pages.py.
        wanted = {f'{t["slug"]}.html' for t in tools} | {f'{o}.html' for o in REDIRECTS}
        # Страницы снятых инструментов и переадресации не сироты — см. generate-pages.py.
        with open(os.path.join(ROOT_DIR, 'scripts', 'retired_tools.json'), encoding='utf-8') as f:
            wanted |= {f'{r[0]}.html' for r in json.load(f)}
        removed = 0
        for fname in os.listdir(out_dir):
            if fname.endswith('.html') and not fname.startswith('_') and fname not in wanted:
                with open(os.path.join(out_dir, fname), encoding='utf-8', errors='ignore') as f:
                    if 'http-equiv="refresh"' in f.read(600):
                        continue
                os.remove(os.path.join(out_dir, fname))
                removed += 1
                print(f'  − удалена осиротевшая страница: {lang}/tools/{fname}')

        print(f'  ✓ {len(tools)} pages → /{lang}/tools/, {removed} orphaned removed')

    print('\nDone.')

if __name__ == '__main__':
    main()
