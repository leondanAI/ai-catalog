#!/usr/bin/env python3
"""Цены подписок AI-инструментов (страница /ai-pricing.html): черновик → таблица pricing.

Черновик: scripts/drafts/prices/prices.json — массив
  {slug, source_url, checked: "YYYY-MM-DD", plans: [...], history: [...]}
plans:   {name, usd (число | null), unit: mo | user_mo | sec | mtok | usage, annual_usd?, from?, cur?, usage?, note?}
         note — одно из NOTES; названия тарифов латиницей, как у вендора.
history: {date, plan, old, new, source_url} — только изменения у вендора с датой
         и ссылкой на первоисточник (не наши правки карточек).

Цены не зависят от языка, поэтому строка одна на инструмент; подписи и единицы
переводит генератор (generate-prices-page.py). Когда при сверке карточки меняется
цена — правится и карточка (tools), и эта строка, а в history добавляется запись.

    python3 scripts/prices.py check   → проверка черновика
    python3 scripts/prices.py sql     → scripts/prices_<дата>.sql для run_sql.py
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DRAFT = os.path.join(HERE, 'drafts', 'prices', 'prices.json')
UNITS = {'mo', 'user_mo', 'sec', 'mtok', 'usage'}   # sec — секунда видео, mtok — 1 млн токенов API
NOTES = {'annual_only', 'monthly_only', 'contact_sales', 'min_seats', 'student'}
DATE = re.compile(r'^20\d\d-\d\d-\d\d$')
LATIN = re.compile(r'^[\x20-\x7eÀ-ɏ’]+$')

CREATE = """CREATE TABLE IF NOT EXISTS pricing (
  slug text PRIMARY KEY,
  sort int NOT NULL DEFAULT 0,
  source_url text NOT NULL,
  plans jsonb NOT NULL,
  history jsonb NOT NULL DEFAULT '[]'::jsonb,
  checked date NOT NULL,
  published boolean NOT NULL DEFAULT true
);
ALTER TABLE pricing ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS "public read published pricing" ON pricing;
CREATE POLICY "public read published pricing" ON pricing FOR SELECT USING (published);
GRANT SELECT ON pricing TO anon, authenticated;
NOTIFY pgrst, 'reload schema';
"""


def load():
    return json.load(open(DRAFT, encoding='utf-8'))


def check(rows):
    errs, seen = [], set()
    for r in rows:
        s = r.get('slug', '?')
        e = lambda m: errs.append(f'{s}: {m}')
        if s in seen:
            e('повтор slug')
        seen.add(s)
        if not str(r.get('source_url', '')).startswith('https://'):
            e('нет source_url')
        if not DATE.match(str(r.get('checked', ''))):
            e('нет даты checked')
        plans = r.get('plans') or []
        if not plans:
            e('нет тарифов')
        for p in plans:
            n = p.get('name', '')
            if not n or not LATIN.match(n):
                e(f'название тарифа «{n}» — нужно латиницей')
            if p.get('unit') not in UNITS:
                e(f'{n}: unit «{p.get("unit")}»')
            usd = p.get('usd')
            if usd is not None and not isinstance(usd, (int, float)):
                e(f'{n}: usd не число')
            if p.get('unit') == 'usage' and not p.get('usage'):
                e(f'{n}: для usage нужна строка usage')
            if usd is None and p.get('unit') != 'usage' and p.get('note') != 'contact_sales':
                e(f'{n}: нет цены и не contact_sales')
            if p.get('note') and p['note'] not in NOTES:
                e(f'{n}: note «{p["note"]}»')
            a = p.get('annual_usd')
            if a is not None and (not isinstance(a, (int, float)) or (usd and a > usd)):
                e(f'{n}: annual_usd {a} при usd {usd}')
        for h in r.get('history') or []:
            if not DATE.match(str(h.get('date', ''))):
                e(f'history: дата «{h.get("date")}»')
            if not str(h.get('source_url', '')).startswith('http'):
                e(f'history {h.get("date")}: нет ссылки на первоисточник')
            if h.get('old') is None and h.get('new') is None:
                e(f'history {h.get("date")}: пусто old и new')
            if str(h.get('date', '')) > datetime.date.today().isoformat():
                e(f'history {h.get("date")}: дата в будущем')
    return errs


def q(v):
    return "$t$" + v + "$t$"


def sql(rows):
    out = ['-- Цены подписок для /ai-pricing.html (scripts/prices.py). Идемпотентно.\n\n', CREATE, '\n']
    out.append('UPDATE pricing SET published = false WHERE slug NOT IN ('
               + ', '.join(q(r['slug']) for r in rows) + ');\n')
    for i, r in enumerate(rows):
        plans = json.dumps(r['plans'], ensure_ascii=False)
        hist = json.dumps(sorted(r.get('history') or [], key=lambda h: h['date'], reverse=True), ensure_ascii=False)
        out.append('INSERT INTO pricing (slug, sort, source_url, plans, history, checked, published)\n'
                   f"VALUES ({q(r['slug'])}, {i}, {q(r['source_url'])}, {q(plans)}::jsonb, {q(hist)}::jsonb, "
                   f"'{r['checked']}', true)\n"
                   'ON CONFLICT (slug) DO UPDATE SET sort = EXCLUDED.sort, source_url = EXCLUDED.source_url, '
                   'plans = EXCLUDED.plans, history = EXCLUDED.history, checked = EXCLUDED.checked, published = true;\n')
    path = os.path.join(HERE, f'prices_{datetime.date.today().isoformat()}.sql')
    open(path, 'w', encoding='utf-8').write(''.join(out))
    print(f'  scripts/{os.path.basename(path)}: {len(rows)} инструментов')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd not in ('check', 'sql'):
        sys.exit(__doc__)
    rows = load()
    errs = check(rows)
    for x in errs:
        print('  ✗', x)
    if errs:
        sys.exit(f'{len(errs)} ошибок — исправить черновик')
    print(f'  ок: {len(rows)} инструментов, {sum(len(r["plans"]) for r in rows)} тарифов, '
          f'{sum(len(r.get("history") or []) for r in rows)} изменений цен')
    if cmd == 'sql':
        sql(rows)


if __name__ == '__main__':
    main()
