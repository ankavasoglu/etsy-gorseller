#!/usr/bin/env python3
"""Fotografli Christmas serisi (H2-PH01..10) tasarim uretici.
Kullanim: python3 uret.py            -> tum ornekler (cikti/phNN-koyu.png, -acik.png, ilan surumleri)
Siparis icin: python3 uret.py ph01 --yuz musteri.png [--yuz2 ...] --metin "NAME" --cikti siparis.png
Yuz dosyasi: arka plani silinmis (seffaf) PNG kafa kesimi."""
import cv2, numpy as np, os, sys, argparse
from PIL import Image, ImageDraw, ImageFont
K=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(K,'..','fonts')
W,H=4500,5400
YESIL,KIRMIZI,KREM,ALTIN=(23,56,43),(176,65,62),(245,239,224),(201,152,52)
_c={}
def keskin(ad,gen):
    """Duz renkli susu baski boyutuna keskin kenarla buyutur (palete oturtma)."""
    key=(ad,gen)
    if key in _c: return _c[key].copy()
    im=cv2.imread(f'{K}/parca/{ad}.png',cv2.IMREAD_UNCHANGED)
    s=gen/im.shape[1]; S=2
    big=cv2.resize(im,None,fx=s*S,fy=s*S,interpolation=cv2.INTER_CUBIC)
    big=cv2.GaussianBlur(big,(0,0),max(1.0,s*S*0.6))
    a=big[:,:,3]>127
    opak=im[im[:,:,3]>250][:,:3].astype(np.float32)
    idx=np.random.RandomState(0).choice(len(opak),min(40000,len(opak)),replace=False)
    _,_,pal=cv2.kmeans(opak[idx],7,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,30,0.5),3,cv2.KMEANS_PP_CENTERS)
    rgb=big[:,:,:3].astype(np.float32)
    lab=np.zeros(rgb.shape[:2],np.uint8); best=np.full(rgb.shape[:2],1e12,np.float32)
    for i,p in enumerate(pal):
        d=((rgb-p)**2).sum(2)
        m=d<best; lab[m]=i; best[m]=d[m]
    lab=cv2.medianBlur(lab,9)
    out=np.zeros(big.shape,np.uint8); out[:,:,:3]=pal[lab].astype(np.uint8); out[:,:,3]=a*255
    out=cv2.resize(out,None,fx=1/S,fy=1/S,interpolation=cv2.INTER_AREA)
    r=Image.fromarray(cv2.cvtColor(out,cv2.COLOR_BGRA2RGBA)); _c[key]=r; return r.copy()
def yuz(yol,gen):
    im=Image.open(yol if os.path.exists(yol) else f'{K}/parca/{yol}.png').convert('RGBA')
    bb=im.getchannel('A').point(lambda v:255 if v>40 else 0).getbbox(); im=im.crop(bb)
    return im.resize((gen,int(im.height*gen/im.width)),Image.LANCZOS)
def font(ad,boy): return ImageFont.truetype(f'{F}/{ad}',boy)
FN={'anton':'Anton-Regular.ttf','bebas':'BebasNeue-Regular.ttf','slab':'AlfaSlabOne-Regular.ttf','el':'Pacifico-Regular.ttf','bungee':'Bungee-Regular.ttf'}
def metin_img(t,f,gen,renk,ara=0,maxboy=None):
    """Metni verilen genislige sigdirip seffaf gorsel dondurur."""
    d=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    boy=400
    def olc(b):
        ft=font(FN[f],b); return sum(d.textlength(c,font=ft) for c in t)+ara*b/100*(len(t)-1)
    boy=int(400*gen/olc(400))
    if maxboy: boy=min(boy,maxboy)
    ft=font(FN[f],boy); w=int(olc(boy))+8; a=ara*boy/100
    asc,desc=ft.getmetrics(); im=Image.new('RGBA',(w,asc+desc+20),(0,0,0,0)); dd=ImageDraw.Draw(im); x=4
    for c in t:
        dd.text((x,10),c,font=ft,fill=renk); x+=dd.textlength(c,font=ft)+a
    return im.crop(im.getbbox())
def kalp(boy,renk=KIRMIZI):
    S=4; n=boy*S; m=Image.new('L',(n,n),0); d=ImageDraw.Draw(m)
    d.ellipse((0,0,n*0.52,n*0.52),fill=255); d.ellipse((n*0.48,0,n,n*0.52),fill=255)
    d.polygon([(n*0.035,n*0.36),(n*0.5,n*0.98),(n*0.965,n*0.36),(n*0.5,n*0.2)],fill=255)
    r=Image.new('RGBA',(n,n),renk+(0,)); r.putalpha(m); return r.resize((boy,boy),Image.LANCZOS)
