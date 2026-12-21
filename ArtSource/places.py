"""Desert Run's two additional road stops, hand-drawn at 640x360.
Run python -B places.py from ArtSource. Requires Pillow and the shared pixels.py.
The moving vehicle, characters, interactivity indicators and pickups are separate.
"""
from pathlib import Path
import math, random, sys
HERE = Path(__file__).resolve().parent
if not (HERE / 'pixels.py').exists():
    sys.path.insert(0,str(HERE.parent.parent / 'outputs/DesertRun/ArtSource'))
import pixels as p
from pixels import (start, mix, rect as r, dot, line as l, poly as q, oval as o,
                    panel, shade, light, ri, pick)
DEST = p.assets if (HERE / 'pixels.py').exists() else HERE
INK = '211d2b'
SUN = 'ffdb8d'
PI = math.pi

def finish(name):
    p.im.convert('RGB').save(DEST/(name+'.png'))

def paint(x,y,w,h,tint,amount):
    px=p.im.load()
    for j in range(max(y,0),min(y+h,360)):
        for i in range(max(x,0),min(x+w,640)):
            px[i,j]=mix(px[i,j],tint,amount)

def tint(x,y,c,t):
    if 0<=x<640 and 0<=y<360:dot(x,y,mix(p.im.getpixel((x,y)),c,t))

def stripe(x,y,w,c,t):
    if 0<=x<640 and 0<=y<360:r(x,y,w,1,mix(p.im.getpixel((x,y)),c,t))

def arc(x,y,rad,co):
    p.d.ellipse((x-rad,y-rad,x+rad,y+rad),outline='#'+co,width=1)

def cable(x,y,X,Y,sag,c):
    for i in range(x,X+1):
        t=(i-x)/(X-x)
        dot(i,round(y+(Y-y)*t+4*t*(1-t)*sag),c)

def skyline(base,a,co,rim):
    jitter=0
    for x in range(640):
        jitter=.93*jitter+ri(-1,1)*.92
        y=int(base+a*(math.cos(x/44)+.43*math.cos(x/12)+.19*math.sin(x/5))+jitter)
        r(x,y,1,190-y,co)
        if x%47<18:r(x,y,1,ri(1,3),rim)

def clouds(x,y,lobes,body,rim,underside):
    # The silhouette is defined by overlapping elliptical lobes with a sheared base.
    for i,h,w in lobes:
        for j in range(-w,w+1):
            t=math.sqrt(max(0,1-(j/w)**2))
            u=x+i+j
            a=y-int(h*t)-ri(0,1)
            r(u,a,1,y-a+1,body)
            if j>w//6:r(u,a,1,ri(1,2),rim)
            if j<0 and j%5==1:r(u+2,a+3,ri(1,7),1,underside)
    a=x+min(i-w for i,h,w in lobes);b=x+max(i+w for i,h,w in lobes)
    r(a+3,y,b-a-5,1,rim)
    for k in range(28):
        xx=ri(a+3,b-9);yy=ri(y-6,y+5)
        r(xx,yy,min(ri(1,28),b-xx),1,pick([rim,body,underside]))

