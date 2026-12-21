"""Desert Run • hand-pixelled cast. Run 'py actors.py' with Pillow.
    40 x 64 uniform cell. Soles touch row 62. Character origin x 20.
    Rows are grouped by actor, then front / back / right / left.
    Columns 0,1 idle, 2:8 walk, 8 interact, 9 crouch.
    Every part is drawn here. No imported artwork or dependencies on Unity.
"""
from pathlib import Path
from math import floor
from PIL import Image, ImageDraw

BASE = Path(__file__).parent
INK='#211a27'
COLORS = {'#':INK}
def ramp(chars, values):
    assert len(chars)==len(values.split())
    COLORS.update({c:'#'+v for c,v in zip(chars,values.split())})

# Small warm highlights, cool occlusion. Codes also name the materials on the rig.
ramp('0123456','281d27 38222c 4e2e33 6e423b 95543e be7450 e49a60') # hair / leather
ramp('abcdefg','6e3836 9c4c3f c76b4c e69361 ffb879 ffda93 fff1bd') # skin
ramp('ABCDEFGHI','1d1923 2b2229 37282c 49312f 5e4035 80573c a67446 db9955 ffda85') # jacket
ramp('ijklmno','272531 343131 484434 63603b 818148 a9a960 d5cd75') # shirt
ramp('qrstuvwx','1c1c2a 242332 2f3040 404358 596273 798796 a2ada1 d6d5aa') # denim
ramp('QRSTUVWXY','6a3031 944434 b35f2c d88126 f4ac2d ffce43 ffe470 fff7a0 fffff0') # hoodie
ramp('JKLMNOP','3d2334 762e39 b43d34 e45031 ff8041 ffbe5c fff19b') # cap
ramp('zZ@%$&*','17202b 1c2934 263843 314b54 426566 659280 92b299') # jumpsuit
ramp('!~+=^','fff5cc 9db6a6 507483 57434c bcf2e0') # glass and chrome

# Heads, centered templates. Front, reverse, profile. A dot is transparent.
# < > denote open eyes. Lids are swapped at draw time.
heads = [
[
"""
....########....
...#GFDDBBAD#...
...#FCBBCBAB#...
...#ECCCCBBB#...
...#BAAAAAAB#...
#GGEFFFCBCCCDB#.
#DCCCEDDDDCCBA#.
.##000011110##..
...#dedddcc#....
..#bA11b11Ab#...
..#e!<A1A>~cd#..
..#db~3e3~3ba#..
...#edfeccb#....
...#dc3222b#....
....#33ec2#.....
....#a3221#.....
.....#310#......
......###.......
""",
"""
....########....
...#GFDDBBAD#...
...#FCBBCBAB#...
...#ECCCCBBB#...
...#BAAAAAAB#...
.##GFFFCBCCC##..
#GECCCDDDDCBBA#.
.##000011110##..
...#dcbcbca#....
..#dfedddccba#..
..#deeddcccba#..
..#cdedccbbca#..
...#cdcccba#....
....#bcbaa#.....
....#abbaa#.....
.....#####......
""",
"""
....########....
...#GFDDBBAD#...
...#FCBBCBAB#...
...#ECCCCBBB#...
...#BAAAAAAB#...
..#FFEDDBCCC###.
.#FEDDCCDDCBBAA#
..##000011110##.
...#eeedddbca#..
...#fd3221111#..
...#edbdcbe<!#..
...#ccacdb32de#.
...#bcccdee3df#.
....#bbcddc23#..
.....#abb32d3#..
.....#aa32112#..
......###322#...
.........###....
"""
],
[
"""
.....######.....
...##WXWWVU##...
..#XWUTVUUUTS#..
..#WU321112ST#..
.#XU1202A001SU#.
.#WT10113b321T#.
.#VS1deeeedb1S#.
.#WT3fecddcc2S#.
.#VSd32cdb22bR#.
.#USdf<dece>bR#.
.#VTdeeefddcbS#.
.#VScddcfccbaR#.
.#WURdc433cbQT#.
.#XVTcbdcbbQSV#.
..#WUSa343QTV#..
..#XVTQ111SVU#..
...#WUQ###RV#...
....###...##....
""",
"""
.....######.....
...##WXWWVU##...
..#XWVWWVUTTS#..
..#WVVWVVUUTS#..
.#XWVVVVVUUTSS#.
.#WWVVVUVUUTST#.
.#WVVVUUVUUUTS#.
.#WVVVVUVUUUTS#.
.#WVVVVVVUUUTS#.
.#XWVVVVVVUUTS#.
.#XWVVVVVVUTSS#.
.#WVVVVVVUTSSS#.
.#UUVVVVUTTSSR#.
.#XWUTTTTTSTU#..
..#WVUTSRSUVU#..
..#UTXVUUUUT#...
...#WVUTTSR#....
....#######.....
""",
"""
.....#######....
...##WXWWVUU#...
..#XWWVVUUTS3#..
..#WVVVUTS3201#.
.#XWVVVUS10211#.
.#WWVVUTS11d3#..
.#WVVVVUS2cdd#..
.#WVVVUTScdecc#.
.#WVVVUTSbc32#..
.#WVVUTSRbde<#..
.#WVUTTSRcdcef#.
.#XVVVUTRcdcdd#.
.#WXWVUTSac43#..
.#WWVUTSSRbdc#..
..#VUUTTRQb43#..
..#WVUTSS#11#...
...#UUVTS#......
....#####.......
"""
],
[
"""
.....######.....
...##ONMMML#....
..#NNMMMMMLL#...
..#NMMPLPMLL#...
..#NMMMMMLLL#...
.#MONNNMMLLLK#..
.#3322332111K#..
.#3dcbcccbb21#..
.#2e42cdc42c1#..
.#3db<cdc>bca#..
.#2deddcedccb#..
.#23cdcdbbba2#..
.#34cdb43dc12#..
.#24acdccba23#..
.#12#abbbb#32#..
..#2##aaa##2#...
..##.#####.##...
""",
"""
.....######.....
...##ONMMML#....
..#NNMMMMMLL#...
..#NMMMMMLLL#...
..#NMMLKJKLK#...
..#MMK2211KL#...
..#NMNNMMMLL#...
..#421323222#...
..#342331221#...
..#43211A112#...
..#300KKKL11#...
..#22#343#21#...
...##43231##....
....#43221#.....
....#34321#.....
....#43221#.....
....#3211#......
....#21#........
.....##.........
""",
"""
.....######.....
...##ONMMML#....
..#NNMMMMMLL#...
..#NMMMMMLLL#...
..#NMMLLMMMML##.
..#NNNMMONNMMML#
..#43332322211#.
..#342332cccd#..
.##3222cbcd32#..
.#11a4cddbbd<#..
.#LJ2bbbcdcde#..
.#3432acdcdcc#..
#3431###bcb4#...
#4321#..#abb#...
#321#....###....
#21#............
#1#.............
.#..............
"""
]
]

