#!/usr/bin/env python3
"""SQL для новых карточек и сравнений из готовых JSON (все 8 языков сразу).

Папка:
  cards/<slug>.json — {lang: {slug, name, url, domain, category, badge, users, best_for,
                      description, description_long, pros, cons, also_consider, choose_if, faq}}
  cmps/<a>-vs-<b>.json — {lang: {tool_a, tool_b, choose_a, choose_b, faq}}
  seo/<slug>.json   — {lang: {title, meta}} → scripts/seo_all_languages.json (--seo)
  prices/<slug>.json — запись для drafts/prices/prices.json (--prices)

Существующий инструмент обновляется (rating и created_at не трогаем), новый вставляется
опубликованным. Проверки: 8 языков, полнота полей, одинаковые общие поля, чужие символы,
имена продуктов ивритом не ловятся — смотреть глазами.

    python3 scripts/import_cards.py <папка> scripts/<имя>.sql [--seo] [--prices]
"""
import datetime, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from card_patches_sql import FOREIGN, LANGS, dq, value
import sbread

SHARED = ['slug', 'name', 'url', 'domain', 'category', 'badge', 'users', 'also_consider']
TEXT = ['best_for', 'description', 'description_long']
FIELDS = ['name', 'url', 'domain', 'category', 'badge', 'users', 'best_for', 'description', 'description_long',
          'pros', 'cons', 'also_consider', 'choose_if', 'faq']


def strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for x in v.values():
            yield from strings(x)
    elif isinstance(v, list):
        for x in v:
            yield from strings(x)


def val(f, v):
    if v is None:
        return 'NULL'
    if f == 'also_consider':
        return 'ARRAY[' + ', '.join(dq(x) for x in v) + ']::text[]'
    return value(f, v, 'tools')


