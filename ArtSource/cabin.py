"""Cabin of the Bounder, 640 x 360. Hand-authored pixel scenery, drawn from scratch.
Place this script beside pixels.py and run python cabin.py.
"""
from pathlib import Path
import math,sys,random
here=Path(__file__).parent
if not (here/'pixels.py').exists():
    sys.path.insert(0,str(here.parent.parent/'outputs/DesertRun/ArtSource'))
import pixels as p
from pixels import rect as r,oval as o,line as l,dot,poly as q,shade,mix,light,ri,pick,panel
from PIL import Image,ImageDraw
random.seed(1186)
p.start()
ink='14171e'; deep='101923'; dark='1c2329'; wine='41252b'; shadow='2a2128'
sun='ffe49b'; gold='e29145'; maple='9b5031'; brass='c3753b'; ash='67514a'; peach='ffc679'
cool='226a70'; teal='42c3be'; ice='befff1'; blue='285261'
lights=[]
def lamp(x,y,w,h,c,t):
    lights.append((x,y,w,h,c,t))
def box(x,y,w,h,top,face,bottom,border=ink):
    r(x,y,w,h,border)
    r(x+1,y+1,w-2,h-2,face)
    r(x+1,y+1,w-2,1,top);r(x+1,y+2,1,h-4,top)
    r(x+2,y+h-2,w-3,1,bottom);r(x+w-2,y+2,1,h-3,bottom)