# Jacket seams, lapels, printed t-shirt and the mechanic's shoulder patch.
bodies = [
[
"""
....#F#ba#E#....
..#GEBm11mBC##..
.#FDCmnnmljBDDE#
.#EDFBinlmBDDBA#
#EDDCCBmlkDECCA#
#FDBDEBmljDDCBA#
#EDDDCBnlkCCCBA#
#FDCCCBmlkCCCBA#
#EDCCCBnlmBCCBA#
#DDDBCBmllBCCBA#
#DDCBCBnkkBCBBA#
#EDDCBBlmkBCCBA#
#DDCBCBmlkBCBBA#
#EDBCCBnlkBCBCA#
#FDCCBBAFHBBCBA#
#ECCBBA0GDABDBA#
#EEDDCA###ABBAA#
#CDCCBA...ABBAA#
.#####.....####.
""",
"""
....#GECCCBA#...
..##FDCCCBBBA#..
.#GEBCBBAAACDE#.
.#FFFEDDDDDDCBA#
#EEDDDDDDDCCCBA#
#FEDDDDDDCCCCBA#
#FDDDDDDCCCCBBA#
#EDDDDDDCCCCBBA#
#EDDDDDDCCCCBBA#
#DDCDDDCCCDCBBA#
#CDCCDDCCDDBBBA#
#EDBCDDCDDCBBCA#
#DDCBCBCDCBBCCA#
#EDBCBCDCBBCBCA#
#GEDCCDCBBCCBBA#
#EEDCCBBBDDCCBA#
#GDDEDDCCCCCBAA#
.#EDCCCCBBBBAA#.
..############..
""",
"""
.....#EDCB##....
...##DCCDCEk#...
..#FEDDCDBBlk#..
..#EDCCCDEBlk#..
..#EDDDCDCBlj#..
..#FDDDDCCBlj#..
..#EDDDCCCBkj#..
..#DDDCCCBBkj#..
..#DDCCBCDBkj#..
..#EDCCBCDBkj#..
..#EDCBBCCBkj#..
..#FDCBBCCBkj#..
..#EDCBDCDBlj#..
..#FDBDCBDBkj#..
..#EDDBCCDBGD#..
..#FEDDCDBBAA#..
..#CCCBDDBB##...
...#DDCCAA#.....
....######......
"""
],
[
"""
...##UQaaRS##...
..#WVUSRRSVU##..
.#XVTUQrrQSVUT#.
#XWUSQqrrqQTVUS#
#WVT!SrrrWS!VUS#
#WVTSUrVrVQSVUT#
#WV!sSrrUrr!VUT#
#WVTTUHVQrsQUUT#
#WVURWGqSHsQVUT#
#WVUSqUHrUrQUUT#
#XWUSrsTVrrQUUT#
#WVTUrWVsuqQUUT#
#WVUSqRUrqrsUUS#
#WUTSrrrsrqQUUS#
#VTUSrrrqrqQTUS#
#WVTSrrrqqqQUUS#
#WUTSqqqqqqQTTS#
#WVUSqrsrrqQUUS#
#XWUSrsrrrqQTTS#
#WVTQrrssssQTSS#
#UVTQ######QRSS#
.###........###.
""",
"""
...##VUTSSS##...
..#XWVUUTSUUT#..
.#XWVVVVUUTTSS#.
#XWVVVVVVUTTUTS#
#XWVVVVUUTTUUTS#
#WVUTTTTTUUUUTS#
#WVVVUUUUUUUUTS#
#WVVVVVUUUUUUTS#
#WVVVVUUUUUUUTS#
#WVVVUUUUUUUTTS#
#WVVUUUUUUUTTSS#
#WVUVUUUUUTTUUS#
#WWVUUUUUTTUUTS#
#WVVVVUUUUUTTUS#
#WVUUUUUUUTUUTS#
#WVVVVUUTTUUTTS#
#VUUTTUTUUUUTSS#
#WVVUUUUUUTTTUS#
#XWVVVVUUUUTTTS#
#WVVVUUUUTTTTSS#
#UVTSSSSSRRRRSS#
.##############.
""",
"""
....#UTVUTS#....
...#XWUUTUSQ#...
..#WUUTTUSUr#...
..#WVUUUTSVr#...
..#WVVUUTSU!#...
.#XWVVUUTSUW#...
.#WVVVUUTTUr#...
.#WVVUUTTTUr#...
.#WVVVUUTSUH#...
.#WVVUUTSSUr#...
.#WVUUTTUSUr#...
.#WVUUTUUTUr#...
.#WVVUUTTSUr#...
.#WVUUUTTSUr#...
.#WVUUUUTSUr#...
.#WVUUUUTSUr#...
.#WVVUUTTSUq#...
.#WVUUTUUSUq#...
.#XWVVUUUSUr#...
.#WVUUUTTSUr#...
..#VUTTSSQ##....
...#######......
"""
],
[
"""
....#*#aa#&#....
..#&&&$rr$&&#...
.#&$$@&rr@$$%#..
#&$%$$@~@%%%@@#.
#&%&&$%@%NNM%@#.
#&%@@@@@%@@@%@#.
#&%&~$%@%$~%@Z#.
#&%$$%%~%%%@Z@#.
.#&$%%@@%%%@Z#..
.#&%$$%@%%@ZZ#..
..#&$%%~%@%Z#...
..#&&$%@%@%Z#...
.#INM22~~2221#..
.#GFD2G=221F1#..
#&&&&$%@%%@$%Z#.
#&$%%%@Z@%%@%Z#.
#&$%@@@Z@%%@%Z#.
##&&$%@Z@@@%@Z#.
.#############..
""",
"""
....#&$%%@@#....
..#&&&&$$%@@#...
.#&$$%%@@@@@%#..
#&$$&&&&$$%%%@#.
#&%%%@%%%%%%%@#.
#&%%HHHHHHHH%@#.
#&%%G4GG44GG%@#.
#&%%GGGGGGGG%@#.
.#&$%%@@%%%@Z#..
.#&%$$%@%%@ZZ#..
..#&$%%@%@%Z#...
..#&&$%@%@%Z#...
.#IFF222222G1#..
.#GE2212211F1#..
#&&$$$%@%%@$%Z#.
#&$%@@@Z@@@@%Z#.
#&%$~%@Z@%~%@Z#.
##&$$%@Z@@@%@Z#.
.#############..
""",
"""
....#&$%@%@#....
...#&$$%@@@%#...
..#&$$%@%%%%@#..
..#&$%%@@%%@@#..
..#&$$%@@%@@@#..
..#&$%%@@%@@@#..
..#&$$%@%%@@@#..
..#&$%%@@%@@#...
...#&$%@@%@Z#...
...#&$%@@%@Z#...
...#&$%@@%@Z#...
...#&$%@@%@Z#...
..#GHG4422FG#...
..#GFD222211#...
..#&$$%@%%@@#...
..#&$$%@%%@@#...
..#&$%%@@%@@#...
..#&$%@@@%@Z#...
...#########....
"""
]]