def seo_text(S):
    """Одна запись на строку — как в исходном файле, чтобы diff показывал только правки."""
    out = []
    for l, rows in S.items():
        recs = ',\n'.join('    { ' + ', '.join(f'"{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in r.items()) + ' }' for r in rows)
        out.append(f'  "{l}": [\n{recs}\n  ]')
    return '{\n' + ',\n'.join(out) + '\n}\n'


def main(folder, out, seo, prices):
    errs, sql = [], []
    today = datetime.date.today().isoformat()
    order = json.load(open(os.path.join(HERE, 'category_order.json')))
    live = {r['slug'] for r in sbread.get('tools?lang=eq.en&published=eq.true&select=slug')}
    cards = {os.path.basename(p)[:-5]: json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(f'{folder}/cards/*.json'))}
    listed = {s for k, v in order.items() if k != '_about' for s in v}
    for slug, d in cards.items():
        e = lambda m: errs.append(f'{slug}: {m}')
        if sorted(d) != sorted(LANGS):
            e(f'языки {sorted(d)}'); continue
        if slug not in order.get(d['en']['category'], []):
            e(f'нет в category_order → {d["en"]["category"]}')
        for s in d['en']['also_consider']:
            if s not in listed:
                e(f'also_consider → {s} снят или не существует')
        for l, x in d.items():
            for f in SHARED:
                if x.get(f) != d['en'].get(f):
                    e(f'{l}.{f} ≠ en')
            for f in TEXT:
                if not x.get(f):
                    e(f'{l}.{f} пусто')
            if not (4 <= len(x['pros']) <= 5 and 4 <= len(x['cons']) <= 5 and len(x['choose_if']) >= 3 and len(x['faq']) >= 4):
                e(f'{l}: число пунктов')
            for s in strings(x):
                if FOREIGN.search(s):
                    e(f'{l}: чужой символ в «{s[:60]}»')
            cols = ['slug', 'lang'] + FIELDS + ['published', 'last_updated']
            vals = [dq(slug), dq(l)] + [val(f, x.get(f)) for f in FIELDS] + ['true', f"'{today}'"]
            upd = ', '.join(f'{c} = EXCLUDED.{c}' for c in cols[2:])
            sql.append(f'INSERT INTO tools ({", ".join(cols)})\nVALUES ({", ".join(vals)})\n'
                       f'ON CONFLICT (slug, lang) DO UPDATE SET {upd};\n')
    urls = {r['slug']: r['url'] for r in sbread.get('tools?lang=eq.en&published=eq.true&select=slug,url')}
    urls.update({s: d['en']['url'] for s, d in cards.items() if 'en' in d})
    for p in sorted(glob.glob(f'{folder}/cmps/*.json')):
        slug = os.path.basename(p)[:-5]
        d = json.load(open(p, encoding='utf-8'))
        a, b = slug.split('-vs-')
        # адрес сравнения может быть короче слага инструмента: берём пару из COMPARISONS
        pair = PAIRS.get(slug)
        if not pair:
            errs.append(f'{slug}: нет в COMPARISONS'); continue
        a, b = pair
        if sorted(d) != sorted(LANGS):
            errs.append(f'{slug}: языки {sorted(d)}'); continue
        for l, x in d.items():
            if not (len(x['choose_a']) >= 3 and len(x['choose_b']) >= 3 and len(x['faq']) >= 4):
                errs.append(f'{slug}/{l}: число пунктов')
            for s in strings(x):
                if FOREIGN.search(s):
                    errs.append(f'{slug}/{l}: чужой символ «{s[:60]}»')
            j = lambda v: dq(json.dumps(v, ensure_ascii=False))
            row = {'slug': dq(slug), 'lang': dq(l), 'tool_a': dq(x['tool_a']), 'tool_b': dq(x['tool_b']),
                   'tool_a_slug': dq(a), 'tool_b_slug': dq(b), 'tool_a_url': dq(urls[a]), 'tool_b_url': dq(urls[b]),
                   'choose_a': j(x['choose_a']), 'choose_b': j(x['choose_b']), 'faq': j(x['faq']) + '::jsonb'}
            upd = ', '.join(f'{c} = EXCLUDED.{c}' for c in row if c not in ('slug', 'lang'))
            sql.append(f'INSERT INTO comparisons ({", ".join(row)})\nVALUES ({", ".join(row.values())})\n'
                       f'ON CONFLICT (slug, lang) DO UPDATE SET {upd};\n')
    if errs:
        sys.exit('Не прошло проверку:\n  ' + '\n  '.join(errs))
    open(out, 'w', encoding='utf-8').write(''.join(sql))
    print(f'{out}: карточек {len(cards)}, запросов {len(sql)}')
    if seo:
        path = os.path.join(HERE, 'seo_all_languages.json')
        S = json.load(open(path, encoding='utf-8'))
        n = 0
        for slug in cards:
            d = json.load(open(f'{folder}/seo/{slug}.json', encoding='utf-8'))
            for l in LANGS:
                rows = S.setdefault(l, [])
                rows[:] = [r for r in rows if r['slug'] != slug]
                rows.append({'slug': slug, 'title': d[l]['title'], 'meta': d[l]['meta']}); n += 1
        open(path, 'w', encoding='utf-8').write(seo_text(S))
        print(f'seo: {n}')
    if prices:
        path = os.path.join(HERE, 'drafts', 'prices', 'prices.json')
        P = json.load(open(path, encoding='utf-8'))
        new = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(f'{folder}/prices/*.json')}
        P = [new.pop(x['slug'], None) or x if x['slug'] in new else x for x in P if x['slug'] in listed] + list(new.values())
        json.dump(P, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'цены: {len(P)} инструментов')


import re
PAIRS = dict((m[0], (m[1], m[2])) for m in re.findall(
    r"\{'slug': '([^']+)',\s*'a': '([^']+)',\s*'b': '([^']+)'", open(os.path.join(HERE, 'generate-compare-pages.py'), encoding='utf-8').read()))

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) != 2:
        sys.exit(__doc__)
    main(a[0], a[1], '--seo' in sys.argv, '--prices' in sys.argv)
