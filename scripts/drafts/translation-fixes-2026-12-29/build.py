"""Собирает SQL с исправлениями переводов из news1-3.py и cards.py, с проверкой тегов против EN."""
import json, os, re, runpy, sys
H=os.path.dirname(os.path.abspath(__file__)); S=os.path.join(H,'..','..'); sys.path.insert(0,S)
import sbread, news_story as ns
q=lambda s:"'"+s.replace("'","''")+"'"
out=[];bad=0
for f in('news1','news2','news3'):
    for slug,tr in runpy.run_path(f'{H}/{f}.py')['N'].items():
        rows={r['lang']:r for r in sbread.get(f'news?slug=eq.{slug}&select=lang,title,summary,body')}
        for l,b in tr.items():
            e=ns.check(l,rows['en'],{**rows[l],'body':b})
            nums=lambda t:sorted(set(re.findall(r'\d{2,}',re.sub(r'(?<=\d)[ .,\u00a0](?=\d{3}\b)','',re.sub('<[^>]+>','',t)))))
            miss=[x for x in nums(rows['en']['body']) if x not in nums(b)]
            if b.count('</p>')!=b.count('<p>') or b.count('</strong>')!=b.count('<strong>') or b.count('<h3>')!=rows['en']['body'].count('<h3>'): e.append('незакрытые теги')
            if l in('ru',) and re.search('[іїєґ]',b) or l=='ua' and re.search('[ыэъё]',b): e.append('чужие буквы')
            if e or miss: print(slug,l,e,'числа EN, которых нет:',miss)
            bad+=len(e)
            out.append(f"UPDATE news SET body={q(chr(10)+b+chr(10))} WHERE slug={q(slug)} AND lang={q(l)};")
C=runpy.run_path(f'{H}/cards.py')
for col,d in(('choose_if',C['CHOOSE']),('faq',C['FAQ'])):
    for slug,tr in d.items():
        for l,v in tr.items(): out.append(f"UPDATE tools SET {col}={q(json.dumps(v,ensure_ascii=False))}::jsonb WHERE slug={q(slug)} AND lang={q(l)};")
out+=["UPDATE tools SET best_for=replace(best_for,'проприietarной','проприетарной') WHERE slug='windsurf' AND lang='ru';",
"UPDATE tools SET description_long=replace(description_long,'Teперь','Теперь') WHERE slug='prezi' AND lang='ru';",
"UPDATE news SET body=replace(body,'поколінняGemini,','покоління Gemini,'), summary=replace(summary,'поколінняGemini','покоління Gemini') WHERE slug='gemini-robotics-er-2-public-preview' AND lang='ua';"]
for cat,lab in(('tools','Tools'),('models','Models')):
    for l in('ru','es','de','ua','he','fr','pt'):
        if ns.CAT[cat][1][l]!=lab: out.append(f"UPDATE news SET cat_label={q(ns.CAT[cat][1][l])} WHERE category={q(cat)} AND lang={q(l)} AND cat_label={q(lab)};")
open(os.path.join(S,'translation_fixes_2026-12-29.sql'),'w',encoding='utf-8').write('\n'.join(out)+'\n')
print(len(out),'операторов, ошибок',bad)
