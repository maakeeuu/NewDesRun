from pixels import *
import pixels as p

def sky(sx,sy,r,h):
    shade(0,0,640,sy,'214952','f59a51',3)
    shade(0,sy,640,h-sy,'ff9b4b','ffe9a1',3)
    light(sx,sy,245,210,'ff9127',.56)
    light(sx,sy,155,128,'ffce57',.8)
    light(sx,sy,95,85,'ffed88',.88)
    oval(sx,sy,r,r,'fff7be')
    oval(sx,sy,r-2,r-2,'fffad4')
    for j in range(120):
        x,y=ri(0,640),ri(2,h)
        if abs(x-sx)<r+15:continue
        rect(x,y,ri(2,30),1,mix(p.im.getpixel((x%640,y)),'ffc975',.32))
def cloud(x,y,s,c,drift):
    # Scalloped cloud crown, ochre rim and horizontal breaks
    for i in range(-s,s,3):
        q=int((s-abs(i))*.26*(1+.48*math.sin(i/15)))+ri(0,4)
        w=ri(5,15)
        u=x+i
        oval(u,y-q,w,5,'ffd784')
        oval(u-drift,y-q+2,w,6,c)
        rect(u-w,y-q+2,w*2,q+ri(0,6),c)
        if i%2==0:
            rect(u,y+ri(1,7),ri(13,28),1,'faad61')
    for i in range(25):
        rect(x+ri(-s,s),y+ri(7,14),ri(1,22),1,pick([c,'ffa55a']))
def hills(y,a,c,b):
    v=0
    for i in range(640):
        v=v*.95+ri(-1,1)*.86
        t=int(y+math.sin(i/22)*a*.6+math.cos(i/49)*a+v)
        rect(i,t,1,80,c)
        if math.sin(i/25)<-.3:rect(i,t,1,ri(1,6),b)