def kafa_olcu(f):
    """Kafanin ust bolgesindeki genisligi ve merkezini bulur (sac/omuz genisligi yaniltmasin)."""
    a=np.array(f.getchannel('A'))>60; h=a.shape[0]
    ys=range(int(h*0.16),int(h*0.34))
    xs=[(np.where(a[y])[0].min(),np.where(a[y])[0].max()) for y in ys if a[y].any()]
    l=np.median([x[0] for x in xs]); r=np.median([x[1] for x in xs])
    return r-l,(l+r)/2
def etiket(boy=120,aci=-8):
    ft=font(FN['anton'],boy); t='YOUR PHOTO HERE'; d=ImageDraw.Draw(Image.new('RGBA',(10,10))); w=int(d.textlength(t,font=ft))
    p=Image.new('RGBA',(w+boy*2,int(boy*1.9)),(0,0,0,0)); pd=ImageDraw.Draw(p)
    pd.rounded_rectangle((0,0,p.width-1,p.height-1),radius=p.height//2,fill=KREM+(255,),outline=YESIL+(255,),width=boy//9)
    pd.text((boy,boy*0.22),t,font=ft,fill=YESIL)
    return p.rotate(aci,resample=Image.BICUBIC,expand=True)
def kirp(im): return im.crop(im.getbbox())
def kafa(yz,gen,tur='sapka',ilan=False,et=True):
    """Yuz + aksesuar grubu. gen = alin hizasindaki kafa genisligi (piksel)."""
    f0=yuz(yz,1000); kw,_=kafa_olcu(f0)
    f=yuz(yz,int(1000*gen/kw)); kw,kc=kafa_olcu(f)
    P=int(gen*1.6); C=Image.new('RGBA',(f.width+2*P,f.height+2*P),(0,0,0,0)); fx,fy=P,P; cx=fx+kc
    def ust(p,y): C.alpha_composite(p,(int(cx-p.width/2),int(y)))
    if tur=='elf':
        b=keskin('elf-govde',int(gen*1.75)); C.alpha_composite(b,(int(cx-b.width*0.49),int(fy+f.height-gen*0.22)))
    if tur=='kutu':
        kb=keskin('hediye-kutusu',int(gen*1.9)); kx=int(cx-kb.width*0.36); ky=int(fy+f.height-kb.height*0.47)
        C.alpha_composite(kb,(kx,ky))
    C.alpha_composite(f,(fx,fy))
    if tur=='kutu':
        on=kb.crop((0,int(kb.height*0.37),int(kb.width*0.795),kb.height)); C.alpha_composite(on,(kx,ky+int(kb.height*0.37)))
    if tur=='sapka':
        s=keskin('sapka',int(gen*1.42)); C.alpha_composite(s,(int(cx-s.width*0.44),int(fy+gen*0.42-s.height)))
    if tur=='elf':
        s=keskin('elf-sapka',int(gen*1.62)); ust(s,fy+gen*0.42-s.height)
    if tur=='geyik':
        s=keskin('boynuz',int(gen*1.22)); ust(s,fy+gen*0.30-s.height)
        n=keskin('burun',int(gen*0.2)); ust(n,fy+f.height*0.50)
    if ilan and et:
        e=etiket(int(gen*0.085)); C.alpha_composite(e,(int(cx+gen*0.05),int(fy+f.height*0.80-e.height/2)))
    return kirp(C)
def yan(grp,ara):
    h=max(g.height for g in grp); w=sum(g.width for g in grp)+ara*(len(grp)-1)
    R=Image.new('RGBA',(w,h),(0,0,0,0)); x=0
    for g in grp: R.alpha_composite(g,(x,h-g.height)); x+=g.width+ara
    return R
def bant(renk,ters=False,gen=4300):
    n=18; w=gen/n; R=Image.new('RGBA',(gen,330),(0,0,0,0)); d=ImageDraw.Draw(R)
    for i in range(n): d.polygon([(i*w,200),(i*w+w/2,0),(i*w+w,200)],fill=renk)
    d.rectangle((0,250,gen,300),fill=renk)
    return R.transpose(Image.FLIP_TOP_BOTTOM) if ters else R
def cizgi(renk,gen=2400,kal=24):
    R=Image.new('RGBA',(gen,kal),(0,0,0,0)); ImageDraw.Draw(R).rounded_rectangle((0,0,gen-1,kal-1),radius=kal//2,fill=renk); return R
def yigin(parcalar):
    """[(gorsel, ustBosluk)] listesini ortalayarak alt alta dizer."""
    w=max(p.width for p,_ in parcalar); h=sum(p.height+b for p,b in parcalar)
    R=Image.new('RGBA',(w,h),(0,0,0,0)); y=0
    for p,b in parcalar:
        y+=b; R.alpha_composite(p,((w-p.width)//2,y)); y+=p.height
    R=kirp(R)
    if R.width>W: R=R.resize((W,int(R.height*W/R.width)),Image.LANCZOS)
    return R

def tasarim(kod,v,yuzler=None,metin=None,ilan=False):
    A=YESIL if v=='koyu' else KREM
    B=KIRMIZI if v=='koyu' else KREM
    Y=yuzler or []; g=lambda i,d: Y[i] if i<len(Y) else d
    T=metin_img
    if kod=='ph01':
        p=[(T('Dear Santa,','el',2600,B),0),(kafa(g(0,'yuz-adam'),1500,ilan=ilan),150),(T('I CAN EXPLAIN','anton',3900,A),170),(T(metin or 'YOUR NAME HERE','bebas',2400,B,ara=8,maxboy=330),150)]
    elif kod in('ph02','ph03'):
        kim='GIRLFRIEND' if kod=='ph02' else 'BOYFRIEND'
        i_=T('I','anton',170,A); my=T('MY','anton',760,A); k=kalp(int(i_.height*1.02))
        ust=yan([i_,k,my],150)
        p=[(ust,0),(T(metin or kim,'anton',3900,A,maxboy=820),130),(kafa(g(0,'yuz-kadin' if kod=='ph02' else 'yuz-adam'),1500,ilan=ilan),170),(T('MERRY CHRISTMAS','bebas',2700,B,ara=8),170)]
    elif kod=='ph04':
        p=[(T('MERRY','anton',2300,A),0),(kafa(g(0,'yuz-kopek'),1500,ilan=ilan),150),(T('WOOFMAS','anton',3700,B),150),(T(metin or "Your Pet's Name",'el',2300,A,maxboy=380),150)]
    elif kod=='ph05':
        ad=[g(0,'yuz-adam'),g(1,'yuz-kadin') if len(Y)!=1 else Y[0],g(2,'yuz-dede') if len(Y)!=1 else Y[0]]
        sira=yan([kafa(a,900,ilan=ilan,et=(i==1)) for i,a in enumerate(ad)],160)
        p=[(bant(B),0),(T('THIS IS MY','bebas',2300,A,ara=10),170),(T('UGLY CHRISTMAS','anton',4100,B),150),(sira,170),(T('SWEATER','anton',3300,A),160),(bant(B,True),170)]
    elif kod=='ph06':
        p=[(kafa(g(0,'yuz-kiz'),1250,'elf',ilan=ilan),0),(T(metin or 'YOUR NAME','anton',3000,B,maxboy=700),150),(T('THE ELF','slab',2500,A),150)]
    elif kod=='ph07':
        p=[(T('THE REAL GIFT','anton',3900,A),0),(T('IS THIS FACE','anton',3900,B),150),(kafa(g(0,'yuz-dede'),1350,'kutu',ilan=ilan),170),(T("You're welcome",'el',2300,A),120)]
    elif kod=='ph08':
        p=[(T('OH DEER','anton',3300,A),0),(kafa(g(0,'yuz-dede'),1500,'geyik',ilan=ilan),150),(T("IT'S CHRISTMAS",'anton',3900,B),170),(T(metin or 'YOUR NAME HERE','bebas',2400,A,ara=8,maxboy=330),150)]
    elif kod=='ph09':
        ad=[g(0,'yuz-bebek'),g(1,'yuz-kiz')]+Y[2:4]
        gw=int(min(1250,3300/len(ad)))
        sira=yan([kafa(a,gw,ilan=ilan,et=(i==0)) for i,a in enumerate(ad)],200)
        p=[(T(metin or "Grandma's",'el',2900,B),0),(T('FAVORITE GIFTS','anton',4000,A),170),(sira,170),(cizgi(B),190),(T('KIDS NAMES HERE','bebas',2600,A,ara=8),120)]
    elif kod=='ph10':
        p=[(T("Santa's",'el',2300,B),0),(T('FAVORITE COOK','anton',4000,A),170),(kafa(g(0,'yuz-kadin'),1500,ilan=ilan),170),(T(metin or 'YOUR NAME HERE','bebas',2400,B,ara=8,maxboy=330),170)]
    return yigin(p)
KODLAR=['ph%02d'%i for i in range(1,11)]
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('kod',nargs='?'); ap.add_argument('--yuz',action='append'); ap.add_argument('--metin'); ap.add_argument('--renk',default='koyu'); ap.add_argument('--cikti')
    a=ap.parse_args(); os.makedirs(f'{K}/cikti',exist_ok=True)
    if a.yuz:
        tasarim(a.kod,a.renk,a.yuz,a.metin).save(a.cikti or f'{K}/cikti/siparis.png')
    else:
        for k in ([a.kod] if a.kod else KODLAR):
            tasarim(k,'koyu').save(f'{K}/cikti/{k}-baski-ornek.png')
            for v in('koyu','acik'): tasarim(k,v,ilan=True).save(f'{K}/cikti/{k}-{v}.png')
            print(k)
