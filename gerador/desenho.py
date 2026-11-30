import base64, datetime as dt, io, json, math, sys
from pathlib import Path

RAIZ = Path(__file__).parent
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image
D, N, MX, OUT = None, 0, 1, None
F = {w: TTFont(RAIZ / f'fontes/SG{w}.ttf') for w in (500,700,900)}
GS = {w: f.getGlyphSet() for w,f in F.items()}
CM = {w: f.getBestCmap() for w,f in F.items()}
KERN = {500:-.005,700:-.015,900:-.045}
RED, YEL, BLU, INK, PAPER, GRN = '#f0371f','#ffc61a','#1f45ff','#120c0a','#ffffff','#0b7a4b'

def larg(t, s, w):
    k = s/F[w]['head'].unitsPerEm
    return sum(F[w]['hmtx'][CM[w][ord(c)]][0]*k + KERN[w]*s+(.06*s if c==' ' and w==900 else 0) for c in t)
def txt(t, x, y, s, w=500, cor=INK, anc='start'):
    k = s/F[w]['head'].unitsPerEm
    if anc != 'start': x -= larg(t,s,w)*(1 if anc=='end' else .5)
    pen = SVGPathPen(GS[w], lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
    for c in t:
        g = CM[w][ord(c)]
        GS[w][g].draw(TransformPen(pen,(k,0,0,-k,x,y)))
        x += F[w]['hmtx'][g][0]*k + KERN[w]*s+(.06*s if c==' ' and w==900 else 0)
    return f'<path fill="{cor}" d="{pen.getCommands()}"/>'
def quebra(t, s, w, mx):
    ls=['']
    for p in t.split():
        n=(ls[-1]+' '+p).strip()
        if larg(n,s,w)<=mx or not ls[-1]: ls[-1]=n
        else: ls.append(p)
    return ls
def par(t,x,y,s,w,mx,cor,lh=1.3):
    return ''.join(txt(l,x,y+i*s*lh,s,w,cor) for i,l in enumerate(quebra(t,s,w,mx)))
def svg(nome,w,h,fundo,corpo,css='',esq=0,dirt=0):
    st=f'<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>' if css else ''
    (OUT / f'{nome}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-esq} 0 {w+esq+dirt} {h}" width="{w+esq+dirt}" height="{h}">{st}<rect width="{w}" height="{h}" fill="{fundo}"/>{corpo}</svg>')

def altura(n,mx,h,e=.6): return h*(n/mx)**e if n else 0
def tom(cor,k): return '#'+''.join(f'{int(int(cor[i:i+2],16)*k):02x}' for i in (1,3,5))
VERDE=('#0e4429','#006d32','#26a641','#39d353'); FUNDO='#0d1117'; CINZA='#9198a1'; TORRE=(190,150)
LUZ=''.join(f'{i/1.5:.4f}%{{opacity:{o}}}' for i,o in enumerate((.16,.45,.62,.34,.14,0)))
def cor_dia(n):
    vs=sorted(d['n'] for d in D['dias'] if d['n'])
    return VERDE[min(3,sum(n>=vs[len(vs)*k//4] for k in (1,2,3)))]
def cidade(m,x,oy):
    wx,wy,dx,dy=(10.1,4.2,-14,8.5) if m else (18.2,5.2,-17,9.5); H=TORRE[m]
    ox=x+7*-dx; d0=dt.date.fromisoformat(D['dias'][0]['d']); off=(d0.weekday()+1)%7; meses=set(); grupos={}; luz={}; rot=''
    P=lambda *q:'M'+'L'.join(f'{u:.1f} {v:.1f}' for u,v in q)+'Z'
    W=(N+off+6)//7; p=.7; e0=8 if m else 12
    q=[(ox+a*wx+b*dx,oy+a*wy+b*dy) for a,b in ((-p,-.4),(W+p,-.4),(W+p,7.4),(-p,7.4))]
    base=f'<path fill="#30363d" d="{P(q[3],q[2],(q[2][0],q[2][1]+e0),(q[3][0],q[3][1]+e0))}"/><path fill="#21262d" d="{P(q[1],q[2],(q[2][0],q[2][1]+e0),(q[1][0],q[1][1]+e0))}"/><path fill="#161b22" d="{P(*q)}"/>'
    pico=max(range(N),key=lambda i:D['dias'][i]['n']); marca=''
    for i,d in enumerate(D['dias']):
        s,k=divmod(i+off,7); t=d0+dt.timedelta(i)
        px,py=ox+s*wx+k*dx,oy+s*wy+k*dy; z=altura(d['n'],MX,H)+(3 if d['n'] else 0)
        g=.84; a,b,e,f=wx*g,wy*g,dx*g,dy*g
        cor=cor_dia(d['n']) if d['n'] else '#232a33'
        if i==pico: cor='#7ee787'
        if z: luz.setdefault(s,[]).append(P((px,py-z),(px+a,py+b-z),(px+a,py+b),(px+a+e,py+b+f),(px+e,py+f),(px+e,py+f-z)))
        blk=f'<path fill="{cor}" d="{P((px,py-z),(px+a,py+b-z),(px+a+e,py+b+f-z),(px+e,py+f-z))}"/>'
        if z: blk+=f'<path fill="{tom(cor,.86)}" d="{P((px+e,py+f-z),(px+a+e,py+b+f-z),(px+a+e,py+b+f),(px+e,py+f))}"/><path fill="{tom(cor,.58)}" d="{P((px+a,py+b-z),(px+a+e,py+b+f-z),(px+a+e,py+b+f),(px+a,py+b))}"/>'
        grupos.setdefault(s,[]).append(f'<g data-dia="{d["d"]}">{blk}</g>')
        if i==pico: marca=txt(f'{MX} on {t.strftime("%b")} {t.day}',px+(a+e)/2,py-z-(16 if m else 20),28 if m else 28,700,PAPER,'middle')
        if t.day==1 and t.strftime('%b%Y') not in meses and not (m and t.month%2):
            meses.add(t.strftime('%b%Y')); rot+=txt(t.strftime('%b'),ox+s*wx+7*dx+4,oy+s*wy+7*dy+(54 if m else 56),27 if m else 25,500,CINZA,'middle')
    return base+''.join(f'<g class="t" style="animation-delay:{s*.03:.2f}s">'+''.join(v)+(f'<path class="l" opacity="0" fill="#e6ffec" style="animation-delay:{2.6+s//3*.12:.2f}s" d="{"".join(luz[s])}"/>' if s in luz else '')+'</g>' for s,v in grupos.items())+f'<g class="t" style="animation-delay:1.8s">{marca}</g>'+rot
def capa(m):
    w,h=(720,1120) if m else (1200,1090); x=40 if m else 52; f=(w-2*x)/larg('Fernandes',1,900)*.985
    c=txt('Douglas',x-f*.03,f*.93 if not m else 138,f,900,PAPER)+txt('Fernandes',x-f*.03,f*1.74 if not m else 254,f,900,PAPER)
    if m: c+=txt('Software engineer',x,338,46,700,'#39d353')+par('SaaS, payments, AI agents, RAG and LLM evals in production.',x,396,34,500,620,PAPER)
    else: c+=txt('Software engineer',x,502,46,700,'#39d353')+par('SaaS, payments, AI agents, RAG and LLM evals in production.',x,560,32,500,620,PAPER)
    c+=cidade(m,x+8,(560 if m else 668))
    if m: c+=txt(f"{D['total']:,}",x-4,1010,110,900,PAPER)+txt('contributions in the last year',x,1064,34,500,CINZA)
    else: c+=txt(f"{D['total']:,}",x-6,990,130,900,PAPER)+txt('contributions in the last year',x,1044,34,500,CINZA)
    svg('capa'+('-m' if m else ''),w,h,FUNDO,c,'.t{animation:t .6s cubic-bezier(.16,1,.3,1) backwards}@keyframes t{from{opacity:0;transform:translateY(18px)}}.l{animation:l 18s steps(1) infinite}@keyframes l{'+LUZ+'}')
def areas(itens,x,y,w,h):
    if len(itens)==1: return [(itens[0][0],x,y,w,h)]
    p=itens[0][1]/sum(v for _,v in itens)
    if w>=h: return [(itens[0][0],x,y,w*p,h)]+areas(itens[1:],x+w*p,y,w*(1-p),h)
    return [(itens[0][0],x,y,w,h*p)]+areas(itens[1:],x,y+h*p,w,h*(1-p))
def linguas(m):
    w,h=(720,900) if m else (1200,620); ls=[tuple(q) for q in D['linguagens']]
    pr=ls[:2]; resto=ls[2:]; tot=sum(v for _,v in resto); it=pr+[('resto',tot)]
    css=[('#39d353',FUNDO),('#26a641',FUNDO),('#006d32',PAPER)]; c=''
    for (n,v),(_,x,y,a,b),(bg,fg) in zip(it,areas(it,0,0,w,h),css):
        c+=f'<rect x="{x:.1f}" y="{y:.1f}" width="{a+.6:.1f}" height="{b+.6:.1f}" fill="{bg}"/>'
        if n!='resto':
            s=min(150 if not m else 130,a*.9/larg('57%',1,900)); e=min(52,a*.8/larg(n,1,700))
            c+=txt(f'{v:.0f}%',x+(36 if m else 44),y+s*.98+14,s,900,fg)+txt(n,x+(38 if m else 46),y+s*.98+14+e*1.25,e,700,fg)
        else:
            nomes=', '.join(k for k,_ in resto[:2])+(' and more')
            if a>b: c+=txt(f'{v:.0f}%',x+36,y+b*.62,min(80,b*.6),900,fg)+txt(nomes,x+190,y+b*.6,min(36,(a-230)/larg(nomes,1,500)),500,fg)
            else: c+=txt(f'{v:.0f}%',x+a/2,y+90,min(70,a*.6/larg('8%',1,900)),900,fg,'middle')
    c+=txt('Share of the lines I wrote this year',44 if not m else 38,(h-36) if not m else 440,32,500,FUNDO)
    svg('linguas'+('-m' if m else ''),w,h,FUNDO,c)
def horas(m):
    w,h=(720,640) if m else (1200,640); x=40 if m else 52; q=D['quartos']; v=[sum(q[i*4:i*4+4]) for i in range(24)]; pk=max(range(24),key=lambda i:v[i])
    nome=f"{(pk%12) or 12} {'pm' if pk>=12 else 'am'}"; f=66 if m else 104
    c=txt(f'Peak hour: {nome}',x,f*1.12+10,f,900,PAPER)+txt(f"{D['commits']:,} commits by hour, Brasília time.",x,f*1.12+(64 if m else 74),34 if m else 36,500,PAPER)
    b=(w-2*x)/24; base=h-70; H=base-(230 if m else 260); mx=max(v)
    for i,k in enumerate(v):
        hh=max(4,H*k/mx); c+=f'<rect class="b" style="animation-delay:{i*.03:.2f}s" x="{x+i*b:.1f}" y="{base-hh:.1f}" width="{b*.8:.1f}" height="{hh:.1f}" fill="{'#39d353' if i==pk else '#196c2e'}"/>'
    for t,r in ((0,'midnight'),(6,'6 am'),(12,'noon'),(18,'6 pm')): c+=txt(r,x+(w-2*x)*t/24,h-26,26 if m else 28,500,CINZA)
    svg('horas'+('-m' if m else ''),w,h,FUNDO,c,'.b{transform-box:fill-box;transform-origin:bottom;animation:b .7s cubic-bezier(.16,1,.3,1) both}@keyframes b{from{transform:scaleY(.04)}}')

CRED=[('Backend','Python, Django, DRF, FastAPI, Celery, Redis'),('Frontend','TypeScript, Next.js, React, Tailwind, GSAP'),('Mobile','React Native, Expo, App Store and Google Play'),('AI','Claude, Gemini, RAG, embeddings, ChromaDB'),('Payments','Asaas, Mercado Pago, PIX'),('Platform','Docker, PostgreSQL, Keycloak, Cloudflare, Caddy'),('Quality','Pytest, Playwright, specs first, pentest'),('Hardware','C, C++, Raspberry Pi Pico W, MQTT')]
def creditos(m):
    w=720 if m else 1200; x=40 if m else 52; f=66 if m else 104
    c=txt('Stack',x,f*1.12+6,f,900,PAPER); y=f*1.12+(90 if m else 92)
    for k,v in CRED:
        if m:
            c+=txt(k,x,y,36,900,'#56d364'); ls=quebra(v,32,500,640)
            for i,l in enumerate(ls): c+=txt(l,x,y+44+i*40,32,500,PAPER)
            y+=44+len(ls)*40+26
        else:
            c+=txt(k,x,y,36,900,'#56d364')+txt(v,x+250,y,34,500,PAPER); y+=64
    svg('creditos'+('-m' if m else ''),w,int(y-(10 if m else 16)),'#0e4429',c)

def tela(arq,crop,larg_px):
    im=Image.open(RAIZ / f'telas/{arq}').convert('RGB').crop(crop); im=im.resize((larg_px,int(im.height*larg_px/im.width)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'WEBP',quality=82,method=6); return base64.b64encode(b.getvalue()).decode(), im.size
def produto(slug,nome,frase,arq,crop,fundo,cor,grande=False,lado=0):
    for m in (0,1):
        if grande:
            w,h=(720,700) if m else (1200,720)
            b,(a,al)=tela(arq,crop,1000 if not m else 900)
            if m: c=txt(nome,40,110,92,900,cor)+par(frase,40,172,36,500,640,cor)+f'<image href="data:image/webp;base64,{b}" x="40" y="300" width="720" height="{720*al/a:.0f}"/>'
            else: c=txt(nome,52,140,128,900,cor)+par(frase,700,66,30,500,450,cor)+f'<image href="data:image/webp;base64,{b}" x="52" y="210" width="1096" height="{1096*al/a:.0f}"/>'
        else:
            w,h=594,620; b,(a,al)=tela(arq,crop,760)
            c=txt(nome,36,100 if m else 92,84 if m else 70,900,cor)
            if not m: c+=par(frase,36,142,27,500,525,cor)
            iy=190 if m else 252; iw=720
            c+=f'<svg x="36" y="{iy}" width="{w-36}" height="{h-iy}"><image href="data:image/webp;base64,{b}" x="0" y="0" width="{iw}" height="{iw*al/a:.0f}"/></svg>'
        svg(slug+('-m' if m else ''),w,h,fundo,c,'',0 if grande or lado==0 else 12,0 if grande or lado else 12)
def contato(slug,nome,fundo,cor,e,d):
    svg(slug,396,150,fundo,txt(nome,28,96,58,900,cor),'',e,d)
def gerar(dados,saida):
    global D,N,MX,OUT
    D=dados; N=len(D['dias']); MX=max(d['n'] for d in D['dias']) or 1; OUT=Path(saida); OUT.mkdir(parents=True,exist_ok=True)
    for m in (0,1): capa(m); linguas(m); horas(m); creditos(m)
    produto('eventroo','Eventroo','Music distribution in three languages, with pitching and one login for everything.','eventroo.png',(0,0,1280,800),'#ff8fb8',INK,True)
    produto('musicid','Music ID','Proof that a song existed on a date, anchored to the Bitcoin network.','musicid.png',(0,0,1280,800),'#58e0b4',INK)
    produto('cwb','CWB Music','Website and content panel for a music copyright consultancy.','cwb.png',(0,0,1280,800),'#ff7a66',INK,False,1)
    produto('studioraw','Studio Raw','Galleries, contracts and PIX billing for photographers.','studioraw.png',(0,0,1280,800),'#ff9a3d',INK)
    produto('mybunker','My Bunker','An encrypted vault for passwords, documents and photos.','mybunker.png',(0,0,1280,800),'#d9bc82',INK,False,1)
    produto('ticketface','TicketFace','Ticketing where your face is the ticket, with a real reader at the door.','ticketface.png',(0,0,1007,515),'#6bd13a',INK)
    produto('phantump','Phantump','A RAG agent that cites its sources and says when it does not know.','phantump.jpg',(0,0,960,600),'#ffe08a',INK,False,1)
    contato('c-linkedin','LinkedIn','#39d353',FUNDO,0,16); contato('c-portfolio','Portfolio','#26a641',FUNDO,8,8); contato('c-email','Email','#006d32',PAPER,16,0)

if __name__=='__main__':
    gerar(json.load(open(sys.argv[1])),sys.argv[2])
