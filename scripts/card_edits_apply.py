#!/usr/bin/env python3
"""Короткие правки карточек → полные значения для card_patches_sql.py.

    python3 scripts/card_edits_apply.py <rev> [slug …]

<rev>/edits/<slug>.json      [{"lang","field","old","new"} | {"lang","field","set"}]
<rev>/edits/cmp__<slug>.json {"<сравнение>": [то же, только old/new]} — правки разных
                             инструментов в одном сравнении складываются сами
Итог: <rev>/patches/out_*.json. Проверяет, что правка есть во всех 8 языках,
старый текст найден, типы полей целы, нет чужих символов.
"""
import json,glob,os,sys,re,copy
R=os.path.abspath(sys.argv[1]);L=['en','es','de','ru','ua','he','fr','pt']
J=lambda p:json.load(open(p,encoding='utf-8'))
FOREIGN=re.compile(r'[぀-ヿ㐀-鿿가-힯؀-ۿ�]')
err=[]
def rep(v,o,n):
    if isinstance(v,str): return v.replace(o,n),v.count(o)
    if isinstance(v,list):
        r=[rep(x,o,n) for x in v]; return [x for x,_ in r],sum(c for _,c in r)
    if isinstance(v,dict):
        r={k:rep(x,o,n) for k,x in v.items()}; return {k:x for k,(x,_) in r.items()},sum(c for _,c in r.values())
    return v,0
def shape(a,b):
    if type(a)!=type(b): return False
    if isinstance(a,dict): return a.keys()==b.keys()
    return True
def run(name,src,edits,cur):
    for i,e in enumerate(edits):
        l,f=e.get('lang'),e.get('field')
        ls=L if l=='*' else [l]
        for l in ls:
            if l not in cur or f not in cur[l]: err.append(f'{name}#{i}: no {l}.{f}');continue
            if 'set' in e:
                if not shape(src[l][f],e['set']): err.append(f'{name}#{i}: {l}.{f} wrong type')
                else: cur[l][f]=copy.deepcopy(e['set'])
            else:
                cur[l][f],c=rep(cur[l][f],e['old'],e['new'])
                if c==0: err.append(f"{name}#{i}: {l}.{f} old text not found: {e['old'][:70]}")
def finish(name,src,cur,out,tool):
    P={l:{f:v for f,v in cur[l].items() if v!=src[l].get(f)} for l in L if l in cur}
    fs=set().union(*[set(p) for p in P.values()])
    for f in fs:
        miss=[l for l in L if f not in P.get(l,{})]
        if miss and f!='users': err.append(f'{name}: field {f} not changed in {miss}')
    for l,p in P.items():
        for f,v in p.items():
            s=json.dumps(v,ensure_ascii=False)
            if FOREIGN.search(s): err.append(f'{name}: foreign chars {l}.{f}')
            if tool and f in('pros','cons') and not 4<=len(v)<=5: err.append(f'{name}: {l}.{f} {len(v)} items')
            if f=='faq' and any(set(q)!={'q','a'} for q in v): err.append(f'{name}: {l}.faq keys')
            if '**' in s: err.append(f'{name}: markdown {l}.{f}')
            # numbers must match EN
            if l!='en' and f in P['en']:
                N=lambda x:sorted(set(re.findall(r'\d+',json.dumps(x,ensure_ascii=False))))
                a,b=set(N(P['en'][f])),set(N(v))
                if a-b: print(f'  note {name} {l}.{f}: digits in EN missing here: {sorted(a-b)[:8]}')
    if fs: json.dump(P,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(name,'fields:',sorted(fs))
only=set(sys.argv[2:])
os.makedirs(R+'/patches',exist_ok=True)
for p in sorted(glob.glob(R+'/edits/*.json')):
    b=os.path.basename(p)[:-5]
    if b.startswith('cmp__') or b.startswith('seo_') or (only and b not in only): continue
    s=J(f'{R}/cards/src_{b}.json');c=copy.deepcopy(s);run(b,s,J(p),c);finish(b,s,c,f'{R}/patches/out_{b}.json',True)
S={};C={}
for p in sorted(glob.glob(R+'/edits/cmp__*.json')):
    t=os.path.basename(p)[5:-5]
    if only and t not in only: continue
    allc=J(f'{R}/cards/src_cmp_{t}.json')
    for cs,ed in J(p).items():
        if cs not in allc: err.append(f'cmp {cs} not in {t}');continue
        S.setdefault(cs,allc[cs]);C.setdefault(cs,copy.deepcopy(allc[cs]))
        run(f'cmp {cs}<{t}>',S[cs],ed,C[cs])
for cs in C: finish('cmp '+cs,S[cs],C[cs],f'{R}/patches/out_cmp_{cs}.json',False)
print('\nERRORS' if err else '\nOK');print('\n'.join(err))
