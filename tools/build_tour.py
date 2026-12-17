#!/usr/bin/env python3
"""노션에서 받아 둔 원본(.notion-cache/*.json)을 웹사이트 데이터(data/tour.js)로 바꿉니다.

사용법: python3 tools/build_tour.py <사이트 폴더> [캐시 폴더]
이미지·음성 목록은 <캐시 폴더>/media.json 에 저장되고, tools/download_media.py 가 내려받습니다.
"""
import json, sys, os, re, urllib.parse
from notion_ids import KO_ROOMS, EN_ROOMS, ROOT, KO_PAGE, EN_PAGE
OUTDIR=sys.argv[1]
CACHE=sys.argv[2] if len(sys.argv)>2 else os.path.join(OUTDIR,'.notion-cache')
R={'block':{},'collection':{},'collection_view':{}}
for f in ('ko_rooms.json','en_rooms.json'):
    x=json.load(open(os.path.join(CACHE,f)))
    for t in R: R[t].update(x[t])
for f in ('ko_top.json','en_top.json'):
    for k,v in json.load(open(os.path.join(CACHE,f))).items(): R['block'].setdefault(k,v)
B=R['block']
LANGS={'ko':(KO_PAGE,KO_ROOMS),'en':(EN_PAGE,EN_ROOMS)}
media=[]
def plain(t): return ''.join(s[0] for s in (t or []))
def rich(t):
    out=[]
    for seg in t or []:
        s={'t':seg[0]}
        for m in (seg[1] if len(seg)>1 else []):
            k=m[0]
            if k=='b': s['b']=1
            elif k=='i': s['i']=1
            elif k=='_': s['u']=1
            elif k=='s': s['s']=1
            elif k=='c': s['c']=1
            elif k=='h': s['h']=m[1]
            elif k=='a': s['a']=m[1]
        out.append(s)
    # trim trailing whitespace-only
    return out
def addmedia(b, kind, src):
    ext=os.path.splitext(urllib.parse.urlparse(src.split(':',2)[-1]).path)[1].lower() or ('.mp3' if kind=='audio' else '.jpg')
    if ext not in ('.jpg','.jpeg','.png','.gif','.webp','.mp3','.m4a','.wav'): ext='.jpg' if kind=='image' else '.mp3'
    if kind=='image' and ext=='.gif': pass
    name=f"media/{b['id'][:8]}{b['id'][-6:]}{ext}"
    media.append({'kind':kind,'src':src,'id':b['id'],'space':b.get('space_id'),'out':name})
    return name
def conv(i):
    b=B.get(i)
    if not b or not b.get('alive',True): return None
    t=b['type']; p=b.get('properties') or {}; f=b.get('format') or {}
    kids=[x for x in (conv(c) for c in (b.get('content') or [])) if x]
    o={'type':t}
    if t in ('text','sub_sub_header','sub_header','header','header_4','numbered_list','bulleted_list','quote','callout','toggle','to_do'):
        o['text']=rich(p.get('title'))
        if t=='header_4': o['type']='sub_sub_header'
        if f.get('block_color'): o['color']=f['block_color']
        if t=='callout': o['icon']=f.get('page_icon')
    elif t=='audio':
        return None  # 음성 해설은 사용하지 않음 (정정 전 원문 녹음이라)
    elif t=='image':
        src=plain(p.get('source'))
        if not src: return None
        o['src']=addmedia(b,t,src) if src.startswith('attachment:') or 'amazonaws' in src or 'notion' in src else src
        cap=plain(p.get('caption'))
        if cap: o['caption']=cap
    elif t=='table':
        order=f.get('table_block_column_order',[])
        o['rows']=[[rich((B[c].get('properties') or {}).get(col)) for col in order] for c in b.get('content') or [] if c in B]
        o['header']=bool(f.get('table_block_column_header')); kids=[]
    elif t in ('column_list','column','divider'): pass
    else: return None
    if kids: o['children']=kids
    if t=='text' and not o['text'] and not kids: o={'type':'spacer'}
    return o
def blocks(pid):
    out=[x for x in (conv(c) for c in B[pid].get('content') or []) if x]
    # collapse runs of spacers, strip ends
    res=[]
    for x in out:
        if x['type']=='spacer' and (not res or res[-1]['type']=='spacer'): continue
        res.append(x)
    while res and res[-1]['type']=='spacer': res.pop()
    return res
def parse_loc(s):
    m=dict(re.findall(r'(Room|Case[^:]*|Number):\s*([^/]+)', s or ''))
    g=lambda k: next((v.strip() for kk,v in m.items() if kk.startswith(k) and v.strip()!='None'),None)
    return {'room':g('Room'),'case':g('Case'),'number':g('Number')}

