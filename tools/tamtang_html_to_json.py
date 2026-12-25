# Chuyển một đoạn trang 01_07 (Aniyata) sang JSON theo SPEC-bai-mau-luat.md; giữ nguyên chữ, chỉ bỏ thẻ trình bày.
import re, json, sys, html
from html.parser import HTMLParser

SRC = sys.argv[1]; START = sys.argv[2]; END = sys.argv[3]
raw = open(SRC, encoding='utf-8').read()
i = raw.index('name="%s"' % START); j = raw.index('name="%s"' % END)
seg = raw[i:j]

class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.blocks=[]; s.cur=None; s.ital=0; s.fnref=None; s.cls=None
    def handle_starttag(s,tag,a):
        a=dict(a)
        if tag in('p','h2','h3','h4'):
            s.cur={'tag':tag,'cls':a.get('class',''),'t':'','ital':[], 'fn':[]}
        elif tag=='span' and 'FormatItalic' in a.get('class',''): s.ital+=1; s.istart=len(s.cur['t']) if s.cur else 0
        elif tag=='a' and a.get('name','').startswith('_ftnref') and s.cur is not None:
            s.fnref=int(a['name'][7:]); s.cur['t']+='['+a['name'][7:]+']'; s.cur['fn'].append(s.fnref)
    def handle_endtag(s,tag):
        if tag=='span' and s.ital and s.cur is not None:
            s.ital-=1
            if s.ital==0:
                w=s.cur['t'][s.istart:].strip()
                if w: s.cur['ital'].append(w)
        elif tag=='a': s.fnref=None
        elif tag in('p','h2','h3','h4') and s.cur is not None:
            s.blocks.append(s.cur); s.cur=None
    def handle_data(s,d):
        if s.cur is None or s.fnref is not None: return
        s.cur['t']+=d
p=P(); p.feed(seg)
def norm(x): return re.sub(r'\s+',' ',x.replace('\xa0',' ')).strip()
out=[]
for b in p.blocks:
    t=norm(b['t'])
    if t: out.append({'tag':b['tag'],'cls':b['cls'],'t':t,'ital':[norm(x) for x in b['ital']],'fn':b['fn']})
json.dump(out,open(sys.argv[4],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(out))
for b in out: print(b['tag'],b['cls'][:12],len(b['t']),b['fn'],b['t'][:70])