def grass(x,y,k,colors):
    a,b,c=colors
    for j in range(17):
        dx=ri(-k,k);u=x+dx;v=y-ri(k//4,k)+int(abs(dx)*.50)
        q(pick([a,b,a]),x+dx//4,y,u,v,x+dx//3+max(1,k//10),y)
        if j%4==0:l(c,u,v,u-dx//4,v+max(1,(y-v)//3))

def rock(x,y,k,colors):
    a,b,c=colors
    q(a,x-k,y,x-k//2,y-k//2,x+k//4,y-k*2//3,x+k,y-1,x+k//2,y+2)
    q(b,x-k,y,x-k//2,y-k//2,x+k//4,y-k*2//3,x+k//2,y-k//3,x-k//3,y-k//4)
    l(c,x-k,y-1,x-k//2,y-k//2,x+k//4,y-k*2//3)

def yucca(x,y,k,palette):
    a,b,c=palette
    for j in range(25):
        t=j/24*2.9-1.45
        dx=int(k*math.sin(t)*random.uniform(.58,1));dy=int(k*math.cos(t)*random.uniform(.51,1.14))
        tip=x+dx,y-dy
        bend=x+dx//3,y-dy*2//3
        q(a,x-3,y,*bend,*tip,x+dx//2+2,y-dy//3,x+3,y)
        l(b if j%4 else c,x,y-4,*bend,*tip)
    if k>23:
        l(a,x,y,x+2,y-k-7,x+5,y-k-17)
        for j in range(6):
            o(x+4+ri(-2,2),y-k-8-j*2,2,2,pick([a,b]));dot(x+5,y-k-9-j*2,c)

def edge(dusk):
    # Keep the entire walk path clear, including the three pickup positions.
    palette=('121927','29253b','754761') if dusk else ('1f2028','4f3030','b05b38')
    shrub=('131a2d','243043','655174') if dusk else ('1b2429','3b3632','ae6538')
    for x in range(0,640,4):
        h=int(12+7*math.cos((x-17)/49)+4*math.sin(x/17)+ri(-2,3))
        r(x,359-h,4,h+1,palette[0])
        grass(x,362-h,ri(4,17),shrub)
    for i in range(29):
        rock(ri(0,639),ri(340,364),ri(8,24),palette)
    for x,k in [(15,38),(91,23),(389,18),(617,31)]:
        yucca(x,359,k,shrub)
    for x,y in [(12,252),(636,260),(224,332),(449,334),(11,307)]:
        for j in range(5):grass(x+ri(-15,15),y+ri(-4,4),ri(4,13),palette)
        rock(x,y,ri(7,15),palette)

def vehicle_shadow(dusk):
    a,b=('302335','171926') if dusk else ('833b32','49242b')
    q(a,0,203,68,181,315,184,338,204,243,216,3,211)
    q(b,8,204,79,193,329,197,328,206,145,209)
    for i in range(33):r(ri(4,314),ri(204,210),ri(3,14),1,pick([a,b]))

DIGITS={
  '0':('111','101','101','101','111'),
  '1':('010','110','010','010','111'),
  '2':('111','001','111','100','111'),
  '3':('111','001','111','001','111'),
  '6':('111','100','111','101','111'),
  '8':('111','101','111','101','111'),
  '9':('111','101','111','001','111'),
  'A':('010','101','111','101','101'),
  'C':('111','100','100','100','111'),
  'E':('111','100','110','100','111'),
  'I':('111','010','010','010','111'),
  'N':('101','111','111','111','101'),
  'O':('111','101','101','101','111'),
  'V':('101','101','101','101','010'),
  'Y':('101','101','010','010','010')
}
def type3(x,y,string,col,scale=1):
    for j,c in enumerate(string):
        if c not in DIGITS:continue
        for b,row in enumerate(DIGITS[c]):
            for a,v in enumerate(row):
                if v=='1':r(x+scale*(j*4+a),y+scale*b,scale,scale,col)

def fuel(dusk):
    # Route 66 enamel dispenser, the same interaction point as the first desert stop.
    dark='251b2f' if dusk else '342027'
    top='fe7f85' if dusk else 'ffd079'
    a,b=('ae3942','672338') if dusk else ('d74625','812828')
    x=397;y=156
    q('292133' if dusk else '9b4b37',377,209,396,201,425,204,431,211,399,216)
    panel(x-3,y+50,35,7,top,'6d4447',dark)
    panel(x,y,28,51,top,b,dark)
    shade(x+2,y+19,22,30,a,b,3)
    panel(x+2,y+2,23,17,'fff3b6','e6b170',dark)
    r(x+5,y+5,16,7,dark);type3(x+7,y+6,'089','fee4ae')
    r(x+4,y+14,6,2,'a6412c');r(x+12,y+14,9,1,'7f4e3e')
    for offset in (0,1):
        l(dark,x+26+offset,y+6,x+33+offset,y+10,x+37+offset,y+41,x+34+offset,y+47,x+29+offset,y+45,x+28+offset,y+27)
    r(x+25,y+21,6,11,dark);r(x+28,y+20,2,6,'957c67')
    o(x+13,y-8,10,10,dark);o(x+13,y-8,9,9,'ffe18b')
    type3(x+10,y-10,'66','b53236')
    r(x+4,y+22,2,23,'eb7440');r(x+7,y+24,1,17,top)
    for j in range(4):r(x+15,y+39+j*2,7,1,dark)
    if dusk:
        light(410,149,25,26,'ffc769',.27)
        r(x+25,y+2,1,43,'ea5680')

def evening():
    shade(0,0,640,81,'191f43','a14c75',3)
    shade(0,80,640,69,'a14c75','ff9b60',3)
    light(336,124,206,89,'ff915b',.52)
    for j in range(121):
        x,y=ri(1,638),ri(2,89)
        tint(x,y,'ffd9be',random.uniform(.13,.74))
        if j%19==1:
            for a,b in [(0,1),(0,-1),(1,0),(-1,0)]:tint(x+a,y+b,'efd1ff',.30)
            dot(x,y,'fff4d2')
    # A thin ivory crescent and a low cloud bank.
    light(307,38,53,43,'ffc3c0',.18)
    for i in range(-14,15):
        for j in range(-14,15):
            if i*i+j*j<=175 and (i+6)**2+(j+3)**2>155:dot(307+i,38+j,'ffe0b6')
    clouds(77,59,[(-62,32,55),(-14,42,49),(28,22,33),(66,12,43)],'52335d','bd5f7c','663661')
    clouds(226,69,[(-20,6,29),(6,12,19),(23,5,21)],'954569','e97a77','ab4e71')
    clouds(601,51,[(-43,7,41),(-7,13,35),(30,28,39)],'59335c','ce647a','733660')
    for i in range(93):
        x,y=ri(2,632),ri(61,119)
        stripe(x,y,ri(3,28),'ffbc72',random.uniform(.13,.50))
    skyline(118,7,'ac4c65','ea6b63')
    skyline(129,9,'753854','a04a61')
    skyline(139,6,'442b4b','64334f')
    # Distant lights of Albuquerque.
    for i in range(91):
        x=ri(0,440);y=ri(133,148)
        r(x,y,ri(3,14),21,'332945')
        for j in range(ri(1,4)):
            r(x+ri(0,5),y+ri(2,7),ri(1,3),1,pick(['ef8359','ffbc7a','bc4e5e','946583']))
    for x,h in [(201,13),(278,17),(335,27),(349,19),(382,18)]:
        r(x,142-h,1,h,'332945');r(x-1,144-h,3,1,'332945')
        dot(x,141-h,'ff6c48');light(x,141-h,5,6,'ea474a',.26)
    # Two-lane blacktop separated from the motel by a narrow gravel verge.
    shade(0,145,640,23,'51334a','372639',3)
    r(0,150,640,2,'bd6265');r(0,154,640,2,'201e30')
    r(0,161,640,1,'b06659')
    for x in range(2,439,36):r(x,156,20,1,'cb7760')
    for x in range(0,446,4):grass(x,152,ri(2,8),('251f34','38233c','99455c'))
    for i in range(2):
        x=[48,211][i];y=[33,62][i];w=4-i
        r(x,y-4,w,154-y,'211d32');r(x+w-1,y,1,126-y,'753451')
        for d in (0,7):
            r(x-9,y+d,22,2,'221a30')
            for j in (-7,-2,8):r(x+j,y+d-2,2,3,'211b32')
        for j in range(2):
            if i==0:
                cable(-44,13+7*j,x,y+j*7,13,'251d33')
                cable(x,y+7*j,211,62+7*j,19,'251d33')
            else:cable(x,y+7*j,356,116+j*3,14,'312035')
    # Last visible span of wire fades behind the road cut.
    r(354,113,3,35,'302035')
    for j in range(2):
        r(351,116+j*3,9,1,'302035')
        cable(357,116+j*3,390,136+j*2,4,'35243c')
    r(390,134,2,15,'302035')
    # Water tower silhouette.
    for x in [125,146]:
        r(x,64,3,75,'302039')
    l('302039',125,69,147,94,125,118,147,134)
    l('302039',147,69,125,94,147,118,125,134)
    q('34213b',115,51,135,42,157,51,157,68,138,76,115,68)
    l('9c475c',136,42,157,51,157,68)
    r(113,51,46,2,'291c32');r(113,66,46,2,'291c32')
    for x in range(118,157,5):r(x,54,1,11,'552845')
    r(135,37,1,7,'252137');dot(135,37,'ff7754')

def courtyard():
    shade(0,165,640,26,'694456','644059',3)
    shade(0,190,640,168,'5f4058','332938',3)
    # Sand encroaches on a broken asphalt surface.
    for x in range(640):
        h=ri(2,6)+int(12+5*math.sin(x/8)+5*math.cos(x/26))
        r(x,163,1,h,'7f4952');r(x,165,1,1,'c76159')
    for i in range(3870):
        x=ri(0,639);y=ri(167,359)
        stripe(x,y,ri(1,4 if i%7 else 17),pick([INK,'995b67','ed8c76','7a3a59']),random.uniform(.14,.37))
    for j in range(118):
        x=ri(0,440);y=ri(161,172)
        grass(x,y,ri(3,9),('342037','57334b','ae5053'))
    for i in range(5):
        x=90+132*i
        for y in range(229,335):
            if ri(0,13):stripe(x+(y-229)*3//5,y,ri(2,4),'f2a170',random.uniform(.23,.44))
    for x,y in [(0,280),(471,237),(302,305),(132,267),(578,255),(43,312),(229,250),(357,213),(484,319)]:
        for j in range(10):
            u,v=x+ri(2,10),y+ri(-4,4)
            l('382439',x,y,u,v)
            if j in (2,6):
                l('372334',x,y,x+ri(-5,7),y+ri(1,7))
            x,y=u,v
    for x,y,w,h,c in [(407,230,34,32,'ff9860'),(527,240,73,55,'fc4e7a'),(628,260,48,70,'3bdfdc'),(323,253,63,26,'a46571')]:
        light(x,y,w,h,c,.13)
        for i in range(181):
            yy=ri(-h,h);xx=ri(-w,w)
            a=(1-(yy/h)**2-(xx/w)**2)
            if a>0:stripe(x+xx,y+yy,ri(2,15),c,a*random.uniform(.08,.38))
    vehicle_shadow(True)
def neon(points,c,core):
    pts=list(zip(points[::2],points[1::2]))
    p.d.line(pts,'#1c1b33',width=5,joint='curve')
    p.d.line(pts,'#'+c,width=3,joint='curve')
    p.d.line(pts,'#'+core,width=1,joint='curve')

def sign():
    # Bent glass letters rather than a scaled font.
    for x in [439,491]:
        panel(x,39,7,60,'826674','39253e',INK)
        r(x+4,42,1,39,'bc6374')
    cable(445,63,499,61,17,INK)
    q('141829',393,38,507,32,517,67,399,74)
    q('41233e',396,40,505,34,514,65,401,72)
    l('bf455f',396,40,505,34,514,65,401,72,396,40)
    bent=[
        [408,63,407,46,414,53,420,45,421,62],
        [431,61,428,58,427,47,430,44,437,44,440,47,441,57,438,61,431,61],
        [453,59,452,44],[445,44,459,43],
        [476,42,465,43,466,59,477,58],[466,51,474,50],
        [483,42,485,58,498,57]
    ]
    for pts in bent:neon(pts,'ff3159','ffcc99')
    # A broken cyan arrow angles across the office.
    neon([398,77,505,70,511,79,516,55,493,58,502,64],'28c3bd','acfff3')
    q('1e2236',431,77,482,74,485,89,433,91)
    panel(434,76,51,15,'a24a62','34233c',INK)
    type3(438,81,'NO','734052')
    type3(449,81,'VACANCY','ff8558')
    for x in range(437,482,5):
        dot(x,78,'ad493e');dot(x,88,'9d4a3b')
    # Mid-century roadside starburst.
    x=398;y=35
    for j in range(8):
        t=j*PI/4
        w=19 if j%2==0 else 11
        l('f6724c',x,y,x+round(math.sin(t)*w),y+round(math.cos(t)*w))
    o(x,y,7,7,'be3a49');o(x,y,4,4,'ffe497')
    q('fff9bb',398,19,400,33,412,35,400,37,398,50,396,37,384,35,396,33)
    light(x,y,28,27,'ff9149',.33)
    light(456,50,89,36,'ff334a',.22)
    light(465,74,66,21,'27d6bd',.17)

def motel():
    dark='1b1a2c'
    q('281f34',390,199,440,177,639,181,639,205,486,210)
    r(443,101,197,91,'865051')
    for x in range(443,640,8):
        r(x,115,8,66,pick(['724657','673e51','814553','714553']))
    for j in range(8):
        for x in range(446-(j%2)*8,640,16):
            panel(x,156+j*4,16,5,'855153',pick(['5e3546','723a48','683645']),'45283e')
    r(443,103,198,16,'48283e')
    r(443,107,198,4,dark)
    for i in range(235):
        x,y=ri(444,639),ri(113,181)
        stripe(x,y,ri(1,4),pick([dark,'d56562']),.3)
    # Faded coral fascia, enamel cap and cool tube.
    q('452538',423,90,628,90,648,109,435,109)
    for x in range(424,634,6):
        l('b2525e',x,91,x+11,102);l('683541',x+2,91,x+13,102)
    r(421,89,219,3,'271d31');r(422,89,218,1,'f68564')
    panel(430,99,212,11,'e2726d','642d44',dark)
    r(433,102,207,2,'ef384f');r(434,102,202,1,'ff806b')
    r(434,107,206,2,'2c5e63');r(436,107,198,1,'53c2b5')
    for x in [437,490,554,611]:
        r(x,100,2,9,'45223b')
    # Television aerial, collapsed roof vent and a pitched cable across the eaves.
    for i in (0,1):l(dark,591+i,89,596+i,48)
    l(dark,580,59,612,62)
    for i in range(5):l(dark,584+i*6,56+i//3,582+i*6,63+i//3)
    cable(546,89,592,73,4,dark)
    panel(547,77,26,13,'ab5d63','603d58','321f33')
    for i in range(3):r(550,80+i*3,18,1,'2b2132')
    sign()
    # Service stairs and front curb.
    panel(430,186,212,7,'ab6362','6a485c','282134')
    panel(427,193,213,6,'965560','503247','211d31')
    for x in range(438,640,32):
        r(x,188,1,5,dark);r(x-7,194,1,4,dark)
    for x in [475,586,635]:
        panel(x,146,40,13,'844853','4c2b41','211c2e')
    for idx,x in enumerate([449,557]):
        panel(x,122,31,64,'b15662','332238',dark)
        panel(x+3,124,25,60,'4c8374','275864' if not idx else '3b2b42',dark)
        for j in range(2):
            panel(x+6,133+22*j,19,18,'223345' if not idx else '32253a','244556' if not idx else '37273b','48605e')
        o(x+23,153,2,2,dark);dot(x+23,152,'ffc875')
        r(x+10,126,11,7,dark)
        type3(x+12,127,'12' if not idx else '13','ffc68b')
        r(x+1,182,29,2,'c97562' if idx==0 else '171b29')
        r(x-1,185,34,3,'302034')
        if idx:
            for yy,dy in [(137,8),(166,-12)]:
                q('43283a',x-3,yy,x+34,yy+dy,x+34,yy+dy+5,x-3,yy+5)
                l('a76658',x-3,yy,x+34,yy+dy)
                dot(x+1,yy+2,INK);dot(x+30,yy+dy+2,INK)
    for x in [485,593]:
        panel(x,122,56,35,'ac6159','212537',dark)
        shade(x+2,124,50,30,'312643','37455c',2)
        for y in range(125,153,4):
            r(x+3,y,48,1,'5f5163' if x==593 else 'a66265')
            r(x+3,y+1,48,1,'222333')
            if x==485:r(x+30,y,20,1,'ffc071')
        for xx in (x+3,x+43):
            for i in range(4):r(xx+i*2,124,2,28,pick(['622e42','983f50','7c3b4b']))
        for j in (0,26,52):r(x+j,122,3,33,dark)
        r(x,153,56,3,dark);r(x-2,156,59,2,'db8367')
        if x==593:
            q(dark,607,125,611,134,618,136,611,140,608,148,613,151,603,151,604,128)
            l('9c7d7e',608,146,616,147,618,152)
    for x in [438,546,634]:
        panel(x,109,6,89,'e66b61','78384d',dark)
        r(x,112,1,74,'5b8b83');r(x+1,112,1,74,'356663')
        panel(x-3,182,12,16,'8f4957','52324c',dark)
        l('3e2135',x+5,124,x+18,110)
    # Wall lights and framed air-conditioner.
    for x in [485,592]:
        panel(x-4,112,9,10,'743449',INK,dark)
        r(x-2,114,5,6,'fe8646');r(x-1,114,3,5,'fff39c')
        light(x,118,26,33,'ff9655',.29)
    panel(489,162,28,16,'c28c76','736876',dark)
    for j in range(4):r(492,165+j*3,18,1,'32253d')
    for j in range(2):o(513,167+j*4,1,1,dark)
    # Small roadside ice machine, disconnected cable and weed-fringed curb.
    panel(602,154,29,38,'7ce8c8','6cb7ae',dark)
    panel(604,156,25,12,'a7f4ce','1f4a61','203549')
    type3(611,159,'ICE','b6ffda')
    panel(606,169,21,17,'274458','3c7983','91bfac')
    r(611,172,10,2,dark)
    light(615,162,41,38,'50f4e3',.21)
    for x in [435,496,558,588,637]:
        for j in range(3):grass(x+ri(-7,7),ri(194,201),ri(6,11),('271d31','472337','95524e'))
    # Sign glow spill on underside of canopy and on palms of gravel.
    light(480,104,121,28,'ec2a55',.13)
    light(520,137,40,34,'ff6c48',.13)

def route66():
    random.seed(661)
    start()
    evening()
    courtyard()
    motel()
    fuel(True)
    # Rusty posts left along the shoulder.
    for x,y in [(15,261),(625,278)]:
        q('2f2032',x-11,y+1,x,y-3,x+5,y,x+2,y+2)
        panel(x-2,y-29,6,30,'a05955','5e3b46','211a32')
        r(x-1,y-26,3,7,'e26249');r(x-1,y-26,2,3,'ffb55b')
    edge(True)
    finish('Route66')


def strata(contour,foot,stone,side=1,rough=1):
    # A hand-defined escarpment profile, with repeated fine sandstone beds and long
    # vertical erosion channels. Light is always from the centre of the canyon.
    hi,pale,lit,rust,dark,recess=stone
    columns=[]
    for (x,y),(X,Y) in zip(contour,contour[1:]):
        if X<=x:continue
        for u in range(x,X):
            t=(u-x)/(X-x)
            a=round(y+(Y-y)*t+math.sin(u*.32)*rough*.32)+ri(-rough,rough)
            if a<foot:columns.append((u,a))
    fixed=ri(0,40)
    for x,y in columns:
        out=math.sin((x+fixed)*.22)+math.cos((x+71)*.4)*.36
        slope=math.sin((x+fixed)*.22+side*.65)+math.cos((x+71)*.4+side*.52)*.36
        level=out+.52*math.sin(x*.071)
        bottom=foot-y
        r(x,y,1,bottom,dark)
        if level<-.67:r(x,y,1,int(bottom*.93),recess)
        if level>-.72:
            r(x,y,1,int(bottom*(.74+.11*math.sin(x*.08))),rust)
        if level>-.11 and slope>out-.25:
            r(x,y,1,int(bottom*(.42+.2*math.cos(x*.17)+.18*level)),lit)
        if slope>out+.055:
            r(x,y,1,int(bottom*(.18+.08*math.cos(x*.41))),lit if level<-.21 else pale)
        for j in range(5,foot-y,9):
            b=y+j+round(math.cos(x/23)*.7+math.sin(x/8)*.44)
            if b>=foot-1:continue
            tint(x,b,recess,.35)
            if x%37<14:tint(x,b+1,hi,.18)
        if x%19 in [2,3,7]:
            r(x,y+3,1,min(bottom-3,ri(3,14)),dark)
        if x%31>26 and bottom>21:
            n=y+ri(9,14)
            r(x,n,1,ri(4,8),rust)
        r(x,y,1,min(bottom,ri(1,2)),hi if level>-.62 else pale)
    # Continuous horizontal shelves follow the distant valley rather than each pinnacle.
    for y in range(min(y for x,y in columns)+14,foot,19):
        for x,a in columns:
            j=round(y+2*math.cos(x/34)+math.cos(x/9))
            if a+3<j<foot-4:
                f=.3+.1*math.sin(x/17)
                tint(x,j,hi,f)
                tint(x,j+1,recess,.43)
                tint(x,j+2,recess,.21)
                if x%21>8:tint(x,j-2,hi,f*.63)
    for _ in range(len(columns)//3):
        x,y=pick(columns)
        if foot>y+8:
            yy=ri(y+4,foot-2)
            stripe(x,yy,ri(1,6),pick([rust,lit,dark]),.39)

def dawn():
    shade(0,0,640,72,'28616e','ffb566',3)
    shade(0,71,640,94,'ffb56a','fff4af',3)
    light(349,75,220,145,'ff9839',.61)
    light(349,75,137,104,'ffda66',.8)
    light(349,75,80,74,'ffef9f',.84)
    o(349,75,23,23,'ffeeb3');o(349,75,21,21,'fffcce')
    clouds(145,43,[(-63,17,45),(-25,29,53),(10,22,47),(45,7,48)],'ba6851','ffc26e','ce7f54')
    clouds(459,33,[(-27,6,33),(9,20,26),(55,22,43)],'d78252','ffd77a','de8650')
    for i in range(126):
        x,y=ri(2,635),ri(3,109)
        if 327<x<373 and 51<y<94:continue
        stripe(x,y,ri(2,29),'ffe595',random.uniform(.13,.5))
    skyline(115,5,'ed9354','ffb464')
    skyline(129,6,'d16e47','eda05c')
    distant=('ffce76','ffac57','e5874d','d96c45','ba5542','b84e40')
    strata([(122,118),(231,108),(245,74),(259,73),(262,67),(281,67),(286,77),(289,102),(315,108),(318,122),(336,131)],141,distant,1)
    strata([(358,133),(370,108),(380,107),(383,86),(392,84),(394,76),(402,76),(408,99),(433,104),(438,58),(457,58),(460,53),(484,53),(521,115)],142,distant,-1)
    skyline(145,6,'ae4e40','ce6c45')
    middle=('ffb153','f79246','dc5d35','b54533','75303a','602939')
    strata([(0,41),(99,41),(106,56),(114,58),(115,43),(128,43),(133,65),(155,67),(161,78),(178,79),(184,99),(211,106),(219,118),(245,124),(253,133),(273,135),(302,160)],166,middle,1)
    strata([(423,166),(452,141),(464,137),(471,115),(490,113),(495,75),(510,64),(514,33),(528,33),(531,22),(546,22),(547,38),(558,41),(561,47),(639,42),(640,45)],168,middle,-1)
    near=('ffb04e','dc733b','b34329','8e362d','582b36','472936')
    strata([(0,12),(30,12),(38,19),(59,22),(62,55),(69,57),(71,43),(84,43),(90,72),(115,76),(122,93),(150,98),(164,123),(170,125),(182,140),(200,154),(211,164)],176,near,1)
    strata([(491,165),(502,122),(522,115),(526,102),(557,96),(559,79),(565,77),(567,38),(575,36),(582,25),(602,25),(607,3),(640,3)],178,near,-1)
    for x,y,w in [(284,42,5),(300,33,4),(313,41,3),(376,58,4)]:
        l('804336',x-w,y-2,x-2,y-2,x,y,x+2,y-2,x+w,y-2)
    light(350,82,135,104,'ffb743',.23)
    light(349,75,55,43,'fff5bc',.44)

def canyon_floor():
    shade(0,159,640,79,'f8ac52','df7942',3)
    shade(0,235,640,125,'df7942','a34534',3)
    # Channels cut through sun-bleached ochre, joining an old prospecting road.
    for j in range(76):
        y=ri(161,341);x=ri(-5,639)
        for t in range(ri(1,6)):
            stripe(x+ri(-3,9),y+t,ri(13,69),pick(['f4c161','ac4734']),random.uniform(.08,.22))
    for j in range(4690):
        x,y=ri(0,639),ri(160,359)
        stripe(x,y,ri(1,5 if j%7 else 17),pick(['52242e','992620','ffc15e','ffde7f']),ri(1,4)/11)
    for x in range(0,639,3):
        grass(x,ri(163,172),ri(3,10),('6a3931','8c4c30','eda346'))
    for i in range(121):
        x,y=ri(0,640),ri(168,185)
        if 281<x<419 and i%4!=0:continue
        rock(x,y,ri(2,13),('8a3935','c65630','ffba59'))
    for j in (0,30):
        for i in range(214):
            x=i*3;y=205+j+int((x-277)**2*.00038)
            stripe(x,y,3,'743127',random.uniform(.1,.32))
            stripe(x+1,y+1,2,'8b3024',.32)
            stripe(x,y+3,3,'ffb95e',.27)
    for x,y in [(367,315),(290,289),(152,317),(20,230),(450,264),(531,285)]:
        for i in range(7):
            xx=x+ri(-3,7);yy=y+ri(3,7)
            l('a74a33',x,y,xx,yy)
            if i%4==0:l('ad5436',xx,yy,xx+ri(4,8),yy+ri(-2,1))
            x,y=xx,yy
    vehicle_shadow(False)

def beam(x,y,u,v,size,color='6f3e30',hi='c07842'):
    for width,c,offset in [(size+2,'291e27',0),(size,color,0),(1,hi,-size//2+1)]:
        if abs(x-u)>abs(y-v):p.d.line([(x,y+offset),(u,v+offset)],fill='#'+c,width=width)
        else:p.d.line([(x+offset,y),(u+offset,v)],fill='#'+c,width=width)

def pulley(x,y,rad):
    o(x,y,rad+1,rad+1,'251c28');o(x,y,rad,rad,'885036')
    o(x,y,rad-2,rad-2,'2c2630')
    for j in range(8):
        t=j*PI/4
        l('af6940',x,y,x+int((rad-1)*math.cos(t)),y+int((rad-1)*math.sin(t)))
    o(x,y,rad//3,rad//3,'191f27')
    o(x,y,rad//3-1,rad//3-1,'b58557')
    dot(x-1,y-1,SUN)

def shaft():
    # Black opening and heavy timber entrance, set under a fractured ledge.
    q('783934',515,192,531,145,549,142,552,126,572,110,590,92,607,94,611,76,640,80,640,201)
    for i in range(39):
        xx=ri(535,639);yy=ri(max(92,144-(xx-535)//2),187)
        rock(xx,yy,ri(5,19),('542934','974032','da7139'))
    q('171b24',549,191,556,143,568,128,609,128,623,148,628,191)
    for k in range(3):
        x=554+k*8;y=133+k*6;w=66-16*k
        col=['814332','4e2f2a','322630'][k]
        top=['e48b45','87503a','52302e'][k]
        beam(x,y,x-5,190-k,6,col,top)
        beam(x+w,y,x+w+5,190-k,6,col,top)
        beam(x-5,y,x+w+5,y,6,col,top)
    for x in [552,620]:
        beam(x,157,x+(16 if x<580 else -16),135,4)
        for y in (134,155,183):
            r(x-3,y-1,8,4,'37262b');dot(x,y,'f2a15a')
    # Abandoned tracks run into the sand, cut off before the player path.
    for j in range(7):
        y=179+j*4;x=577+j*3
        q('552931',x-11-j*3,y,x+25+j*3,y,x+26+j*3,y+2,x-14-j*3,y+2)
        r(x-11-j*3,y,36+6*j,1,'b56536')
    beam(577,178,566,204,2,'834938','d39957')
    beam(594,178,624,204,2,'834938','d39957')
    # Caution stripes, warning board, dangling amber cage light.
    panel(570,119,35,16,'e98847','3a2529','211924')
    r(572,121,31,11,'c77837')
    for x in range(574,603,7):q('2d222b',x,122,x+3,122,x,130,x-3,130)
    r(577,125,24,3,'7b3b32')
    r(578,125,22,1,'f5aa55')
    l(INK,606,140,606,150)
    panel(602,147,9,10,'7a4231',INK,'161823')
    r(604,148,5,7,'e89038');r(605,150,3,5,'ffcb63')
    r(606,148,1,7,'9a5732')
    light(606,151,28,21,'fa8c23',.32)
    for i in range(14):
        x=pick([550,631])+ri(-10,6)
        rock(x,ri(187,203),ri(3,11),('492734','854336','fa9241'))

def headframe():
    # Iron winding tower. Wide rear trusses and a sloped roof over the brake.
    ink='211e28'
    q('88402e',430,192,516,179,628,202,553,207,474,201)
    for x,X in [(446,469),(536,494),(470,475),(520,495)]:
        beam(x,189,X,66,6,'704032','b8653f')
    for j in range(3):
        y=78+j*33
        x=467-j*6;X=498+j*9
        beam(x-5,y+32,X,y,3,'924b34','da8343')
        beam(x,y,X+7,y+32,3,'72382f','c6683c')
        beam(x-5,y,X+5,y,4,'814434','de8640')
        for u in [x,X]:
            o(u,y,2,2,ink);dot(u,y,'d59952')
    # Ladder visible through the gaps between braces.
    for j in range(16):
        x=462-j;y=84+6*j
        l('c68b4c',x,y,x+8,y)
    for d in [0,8]:
        beam(463+d,78,446+d,179,2,'865034','eca553')
    beam(441,71,515,71,6,'64332b','de8c47')
    for j in range(3):
        l(ink,445,55+j*6,515,55+j*6)
    for x in range(445,516,10):r(x,52,2,19,ink)
    beam(455,70,455,39,4);beam(503,70,503,39,4)
    q(ink,439,38,478,23,521,38,519,43,439,43)
    q('3e4242',443,37,479,25,516,37)
    for x in range(445,516,4):l('99704b',479,25,x,37)
    r(438,38,82,3,'593132');r(438,38,82,1,'fcb25d')
    l(SUN,440,37,478,23,517,37)
    for d in [0,2]:
        l('26212b',476,41+d,410,97+d,410,121)
        l('231f2b',491,46+d,531,134+d)
    pulley(478,53,13);pulley(498,57,7)
    # Broken hoist hook left suspended in mid-air.
    panel(406,117,9,8,'d89758','8c4832',ink)
    l(ink,410,124,410,128,413,130,413,133,411,135,408,135,406,132,406,131)
    r(409,125,2,5,ink)
    # Salvage winch and weathered machine shed.
    boxx=453
    panel(boxx,147,76,42,'dd9453','744238',ink)
    for x in range(455,529,6):
        r(x,148,5,39,pick(['744134','9d5030','7f4231']))
        r(x,149,1,32,'492d2d')
    q(ink,443,151,455,137,524,137,535,151)
    for x in range(458,526,4):
        l('7d7761',x,138,x-8,148);l('415257',x+2,138,x-5,148)
    r(443,149,91,3,'43272b');r(444,149,88,1,'ffc368')
    panel(465,156,24,33,'c06a39','21202a','412629')
    for yy in (161,167,173):r(468,yy,17,2,'483435')
    panel(494,156,27,19,'e19646','2d4144',ink)
    for x in (496,505,514):r(x,158,3,14,'60352e')
    r(496,166,23,2,ink)
    beam(442,188,532,188,4)
    pulley(455,178,12)
    panel(436,183,34,11,'ca7b42','754231',ink)
    r(441,186,23,3,'382831')
    for x in (439,461):o(x,188,2,2,'ab6141')
    # Rope spool, static metal barrel.
    for x in (478,493):
        panel(x,175,14,20,'ffc269','ac4930',ink)
        for y in [178,186,192]:r(x,y,13,2,'58302c')
        r(x+2,177,1,15,'e07a36')

def ore_cart():
    # Stranded mine cart. Deliberately bent rear wheel and chipped enamel.
    for x,y in [(533,192),(570,194)]:
        pulley(x,y,8)
    beam(522,184,584,188,3,'6e392d','c27b45')
    for i in range(17):
        rock(ri(523,580),ri(160,169),ri(4,11),pick([('3c2832','673837','ad5741'),('292531','49434a','ab805a')]))
    q('1e202b',513,160,590,163,579,188,526,185)
    q('39616a',516,162,587,165,577,185,527,183)
    q('254452',566,165,587,165,577,185,568,185)
    l('b8aa78',517,162,586,165)
    l('c67742',523,164,580,167)
    for x in [522,552,572]:
        beam(x,163+(x-522)//16,x+(-4 if x>561 else 5),183+(x-522)//15,2,'3c3634','86614a')
    for i in range(26):
        xx=ri(529,573);yy=ri(166,181)
        r(xx,yy,ri(1,4),1,pick(['5b7871','6b4c3a','a65b38','304952']))
    type3(535,171,'09','efbc70')
    beam(513,161,589,164,2,'6b3f31','d7944c')
    for x in range(526,578,7):dot(x,181+(x-526)//21,'c3926a')
    for x in [519,565,582]:
        grass(x,202,ri(8,15),('462835','6d4033','e59441'))

def sandia():
    random.seed(512)
    start()
    dawn()
    canyon_floor()
    shaft()
    headframe()
    ore_cart()
    fuel(False)
    # Dry sunlight spilling across the rising dust.
    for i in range(80):
        xx=ri(295,445);yy=ri(87,182)
        tint(xx,yy,'ffed91',random.uniform(.15,.55))
    light(351,130,104,75,'ffa844',.15)
    for x,y in [(16,202),(625,244),(145,322),(615,321)]:
        for i in range(6):grass(x+ri(-15,12),y+ri(-6,4),ri(5,15),('532931','794034','ee9941'))
        rock(x,y,ri(8,17),('662c33','ab4833','f8883e'))
    edge(False)
    finish('Sandia')

if __name__=='__main__':
    route66()
    sandia()
