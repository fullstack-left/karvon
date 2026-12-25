#!/usr/bin/env python3
"""game/data/*.json ga yangi bo'lak qo'shadi (fayl ko'rinishini buzmay) va tarjimasini til/ru.json, til/en.json ga yozadi.

Alohida skriptdan chaqiriladi:

    import sys; sys.path.insert(0, "scripts"); from yoz import *
    ui({"kalit": ("o'zbekcha", "русский", "english")})                     # oynadagi matn
    put("story.json", ["quests"], {"X1": {"text": T("uz", "ru", "en")}})   # yangi kalitlar, before="..." shu kalitdan oldin
    over("world.json", ["goods", "tuz", "price"], 30)                      # bor qiymatni almashtirish
    tugat()                                                                # tarjimalarni yozadi va til, gaplar, tekshir skriptlarini yuritadi
"""
import json
import os
import subprocess
import sys

ILDIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
R = os.path.join(ILDIZ, "game", "data", "")
TR={}; UI={}
def T(u, r, e): TR[u]=(r, e); return u
def L(who, u, r, e, **k): return {"who": who, "text": T(u, r, e), **k}
def pretty(v, ind, wide=118):
    one=json.dumps(v, ensure_ascii=False)
    if not isinstance(v,(dict,list)) or not v or len(one)+ind<=wide: return one
    pad=' '*(ind+2)
    if isinstance(v,dict): body=[pad+json.dumps(k,ensure_ascii=False)+': '+pretty(x,ind+2,wide) for k,x in v.items()]; o,c='{}'
    else: body=[pad+pretty(x,ind+2,wide) for x in v]; o,c='[]'
    return o+'\n'+',\n'.join(body)+'\n'+' '*ind+c
def _end(t, i):
    """i dagi { yoki [ ning yopilishi"""
    d=0; q=False
    while True:
        ch=t[i]
        if q:
            if ch=='\\': i+=1
            elif ch=='"': q=False
        elif ch=='"': q=True
        elif ch in '{[': d+=1
        elif ch in '}]':
            d-=1
            if d==0: return i
        i+=1
def _find(t, i, key):
    """i dagi obyekt ichida kalit qiymatining boshi"""
    d=0; j=i
    while True:
        ch=t[j]
        if ch=='"':
            k=j+1
            while t[k]!='"' or t[k-1]=='\\': k+=1
            if d==1 and t[k+1:].lstrip().startswith(':') and t[j+1:k]==key:
                m=t.index(':',k)+1
                while t[m] in ' \n': m+=1
                return m, j
            j=k
        elif ch in '{[': d+=1
        elif ch in '}]':
            d-=1
            if d==0: return None, None
        j+=1
def put(file, path, items, before=None):
    p=R+file; t=open(p, encoding='utf-8').read(); i=t.index('{')
    for k in path: i,_=_find(t,i,k); assert i, (file, path, k)
    e=_end(t,i); lst=t[i]=='['
    line=t.rfind('\n',0,e)+1; ind=len(t[line:e]) if t[line:e].strip()=='' else 2*len(path)
    if not lst:
        for k in items: assert _find(t,i,k)[0] is None, ('bor', k)
    body=[' '*(ind+2)+(('' if lst else json.dumps(k,ensure_ascii=False)+': ')+pretty(v,ind+2)) for k,v in (enumerate(items) if lst else items.items())]
    if before:
        _,at=_find(t,i,before); s=t.rfind('\n',0,at)+1; t=t[:s]+',\n'.join(body)+',\n'+t[s:]
    else:
        a=t[:e].rstrip(); t=a+(',' if a[-1] not in '{[' else '')+'\n'+',\n'.join(body)+'\n'+' '*ind+t[e:]
    json.loads(t); open(p, 'w', encoding='utf-8', newline='\n').write(t)
def over(file, path, value):
    """mavjud qiymatni almashtirish"""
    p=R+file; t=open(p, encoding='utf-8').read(); i=t.index('{')
    for k in path: i,_=_find(t,i,k); assert i,(path,k)
    e=_end(t,i)+1 if t[i] in '{[' else i+len(json.JSONDecoder().raw_decode(t[i:])[1:2] and t[i:i+json.JSONDecoder().raw_decode(t[i:])[1]])
    line=t.rfind('\n',0,i)+1; ind=len(t[line:])-len(t[line:].lstrip(' '))
    t=t[:i]+pretty(value,ind)+t[e:]; json.loads(t); open(p, 'w', encoding='utf-8', newline='\n').write(t)
def ui(d):
    """{"kalit": (uz, ru, en)}"""
    have=json.load(open(R+'ui.json', encoding='utf-8'))['uz']
    fresh={k:v[0] for k,v in d.items() if k not in have}
    if fresh: put('ui.json',['uz'],fresh)
    for k,v in d.items():
        if k in have and have[k]!=v[0]: over('ui.json',['uz',k],v[0])
    for k,v in d.items(): UI[k]=v[1:]
def _run(name, *a):
    return subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(ILDIZ, 'scripts', name + '.py'), *a], capture_output=True, encoding='utf-8', cwd=ILDIZ).stdout
def tugat():
    keys=list(json.load(open(R+'ui.json', encoding='utf-8'))['uz'])
    gap=[l.split('\t')[2] for l in _run('til', '--royxat').rstrip('\n').split('\n')]
    for n,t in enumerate(('ru','en')):
        D=json.load(open(R+f'til/{t}.json', encoding='utf-8'))
        for k,v in UI.items(): D['ui'][k]=v[n]
        for k,v in TR.items(): D['gap'][k]=v[n]
        D['ui']={k:D['ui'][k] for k in keys if k in D['ui']}; D['gap']={k:D['gap'][k] for k in gap if k in D['gap']}
        json.dump(D,open(R+f'til/{t}.json', 'w', encoding='utf-8', newline='\n'),ensure_ascii=False,indent=2)
    for n in ('til', 'gaplar', 'tekshir'):
        print(_run(n)[-900:], end='')
