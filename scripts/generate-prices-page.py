#!/usr/bin/env python3
"""Страница «Цены подписок на нейросети»: /ai-pricing.html на 8 языках.

Тарифы и история изменений — из таблицы pricing (scripts/prices.py), названия,
категории и иконки — из tools, подписи разделов — из js/i18n.js (cat.*).
Цены одни на все языки; генератор переводит только подписи и единицы.

Зачем страница: на наши карточки уже ссылаются блогеры как на источник цен.
Сводная таблица с датой сверки и журналом изменений — то, что цитируют чаще всего.

Шапка и подвал — как у страниц «ИИ для…», поэтому запускать после
generate-pages.py и generate-lang-tool-pages.py.
"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import sbread


def _load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), os.path.join(HERE, f'{name}.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


af = _load('generate-ai-for-pages')
sc = _load('generate-static-content')
SITE, LANGS, esc, pre = af.SITE, af.LANGS, af.esc, af.pre
PATH = 'ai-pricing.html'
CAT_ORDER = ['chat', 'code', 'image', 'video', 'voice', 'design', 'writing', 'productivity', 'presentations',
             'research', 'agents', 'nocode', 'data', 'marketing', 'education', 'jobs', 'business-investment']
FAQ_TOOLS = ['chatgpt', 'claude', 'gemini', 'cursor', 'midjourney']

UI = {
    'en': dict(
        ch_ren='{tool}: {from_} renamed to {plan}, price unchanged ({new})', ch_ren_price='{tool}: {from_} {old} → {plan} {new}', yr=' (billed yearly)',
        title='AI Subscription Prices {year}: ChatGPT, Claude, Gemini', h1='AI subscription prices', crumb='AI prices',
        meta='Current prices of {n} AI tools in one table: ChatGPT, Claude, Gemini, Cursor, Midjourney and more. Checked on vendor sites twice a week, with a change log.',
        lead="Plans and monthly prices of {n} popular AI tools, each checked against the vendor's own pricing page. Prices are in US dollars before tax; some vendors charge differently by country. We re-check them twice a week and log every change below.",
        checked='Last checked {date}', changes_h='Recent price changes', more_changes='Earlier changes',
        ch_new='{tool}: new plan {plan}, {new}', ch_gone='{tool}: plan {plan} removed (was {old})', ch_price='{tool} {plan}: {old} → {new}',
        src='source', th_tool='Tool', th_plan='Plan', th_price='Price', th_year='Billed yearly',
        free='Free', from_='from {p}', mo='/mo', user_mo='/user/mo', sec='/sec', mtok='/1M tokens', custom='Custom pricing',
        notes=dict(annual_only='billed yearly only', monthly_only='monthly only', min_seats='minimum seats', student='students'),
        official='Official pricing ↗', checked_on='checked {date}', jump='Jump to',
        cite_h='Using these prices', cite_p='You can quote this table in articles, posts and research. Please link to this page as the source:',
        cite_line='Source: AItoolFit, “AI subscription prices”, checked {date}. {url}', copy='Copy', copied='Copied',
        faq_h='FAQ', cost_q='How much does {name} cost?', cost_a='{name} pricing: {plans}. Checked {date} on the official pricing page.',
        free_q='Which of these AI tools have a free plan?', free_a='A free plan is available for {list}. Free plans usually come with usage limits.',
        upd_q='How often are these prices updated?',
        upd_a="Twice a week. Each tool is re-checked on the vendor's own pricing page, and every change goes to “Recent price changes” with a link to the vendor's announcement.",),
    'ru': dict(
        ch_ren='{tool}: тариф {from_} переименован в {plan}, цена прежняя ({new})', ch_ren_price='{tool}: {from_} {old} → {plan} {new}', yr=' (при оплате за год)',
        title='Цены на нейросети {year}: ChatGPT, Claude, Gemini', h1='Цены подписок на нейросети', crumb='Цены на нейросети',
        meta='Актуальные цены популярных нейросетей в одной таблице: ChatGPT, Claude, Gemini, Cursor, Midjourney и другие. Сверяем с сайтами разработчиков дважды в неделю.',
        lead='Тарифы и месячные цены популярных AI-инструментов в одной таблице — каждый сверен со страницей цен на сайте разработчика. Цены в долларах США без налогов; в некоторых странах они отличаются. Перепроверяем дважды в неделю, а каждое изменение записываем ниже.',
        checked='Проверено {date}', changes_h='Последние изменения цен', more_changes='Более ранние изменения',
        ch_new='{tool}: новый тариф {plan}, {new}', ch_gone='{tool}: тариф {plan} убран (был {old})', ch_price='{tool} {plan}: {old} → {new}',
        src='источник', th_tool='Инструмент', th_plan='Тариф', th_price='Цена', th_year='При оплате за год',
        free='Бесплатно', from_='от {p}', mo='/мес', user_mo='/польз./мес', sec='/сек', mtok='/1 млн токенов', custom='Цена по запросу',
        notes=dict(annual_only='только оплата за год', monthly_only='только помесячно', min_seats='есть минимум мест', student='для студентов'),
        official='Цены на сайте ↗', checked_on='проверено {date}', jump='Перейти к разделу',
        cite_h='Как использовать эти цены', cite_p='Таблицу можно цитировать в статьях, постах и исследованиях. Пожалуйста, указывайте ссылку на эту страницу как на источник:',
        cite_line='Источник: AItoolFit, «Цены подписок на нейросети», проверено {date}. {url}', copy='Копировать', copied='Скопировано',
        faq_h='Частые вопросы', cost_q='Сколько стоит {name}?', cost_a='Тарифы {name}: {plans}. Проверено {date} на официальной странице цен.',
        free_q='У каких нейросетей из списка есть бесплатный план?', free_a='Бесплатный план есть у {list}. На бесплатных планах обычно есть лимиты.',
        upd_q='Как часто обновляются цены?',
        upd_a='Дважды в неделю. Каждый инструмент перепроверяем на странице цен разработчика, а каждое изменение попадает в «Последние изменения цен» со ссылкой на объявление компании.',),
    'ua': dict(
        ch_ren='{tool}: тариф {from_} перейменовано на {plan}, ціна та сама ({new})', ch_ren_price='{tool}: {from_} {old} → {plan} {new}', yr=' (при оплаті за рік)',
        title='Ціни на нейромережі {year}: ChatGPT, Claude, Gemini', h1='Ціни підписок на нейромережі', crumb='Ціни на нейромережі',
        meta='Актуальні ціни популярних нейромереж в одній таблиці: ChatGPT, Claude, Gemini, Cursor, Midjourney та інші. Звіряємо із сайтами розробників двічі на тиждень.',
        lead='Тарифи та місячні ціни популярних ШІ-інструментів в одній таблиці — кожен звірено зі сторінкою цін на сайті розробника. Ціни в доларах США без податків; у деяких країнах вони відрізняються. Перевіряємо двічі на тиждень, а кожну зміну записуємо нижче.',
        checked='Перевірено {date}', changes_h='Останні зміни цін', more_changes='Раніші зміни',
        ch_new='{tool}: новий тариф {plan}, {new}', ch_gone='{tool}: тариф {plan} прибрано (був {old})', ch_price='{tool} {plan}: {old} → {new}',
        src='джерело', th_tool='Інструмент', th_plan='Тариф', th_price='Ціна', th_year='При оплаті за рік',
        free='Безкоштовно', from_='від {p}', mo='/міс', user_mo='/корист./міс', sec='/с', mtok='/1 млн токенів', custom='Ціна за запитом',
        notes=dict(annual_only='лише оплата за рік', monthly_only='лише помісячно', min_seats='є мінімум місць', student='для студентів'),
        official='Ціни на сайті ↗', checked_on='перевірено {date}', jump='Перейти до розділу',
        cite_h='Як використовувати ці ціни', cite_p='Таблицю можна цитувати в статтях, дописах і дослідженнях. Будь ласка, вказуйте посилання на цю сторінку як на джерело:',
        cite_line='Джерело: AItoolFit, «Ціни підписок на нейромережі», перевірено {date}. {url}', copy='Копіювати', copied='Скопійовано',
        faq_h='Часті питання', cost_q='Скільки коштує {name}?', cost_a='Тарифи {name}: {plans}. Перевірено {date} на офіційній сторінці цін.',
        free_q='Які нейромережі зі списку мають безкоштовний план?', free_a='Безкоштовний план є в {list}. На безкоштовних планах зазвичай є ліміти.',
        upd_q='Як часто оновлюються ціни?',
        upd_a='Двічі на тиждень. Кожен інструмент перевіряємо на сторінці цін розробника, а кожна зміна потрапляє в «Останні зміни цін» із посиланням на оголошення компанії.',),
    'es': dict(
        ch_ren='{tool}: el plan {from_} pasa a llamarse {plan}, mismo precio ({new})', ch_ren_price='{tool}: {from_} {old} → {plan} {new}', yr=' (pago anual)',
        title='Precios de IA {year}: ChatGPT, Claude, Gemini y más', h1='Precios de las suscripciones de IA', crumb='Precios de IA',
        meta='Precios actuales de {n} herramientas de IA en una tabla: ChatGPT, Claude, Gemini, Cursor, Midjourney y más. Verificados en la web oficial dos veces por semana.',
        lead='Planes y precios mensuales de {n} herramientas de IA populares, cada uno verificado en la página de precios de su empresa. Precios en dólares estadounidenses sin impuestos; en algunos países son distintos. Los revisamos dos veces por semana y anotamos cada cambio abajo.',
        checked='Verificado el {date}', changes_h='Cambios de precio recientes', more_changes='Cambios anteriores',
        ch_new='{tool}: nuevo plan {plan}, {new}', ch_gone='{tool}: se retira el plan {plan} (costaba {old})', ch_price='{tool} {plan}: {old} → {new}',
        src='fuente', th_tool='Herramienta', th_plan='Plan', th_price='Precio', th_year='Pago anual',
        free='Gratis', from_='desde {p}', mo='/mes', user_mo='/usuario/mes', sec='/s', mtok='/1 M de tokens', custom='Precio a consultar',
        notes=dict(annual_only='solo pago anual', monthly_only='solo mensual', min_seats='mínimo de usuarios', student='estudiantes'),
        official='Precios oficiales ↗', checked_on='verificado el {date}', jump='Ir a',
        cite_h='Cómo usar estos precios', cite_p='Puedes citar esta tabla en artículos, publicaciones e investigaciones. Enlaza esta página como fuente:',
        cite_line='Fuente: AItoolFit, «Precios de las suscripciones de IA», verificado el {date}. {url}', copy='Copiar', copied='Copiado',
        faq_h='Preguntas frecuentes', cost_q='¿Cuánto cuesta {name}?', cost_a='Planes de {name}: {plans}. Verificado el {date} en la página oficial de precios.',
        free_q='¿Qué herramientas de IA de la lista tienen plan gratuito?', free_a='Tienen plan gratuito {list}. Los planes gratuitos suelen tener límites de uso.',
        upd_q='¿Cada cuánto se actualizan los precios?',
        upd_a='Dos veces por semana. Revisamos cada herramienta en la página de precios de su empresa y cada cambio pasa a «Cambios de precio recientes» con un enlace al anuncio oficial.',),
    'de': dict(
        ch_ren='{tool}: Tarif {from_} heißt jetzt {plan}, Preis unverändert ({new})', ch_ren_price='{tool}: {from_} {old} → {plan} {new}', yr=' (bei jährlicher Zahlung)',
        title='KI-Abo-Preise {year}: ChatGPT, Claude, Gemini & Co.', h1='Preise für KI-Abos', crumb='KI-Preise',
        meta='Aktuelle Preise von {n} KI-Tools in einer Tabelle: ChatGPT, Claude, Gemini, Cursor, Midjourney und mehr. Zweimal pro Woche auf den Anbieterseiten geprüft.',
        lead='Tarife und Monatspreise von {n} beliebten KI-Tools, jeweils mit der Preisseite des Anbieters abgeglichen. Preise in US-Dollar ohne Steuern; in manchen Ländern weichen sie ab. Wir prüfen zweimal pro Woche und halten jede Änderung unten fest.',
        checked='Geprüft am {date}', changes_h='Aktuelle Preisänderungen', more_changes='Frühere Änderungen',
        ch_new='{tool}: neuer Tarif {plan}, {new}', ch_gone='{tool}: Tarif {plan} entfällt (vorher {old})', ch_price='{tool} {plan}: {old} → {new}',
        src='Quelle', th_tool='Tool', th_plan='Tarif', th_price='Preis', th_year='Bei jährlicher Zahlung',
        free='Kostenlos', from_='ab {p}', mo='/Monat', user_mo='/Nutzer/Monat', sec='/Sek.', mtok='/1 Mio. Tokens', custom='Preis auf Anfrage',
        notes=dict(annual_only='nur jährlich', monthly_only='nur monatlich', min_seats='Mindestanzahl Nutzer', student='für Studierende'),
        official='Offizielle Preise ↗', checked_on='geprüft am {date}', jump='Springen zu',
        cite_h='Diese Preise verwenden', cite_p='Du kannst diese Tabelle in Artikeln, Beiträgen und Analysen zitieren. Bitte verlinke diese Seite als Quelle:',
        cite_line='Quelle: AItoolFit, „Preise für KI-Abos“, geprüft am {date}. {url}', copy='Kopieren', copied='Kopiert',
        faq_h='Häufige Fragen', cost_q='Was kostet {name}?', cost_a='Tarife von {name}: {plans}. Geprüft am {date} auf der offiziellen Preisseite.',
        free_q='Welche dieser KI-Tools haben einen Gratis-Plan?', free_a='Einen Gratis-Plan haben {list}. Gratis-Pläne sind meist begrenzt.',
        upd_q='Wie oft werden die Preise aktualisiert?',
        upd_a='Zweimal pro Woche. Jedes Tool wird auf der Preisseite des Anbieters neu geprüft, und jede Änderung landet mit Link zur Ankündigung unter „Aktuelle Preisänderungen“.',),
    'fr': dict(
        ch_ren="{tool} : l'offre {from_} devient {plan}, prix inchangé ({new})", ch_ren_price='{tool} : {from_} {old} → {plan} {new}', yr=' (paiement annuel)',
        title='Prix des IA {year} : ChatGPT, Claude, Gemini et plus', h1='Prix des abonnements IA', crumb='Prix des IA',
        meta="Prix actuels de {n} outils d'IA dans un seul tableau : ChatGPT, Claude, Gemini, Cursor, Midjourney et plus. Vérifiés deux fois par semaine.",
        lead="Offres et prix mensuels de {n} outils d'IA populaires, chacun vérifié sur la page tarifs de l'éditeur. Prix en dollars américains hors taxes ; ils varient dans certains pays. Nous les revérifions deux fois par semaine et notons chaque changement ci-dessous.",
        checked='Vérifié le {date}', changes_h='Derniers changements de prix', more_changes='Changements plus anciens',
        ch_new='{tool} : nouvelle offre {plan}, {new}', ch_gone='{tool} : offre {plan} supprimée (était à {old})', ch_price='{tool} {plan} : {old} → {new}',
        src='source', th_tool='Outil', th_plan='Offre', th_price='Prix', th_year='Paiement annuel',
        free='Gratuit', from_='à partir de {p}', mo='/mois', user_mo='/utilisateur/mois', sec='/s', mtok='/1 M de tokens', custom='Sur devis',
        notes=dict(annual_only='paiement annuel uniquement', monthly_only='mensuel uniquement', min_seats="nombre minimum d'utilisateurs", student='étudiants'),
        official='Tarifs officiels ↗', checked_on='vérifié le {date}', jump='Aller à',
        cite_h='Utiliser ces prix', cite_p='Vous pouvez citer ce tableau dans vos articles, publications et études. Merci de mettre un lien vers cette page comme source :',
        cite_line='Source : AItoolFit, « Prix des abonnements IA », vérifié le {date}. {url}', copy='Copier', copied='Copié',
        faq_h='Questions fréquentes', cost_q='Combien coûte {name} ?', cost_a='Offres de {name} : {plans}. Vérifié le {date} sur la page tarifs officielle.',
        free_q="Quels outils d'IA de la liste ont une offre gratuite ?", free_a="Une offre gratuite existe pour {list}. Les offres gratuites sont généralement limitées.",
        upd_q='À quelle fréquence les prix sont-ils mis à jour ?',
        upd_a="Deux fois par semaine. Chaque outil est revérifié sur la page tarifs de l'éditeur, et chaque changement apparaît dans « Derniers changements de prix » avec un lien vers l'annonce officielle.",),
    'pt': dict(
        ch_ren='{tool}: o plano {from_} passa a se chamar {plan}, mesmo preço ({new})', ch_ren_price='{tool}: {from_} {old} → {plan} {new}', yr=' (pagamento anual)',
        title='Preços de IA {year}: ChatGPT, Claude, Gemini e mais', h1='Preços das assinaturas de IA', crumb='Preços de IA',
        meta='Preços atuais de {n} ferramentas de IA em uma tabela: ChatGPT, Claude, Gemini, Cursor, Midjourney e mais. Conferidos no site oficial duas vezes por semana.',
        lead='Planos e preços mensais de {n} ferramentas de IA populares, cada um conferido na página de preços da empresa. Preços em dólares americanos sem impostos; em alguns países eles variam. Conferimos duas vezes por semana e registramos cada mudança abaixo.',
        checked='Conferido em {date}', changes_h='Mudanças de preço recentes', more_changes='Mudanças anteriores',
        ch_new='{tool}: novo plano {plan}, {new}', ch_gone='{tool}: plano {plan} removido (custava {old})', ch_price='{tool} {plan}: {old} → {new}',
        src='fonte', th_tool='Ferramenta', th_plan='Plano', th_price='Preço', th_year='Pagamento anual',
        free='Grátis', from_='a partir de {p}', mo='/mês', user_mo='/usuário/mês', sec='/s', mtok='/1 M de tokens', custom='Preço sob consulta',
        notes=dict(annual_only='só pagamento anual', monthly_only='só mensal', min_seats='mínimo de usuários', student='estudantes'),
        official='Preços oficiais ↗', checked_on='conferido em {date}', jump='Ir para',
        cite_h='Como usar estes preços', cite_p='Você pode citar esta tabela em artigos, posts e pesquisas. Coloque um link para esta página como fonte:',
        cite_line='Fonte: AItoolFit, “Preços das assinaturas de IA”, conferido em {date}. {url}', copy='Copiar', copied='Copiado',
        faq_h='Perguntas frequentes', cost_q='Quanto custa o {name}?', cost_a='Planos do {name}: {plans}. Conferido em {date} na página oficial de preços.',
        free_q='Quais ferramentas de IA da lista têm plano gratuito?', free_a='Têm plano gratuito: {list}. Planos gratuitos costumam ter limites de uso.',
        upd_q='Com que frequência os preços são atualizados?',
        upd_a='Duas vezes por semana. Cada ferramenta é conferida na página de preços da empresa, e cada mudança entra em «Mudanças de preço recentes» com link para o anúncio oficial.',),
    'he': dict(
        ch_ren='{tool}: התוכנית {from_} שונתה ל־{plan}, המחיר לא השתנה ({new})', ch_ren_price='{tool}: {from_} {old} ← {plan} {new}', yr=' (בתשלום שנתי)',
        title='מחירי מנויי AI {year}: ChatGPT, Claude, Gemini ועוד', h1='מחירי מנויים לכלי AI', crumb='מחירי AI',
        meta='המחירים העדכניים של {n} כלי AI בטבלה אחת: ChatGPT, Claude, Gemini, Cursor, Midjourney ועוד. נבדקים מול אתרי החברות פעמיים בשבוע, עם יומן של כל שינוי במחיר.',
        lead='תוכניות ומחירים חודשיים של {n} כלי AI פופולריים, כל אחד נבדק מול עמוד המחירים באתר החברה. המחירים בדולר אמריקאי לפני מס; במדינות מסוימות הם שונים. אנחנו בודקים אותם מחדש פעמיים בשבוע ורושמים כל שינוי למטה.',
        checked='נבדק ב־{date}', changes_h='שינויי מחיר אחרונים', more_changes='שינויים קודמים',
        ch_new='{tool}: תוכנית חדשה {plan}, {new}', ch_gone='{tool}: התוכנית {plan} הוסרה (עלתה {old})', ch_price='{tool} {plan}: {old} ← {new}',
        src='מקור', th_tool='כלי', th_plan='תוכנית', th_price='מחיר', th_year='בתשלום שנתי',
        free='חינם', from_='החל מ־{p}', mo='/חודש', user_mo='/משתמש/חודש', sec='/שנייה', mtok='/מיליון טוקנים', custom='מחיר לפי פנייה',
        notes=dict(annual_only='תשלום שנתי בלבד', monthly_only='חודשי בלבד', min_seats='מינימום משתמשים', student='לסטודנטים'),
        official='מחירים רשמיים ↗', checked_on='נבדק ב־{date}', jump='מעבר אל',
        cite_h='שימוש במחירים האלה', cite_p='אפשר לצטט את הטבלה בכתבות, בפוסטים ובמחקרים. נשמח לקישור לעמוד הזה כמקור:',
        cite_line='מקור: AItoolFit, „מחירי מנויים לכלי AI“, נבדק ב־{date}. {url}', copy='העתקה', copied='הועתק',
        faq_h='שאלות נפוצות', cost_q='כמה עולה {name}?', cost_a='התוכניות של {name}: {plans}. נבדק ב־{date} בעמוד המחירים הרשמי.',
        free_q='לאילו כלי AI ברשימה יש תוכנית חינמית?', free_a='יש תוכנית חינמית ל־{list}. בתוכניות חינמיות יש בדרך כלל מגבלות שימוש.',
        upd_q='באיזו תדירות המחירים מתעדכנים?',
        upd_a='פעמיים בשבוע. כל כלי נבדק מחדש בעמוד המחירים של החברה, וכל שינוי נכנס ל„שינויי מחיר אחרונים“ עם קישור להודעה הרשמית.',),
}

CSS = """
.pr-page{max-width:980px}
.pr-page [id^="t-"],.pr-page [id^="cat-"]{scroll-margin-top:84px}
.pr-lead{color:var(--text2);font-size:16px;line-height:1.65;margin-bottom:.75rem;max-width:760px}
.pr-jump{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 1.5rem}
.pr-changes{list-style:none;margin:0;padding:0;background:var(--bg2);border:1px solid var(--border);border-radius:14px}
.pr-changes li{padding:10px 16px;border-top:1px solid var(--border);font-size:14px;color:var(--text2);line-height:1.5}
.pr-changes li:first-child{border-top:none}
.pr-changes time{color:var(--text3);font-size:13px;margin-inline-end:8px;white-space:nowrap}
.pr-changes a{color:var(--text3);font-size:12px;text-decoration:underline;margin-inline-start:6px}
.pr-changes details summary{cursor:pointer;padding:10px 16px;color:var(--text3);font-size:13px;border-top:1px solid var(--border)}
.pr-wrap{overflow-x:auto;border:1px solid var(--border);border-radius:14px;background:var(--bg2)}
table.pr{width:100%;border-collapse:collapse;font-size:14px}
table.pr th{text-align:start;font-weight:500;color:var(--text3);font-size:12px;padding:10px 12px;border-bottom:1px solid var(--border2)}
table.pr td{padding:8px 12px;border-top:1px solid var(--border);vertical-align:top;color:var(--text2)}
table.pr tr.pr-first td{border-top:1px solid var(--border2)}
table.pr tbody tr:first-child td{border-top:none}
td.pr-tool{min-width:150px}
.pr-tool-in{display:flex;gap:10px;align-items:flex-start}
.pr-tool img{width:28px;height:28px;border-radius:7px;background:#fff;padding:2px;flex-shrink:0}
.pr-name{font-family:var(--font-display);font-weight:600;color:var(--text);font-size:15px}
.pr-meta{font-size:12px;color:var(--text3);margin-top:3px;line-height:1.5}
.pr-meta a{color:var(--text3);text-decoration:underline}
td.pr-plan{color:var(--text);font-weight:500}
td.pr-price{white-space:nowrap;color:var(--text);font-variant-numeric:tabular-nums}
td.pr-price .pr-free{color:var(--green)}
.pr-note{display:block;font-size:12px;color:var(--text3);white-space:normal}
.pr-yr-m{display:none}
.pr-cite{background:var(--bg2);border:1px solid var(--border);border-radius:14px;padding:1rem 1.25rem;margin-top:2.25rem}
.pr-cite p{color:var(--text2);font-size:14px;line-height:1.6;margin-bottom:10px}
.pr-cite-row{display:flex;gap:8px;align-items:stretch}
.pr-cite code{flex:1;min-width:0;background:var(--bg);border:1px solid var(--border2);border-radius:10px;padding:10px 12px;font-size:13px;color:var(--text);white-space:normal;word-break:break-word}
.pr-cite button{background:var(--bg3);border:1px solid var(--border2);border-radius:10px;color:var(--text);padding:0 14px;cursor:pointer;font-size:13px}
@media(max-width:600px){.pr-yr{display:none}.pr-yr-m{display:block}table.pr{font-size:13px}table.pr th,table.pr td{padding:7px 8px}td.pr-tool{min-width:110px}
.pr-tool img{display:none}.pr-cite-row{flex-direction:column}.pr-cite button{padding:10px}}
"""

COPY_JS = """<script>
document.querySelectorAll('.pr-cite button').forEach(b=>b.addEventListener('click',()=>{
  navigator.clipboard.writeText(b.previousElementSibling.textContent).then(()=>{const t=b.textContent;b.textContent=b.dataset.ok;setTimeout(()=>b.textContent=t,1500);});
}));
</script>"""


def money(v, cur=None):
    sym = '€' if cur == 'EUR' else '£' if cur == 'GBP' else '$'
    s = f'{v:.2f}' if isinstance(v, float) and v != int(v) else f'{int(v)}'
    return f'{sym}{s}'


def price(p, u, compact=False):
    """Цена тарифа текстом: '$20/mo', 'Free', 'from $8/user/mo', 'Custom pricing'."""
    if p.get('unit') == 'usage':
        return p.get('usage') or u['custom']
    if p.get('usd') is None:
        return u['custom']
    if p['usd'] == 0:
        return u['free']
    s = money(p['usd'], p.get('cur')) + u[p['unit']]
    return u['from_'].format(p=s) if p.get('from') else s


def yearly(p, u):
    a = p.get('annual_usd')
    if a is None or p.get('usd') in (None, 0):
        return ''
    return money(a, p.get('cur')) + u[p['unit']]


def loc(s, u):
    """'$20/mo', '$25/user/mo' из истории — единицы на языке страницы."""
    return s.replace('/user/mo', u['user_mo']).replace('/mo', u['mo']) if s else s


def change_line(h, name, u):
    """HTML строки журнала. Названия и цены — в <bdi>: на иврите латиница и «$80/חודש»
    без изоляции перемешивались с соседними словами."""
    b = lambda v: f'<bdi dir="ltr">{esc(v)}</bdi>' if v else ''
    yr = esc(u['yr']) if h.get('yearly') else ''
    old, new = loc(h.get('old'), u), loc(h.get('new'), u)
    v = dict(tool=b(name), plan=b(h['plan']), old=b(old), new=b(new), from_=b(h.get('renamed_from')))
    if h.get('renamed_from'):
        t = u['ch_ren'] if old == new else u['ch_ren_price']
    elif old is None:
        t = u['ch_new']
    elif new is None:
        t = u['ch_gone']
    else:
        t = u['ch_price']
    # шаблон экранируем по частям, подставленные значения уже в <bdi>
    parts = re.split(r'(\{\w+\})', t)
    return ''.join(v[p[1:-1]] if re.fullmatch(r'\{\w+\}', p) else esc(p) for p in parts) + (yr if not old is None and not new is None or h.get('renamed_from') else '')


def page(lang, rows, T, labels, header, footer):
    u, a = UI[lang], af.UI[lang]
    p = pre(lang)
    rows = [r for r in rows if r['slug'] in T]
    n = len(rows)
    checked = max(r['checked'] for r in rows)
    year = checked[:4]
    title = u['title'].format(year=year) + ' | AItoolFit'
    url = f'{SITE}{p}/{PATH}'

    # журнал изменений: свежие сверху, первые 8 видны, остальные под «Более ранние»
    hist = sorted(((h, r['slug']) for r in rows for h in r.get('history') or []), key=lambda x: x[0]['date'], reverse=True)
    li = [f'<li><time datetime="{h["date"]}">{h["date"]}</time> {change_line(h, T[s]["name"], u)}'
          f'<a href="{esc(h["source_url"])}" target="_blank" rel="noopener">{esc(u["src"])}</a></li>' for h, s in hist]
    changes = ''
    if li:
        rest = f'<li><details><summary>{esc(u["more_changes"])}</summary><ul class="pr-changes">{"".join(li[8:])}</ul></details></li>' if len(li) > 8 else ''
        changes = f'<h2 class="sec">{esc(u["changes_h"])}</h2>\n  <ul class="pr-changes">{"".join(li[:8])}{rest}</ul>'

    by_cat = {}
    for r in rows:
        by_cat.setdefault(T[r['slug']]['category'], []).append(r)
    cats = [c for c in CAT_ORDER if c in by_cat] + [c for c in by_cat if c not in CAT_ORDER]

    sections = []
    for c in cats:
        body = []
        for r in by_cat[c]:
            t = T[r['slug']]
            plans = r['plans']
            for i, pl in enumerate(plans):
                cls = ' class="pr-first"' if i == 0 else ''
                tool = ''
                if i == 0:
                    tool = (f'<td class="pr-tool" rowspan="{len(plans)}" id="t-{r["slug"]}"><div class="pr-tool-in">'
                            f'<img src="https://www.google.com/s2/favicons?domain={esc(t["domain"] or "")}&sz=64" alt="" width="28" height="28" loading="lazy">'
                            f'<div><a class="pr-name" href="{p}/tools/{r["slug"]}.html">{esc(t["name"])}</a>'
                            f'<div class="pr-meta">{esc(u["checked_on"].format(date=r["checked"]))}<br>'
                            f'<a href="{esc(r["source_url"])}" target="_blank" rel="noopener">{esc(u["official"])}</a></div></div></div></td>')
                pr = price(pl, u)
                pr_html = f'<span class="pr-free">{esc(pr)}</span>' if pl.get('usd') == 0 and pl.get('unit') != 'usage' else f'<bdi dir="ltr">{esc(pr)}</bdi>'
                note = u['notes'].get(pl.get('note') or '', '')
                if note:
                    pr_html += f'<span class="pr-note">{esc(note)}</span>'
                if yearly(pl, u):   # на телефоне колонка «за год» скрыта — показываем под ценой
                    pr_html += f'<span class="pr-note pr-yr-m">{esc(u["th_year"])}: <bdi dir="ltr">{esc(yearly(pl, u))}</bdi></span>'
                body.append(f'<tr{cls}>{tool}<td class="pr-plan">{esc(pl["name"])}</td><td class="pr-price">{pr_html}</td>'
                            f'<td class="pr-price pr-yr"><bdi dir="ltr">{esc(yearly(pl, u))}</bdi></td></tr>')
        sections.append(f'''
  <h2 class="sec" id="cat-{c}">{esc(labels.get(c, c))}</h2>
  <div class="pr-wrap"><table class="pr">
    <thead><tr><th>{esc(u['th_tool'])}</th><th>{esc(u['th_plan'])}</th><th>{esc(u['th_price'])}</th><th class="pr-yr">{esc(u['th_year'])}</th></tr></thead>
    <tbody>{''.join(body)}</tbody>
  </table></div>''')
    jump = ''.join(f'<a class="rel-chip" href="#cat-{c}">{esc(labels.get(c, c))}</a>' for c in cats)

    def plans_text(r):
        return '; '.join(f'{x["name"]} — {price(x, u)}' for x in r['plans'])
    faq = [(u['cost_q'].format(name=T[s]['name']),
            u['cost_a'].format(name=T[s]['name'], plans=plans_text(r), date=r['checked']))
           for s in FAQ_TOOLS for r in rows if r['slug'] == s]
    free = [T[r['slug']]['name'] for r in rows if any(x.get('usd') == 0 and x.get('unit') != 'usage' for x in r['plans'])]
    if free:
        faq.append((u['free_q'], u['free_a'].format(list=af.join(free, lang))))
    faq.append((u['upd_q'], u['upd_a']))
    faq_html = ''.join(f'<details class="faq-item"{" open" if i == 0 else ""}><summary>{esc(q)}</summary><div>{esc(ans)}</div></details>'
                       for i, (q, ans) in enumerate(faq))

    cite = u['cite_line'].format(date=checked, url=url)
    meta = u['meta'].format(n=n)
    ld = [
        {'@context': 'https://schema.org', '@type': 'Dataset', 'name': u['h1'], 'description': u['lead'].format(n=n),
         'url': url, 'dateModified': checked, 'inLanguage': af.HREFLANG.get(lang, lang), 'isAccessibleForFree': True,
         'creator': {'@type': 'Organization', 'name': 'AItoolFit', 'url': f'{SITE}/'},
         'variableMeasured': ['Plan', 'Monthly price (USD)', 'Monthly price billed yearly (USD)'],
         'keywords': [T[r['slug']]['name'] for r in rows[:20]]},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': ans}} for q, ans in faq]},
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': a['home'], 'item': f'{SITE}{p}/'},
            {'@type': 'ListItem', 'position': 2, 'name': u['crumb'], 'item': url}]},
    ]
    body = f'''{header}
<main class="af-page pr-page">
  <nav class="breadcrumb"><a href="{p}/">{esc(a['home'])}</a><span>›</span><span>{esc(u['crumb'])}</span></nav>
  <h1 class="af-h1">{esc(u['h1'])}</h1>
  <p class="pr-lead">{esc(u['lead'].format(n=n))}</p>
  <div class="af-meta">{esc(u['checked'].format(date=checked))}</div>
  <nav class="pr-jump" aria-label="{esc(u['jump'])}">{jump}</nav>
  {changes}
  {''.join(sections)}
  <div class="pr-cite">
    <h2 class="sec" style="margin-top:0">{esc(u['cite_h'])}</h2>
    <p>{esc(u['cite_p'])}</p>
    <div class="pr-cite-row"><code>{esc(cite)}</code><button type="button" data-ok="{esc(u['copied'])}">{esc(u['copy'])}</button></div>
  </div>
  <div class="finder-box">
    <p>{esc(a['finder_p'])}</p>
    <form class="finder-row" action="{p}/" method="get">
      <input name="q" aria-label="{esc(a['finder_p'])}">
      <button class="btn-visit" type="submit">{esc(a['finder_btn'])}</button>
    </form>
  </div>
  <h2 class="sec">{esc(u['faq_h'])}</h2>
  {faq_html}
</main>
{COPY_JS}
'''
    html = af.head(lang, title, meta, PATH, f'{SITE}/og-image.png', ld, LANGS).replace('</style>', CSS + '</style>', 1)
    return html + body + af.tail(footer)


def load():
    """Строки pricing по порядку sort; пусто — страница не собирается."""
    return sbread.get('pricing?published=eq.true&order=sort.asc&select=slug,source_url,plans,history,checked')


def main():
    rows = load()
    if not rows:
        sys.exit('pricing пуста — нечего собирать (scripts/prices.py sql → run_sql.py)')
    i18n = sc.parse_i18n()
    for lang in LANGS:
        tr = i18n.get(lang, {})
        labels = {c: tr.get(f'cat.{c}') or i18n['en'].get(f'cat.{c}') or c for c in CAT_ORDER}
        T = {t['slug']: t for t in sbread.get(f'tools?lang=eq.{lang}&published=eq.true&select=slug,name,domain,category')}
        missing = [r['slug'] for r in rows if r['slug'] not in T]
        if missing:
            print(f'  {lang}: нет опубликованной карточки — пропущены {missing}')
        header, footer = af.chrome(lang)
        header = header.replace('class="nav-link active" data-nav="ai-for.html"', 'class="nav-link" data-nav="ai-for.html"')
        out = os.path.join(ROOT, pre(lang).lstrip('/'), PATH)
        open(out, 'w', encoding='utf-8').write(page(lang, rows, T, labels, header, footer))
    print(f'Done — {PATH} на {len(LANGS)} языках, {len(rows)} инструментов')


if __name__ == '__main__':
    main()
