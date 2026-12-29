"""Подписи меню из js/i18n.js — прямо в HTML, а не только скриптом в браузере.

Сравнения и новости печатают меню английскими словами с data-i18n, и i18n.js
переводит их уже в браузере. Поисковик и посетитель без JS видели на /ru/ «Find AI»,
«Compare». bake() подставляет перевод при сборке — так же, как generate-lang-pages.py
делает для шаблонов.
"""
import functools
import os
import re

_JS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'i18n.js')


@functools.lru_cache(maxsize=1)
def _labels():
    content = open(_JS, encoding='utf-8').read()
    result, blocks = {}, list(re.finditer(r'\n    (\w{2,3}):\s*\{', content))
    for i, m in enumerate(blocks):
        end = blocks[i + 1].start() if i + 1 < len(blocks) else len(content)
        pairs = re.findall(r"'([\w.-]+)':\s*'((?:[^'\\]|\\.)*)'", content[m.end():end])
        result.setdefault(m.group(1), {k: v.replace("\\'", "'") for k, v in pairs})
    return result


def bake(html, lang):
    t, en = _labels().get(lang, {}), _labels().get('en', {})
    return re.sub(r'(<a [^>]*class="nav-link[^"]*"[^>]*data-i18n="(nav\.[\w-]+)"[^>]*>)[^<]*(</a>)',
                  lambda m: m.group(1) + (t.get(m.group(2)) or en.get(m.group(2)) or '') + m.group(3)
                  if (t.get(m.group(2)) or en.get(m.group(2))) else m.group(0), html)


# Подвал печатается по-английски без data-i18n, поэтому на всех языках в нём
# оставались «Find AI», «Best AI Tools», «AI Chat» (нашли 2026-12-29).
_FOOTER = {
    'Find AI': 'nav.home', 'Best AI Tools': 'nav.directory', 'AI for…': 'nav.aifor',
    'Compare': 'nav.compare', 'News': 'nav.news', 'Newsletter': 'nav.newsletter',
    'AI Chat': 'cat.chat', 'Development': 'cat.code', 'Image Gen': 'cat.image',
    'Video Gen': 'cat.video', 'Voice & Audio': 'cat.voice', 'Voice &amp; Audio': 'cat.voice',
    'Data & Analytics': 'cat.data', 'Data &amp; Analytics': 'cat.data',
    'Models': 'newscat.models', 'Tools': 'newscat.tools', 'Business': 'newscat.business',
    'Research': 'newscat.research', 'Regulation': 'newscat.regulation',
}


def bake_footer(html, lang):
    """Ссылки в подвале — на языке страницы. Трогает только <footer>…</footer>."""
    if lang == 'en':
        return html
    t = _labels().get(lang, {})

    def link(m):
        key = _FOOTER.get(m.group(2).strip())
        return m.group(1) + t[key].replace('&', '&amp;') + '</a>' if key and t.get(key) else m.group(0)

    return re.sub(r'<footer\b.*?</footer>',
                  lambda f: re.sub(r'(<a [^>]*>)([^<]*)</a>', link, f.group(0)), html, flags=re.S)


def users_text(users):
    """Число пользователей для показа с 👥. У части инструментов в поле users лежит
    цена («Free / from $20/mo») — это не пользователи, рядом со значком её не печатаем."""
    return '' if '$' in (users or '') else (users or '')


def price_label(price, lang):
    """«from $20/mo» → «от $20/мес». То же, что localizePrice() в js/data.js."""
    m = re.search(r'from \$(\d+(?:\.\d+)?)', price or '')
    if not m or lang == 'en':
        return price
    frm = {'ru': 'от', 'es': 'desde', 'de': 'ab', 'ua': 'від', 'he': 'מ-', 'fr': 'dès', 'pt': 'a partir de'}[lang]
    mo = {'ru': '/мес', 'es': '/mes', 'de': '/Mo.', 'ua': '/міс', 'he': "/חו'", 'fr': '/mois', 'pt': '/mês'}[lang]
    free = {'ru': 'Бесплатно', 'es': 'Gratis', 'de': 'Kostenlos', 'ua': 'Безкоштовно', 'he': 'חינם', 'fr': 'Gratuit', 'pt': 'Grátis'}[lang]
    return (f'{free} / ' if price.startswith('Free /') else '') + f'{frm} ${m.group(1)}{mo}'
