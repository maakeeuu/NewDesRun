"""Small pixel drawing vocabulary. Coordinates are inclusive, top left origin."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,random
from random import randint as ri, choice as pick
root=Path(__file__).parent.parent
assets=root/'Assets/Resources/Art'
def start(w=640,h=360):
    global im,d
    im=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(im)
def save(name):
    im.save(assets/(name+'.png'))
def col(c):return '#'+c if isinstance(c,str) else c
def mix(a,b,u):
    a=bytes.fromhex(a) if isinstance(a,str) else a
    b=bytes.fromhex(b) if isinstance(b,str) else b
    u=min(1,max(0,u))
    return tuple(round(i+(j-i)*u) for i,j in zip(a,b))
def rect(x,y,w,h,c):
    if w>=1 and h>=1:d.rectangle((x,y,x+w-1,y+h-1),col(c))
def dot(x,y,c):d.point((x,y),col(c))
def line(c,*pts):d.line(pts,col(c))
def poly(c,*pts):d.polygon(pts,col(c))
def oval(x,y,w,h,c):d.ellipse((x-w,y-h,x+w,y+h),col(c))
def words(x,y,s,size,c):
    font=ImageFont.truetype(str(root/'Assets/Resources/Fonts/PixelifySans.ttf'),size)
    d.fontmode='1'
    d.text((x,y),s,col(c),font)
def shade(x,y,w,h,c1,c2,step=1):
    for i in range(0,h,step):rect(x,y+i,w,step,mix(c1,c2,i/max(1,h-1)))
def panel(x,y,w,h,a,b,c):
    rect(x,y,w,h,c);rect(x,y,w-1,h-1,a);rect(x+1,y+1,w-2,h-2,b)
def light(x,y,w,h,c,power):
    for j in range(max(0,y-h),min(im.height,y+h)):
        for i in range(max(0,x-w),min(im.width,x+w)):
            t=(1-((x-i)/w)**2-((y-j)/h)**2)
            if t>0:dot(i,j,mix(im.getpixel((i,j)),c,t*t*power))
def glaze(x,y,w,h,c,power):
    for j in range(max(0,y),min(im.height,y+h)):
        for i in range(max(0,x),min(im.width,x+w)):
            dot(i,j,mix(im.getpixel((i,j)),c,power))
def wheel(x,y,r):
    oval(x,y,r+2,r+2,'211922')
    for s,c in [(0,'433338'),(1,'211d26'),(4,'34282b'),(5,'171b20'),(7,'60504c'),(8,'e6ae6c'),(10,'846255'),(12,'413536'),(14,'d99858')]:
        oval(x,y,r-s,r-s,c)
    for i in range(8):
        t=i*.7854
        oval(x+int(5*math.cos(t)),y+int(5*math.sin(t)),1,1,'261c22')
    rect(x-2,y-2,4,2,'ffedb5')
    rect(x-6,y-8,8,1,'ffe59e')
def rv():
    random.seed(363)
    start(306,132)
    ink='211d25'
    # chassis, running boards, wheel wells
    rect(17,91,276,24,ink)
    rect(262,108,27,17,ink)
    for x in (52,208):wheel(x,109,17)
    # roof crown and ventilation equipment
    for x in (31,146):
        panel(x,6,40,12,'fff1be','c3a282','664349')
        rect(x+1,7,10,9,'98735d')
        rect(x+11,8,25,5,ink)
        for k in range(8):rect(x+12+k*3,8,1,6,'93604d')
    for x in (87,108,198,219):panel(x,12,9,6,'ffdeb0','bd9372','623e3c')
    line(ink,127,17,123,2,114,2)
    line(ink,193,16,193,4,204,4)
    poly(ink,4,20,216,15,277,19,285,22,300,65,302,112,234,116,227,101,220,95,201,94,189,102,187,115,74,114,71,103,63,94,44,94,34,101,30,113,4,111)
    poly('edc287',5,21,220,16,279,20,233,27,6,26)
    rect(5,25,227,66,'c39164')
    for j in range(26,92,3):
        rect(6,j,224,2,mix('f2cb8d','be855d',(j-29)/80))
    rect(6,23,222,2,'ffe4a3')
    rect(6,26,222,1,'7b3b32')
    rect(6,28,222,2,'b45532')
    rect(7,31,221,1,'955135')
    for x in (8,44,113,156,194,225):
        rect(x,33,1,57,'a97152');rect(x+1,34,1,55,'efbe7c')
    for x,w in [(6,25),(74,113),(226,9)]:
        panel(x,90,w,21,'f4bf79','b8825c','623e34')
    for x,w in [(10,15),(79,23),(104,20),(128,34),(165,17)]:
        panel(x,93,w,15,'794c41','b7835e','efb876')
        rect(x+4,95,4,2,'664337')
        rect(x+4,95,3,1,'ffdaa0')
    for j,c,h in [(69,'f0cd89',1),(70,'7d362c',3),(73,'9b472f',4),(77,'eb8135',2),(79,'ffbc47',1),(81,'804036',1),(85,'ffcf83',1),(88,'78503f',2)]:
        rect(5,j,229,h,c)
    for i in range(280):
        x,y=ri(8,230),ri(32,90)
        if ri(0,3)==0:rect(x,y,ri(1,3),1,pick(['ba7653','996346','d49963']))
    # rain gutter, awning
    panel(12,29,181,5,'ffd693','936651','412b2b')
    rect(17,31,166,1,'422f2a')
    for x in (13,188):
        panel(x,29,4,58,'ffe1a0','916453',ink)
        rect(x-1,80,6,3,'684330')
    def window(x,y,w,h):
        rect(x-1,y+2,w+2,h,'ecbb7a')
        panel(x,y,w,h,'523638',ink,'7f533f')
        shade(x+2,y+2,w-4,h-4,'19262b','594038',3)
        rect(x+3,y+3,w-6,1,'9e7756')
        for k in range(4,w-2,5):
            if k<w//2:rect(x+k,y+6,2,h-10,'7e513a')
        rect(x+w//2,y,2,h,ink)
        rect(x+1,y+h-4,w-2,1,'121c20')
        rect(x+3,y+h-2,w-5,1,'846145')
        line('ca9264',x+w-5,y+3,x+w-10,y+8)
    for x,w in [(22,42),(99,32),(164,19),(197,29)]:
        window(x,39,w,24 if x<196 else 27)
    for k in range(5):rect(72,40+k*3,16,2,'7f513e')
    panel(135,36,26,68,'603836','f8ce90','563938')
    rect(137,37,22,65,'ba8355')
    rect(138,38,20,62,'dbad75')
    window(140,41,16,22)
    rect(138,71,20,6,'9e422d');rect(138,77,20,2,'ed8432')
    rect(138,68,6,3,ink);rect(139,68,4,1,'ffdb97')
    for a,b in [(145,81),(152,85),(142,86),(147,90),(154,92)]:
        rect(a,b,3,3,'f7c583');rect(a,b,2,2,'452b24')
    panel(133,104,30,4,'efbd75','493037',ink)
    panel(131,112,33,3,'e5ab64','48353a',ink)
    # sloping nose and split glass
    poly('ffd690',228,19,276,20,282,23,298,66,300,109,234,113,231,66)
    poly('ffedb8',229,19,278,20,282,25,230,26)
    poly('ca9562',230,26,282,26,284,32,231,34)
    for x in [233,248,255,262,276]:
        rect(x,23,4,3,'713434');rect(x+1,23,2,2,'ff9241')
    poly(ink,231,34,283,32,297,66,234,67)
    poly('29414a',233,36,282,34,294,63,236,64)
    poly('513b39',236,57,256,50,279,53,291,50,294,63,236,63)
    poly('557676',235,36,250,36,236,50)
    poly('73817a',266,35,274,35,246,61,239,61)
    poly('577877',277,35,280,35,251,62,248,62)
    poly('182729',239,59,252,60,258,54,277,54,286,61,293,59,293,63,237,64)
    line(ink,256,34,264,65);line(ink,257,34,265,65)
    line('bf8561',258,34,266,65)
    line(ink,241,65,254,51,249,56,258,48)
    line(ink,269,64,281,51)
    for y,c in [(70,'8e3d2c'),(74,'b7502e'),(78,'ffac33')]:
        poly(c,232,y,298,y-2,298,y+1,233,y+3)
    words(245,68,'BOUNDER',8,'ffe2a2')
    panel(234,84,66,19,'d39b66','624639',ink)
    rect(236,85,62,15,ink)
    for j in range(6):rect(249,86+j*2,36,1,'6f5147')
    for x in [237,286]:
        panel(x,88,11,7,'be895a','ffca74','5d443c');rect(x+1,89,8,4,'fff9cd')
        rect(x+2,97,6,2,'fa6530')
    panel(233,103,68,8,'fff7be','d7a16d','7e5747')
    rect(234,108,66,2,'83604b')
    rect(261,105,14,7,ink);rect(262,106,12,5,'ffb931')
    rect(264,107,7,2,'992b20')
    line(ink,233,57,221,56,221,48)
    panel(217,46,6,11,'ffdaa0','ad8764',ink)
    for y in range(32,97,7):rect(0,y,5,1,ink)
    rect(0,30,2,70,'56443c')
    panel(5,79,4,9,'e45f29','b83324','772f29')
    save('Bounder')
if __name__=='__main__':rv()