def wood(x,y,w,h,base,vertical=False,intensity=.24):
    r(x,y,w,h,base)
    for i in range(w*h//13):
        length=ri(1,13)
        dx=ri(0,w-1);dy=ri(0,h-1)
        c=mix(base,pick([ink,ink,'ffa14e','ffc57b']),random.uniform(.045,intensity))
        if vertical:r(x+dx,y+dy,1,min(h-dy,length),c)
        else:r(x+dx,y+dy,min(w-dx,length),1,c)
def paint(x,y,w,h,c,t):
    px=p.im.load()
    for j in range(max(y,0),min(360,y+h)):
        for i in range(max(x,0),min(640,x+w)):
            px[i,j]=mix(px[i,j],c,t)
def chrome(x,y,w,h,col='9da69b'):
    r(x,y,w,h,ink)
    for i in range(1,w-1):
        a=i/w
        u=.15+.64*max(0,1-abs(a-.29)*2)+.18*max(0,1-abs(a-.9)*4)
        r(x+i,y+1,1,h-2,mix(dark,col,u))
    r(x+w//4,y+1,1,h-2,mix(col,'fff4bf',.55))
def pipe(pts,thickness=4,colors=(ink,'86442f','ffad5c')):
    for offset,(width,c) in enumerate(zip([thickness+2,thickness,1],colors)):
        p.d.line([(x,y-(offset==2)) for x,y in pts], '#'+c if isinstance(c,str) else c,width=width,joint='curve')
def gauge(x,y,rad):
    o(x,y,rad+2,rad+2,ink);o(x,y,rad+1,rad+1,'8b8470');o(x,y,rad,rad,'fcdb91')
    for i in range(5):dot(x+int(math.sin(i*1.35)*rad),y+int(math.cos(i*1.35)*rad),wine)
    l('a24224',x,y,x+rad-1,y-rad+1);dot(x,y,ink)
def grate(x,y,w,h,body='69504a',rim='d18d55'):
    box(x,y,w,h,rim,body,shadow)
    for yy in range(y+3,y+h-2,3):
        r(x+3,yy,w-6,1,ink);r(x+3,yy+1,w-6,1,mix(body,rim,.4))
def pull(x,y,w,c='d19856'):
    r(x-1,y-1,w+2,5,shadow);r(x,y,w,2,'906344')
    r(x,y,w,1,c);dot(x,y+2,'fdcc73');dot(x+w-1,y+2,'bd7543')
def cupboard(x,y,w,h,base):
    hi=mix(base,'ffb355',.53);lo=mix(base,ink,.55)
    box(x,y,w,h,hi,base,lo)
    wood(x+2,y+2,w-4,h-4,base,True,.11)
    r(x+4,y+4,w-8,h-8,lo);r(x+5,y+5,w-9,h-9,hi)
    wood(x+6,y+6,w-12,h-12,mix(base,wine,.14),True,.13)
    r(x+6,y+6,w-12,2,mix(base,ink,.36))
    for yy in [y+5,y+h-9]:
        r(x,yy,2,4,ink);r(x,yy,2,2,brass)
    pull(x+w//2-5,y+h-6,10)
def plaid(x,y,w,h):
    r(x,y,w,h,'883033')
    for i in range(0,w,14):
        r(x+i,y,min(6,w-i),h,'552833')
        r(x+i+2,y,1,h,'ac5441')
        if i+9<w:r(x+i+9,y,1,h,'c87340')
    for j in range(1,h,11):
        paint(x,y+j,w,min(4,h-j),dark,.36)
        if j+6<h:paint(x,y+j+6,w,1,peach,.48)
def curtain(x,y,w,h,flip=False):
    for i in range(w):
        a=1 if not flip else -1
        ix=x+i if not flip else x+w-1-i
        t=int(min(1,i/w)*15)
        col=['55272c','74262c','a74130','bd5033','d07440','98402f','6a242e'][t%7]
        end=y+h-ri(0,2)-int(i*.2)
        r(ix,y,1,end-y,col)
        if i>0 and i<w-3:
            for j in range(y+5,end-1,12):
                r(ix,j,1,min(end-j,3),mix(col,ink,.43))
                if j+6<end:dot(ix,j+6,mix(col,peach,.47))
        if i%7==3:r(ix,y,1,end-y,mix(col,sun,.18))
        dot(ix,end-1,'de8b44')
    r(x,y+h-18,w,2,'e59842');r(x+1,y+h-16,w,2,'71402c')
    r(x if flip else x+w-2,y+h-17,2,8,gold)
def valance(x,y,w):
    box(x-1,y-2,w+2,6,'c58644','78412d',ink)
    for i in range(w):
        c=['6a3728','b65a30','cd7935','e59943','ba6430','924327'][i%6]
        h=10+int(2*math.cos(i*.28))
        r(x+i,y+2,1,h,c);dot(x+i,y+h+2,wine);dot(x+i,y+h+3,'efb551')
        dot(x+i,y+5,mix(c,wine,.52))
def desert(x,y,w,h,shift=0):
    shade(x,y,w,h,'d2583b','ffcd64',4)
    horizon=y+int(h*.7)
    for i in range(18):
        xx=ri(x,x+w-5);yy=ri(y+4,horizon-6)
        r(xx,yy,min(x+w-xx,ri(3,25)),1,pick(['ffc269','f49743','ffae56']))
    sx=x+w*2//3;sy=horizon-9
    o(sx,sy,min(w//5,12),min(w//5,12),'fff89d')
    light(sx,sy,33,23,'ffe777',.56)
    for a,c in enumerate(['d75d37','9c3d31','693138']):
        for i in range(w):
            z=i+shift
            delta=math.sin(z*.09+a*2)*4+math.sin(z*.24)*1.25+math.cos(z*.051-2*a)*3
            hh=int(h*.33-a*5+delta)
            if a==1 and 14<(z%59)<29:hh+=6
            r(x+i,y+h-hh,1,hh,c)
    for i in range(max(2,w//8)):
        xx=ri(x+1,x+w-2); yy=y+h-ri(2,5)
        r(xx-1,yy,3,2,wine);r(xx,yy-2,1,3,wine)
def window(x,y,w,h,blinds=True):
    box(x-3,y-3,w+6,h+7,'50342b',ink,'db8a43')
    desert(x+2,y+2,w-4,h-5,x)
    if blinds:
        for i in range(y+2,y+h-4,5):
            r(x+2,i,w-4,2,'633738');r(x+2,i,w-4,1,'bd6834');r(x+2,i+2,w-4,1,'ffce72')
        r(x+11,y,1,h,'5b3931');r(x+w-12,y,1,h,'613b32')
    r(x+w//2-2,y,4,h,ink);r(x+w//2-2,y+1,1,h-2,'b06240')
    r(x+2,y+h-3,w-4,1,'db8244')
def spot(x,y,w=30,cold=False):
    co='79eadb' if cold else 'ffc863'
    box(x-w//2-3,y-3,w+6,7,'754333',shadow,ink)
    r(x-w//2,y,w,4,co);r(x-w//2+2,y+1,w-4,2,'ffffd8')
    lamp(x,y+6,w+16,27,co,.31)
def fleece(x,y,w,h):
    q(ink,x,y+3,x+4,y,x+w-7,y+1,x+w,y+7,x+w-4,y+h,x+3,y+h-1)
    q('c29169',x+2,y+4,x+5,y+1,x+w-8,y+2,x+w-2,y+7,x+w-5,y+h-2,x+4,y+h-2)
    q('764842',x+4,y+h-4,x+w//2,y+h-6,x+w-4,y+h-8,x+w-5,y+h-2,x+5,y+h-2)
    l('ffe39a',x+3,y+3,x+7,y+2,x+w-8,y+3)
    l('8d5140',x+3,y+5,x+8,y+8,x+4,y+7)
    l('f4bf7c',x+9,y+8,x+w-6,y+5)
def floor():
    r(0,0,640,360,ink)
    for y in range(163,340,9):
        x=ri(-131,-5)
        while x<640:
            w=ri(64,155)
            base=mix('51353a','8a5942',random.uniform(.28,.65))
            wood(x,y,w-1,8,base,False,.13)
            for i in range(5):
                xx=ri(x,x+w-8);r(xx,ri(y+1,y+6),min(ri(1,31),x+w-xx-1),1,mix(base,pick(['ffae64',ink,ink]),.13))
            r(x,y,w-1,1,mix(base,'f9aa67',.18))
            r(x,y+8,w,1,'442d32')
            r(x+1,y+1,1,7,mix(base,'ffc778',.18))
            dot(x+3,y+2,wine);dot(x+3,y+6,wine)
            if ri(0,2)==0:
                xx=x+ri(8,w-15);o(xx,y+4,6,1,mix(base,shadow,.18));r(xx-2,y+4,4,1,mix(base,shadow,.41))
            x+=w
    # Plank reflections, bench shadows, sunlight through the blinds.
    for y in range(166,341):
        paint(0,y,640,1,deep,min(.85,max(0,(225-y)/39)*.58+max(0,(y-254)/53)*.56))
    for xx,w in [(0,111),(122,73),(195,144),(340,77),(413,13),(500,140)]:
        for j in range(11):
            paint(xx+j,198+j,w,1,ink,(12-j)/20)
    light(279,197,135,90,'14989b',.26)
    light(463,224,124,76,'fc8836',.18)
    light(77,226,137,68,'ffaa50',.13)
    for y in range(202,304):
        for xx,w,weight,phase in [(9,77,.38,1),(434,36,.5,2),(518,89,.3,4)]:
            dx=(y-211)*6//7
            t=math.sin((y-202)*math.pi/104)**.65
            ray=weight*t*(1 if ((y+phase)%10)<6 else .11)
            paint(xx+dx,y,w//2-2,1,'ffb34b',ray)
            paint(xx+dx+w//2+1,y,w//2-2,1,'ffc463',ray*.83)
    for i in range(180):
        x=ri(0,639);y=ri(207,299);c=mix(p.im.getpixel((x,y)),pick(['ffb667',ink]),.29)
        r(x,y,ri(1,3),1,c)
def walls():
    wood(0,28,640,143,'603531',True,.16)
    for x in range(0,640,17):
        r(x,47,1,121,'3b2729');r(x+1,47,1,118,'845234')
    r(0,126,640,4,'44232a');r(0,126,640,1,'dd823a')
    r(0,161,640,6,ink)
    for x in [0,112,185,334,413,505,631]:
        wood(x,45,9,130,'452b2a',True);r(x,45,1,117,ink);r(x+8,45,1,117,'ae6836')
    # Cabinet bulkhead, ceiling vent and lights.
    shade(0,0,640,32,'13151f','46302b',3)
    for x in range(0,640,24):
        r(x,0,2,28,'231f25');r(x+2,0,1,28,'65402e')
    for x in [55,379]:
        grate(x,5,68,16,'452d2d','896043')
    for x,w in [(162,87),(518,64)]:
        box(x,7,w,9,'ba7238','73452f',ink)
        r(x+5,9,w-10,4,'f7a444');r(x+9,10,w-18,2,sun)
        lamp(x+w//2,13,w,29,'ff973a',.26)
    wood(0,22,640,5,'5d382e',False,.22);r(0,24,640,1,'b16a3b');r(0,27,640,3,ink)
    for k,(x,w) in enumerate([(0,57),(57,58),(115,39),(154,39),(193,46),(239,49),(288,49),(337,39),(376,42),(418,89),(507,71),(578,62)]):
        cupboard(x,29,w,39,pick(['824334','8f4e32','955134','763b2e']))
    r(0,68,640,3,'321e23');r(0,71,640,1,'be6532');r(0,72,640,2,'281d22')
    # Soft reflected skylight.
    light(267,56,128,50,'faa14e',.16)
    light(75,67,103,43,'fd9b41',.14)
    # runs in the cut roof
    for x in [20,303,475,612]:
        pipe([(x,-4),(x,16),(x+6,21),(x+6,24)],4,(ink,'564643','805f44'))
        r(x-4,12,8,3,ink);r(x-3,12,6,1,'d49c5d')
def bench():
    window(8,81,98,55)
    curtain(5,79,16,61);curtain(92,79,17,61,True);valance(4,73,107)
    lamp(62,107,81,63,'f88a3d',.17)
    box(1,152,113,48,'9e5e3a','583633','30232b')
    box(3,130,108,38,'da8e4d','714034','3a242d')
    for x,w in [(6,48),(56,51)]:
        plaid(x,133,w,29)
        r(x,133,w,1,'d58045');r(x,160,w,2,'40262e')
        for xx in range(x+10,x+w,17):
            o(xx,145,1,1,'361d25');dot(xx+1,146,'be6a42')
    box(1,161,113,21,'d58649','953932','45282e')
    plaid(4,163,107,12)
    r(3,163,108,1,'cc693d');r(3,177,108,2,'5d262b');r(54,162,2,17,'49242b')
    fleece(9,148,34,21)
    # Worn turquoise throw folded over the cushion.
    q('163539',66,155,90,155,101,165,101,191,73,188,73,168)
    for j,c in enumerate(['317279','52a58f','316464','43857a','25515c','69b495']):
        q(c,67+j*4,156,70+j*4,156,77+j*4,166,77+j*4,187+j%3,74+j*4,187+j%2,74+j*4,166)
    for yy in [174,178,184]:l('d1b472',74,yy,99,yy+1)
    for x in range(75,100,3):r(x,187,1,ri(2,6),'ae9061')
    for x in [3,104]:
        box(x,150,9,28,'fbac59','8b4e34','401e27')
        r(x+2,153,5,14,'a95b37')
    grate(10,184,39,12,'452e31','9e603b')
    pull(53,187,11)
    r(2,198,110,4,ink)
    r(4,197,103,1,'985134')
def tools():
    box(118,76,71,70,'8b582d','49312d',ink)
    for j in range(80,141,4):
        for i in range(122,186,4):dot(i,j,'201d23')
    for x in (132,164,179):
        r(x,87,1,8,ink);r(x,86,3,2,brass)
    for j in range(3):
        x=127+8*j;y=91+2*j
        o(x,y,3,3,ink);o(x,y,2,2,'c7ab7b');o(x,y-1,1,2,'382a27')
        r(x-2,y+1,5,22-3*j,ink);r(x-1,y+1,2,22-3*j,'a79c7c')
        r(x-1,y+1,1,21-3*j,'e6c992')
        o(x,y+22-3*j,2,2,'d0ad73');dot(x,y+22-3*j,shadow)
    # Red-handled pliers and hammer.
    pipe([(155,91),(158,96),(154,110)],2,(ink,'972f27','ea6833'))
    pipe([(161,91),(158,96),(163,110)],2,(ink,'ad3a29','e48947'))
    o(158,96,2,2,'838473');dot(158,96,sun)
    box(175,96,5,24,'c6955a','9a492f','5b2b26')
    box(168,90,18,8,'e8c287','7e8277','363235')
    r(171,93,4,3,'555049')
    spot(153,76,34)
    # Cord reel and batteries.
    for x in [129,134]:
        for t in range(4):
            p.d.ellipse((x-8+t,116+t,x+9-t,139-t),outline='#'+pick([ink,'26212a','342331']))
    pipe([(129,127),(131,131),(139,147),(139,166)],2,(ink,'3e2526','8e362d'))
    box(146,125,39,20,'fd7941','ae3225','5a2625')
    r(146,132,39,2,ink)
    box(155,121,18,5,'eb944a','4c3030',ink);r(158,123,12,2,'8b5130')
    for x in [152,176]:box(x,130,4,6,'e0b269','988064',shadow)
    r(160,136,9,3,'ebc083')
    r(116,145,74,6,ink);r(116,145,74,2,'e3984a')
    # Portable alternator with blackened rubber chassis.
    box(115,155,79,46,'c37936','6c3830','292127')
    box(119,158,71,40,'1c3037','111e27',ink)
    box(121,160,63,12,'f49047','bc392b','733332')
    box(127,157,12,4,'de9b49','5d4240',ink)
    box(167,159,13,5,'ab7440','3c3331',ink)
    for i in range(3):
        o(140,184,14-i*2,13-i*2,['6e6960','29343b','181d28'][i])
    for a in range(12):
        t=a*math.pi/6
        l('536260',140+round(math.cos(t)*6),184+round(math.sin(t)*6),140+round(math.cos(t+.18)*10),184+round(math.sin(t+.18)*9))
    o(140,184,5,5,'9f3526');o(140,184,3,3,'ed6a30');dot(138,183,'ffcc68')
    box(156,174,27,22,'756052','263139','16222a')
    gauge(164,181,4)
    for x in [172,177]:
        o(x,181,2,2,ink);r(x-1,180,3,2,pick(['eb602a','80f5b5']))
    grate(158,187,21,8,'403934','7c6952')
    for x in [120,183]:
        chrome(x,154,6,46,'886550');r(x-2,198,11,4,ink)
    pipe([(181,189),(192,188),(197,196),(195,203),(174,204),(165,201)],2,(ink,'642d24','b94a2d'))
floor();walls();bench();tools()
def drawer(x,y,w,h,body='734230'):
    box(x,y,w,h,'cc8345',body,'462829')
    wood(x+2,y+2,w-4,h-4,body,False,.14)
    pull(x+w//2-6,y+3,12)
def tube(x,y,h):
    r(x-1,y,3,h,ink)
    r(x,y,1,h,'44ccbd')
    r(x-2,y,5,1,ice)
    r(x-1,y+1,1,h-2,'318385')
def flask(x,y,w,h,liquid='199aa5',base='1b3d48',hot=False):
    a=x-w//2;b=a+w;mid=y-h*2//3;top=y-h
    # Mushroom-shaped reservoir with a separate liquid meniscus. No real-world markings.
    o(x,y-h//4,w//2+1,h//4+1,ink)
    q(ink,a-1,y-h//4,x-4,mid,x-4,top,x+4,top,x+4,mid,b+1,y-h//4)
    o(x,y-h//4,w//2,h//4,base)
    q(base,a,y-h//4,x-3,mid,x-3,top,x+3,top,x+3,mid,b,y-h//4)
    for i in range(-w//2+1,w//2):
        t=i/(w/2)
        hh=round((h//4-1)*math.sqrt(max(0,1-t*t)))
        r(x+i,y-h//4,1,hh,mix(liquid,'101d34',.26+.54*abs(t)))
        if hh>1:r(x+i,y-h//4,1,max(1,hh//2),mix(liquid,ice,.12))
    high='ffcc6d' if hot else '71ffed'
    o(x,y-h//4,w//2-1,2,mix(liquid,high,.43))
    r(x-w//2+2,y-h//4-1,w-4,1,high)
    l(high,x-2,top+2,x-2,mid+1,a+1,y-h//4,a+1,y-h//4+2)
    l(mix(liquid,ice,.56),x+2,top+3,x+2,mid,b,y-h//4-1,b,y-h//4+1)
    r(x-4,top,9,3,ink);r(x-4,top,8,1,high)
    r(x-3,top+1,5,1,'4c8477')
    r(a+3,y-h//4-2,2,4,'ecfff3');dot(a+5,y-h//4-4,ice)
    for j in range(3):dot(ri(a+4,b-4),ri(y-h//4+1,y-3),high)
    r(x-3,y-1,6,1,mix(liquid,high,.58))
    lamp(x,y-h//4,w,w,high,.12)
def tank(x,y,w,h,co):
    o(x+w//2,y-h+6,w//2,6,ink)
    o(x+w//2,y-h+6,w//2-1,5,co)
    chrome(x,y-h+6,w+1,h-7,co)
    for yy in [y-h+9,y-9]:
        r(x-1,yy,w+2,4,ink);r(x,yy,w,2,'635454')
        r(x+1,yy,5,1,'f6c487')
    chrome(x+w//2-3,y-h-5,6,8,'d89b55');box(x+w//2-6,y-h-8,12,5,'edab44','ac3c29',ink)
    r(x+4,y-24,w-7,8,'d7b580');r(x+6,y-23,w-10,1,'89543e')
    r(x+5,y-20,4,1,'ac693d');r(x+6,y-19,4,1,'9e734a')
def laboratory():
    box(194,74,142,76,'734434','1a292f',ink)
    shade(197,75,136,68,'0f2c36','226065',4)
    for x in range(200,335,15):r(x,75,1,68,'26444c')
    for y in range(85,139,14):r(196,y,138,1,'34555b')
    r(197,142,136,3,ink)
    # Backlit glass shelf. Metallic rail and old vent hood.
    grate(195,74,34,21,'46494b','828471')
    grate(301,74,34,21,'4e4740','988668')
    box(227,74,75,14,'96947a','414040',ink)
    for j in range(6):r(236+j*10,77,5,2,'272733')
    spot(265,85,63,True)
    light(266,120,67,61,'34eac9',.23)
    # Cylinders, branched copper lines and condenser coil.
    tank(199,148,19,43,'af7661');tank(217,150,15,37,'679ca0')
    gauge(216,104,4)
    pipe([(204,97),(204,89),(193,89),(193,120),(193,142)],3)
    pipe([(311,137),(311,114),(304,104),(271,104),(266,111),(266,116)],3)
    pipe([(232,139),(232,98),(239,92),(245,92),(245,105)],3)
    pipe([(295,139),(295,112),(306,101),(323,101),(323,117)],2,(ink,'417d78','91e6c6'))
    for t in (230,286):
        chrome(t,101,4,49,'b3bda7');r(t-6,146,17,3,'17212b');r(t-5,146,13,1,'72a798')
        box(t-3,110,12,5,'ffcd75','9e793d',ink)
    for j in range(5):
        yy=105+j*5
        o(245,yy,9,3,ink);o(245,yy,8,2,'b65b31')
        l('ffc469',238,yy,241,yy-1,249,yy-1,251,yy)
        r(240,yy,9,2,'653e36');dot(239,yy,'fff39e')
    pipe([(246,126),(249,131),(257,131),(258,135)],2)
    # Work surface and cutaway front.
    box(194,146,147,55,'819c8f','344447','17262c')
    shade(196,148,143,12,'306265','6a8576',2)
    for x,w in [(194,45),(239,45),(284,55)]:
        r(x,159,w,40,ink)
    for yy in [164,175,186]:
        drawer(195,yy,43,11,'694638')
    box(240,164,43,33,'81907a','263a41','18202c')
    grate(243,175,37,19,'31474c','557371')
    box(244,166,19,8,'777c70','18292e',ink)
    for j in range(4):r(246+j*4,168,2,3,pick([ice,'87eaa5','3f8d7e']))
    for x in [269,277]:
        o(x,170,3,3,ink);o(x,169,2,2,'839482');dot(x,168,sun)
    for x in [285,312]:cupboard(x,164,26,34,'74503a')
    r(193,158,148,5,ink);r(194,158,146,2,'9fafa0')
    r(205,159,79,1,'a6efd4');r(195,161,142,1,'435155')
    r(196,198,142,3,ink)
    # Shadowed cast-iron supports and a glowing core.
    box(247,144,41,12,'bedbb3','356368','20404b')
    r(251,148,15,5,ink)
    for i in range(5):r(252+i*3,149,2,2,'6effe2')
    for x in [272,280]:
        o(x,150,3,3,'122128');o(x,150,1,1,'ff9c50')
    o(267,143,15,2,'70ffdf')
    flask(267,143,27,34,'19c2c8')
    flask(299,150,18,29,'2ea6bf')
    flask(235,152,14,22,'b85b28','463638',True)
    box(310,131,25,22,'98a691','39545b',ink)
    gauge(319,140,5)
    for j in range(4):r(327,136+j*3,5,1,ink)
    for j in range(3):r(315+j*6,148,3,2,pick(['ef743e',teal]))
    flask(322,131,14,19,'32daa9')
    # Test vial rack. 
    for x in range(202,225,5):
        tube(x,ri(135,140),15);r(x-1,147,2,5,pick([teal,'20e5b7',gold]))
    r(199,145,28,2,'dcc480');r(199,154,29,2,'5b4135')
    r(199,153,29,1,'bd8563');r(199,146,2,7,'be955d');r(225,146,2,7,'78604e')
    lamp(267,136,52,36,'56f9e3',.31);lamp(301,143,42,21,'2dcec7',.18)
    lamp(253,170,27,11,'4dffcf',.16)
    for i in range(7):
        x=ri(252,285);y=ri(116,142)
        if i%3==0:
            r(x-1,y,3,1,ice);r(x,y-1,1,3,ice)
        else:dot(x,y,ice)
def cooler():
    # Olive wall, metal icebox, travel postcards on door.
    box(339,74,75,125,'bd7a40','473733','351f28')
    box(343,77,65,56,'88735a','3a3734','2b272b')
    for j in range(6):
        x=347+j*9;h=ri(12,21)
        box(x,102-h,8,h,'dba451',pick(['753932','8a5d40','585f57','695444']),'342432')
        r(x+2,104-h,4,1,'dbc083');r(x+2,97,5,2,'8b653e')
    r(343,102,65,3,ink);r(343,102,65,1,'cc8447')
    grate(348,111,53,18,'54483e','af794e')
    # Deep blue enamel.
    box(341,133,67,68,'f2d89e','213241','1b2029')
    box(344,140,61,56,'60bbc4','245572','152b3e')
    shade(347,143,54,49,'378ea1','184661',4)
    r(346,145,2,43,'54abb3');r(349,147,1,37,'3f929c')
    for yy in [148,183]:box(401,yy,5,7,'fff3b1','676660','4f4944')
    box(339,131,71,13,'fff4bf','afb8a0','698583')
    r(342,135,65,2,'d6e0bf');r(347,138,52,1,'8d9781')
    box(362,136,21,12,'d8dec3','6d9390','23404e')
    pull(365,139,15,'eae2bc')
    # Postcards, horseshoe magnet, chrome handle and insulated bottle.
    r(354,158,16,13,'f9d99d');r(355,160,14,6,'d2643c')
    q('8d4130',355,167,359,162,362,164,366,163,369,167)
    o(365,160,2,2,'fddd5e');o(359,158,2,2,'b9372a');dot(358,157,'ffc476')
    q('ebc08a',379,151,391,153,389,163,377,161)
    l('a36845',380,156,386,157);l('ad7948',379,158,384,159)
    o(384,153,2,2,'668852');dot(384,152,ice)
    box(351,176,40,9,'82acad','204b61','162738')
    for j in range(3):r(354,178+j*2,34,1,'102539')
    r(344,197,62,4,ink)
    chrome(354,112,11,20,'dc7752');box(353,111,13,5,'fdb671','523d39','28252b')
    r(356,121,7,5,'e3cb96')
    box(378,121,13,10,'ffefa0','b05e39','683633')
    l('dfb581',390,123,394,123,394,127,390,128)
    r(379,121,11,1,'54332d')
    lamp(370,151,47,55,'4eebf3',.10)
def door():
    box(415,74,93,128,'e48d4a','17232b',ink)
    box(422,77,80,121,'b18e6c','745146','39272e')
    box(426,79,72,114,'d39f69','a96b45','553332')
    window(437,85,50,53,False)
    r(461,87,4,46,'db6138')
    # Small window's single pane, with a mesa in the sunset.
    desert(439,87,46,46)
    for y in (90,94,98):
        r(439,y,46,2,'854533');r(439,y,46,1,'fbc66f')
    l(ink,445,87,445,111);r(444,108,3,4,'d4a973')
    r(472,117,1,12,wine);r(470,119,5,1,wine)
    l('6a3433',472,119,481,121,485,121)
    for y in [85,126,165]:
        chrome(423,y,6,14,'a78d72');r(424,y+6,3,1,'d3865b')
    # Five punctures covered with weathered silver tape on the lower panel.
    box(435,150,49,36,'714130','ad7047','d79a5e')
    for i,j in [(451,159),(464,161),(457,169),(472,173),(448,177)]:
        o(i,j,2,2,'d69c61');o(i,j,1,1,ink)
        if j in (159,169,173):
            q('948a73',i-6,j,i+4,j-4,i+6,j,i-4,j+4)
            l('bdb194',i-5,j,i+5,j-3)
    box(483,140,13,17,'e6b778','6a554b',ink)
    o(489,145,3,3,ink);dot(489,145,sun)
    pull(475,150,17,'ffe49b')
    for xx in [418,502]:
        r(xx,78,3,120,'433139');r(xx+1,78,1,120,'b5704a')
    r(427,192,70,2,'f5a745')
    box(418,196,88,8,'e5bc7b','6d5845','3b2e2c')
    for i in range(13):r(422+i*6,199,4,1,ink)
    lamp(459,113,60,54,'ffad4d',.26);lamp(454,195,67,15,'f58b36',.20)
def cab():
    window(513,75,133,68,False)
    # Strong sun and windshield reflections.
    q('824134',529,123,544,113,548,112,550,107,558,106,562,115,575,123)
    r(562,112,2,20,'512c35');r(558,113,11,1,'4a2d34')
    l(wine,518,110,539,115,563,113,594,121,628,118)
    l(ink,521,138,566,116,553,122,577,108);l(ink,523,138,566,117)
    l(ink,580,138,619,120,627,110);l(ink,606,127,627,110)
    q(ink,580,73,588,73,601,139,593,139)
    l('bf7540',586,75,599,138)
    curtain(508,74,17,69)
    # Mirrored sunvisor and hanging pine.
    r(611,69,3,11,ink)
    box(596,76,33,12,'de9557','2c4854',ink)
    r(599,79,27,3,'7c8b7b')
    q('c4ac73',600,83,606,79,611,79,605,83)
    l(ink,610,87,610,95)
    for j in range(3):q('244443',610,93+j*3,607-j,100+j*3,613+j,100+j*3)
    r(609,106,3,3,'392f2a')
    # Dashboard in perspective and instrument cluster.
    q(ink,513,131,628,129,641,141,641,195,514,195)
    q('734840',514,133,637,131,640,145,527,146)
    r(528,145,113,4,'b67846');r(529,145,109,1,'e6974e')
    wood(530,150,109,35,'663733')
    grate(616,154,27,15)
    for x in [597,629]:gauge(x,141,5)
    # Radio with old phosphor tuner.
    box(541,131,46,24,'cab091','393f40','20202a')
    box(545,134,37,9,'565c57','182932',ink)
    r(547,136,32,1,'9eeeae')
    for x in range(547,580,3):r(x,137,1,ri(1,3),'6cb488')
    r(562,135,2,5,'ffaa41')
    for x in [547,579]:
        o(x,148,4,4,ink);o(x,147,3,3,'8a7f69');dot(x,145,sun)
    for i in range(6):box(553+i*4,145,4,6,'fdbe70','67433d',ink)
    lamp(563,138,32,19,'6effb8',.22)
    # Handset, coiled lead, glovebox, ignition keys.
    box(533,132,9,22,'906247','343331',ink)
    for j in range(4):r(535,135+j*2,5,1,ink)
    for i in range(11):
        x=536+i*2;y=154+int(math.sin(i*.292)*12)
        o(x,y,2,2,ink);dot(x-1,y-1,'a5714d')
    box(541,158,43,23,'a96343','4e302f','251d24');pull(558,161,11)
    r(629,172,3,11,'bc8e5f');o(630,182,3,3,ink);dot(630,181,sun)
    # Steering column and slanted wheel.
    pipe([(627,183),(616,163),(609,151)],6,(ink,'523e37','9a6948'))
    for i in range(4):p.d.ellipse((591+i,135+i,626-i,164-i),outline='#'+[ink,'9a6949','45312c',ink][i])
    pipe([(594,147),(608,152),(623,147)],2,(ink,'4b3b32','a57850'))
    pipe([(608,152),(608,162)],2,(ink,'3e2d2b','806249'))
    o(608,151,6,5,ink);o(608,150,5,4,'785037');r(605,148,6,1,'e59752')
    # Upholstered captain's seat.
    box(548,177,47,25,'705049','392936',ink)
    box(543,164,54,26,'e9a162','935139','41262b')
    box(544,168,48,13,'d7965f','ae6646','804333')
    for xx in range(551,590,7):
        r(xx,168,1,12,'915237');r(xx+1,169,1,10,'d38449')
    q(ink,520,132,535,132,551,168,558,193,545,199,531,195)
    q('79433a',522,134,533,134,549,168,556,192,544,196,533,193)
    q('ba7147',523,134,531,134,543,168,547,192,540,191)
    l('f9b960',524,134,532,134,544,168)
    box(519,121,20,17,'f0a155','97553a','56272d')
    box(537,161,38,10,'f4b062','984b34','45242b')
    o(543,166,2,2,ink);dot(543,165,peach)
    r(535,197,61,4,ink);r(553,197,30,1,'64544d')
    # Rubber mat, pedals and floor shift.
    grate(597,185,46,17,'3f3130','6b4c40')
    pipe([(606,194),(609,172)],2,(ink,'695d5a','b8884a'))
    o(609,172,4,4,ink);o(608,171,2,2,'8d5034');dot(607,170,sun)
    o(605,195,6,3,ink)
    lamp(601,112,108,71,'ff9634',.16)
laboratory();cooler();door();cab()
def crate(x,y,w,h,body='734230'):
    box(x,y,w,h,'d29557',body,'452929')
    for xx in range(x+4,x+w-4,9):
        r(xx,y+2,1,h-5,'47292b');r(xx+1,y+2,1,h-6,'a16344')
    for yy in (y+2,y+h-9):
        wood(x+1,yy,w-2,7,mix(body,peach,.16))
        r(x+1,yy,w-2,1,'cd9051');r(x+1,yy+6,w-2,1,'492629')
        for xx in [x+4,x+w-6]:o(xx,yy+3,1,1,'43272b');dot(xx,yy+2,'e6b675')
    q('412127',x+5,y+h-9,x+13,y+h-9,x+w-5,y+9,x+w-14,y+9)
    q('ac6c41',x+6,y+h-10,x+12,y+h-10,x+w-6,y+9,x+w-13,y+9)
    l('dc9e58',x+6,y+h-10,x+w-13,y+9)
def foreground():
    # Shadowed cutaway of opposing worktops. The central corridor stays unobstructed.
    for i in range(17):
        paint(0,320-i,640,1,deep,(17-i)/25)
    r(0,314,640,48,ink)
    for x,w in [(-8,146),(138,103),(241,105),(346,72),(418,101),(519,126)]:
        box(x,312,w,48,'f5ba66','533634',ink)
        wood(x+2,314,w-4,26,'8d593b',False,.18)
        r(x,341,w,4,ink);r(x+1,341,w-2,1,'be784d')
        r(x+3,313,w-6,1,'dfab64')
        for j in range(0,w-17,20):
            r(x+3+j,343,16,1,'70493d')
    for j in range(9):drawer(j*77-4,345,76,15,'683a30')
    # Red kettle and grill rings.
    box(-6,308,90,35,'b7915f','464e4b','302931')
    box(1,311,78,27,'8b795d','262a2e','5a4840')
    for xx in [20,58]:
        for i,col in enumerate([ink,'676b62',ink,'97795e',ink,'494f4a',ink,'4e5455']):
            o(xx,324,14-i,9-i,col)
        r(xx-16,323,32,2,ink);r(xx-1,313,3,22,ink)
        for u,v in [(11,6),(11,-6)]:l(ink,xx-u,324-v,xx+u,324+v)
    for xx in [10,23,55,68]:
        o(xx,341,4,4,ink);o(xx,340,3,3,'897359');r(xx-1,338,2,3,'edb968')
    o(24,321,17,9,ink)
    o(24,318,15,10,'8b312d');r(10,310,28,8,'ae3a28')
    q('e85e2a',11,311,18,308,18,320,13,323)
    q('bb4331',10,313,1,307,3,312,12,321)
    o(24,310,14,6,ink);o(24,310,12,4,'cf5b35');o(24,309,6,2,'96372c')
    o(24,307,4,2,ink);r(22,306,4,1,'896449')
    pipe([(12,313),(11,304),(15,299),(30,299),(36,304),(36,313)],3,(ink,'56403a','b58754'))
    # Kitchen sink, mixer tap, drainboard and half-full camping mug.
    box(91,309,90,31,'b9b19c','636965','37474d')
    box(95,312,54,24,'4f605f','2f3e43','8b9687')
    shade(98,315,47,18,'1d2931','637572',2)
    o(114,328,6,3,'7e8d80');o(114,328,4,2,ink)
    r(111,328,7,1,'4c5653');r(110,318,27,1,'465458')
    for x in range(152,178,4):
        r(x,313,2,21,'434d4c');r(x+1,315,1,18,'98a28f')
    pipe([(119,313),(119,304),(122,300),(130,300),(134,303),(134,310)],4,(ink,'7f8c82','d9d59c'))
    for x in [110,127]:
        o(x,312,5,3,ink);o(x,311,4,2,'9f9b77');dot(x,310,'e5e3a9')
    l('c9b68a',167,318,173,318,173,324,167,325)
    box(153,315,16,14,'dccb9e','b8a382','776754')
    o(161,315,8,3,'e5d6a5');o(161,315,6,2,'44282a')
    # Crosshatch checkered dish cloth.
    q('733335',183,315,203,313,212,336,212,358,190,358,190,340)
    for i in range(4):
        u=184+i*6
        l('ec8b51',u,316,u+7,337,u+7,356);l('ad4d3c',u+1,316,u+8,337,u+8,356)
        l('4c2332',u+3,317,u+10,337,u+10,356)
    for j in range(319,357,7):
        x=183+min(8,(j-316)//3)
        l('e5844b',x,j,x+18,j-2);l('5e2c36',x,j+1,x+18,j-1)
    # Teal first-aid case, rolled bandage, hazard striped strap.
    box(216,307,45,33,'79a193','27404a','1d2631')
    box(221,310,35,20,'547875','2e6364','1b303a')
    r(222,332,34,2,ink);r(233,303,10,5,ink);r(235,304,6,2,'454a44')
    r(236,314,5,13,'eece88');r(232,318,13,5,'eece88')
    for x in [221,248]:box(x,331,7,6,'d19b54','6d5f54','413438')
    for j in range(3):r(220+j*9,309,3,1,'9ed8b2')
    # Surface with chemistry props caught in cyan rim light.
    box(266,313,68,25,'55a497','1b3c44','15242d')
    shade(269,315,62,18,'28535a','19303c',3)
    flask(280,330,20,27,'25819c')
    flask(303,331,19,23,'b4542a','543635',True)
    chrome(317,301,13,30,'8ea697');r(316,301,15,3,'693b36');r(320,312,8,9,'b28d5a')
    for x in [274,276,280,286,291]:r(x,332,ri(2,5),1,'477d78')
    lamp(288,315,72,48,'20becc',.20)
    # Storage crate at the edge, vent, warning chevrons.
    crate(344,304,64,42)
    box(411,315,36,23,'b27943','494d49','202832')
    grate(412,318,33,18,'484444','71645a')
    for x in range(416,445,7):q('a9783f',x,316,x+3,316,x+6,319,x+3,319)
    # Road map pinned by a chipped compass and stub of pencil.
    q('483035',451,320,466,314,482,319,497,311,512,317,517,338,502,334,488,341,469,336,455,341)
    q('d3b778',450,317,467,313,475,336,456,339)
    q('a89362',467,313,482,317,488,339,475,336)
    q('ddbe76',482,317,497,310,502,333,488,339)
    q('c1985f',497,310,512,315,516,337,502,333)
    for x in [458,472,490,505]:
        for i in range(4):r(x+ri(0,4),ri(318,332),ri(1,4),1,'9e794e')
    l('607e6c',456,322,467,326,483,321,494,325,504,321)
    l('99362f',465,332,472,324,481,329,488,328,491,318,499,316,503,323)
    for xx,yy in [(465,332),(481,329),(491,318)]:o(xx,yy,1,1,'71312d')
    o(505,331,8,6,ink);o(505,330,7,5,'b59656');o(505,330,5,4,'d4c797')
    l('a33d2b',502,333,506,327)
    pipe([(479,335),(496,325)],2,(ink,'ab592f','dc8a3c'))
    # Additional crate and ribbed hose.
    crate(530,308,49,39,'744433');grate(584,315,56,28,'4a3e3b','8e6546')
    for j in range(4):
        p.d.ellipse((570+2*j,301+2*j,638-2*j,337-2*j),outline='#101a22',width=3)
        p.d.ellipse((571+2*j,302+2*j,637-2*j,336-2*j),outline='#534137',width=1)
    pipe([(613,325),(626,328),(640,326)],6,(ink,'393337','62473b'))
    box(596,303,14,26,'9a795a','72412c','34272a')
    r(598,306,10,2,'c08a4d');r(598,324,10,1,'a76b43')
    # Subdued foreground to leave focus on the players, with a warm edge toward the windshield.
    for yy in range(298,360):
        paint(0,yy,640,1,'0e1926',.08+.61*(yy-298)/61)
    light(541,308,104,50,'ee853f',.12)
    light(77,304,81,31,'e97c3d',.12)
def ceiling_details():
    # An old route card and polaroid; inverter LEDs; small inset vent and loose power cable.
    box(432,35,60,26,'ac8a54','3c3734','2c2026')
    grate(433,36,36,23,'3d3d3e','6b6654')
    r(471,39,17,8,ink)
    for j in range(5):r(473+j*3,41,2,4,'ff9c3e' if j>2 else '7bdf97')
    for j in range(2):
        o(476+j*9,53,3,3,ink);o(476+j*9,53,2,2,'5b524a');dot(476+j*9,52,peach)
    q('edc385',82,34,102,37,98,56,78,53)
    q('ae5a38',84,36,100,39,97,51,81,48)
    q('6c3832',82,48,86,42,91,46,95,42,97,51)
    o(95,41,2,2,'edb65f');o(91,36,2,2,'983128');dot(90,35,peach)
    # Ceiling cables as a framing device.
    for offset in [0,4]:
        points=[]
        for i in range(30):
            points.append((328+i*5,int(19+offset+math.sin(i*math.pi/29)*23)))
        pipe(points,2,(ink,'38232a','664330' if offset else '945332'))
    for xx,yy in [(329,22),(391,42),(472,21)]:
        box(xx-2,yy-3,6,10,'986343','73412e','3a2428')
        dot(xx,yy-1,peach)
    for j in range(3):
        x=291+j*11
        r(x,33,7,14,ink);r(x+1,34,5,11,'80503b')
        r(x+1,35,5,5,'753129' if j else '295251')
        r(x+2,35,3,3,'83d9a1' if j==0 else 'df7238')
def finish():
    for args in lights:light(*args)
    # Direct window rays through dust, broad colour separation, and dark framing.
    px=p.im.load()
    for x,y,w,end,t,slant in [(16,89,61,305,.14,.83),(437,87,46,305,.16,.87),(531,89,106,291,.12,.87)]:
        for j in range(y,end):
            f=(j-y)/(end-y)
            start=x+int((j-y)*slant)
            for k in range(w):
                i=start+k
                if i>=640: break
                z=math.sin(math.pi*k/w)**.7*(1-f)**.7
                band=.36 if (k+4)%25<3 else 1
                px[i,j]=mix(px[i,j],'ffb357',t*z*band)
    for x,y,w,h in [(46,114,64,125),(442,118,51,95),(552,107,67,89),(210,88,103,63)]:
        for j in range(38):
            xx=ri(x,min(x+w,634));yy=ri(y,y+h)
            if x!=210:xx+=(yy-y)//3
            if xx>=640:continue
            co='91fff1' if x==210 else 'ffe48b'
            dot(xx,yy,mix(px[xx,yy],co,random.uniform(.13,.5)))
    for y in range(360):
        for x in range(640):
            u,v=(x-320)/320,(y-179)/180
            t=.23*(u**4+v**4)
            if t>.02:px[x,y]=mix(px[x,y],'0c1421',t)
ceiling_details();foreground();finish()
result = here/'Cabin.png' if not (here/'pixels.py').exists() else p.assets/'Cabin.png'
p.im.convert('RGB').save(result)
