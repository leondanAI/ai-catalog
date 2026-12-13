"""Ссылки на страницу цен (/ai-pricing.html) со страниц инструментов и категорий.

Только ссылка, без цифр: цены живут в таблице pricing и в тексте карточки,
третья копия на странице инструмента разъезжалась бы с ними.
"""
import html
import re

TOOL = {
    'en': 'Compare {name} prices with other AI tools →', 'ru': 'Сравнить цены {name} с другими нейросетями →',
    'ua': 'Порівняти ціни {name} з іншими нейромережами →', 'es': 'Comparar los precios de {name} con otras herramientas de IA →',
    'de': 'Preise von {name} mit anderen KI-Tools vergleichen →', 'fr': "Comparer les prix de {name} avec d'autres outils d'IA →",
    'pt': 'Comparar os preços do {name} com outras ferramentas de IA →', 'he': 'השוו את המחירים של {name} לכלי AI אחרים ←',
}
CAT = {
    'en': 'Prices of these AI tools →', 'ru': 'Цены на эти нейросети →', 'ua': 'Ціни на ці нейромережі →',
    'es': 'Precios de estas herramientas de IA →', 'de': 'Preise dieser KI-Tools →', 'fr': "Prix de ces outils d'IA →",
    'pt': 'Preços destas ferramentas de IA →', 'he': 'המחירים של הכלים האלה ←',
}
STYLE = 'display:inline-block;margin:0 0 1.5rem;color:var(--accent);font-size:14px;text-decoration:underline'
_SLUGS = None


def slugs():
    global _SLUGS
    if _SLUGS is None:
        import sbread
        try:
            _SLUGS = {r['slug'] for r in sbread.get('pricing?published=eq.true&select=slug')}
        except Exception:   # таблицы ещё нет — без ссылок
            _SLUGS = set()
    return _SLUGS


def _pre(lang):
    return '' if lang == 'en' else f'/{lang}'


def tool_link(lang, slug, name):
    if slug not in slugs():
        return ''
    return (f'<a class="prices-link" href="{_pre(lang)}/ai-pricing.html#t-{html.escape(slug)}" style="{STYLE}">'
            f'{html.escape(TOOL[lang].format(name=name))}</a><br>\n  ')


def cat_link(lang, cat, tool_slugs):
    if not slugs() & set(tool_slugs):
        return ''
    return (f'<p><a class="prices-link" href="{_pre(lang)}/ai-pricing.html#cat-{html.escape(cat)}" style="{STYLE}">'
            f'{html.escape(CAT[lang])}</a></p>')


_START = None


def offer_price(slug, badge, users=''):
    """Цена для schema.org offers: 0 у free/freemium; у платных — самый дешёвый
    платный тариф помесячно из таблицы pricing, иначе «from $N» из поля users.
    Нет проверенной цены — None, offers не ставим (не угадываем)."""
    global _START
    if badge in ('free', 'freemium'):
        return '0'
    if badge != 'paid':
        return None
    if _START is None:
        import sbread
        _START = {}
        for r in sbread.get('pricing?published=eq.true&select=slug,plans'):
            usd = [p['usd'] for p in r['plans'] if p.get('usd') and p.get('unit') in ('mo', 'user_mo')
                   and p.get('cur') in (None, 'USD') and p.get('note') != 'student']
            if usd:
                _START[r['slug']] = f'{min(usd):g}'
    if slug in _START:
        return _START[slug]
    m = re.search(r'\$([0-9]+(?:\.[0-9]{1,2})?)', users or '')
    return m.group(1) if m else None
