import re
RAW=open('/tmp/pdf/pages.txt',encoding='utf-8').read()
PAGES={}
for blk in RAW.split('=====P')[1:]:
    n,_,body=blk.partition('\n')
    PAGES[int(n)]=[re.sub(r'\s{2,}',' ',l).strip() for l in body.split('\n') if l.strip()]
def _idx(lines,marker,start=0):
    for i in range(start,len(lines)):
        if marker in lines[i]: return i
    raise KeyError(marker)
def seg(page,start,end=None,include_start=False,endpage=None):
    """Text from line containing `start` (excluded unless include_start) up to line containing `end` (excluded)."""
    lines=PAGES[page]
    i=_idx(lines,start)
    if include_start:
        first=lines[i]
        # keep part from marker onward
        first=first[first.index(start):]
        out=[first]
    else:
        rest=lines[i].split(start,1)[1].strip()
        out=[rest] if rest else []
    pages=[page] if endpage is None else list(range(page,endpage+1))
    for pi,p in enumerate(pages):
        L=PAGES[p]; s=i+1 if pi==0 else 0
        for j in range(s,len(L)):
            if end and end in L[j]:
                return join(out)
            if L[j].startswith('Un viaje por las cumbres de España'): continue
            out.append(L[j])
    return join(out)
def join(lines):
    paras=[];cur=''
    for l in lines:
        cur=(cur+' '+l).strip() if cur else l
        if re.search(r'[\.\!\)…]$',l) and len(l)<72:
            paras.append(cur);cur=''
    if cur: paras.append(cur)
    paras=[p for p in paras if re.search(r'\w',p)]
    t='\n\n'.join(paras)
    return re.sub(r' {2,}',' ',t).strip()
SECS=[('emplazamiento','EMPLAZAMIENTO:'),('geologia','GEOLOGÍA:'),('vegetacion','VEGETACIÓN:'),('poblaciones','POBLACIONES CERCANAS:'),('cultura','INTERES CULTURAL EN SU ENTORNO:'),('gastronomia','GASTRONOMÍA:')]
def entorno(page):
    d={}
    for k,(key,m) in enumerate(SECS):
        nxt=SECS[k+1][1] if k+1<len(SECS) else None
        d[key]=seg(page,m,nxt)
    return d