def stamp(im,pattern,x,y,blink=False):
    for j,row in enumerate(pattern.strip().splitlines()):
        for i,c in enumerate(row):
            if c=='.': continue
            if c in '<>': c='a' if blink else '#'
            X,Y=x+i,y+j
            assert 0<=X<im.width and 0<=Y<im.height,(X,Y)
            im.putpixel((X,Y),col(c))

def col(c): return tuple(bytes.fromhex(COLORS[c][1:]))+(255,)
def mark(im,x,y,s):
    stamp(im,s,round(x),round(y))

def cloth(im,points,shade,fold=True):
    """Sweep a stepped, shaded fabric tube over a jointed bone."""
    region=set()
    for (x,y,w),(X,Y,W) in zip(points,points[1:]):
        n=max(1,int(max(abs(X-x),abs(Y-y))*2))
        for i in range(n+1):
            t=i/n
            xx=round(x+t*(X-x))
            yy=round(y+t*(Y-y))
            r=round((w+t*(W-w))/2,1)
            for py in range(round(yy-r),round(yy+r)+1):
                for px in range(round(xx-r),round(xx+r)+1):
                    if (px-xx)**2+(py-yy)**2<r*r:
                        region.add((px,py))
    for x,y in sorted(region):
        u=(x,y-1) not in region
        l=(x-1,y) not in region
        r=(x+1,y) not in region
        b=(x,y+1) not in region
        if l or r or b or u: c=shade[0]
        elif (x-2,y) not in region: c=shade[4] if y%12<4 else shade[3]
        elif (x+2,y) not in region or (x,y+2) not in region: c=shade[1]
        elif (x-3,y) not in region: c=shade[3]
        else: c=shade[2]
        mark(im,x,y,c)
    if fold:
        x,y,_=points[1]
        mark(im,x-1,y-1,shade[2]+shade[3]+shade[1])
        mark(im,x-1,y,shade[1]*2+shade[2])
        mark(im,x-1,y+1,shade[3]+shade[2]+shade[1])