HANGUL=re.compile(r'[\uac00-\ud7a3]')
def titles(raw, lang):
    t=re.sub(r'\s+',' ',raw).strip()
    if t.count('(')!=t.count(')'): t=t.replace('(','').replace(')','').strip()
    m=re.match(r'^([^()]+?)\s*\(([^()]+)\)$', t)
    if m: a,b=m.group(1).strip(),m.group(2).strip()
    else:
        m=HANGUL.search(t)
        if t.count('(')==0 and m and m.start()>0 and not HANGUL.search(t[:m.start()]):
            a,b=t[:m.start()].strip(),t[m.start():].strip()
        else: a,b=t,''
    t=re.sub(r'([\uac00-\ud7a3])[a-z]$',r'\1',t); a=re.sub(r'([\uac00-\ud7a3])[a-z]$',r'\1',a); b=re.sub(r'([\uac00-\ud7a3])[a-z]$',r'\1',b)
    if b and HANGUL.search(a) and HANGUL.search(b): return {'title':a,'sub':'' if a==b else b}
    ko,en=(a,b) if HANGUL.search(a) else (b,a)
    if not b: return {'title':t,'sub':''}
    main,sub=(ko,en) if lang=='ko' else (en,ko)
    if not HANGUL.search(ko): main,sub=t,''
    return {'title':main,'sub':'' if sub==main else sub}
ROOM_IDS=['israel','egypt','assyria','babylon','persia','greece','rome']
rootb=B[ROOT]; cov=rootb['format'].get('page_cover')
tour={'cover':addmedia(rootb,'image',cov) if cov else None,'langs':{}}
for lang,(page,dbs) in LANGS.items():
    covers=[b for b in (B[c] for c in B[page]['content']) if b['type']=='image']
    rooms=[]
    for n,db in enumerate(dbs):
        d=B[db]; cid=d['collection_id']; col=R['collection'][cid]; sch=col['schema']
        key=lambda name: next((k for k,v in sch.items() if v['name']==name),None)
        tkey=next((k for k,v in sch.items() if v['name'].startswith('시간')),None)
        view=R['collection_view'][d['view_ids'][0]]
        rows=[r for r in view.get('page_sort',[]) if B.get(r,{}).get('parent_id')==cid and B[r].get('alive')]
        rows+=[k for k,x in B.items() if x.get('parent_id')==cid and x.get('alive') and x.get('type')=='page' and k not in rows]
        cname=plain(col['name']); m=re.match(r'(.+?)\s*-\s*(\d+)\s*(분|min)',cname)
        room={'id':ROOM_IDS[n],'name':m.group(1).strip() if m else cname,'minutes':int(m.group(2)) if m else None,
              'cover':addmedia(covers[n],'image',plain(covers[n]['properties']['source'])),'route':None,'artefacts':[]}
        for r in rows:
            rb=B[r]; pp=rb.get('properties') or {}
            raw=plain(pp.get('title'))
            if raw.strip().startswith('('):
                room['route']={'title':re.sub(r'^\([^)]*\)\s*','',re.sub(r'\s+',' ',raw).strip()),'blocks':blocks(r)}
                continue
            sec=plain(pp.get(tkey)) if tkey else ''
            tt=titles(raw,lang)
            if lang=='en' and HANGUL.search(tt['title']):
                for c in (rb.get('content') or [])[:4]:
                    cb=B.get(c,{})
                    if cb.get('type') not in ('text','sub_sub_header','sub_header','header'): continue
                    x=plain((cb.get('properties') or {}).get('title')).strip()
                    if x and not HANGUL.search(x) and not x.startswith('Room') and len(x)<60:
                        tt={'title':x,'sub':tt['title']}; break
            room['artefacts'].append({'id':r.replace('-','')[-10:],**tt,'loc':parse_loc(plain(pp.get(key('Room & No')))),
                'importance':plain(pp.get(key('자산 설명'))) or None,'seconds':int(sec) if sec.isdigit() else None,'blocks':blocks(r)})
        rooms.append(room)
    tour['langs'][lang]={'rooms':rooms}
# cross-language matching by museum number, else by room+case
def mkey(a):
    l=a['loc']; return ('n',re.sub(r'\s','',l['number'])) if l['number'] else ('rc',l['room'],l['case'])
for la,lb in (('ko','en'),('en','ko')):
    for ra,rb in zip(tour['langs'][la]['rooms'],tour['langs'][lb]['rooms']):
        idx={}
        for a in rb['artefacts']: idx.setdefault(mkey(a),[]).append(a['id'])
        for a in ra['artefacts']:
            c=idx.get(mkey(a),[])
            if len(c)==1: a['match']=c[0]
os.makedirs(OUTDIR+'/data',exist_ok=True)
open(OUTDIR+'/data/tour.js','w').write('window.TOUR = '+json.dumps(tour,ensure_ascii=False,indent=1)+';\n')
json.dump(media,open(os.path.join(CACHE,'media.json'),'w'),indent=1)
for l,v in tour['langs'].items():
    arts=[a for r in v['rooms'] for a in r['artefacts']]
    print(l,'artefacts',len(arts),'matched',sum('match' in a for a in arts),'routes',sum(bool(r['route']) for r in v['rooms']))
print('media',len(media))