def mesa(x,y,w,h,top,face,dark):
    # Draw broken cap rock, wind-carved column faces, scree and sandstone bands.
    for i in range(-w//2,w//2+1):
        u=abs(i)/w
        j=x+i
        k=h*(.04*math.sin(i/8)+.39*(u>.30)+.27*(u>.36)+.18*(u>.42))
        yy=y+int(k+h*.20*u)+ri(-1,1)
        if yy>=y+h:continue
        rect(j,yy,1,y+h-yy,dark)
        if i<w*.18 and math.sin(i*.31)+math.cos(i*.9)*.3>-.76:
            rect(j,yy,1,int((y+h-yy)*(.7+.24*math.sin(i*.22))),face)
        rect(j,yy,1,ri(1,3),top)
        if i%9<3:rect(j,yy+4,1,ri(3,10),dark)
    for j in range(h//2):
        u=x+ri(-w//3,w//4)
        v=y+ri(h//3,h-2)
        rect(u,v,ri(3,15),1,pick([dark,face]))
def poles(x,y,h,n,dir):
    ink='3d3133'
    for k in range(n):
        X=x+dir*int(h*1.55)
        z=int(h*.61)
        for a in range(2):
            for i in range(abs(x-X)):
                t=i/abs(x-X)
                dot(x+i*dir,round(y-h+(h-z)*t+4*t*(1-t)*h*.19+a*5),ink)
        w=max(1,h//22)
        panel(x-w//2,y-h-5,w,h+6,'ae5f3d',ink,'1b2428')
        for q in (0,5):
            rect(x-2*w,y-h+q,4*w,2,ink)
            for i in (-2,1):rect(x+w*i,y-h-2+q,w,3,ink)
        x=X;h=z
def scrub(x,y,k,mode=0):
    a,b,c=[('443532','9e6036','ffc457'),('142329','283735','9f6739'),('241e28','483238','c67b3f')][mode]
    for j in range(18):
        dx=ri(-k,k)
        dy=ri(k//5,k)
        u=x+dx;v=y-dy+int(abs(dx)*.45)
        poly(pick([a,b,a]),x+dx//4,y,u,v,x+dx//3+max(1,k//10),y)
        if j%3==0:line(c,u,v,u-(dx//4),v+dy//3)
def rock(x,y,k,a='794035',b='b86439',c='ffab4a'):
    poly(a,x-k,y,x-k//2,y-k//2,x+k//4,y-k*2//3,x+k,y-1,x+k//2,y+2)
    poly(b,x-k,y,x-k//2,y-k//2,x+k//4,y-k*2//3,x+k//2,y-k//3,x-k//3,y-k//4)
    line(c,x-k,y-2,x-k//2,y-k//2,x+k//4,y-k*2//3)
def ground(y,mode):
    shade(0,y,640,362-y,'f2a153' if mode else 'e58a48','492d37' if mode else 'bd613d',3)
    for i in range(4200):
        x,j=ri(0,639),ri(y,359)
        rect(x,j,ri(1,13 if i%6==0 else 4),1,mix(p.im.getpixel((x,j)),pick(['4a2725','971f19','ffbe6c','ffd579']),ri(1,4)/10))
    for j in range(190):
        x,v=ri(0,639),ri(y,y+17)
        scrub(x,v,ri(2,9))
    for k in range(110):
        x,v=ri(0,639),ri(y+1,359)
        if 62<x<552 and v<310 and k%5>0:continue
        r=ri(2,10)
        rect(x-r*2,v,r*3,2,'8b4937')
        if k%2:rock(x,v,r)
        else:scrub(x,v,r)
def edge():
    for x in range(0,641,4):
        h=int(17+15*math.cos(x/49)+5*math.sin(x/17)+ri(-2,3))
        rect(x,359-h,4,h+1,'18232a')
        scrub(x,362-h,ri(6,23),1)
    for i in range(30):
        x=ri(0,640);rock(x,ri(334,364),ri(8,27),'172129','33272c','965138')
    for x,k in [(19,65),(74,34),(278,17),(542,24),(625,49)]:scrub(x,359,k,1)
def title():
    random.seed(45)
    start()
    sky(452,126,41,220)
    cloud(252,53,85,'986052',2)
    cloud(396,86,52,'f3a356',3)
    cloud(92,88,157,'685053',2)
    cloud(644,59,117,'865154',-3)
    cloud(591,114,80,'de7950',-3)
    hills(182,9,'d66d43','fc9844')
    mesa(310,114,116,94,'ffb355','cb5c3c','ad4e3e')
    mesa(582,122,127,81,'ffbd64','c7613d','9a4240')
    hills(194,8,'8b4441','c36542')
    hills(216,7,'60343a','904339')
    mesa(152,96,206,132,'e9904f','803838','5c353c')
    ground(222,True)
    poles(615,245,148,5,-1)
    for x in range(304,640,22):
        rect(x,218+ri(0,2),2,11,'6e3d31')
    line('723c2e',308,223,639,225)
    poly('623436',68,285,332,262,588,270,537,297,138,296)
    poly('34222b',184,285,311,270,578,274,579,285,388,292)
    for i in range(110):
        x,y=ri(0,640),ri(288,339)
        rect(x,y,ri(2,22),1,pick(['783937','c16435','efa34e']))
    light(453,116,164,116,'ffc748',.31)
    light(460,136,76,80,'fffbb1',.50)
    # Cliff on the shaded left, negative space reserved for type.
    poly('392831',0,0,133,0,145,35,173,44,171,94,191,105,193,122,218,139,220,195,245,214,254,265,299,295,304,360,0,360)
    for i in range(95):
        x=ri(10,242);y=ri(max(0,(x-115)*2),300)
        rect(x,y,ri(1,11),ri(3,65),pick(['332730','422b31','382631','462a2e']))
    for i in range(285):
        for j in range(354):
            t=min(.79,max(0,(281-i)/65)*.69)
            dot(i,j,mix(p.im.getpixel((i,j)),'071e25',t))
    for x in range(270,330,3):
        scrub(x,300,ri(9,24),2)
    edge()
    save('Title')
def shack():
    ink='292630'
    poly('9a5039',366,204,431,179,618,173,639,197,600,213)
    rect(435,105,178,86,'482d2b')
    for i in range(22):
        panel(436+i*8,105,8,84,'98623c',pick(['714032','7c4837','844c37']),'442d2c')
    rect(435,108,178,21,'412c2a')
    poly(ink,417,89,594,89,627,111,434,111)
    for x in range(419,594,5):
        line('b3573f',x,89,x+17,108);line('d68152',x+2,89,x+19,108)
    panel(432,106,196,9,'f0ad5d','80443b','30262c')
    panel(481,78,88,30,'f1a767','6a352d',ink)
    rect(484,81,82,24,'a63f29')
    words(491,79,'GAS  66',21,'ffe69b')
    for x in (446,555):
        panel(x,129,42,38,'bc7347','192b2e','4c2b2c')
        for j in range(6):rect(x+3,132+j*5,36,2,'465350')
        for k in (0,19,39):rect(x+k,130,2,36,'ae693e')
    panel(500,121,45,71,'cc7941','172627',ink)
    for i in range(4):rect(504,130+i*12,18,3,'393534')
    rect(500,180,44,4,'925439')
    for x in [432,605]:
        panel(x,113,6,93,'ffc173','9b5136',ink)
        rect(x-3,198,13,9,ink)
    for x,y in [(581,187),(591,193),(577,199),(591,207)]:
        oval(x,y,18,8,'29212a');oval(x,y-4,17,5,'54383a');oval(x,y-5,10,3,'151e22')
    # enamel fuel pump
    x=397;y=156
    panel(x-3,y+50,35,7,'ffb464','7d5140',ink)
    panel(x,y,28,51,'ffc97c','9c3025',ink)
    shade(x+2,y+19,22,30,'d74727','922c22',3)
    panel(x+2,y+2,23,17,'fff3b6','e6b170',ink)
    rect(x+5,y+5,16,6,'332733');words(x+7,y+3,'080',7,'fee4ae')
    line(ink,x+26,y+6,x+33,y+10,x+37,y+41,x+34,y+47,x+29,y+45,x+28,y+27)
    rect(x+25,y+21,6,11,ink)
    oval(x+13,y-8,10,10,ink);oval(x+13,y-8,9,9,'ffd18a')
    words(x+7,y-14,'66',10,'ba422c')
    rect(x+4,y+22,2,23,'eb7440')
def outside():
    random.seed(780)
    start()
    sky(388,78,21,164)
    cloud(95,50,128,'ae6850',3);cloud(467,50,58,'efa066',-1)
    hills(114,10,'d86b41','ffa958')
    mesa(320,73,118,71,'ffc36a','c45d38','913e35')
    mesa(620,37,181,114,'ffb65c','ae4c35','773440')
    hills(134,12,'88433d','af523c')
    mesa(43,58,214,114,'f4a451','9f4133','67333a')
    ground(163,False)
    poles(368,162,94,4,-1)
    for j in range(225):
        x=ri(0,640);y=ri(226,335)
        rect(x,y,ri(3,21),1,pick(['f1994f','dc7943','dc7943','b75f3c']))
    for j in (0,37):
        for i in range(230):
            u=i*3;v=212+j+int((u-230)**2*.00052)
            rect(u,v,3,3,'b8623d')
            rect(u+1,v,2,1,'d68248')
            rect(u,v+5,2,1,'e69753')
    poly('824336',0,203,68,181,315,184,338,204,243,216,3,211)
    poly('4c2a30',8,204,79,193,329,197,328,206,145,209)
    shack()
    for x,y in [(15,249),(631,283),(613,260),(488,319),(127,327),(20,293),(363,333)]:
        for i in range(6):scrub(x+ri(-16,16),y+ri(-5,5),ri(6,20),2)
        rock(x,y,ri(8,19))
    edge()
    save('Desert')
def bench():
    random.seed(6)
    start()
    shade(0,0,640,360,'17252a','384e4a',6)
    for j in range(4500):
        x,y=ri(0,639),ri(0,359)
        rect(x,y,ri(1,17),1,mix(p.im.getpixel((x,y)),pick(['916745','122327']),.15))
    for i in (0,35,605):
        panel(i,0,30,360,'846444','563f35','131e23')
        for k in range(420):rect(i+ri(1,28),ri(0,350),1,ri(3,13),pick(['573b30','644431']))
    for i in range(8):
        rect(0,i*7,640,7,'281f20')
        rect(0,i*7,640,1,'995c34')
        rect(0,i*7+1,640,1,'f2aa57')
    for x,y in [(15,90),(63,112),(23,166),(56,202),(605,142),(590,210),(606,287)]:
        panel(x-7,y-26,15,20,'ffc96c','865034','1b2629')
        rect(x-8,y-28,16,6,'141f22')
        oval(x,y-9,15,7,'865034');shade(x-15,y-8,31,34,'955036','442833')
        rect(x-9,y,23,14,'baa46c');rect(x-12,y-11,2,27,'e57b3d')
    for i in range(7):
        line('60413b',540+i*3,360,541+i*3,328,560+i*2,305,640,304-i*3)
    light(122,40,205,158,'ffa537',.19)
    save('Bench')
title()
outside()
bench()