def actor(a,d,f):
    im=Image.new("RGBA",(40,64))
    back=d==1
    side=d>1
    view=min(d,2)
    jesse=a==1
    mech=a==2
    walk=2<=f<8
    reach=f==8
    kneel=f==9
    stride=[0,0,-6,-2,4,6,2,-4,0,0][f]
    shift=[0,0,1,1,0,-1,-1,0,0,0][f] if not side else 0
    lift=[0,0,0,2,1,0,2,1,0,0][f]
    dy=(12 if kneel else 0)+(f==1)+(-lift if walk else 0)+(reach and side)
    waist=39+dy
    cx=20+shift+(2 if (reach or kneel) and side else 0)
    def leg(direction):
        far=side and direction==-1
        up=walk and ((f<5)==(direction>0))
        dx=direction*stride
        k=[0,0,0,4,3,0,4,3,0,0][f] if up else 0
        if side:
            x=20+dx+(0 if walk else direction)
            y=62-k
            knee=20+round(dx*.5)+(4 if up else 0)
            hip=20
            if kneel:
                knee=25 if far else 28
                x=14 if far else 26
            if reach:
                x+=direction*3
        else:
            hip=cx+direction*3
            x=20+(5 if jesse else 4)*direction
            y=62-k
            knee=hip+(direction if up else 0)
            if kneel:
                x+=direction*2
                knee=x+direction
                y-=int(direction<0)
        ky=49+dy//2-(3 if up else 0)
        if kneel: ky=(58 if far else 50)
        w=[8,10,8][a]
        p=['#ijkm','#rstu','#@%$&'][a] if not far else ['#ijjk','#qrrs','#Z@@%'][a]
        cloth(im,[(hip,waist-1,w),(knee,ky,w-1),(x,y-4,w-jesse)],p)
        mark(im,x-2,y-6,p[3]+p[2]*2+p[1]*2)
        mark(im,x-2,y-5,p[1]*2+p[2]*2+p[1])
        if jesse:
            mark(im,x-3,y-5,'tsstsr')
            mark(im,x-3,y-4,'urrrsr')
        if side:
            shoe=['#DDCCC##.\n#EDDDDDC#\n#BBBCCBA#\n.#######.', '#qssrs##..\n#r~rrswx##\n#wwxwxwwx#\n.########.', '#EFDDD##.\n#FFEDDED#\n#BBCBCBA#\n.#######.'][a]
            mark(im,x-3,y-3,shoe)
        elif back:
            mark(im,x-3,y-3,['#DCCCB#\n#EDDCB#\n#BABBA#\n.#####.', '#rstsr#\n#ststr#\n#xwwwx#\n.#####.', '#FDDDE#\n#EEEDD#\n#CBCBC#\n.#####.'][a])
        else:
            shoe=['.##DDB#\n#FDDDB#\n#DCCCB#\n.#####.','.##rss##\n#sswwwr#\n#wwwxxx#\n.######.','.##FEE#\n#HEEED#\n#DCCCB#\n.#####.'][a]
            if direction>0: shoe='\n'.join(l[::-1] for l in shoe.splitlines())
            mark(im,x-3-(jesse and direction==-1),y-3,shoe)
    def arm(direction):
        far=side and direction==-1
        sx=cx+((-1 if far else -2) if side else 7*direction)
        sy=25+dy
        if side:
            wrist=sx+2-direction*stride
            elbow=sx-1-round(direction*stride*.48)
            if reach:
                wrist=cx+(9 if far else 12)
                elbow=cx+6
            if kneel:
                wrist=cx+(7 if far else 11)
                elbow=cx+(5 if far else 3)
        else:
            wrist=cx+(9 if not mech else 8)*direction
            elbow=cx+(9 if not mech else 8)*direction
            if walk and not back:
                wrist+=round(stride*.4)
            if reach:
                wrist=cx+direction*(3 if direction==1 else 5)
            if kneel:
                wrist=cx+direction*(10 if direction==-1 else 3)
                elbow=cx+direction*10
        end=39+dy+jesse-(abs(stride)//2 if walk and side else 0)
        if walk and not side: end-=max(0,-direction*stride)//2
        ey=32+dy
        if reach:
            end=(29 if side else 28)+dy+(direction==-1)*3
            ey=end+2
        if kneel:
            end=56 if direction>0 else 47
            ey=46
        w=8 if jesse else 7
        p=['#BCDF','#STVX','#@%$&'][a] if not far else ['#ABCD','#RSUT','#Z@%$'][a]
        cloth(im,[(sx,sy,w),(elbow,ey,w-0.8),(wrist,end-1,w-.5)],p)
        if mech and not far:
            mark(im,sx-1,sy,'MNO\nKML')
        if reach and side:
            mark(im,wrist+1,end-3,'###.\n#ed#\n#dc#\n#cb#\n.##.')
        else:
            mark(im,wrist-2,end-2,p[1]+p[2]+p[1]*2+'#')
            mark(im,wrist-2,end-1,'#'+p[1]*3+'#')
            mark(im,wrist-2,end,'#edc#\n#dcb#\n.bc#.\n.##..')
    leg(-1)
    leg(1)
    if side: arm(-1)
    elif back or not(reach or kneel or walk):
        arm(-1)
        arm(1)
    stamp(im,bodies[a][view],cx-8,20+dy)
    if side: arm(1)
    elif not back and (reach or kneel or walk):
        arm(-1)
        arm(1)
    hx=cx-8+(1 if side else 0)+(1 if walk and side and jesse else 0)+(2 if kneel and side else 0)
    hy=6+dy+(1 if jesse or mech else 0)+(1 if kneel else 0)
    stamp(im,heads[a][view],hx,hy,blink=f==1)
    # Close isolated pinholes at folded seams, while retaining gaps between limbs.
    alpha=im.getchannel("A")
    for y in range(1,63):
        for x in range(1,39):
            if not alpha.getpixel((x,y)) and all(alpha.getpixel((x+xx,y+yy))
                    for xx,yy in ((1,0),(0,1),(-1,0),(0,-1))):
                im.putpixel((x,y),col('#'))
    if d==3: im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return im

def emit():
    table=Image.new('RGBA',(400,768))
    for a in range(3):
        for d in range(4):
            for f in range(10):
                frame=actor(a,d,f)
                table.paste(frame,(f*40,(4*a+d)*64))
    table.save(BASE/'Actors.png')
    preview=Image.new('RGB',(400,768),'#c57c56')
    preview.paste(table,(0,0),table)
    preview.resize((1200,2304),Image.Resampling.NEAREST).save(BASE/'preview.png')
    front=Image.new('RGB',(3*40,3*64),'#ca865e')
    for a in range(3):
        for d in range(3):
            frame=actor(a,d,0)
            front.paste(frame,(40*d,a*64),frame)
    front.resize((840,1344),Image.Resampling.NEAREST).save(BASE/'idle.png')
if __name__=='__main__': emit()

