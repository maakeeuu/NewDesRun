// Desert Run teaser. Original hand-pixelled title plates; no image inputs.
// node titles.cjs writes raw RGB title frames for PyAV next to the script.
const fs=require('node:fs'),path=require('node:path');
const W=640,H=360,b=Buffer.alloc(W*H*3);
const {abs,round,cos,sin,min,max,PI,sqrt,floor}=Math;
const C=v=>typeof v==='string'? parseInt(v,16):v;
const ch=(v,n)=>((v>>(8*n))&255);
function rgb(r,g,b) { return (min(255,max(0,round(r)))<<16)|(min(255,max(0,round(g)))<<8)|min(255,max(0,round(b))); }
function blend(a,z,t) {a=C(a);z=C(z);t=min(1,max(0,t));return rgb(...[2,1,0].map(n=>ch(a,n)*(1-t)+ch(z,n)*t));}
function pix(x,y,c) {
    x=round(x);y=round(y);if(x<0||x>=W||y<0||y>=H)return;
    const i=3*(y*W+x);
    c=C(c);b[i]=c>>16;b[i+1]=c>>8;b[i+2]=c;
}
function read(x,y) {let i=3*(y*W+x);return rgb(b[i],b[i+1],b[i+2]);}
function rect(x,y,w,h,c) {
    c=C(c);
    for(let i=0;i<h;i++)for(let j=0;j<w;j++)pix(x+j,y+i,c);
}
function line(x,y,X,Y,c) {
    let n=max(abs(X-x),abs(Y-y));if(n==0){pix(x,y,c);return;}
    for(let i=0;i<=n;i++)pix(x+(X-x)*i/n,y+(Y-y)*i/n,c);
}
function dots(c,...p) {for(let i=0;i<p.length;i+=2)pix(p[i],p[i+1],c);}
function ink(c,...p) {for(let i=2;i<p.length;i+=2)line(p[i-2],p[i-1],p[i],p[i+1],c);}
function glow(x,y,r,c,a) {
    for(let i=max(0,y-r);i<=min(H-1,y+r);i++)for(let j=max(0,x-r);j<=min(W-1,x+r);j++){
        let f=1-(((i-y)/r)**2+((j-x)/r)**2);
        if(f<=0)continue;
        pix(j,i,blend(read(j,i),c,f*f*a));
    }
}
function disk(x,y,r,c) {
    for(let i=-r;i<=r;i++){
        const span=round(sqrt(r*r-i*i));
        rect(x-span,y+i,2*span+1,1,c);
    }
}
function ridge(c,...points) {
    for(let i=2;i<points.length;i+=2) {
        const [x,y,X,Y]=points.slice(i-2,i+2);
        for(let j=x;j<X;j++) {
            const h=round(y+(Y-y)*(j-x)/(X-x));
            rect(j,h,1,H-h,c);
        }
    }
}
function wire(c,x,y,X,Y,drop){for(let j=x;j<=X;j++){let t=(j-x)/(X-x);pix(j,y*(1-t)+Y*t+4*t*(1-t)*drop,c);}}
function pole(x,y,w,h,c,light) {
    rect(x,y,w,h,c);rect(x-w*2,y+5,w*5,w/2,c);
    rect(x,y+5,w*3,1,light);rect(x+w-1,y+1,1,h-1,light);
    for(let sign of [-1,1]){
        let a=x+w/2+sign*w*1.9;
        rect(a-1,y+1,3,4,c);rect(a-2,y+2,5,1,c);
        rect(a-1,y+1,3,1,light);
        line(a,y+6,x+w/2,y+6+w*2,c);
    }
    for(let u=0;u<h*.57;u+=10)rect(x-1,y+w*4+u,w+2,1,c);
}
function bush(x,y,w,c,rim) {
    for(let sign of [-1,1]){
        line(x,y,x+sign*w,y-w/3,c);
        line(x,y,x+sign*w*.62,y-w*.63,c);
        line(x,y,x+sign*w*.26,y-w,c);
        line(x,y,x+sign*w*.55,y-w*.45,c);
        line(x,y,x+sign*w*.14,y-w*.68,c);
        line(x,y,x+sign*w*.84,y-w*.13,c);
        line(x,y,x+sign*w*.42,y-w*.17,c);
        line(x,y,x+sign*w*.55,y-w*.86,c);
        line(x+sign,y,x+sign*w*.47,y-w*.82,c);
        line(x+sign*w*.32,y-w*.56,x+sign*w*.57,y-w*.86,rim);
    }
}
function sky(end,t) {
    let seed=127892;
    const rand=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
    let stops=end?['0d1a26','142738','2a303f','774544','c55e39','eb8339']:['0e202d','19303c','39373f','ad5441','f2843b','ffcd64'];
    let yp=[0,95,190,251,282,312];
    for(let y=0;y<360;y++) {
        let i=0;
        while(i<4&&yp[i+1]<y)i++;
        const col=blend(stops[i],stops[i+1],(y-yp[i])/(yp[i+1]-yp[i]));
        rect(0,y,640,1,col);
    }
    // Stars and dry western sky
    for(let i=0;i<148;i++) {
        const x=floor(rand()*639), y=floor(rand()*197);
        const lum=rand()*(end?.62:.23)*(.8+.2*sin(t*3+i*1.4));
        pix(x,y,blend(read(x,y),'ffe8b9',lum));
    }
    for(let n=0;n<6;n++){
        const x=[91,440,523,214,320,571][n],y=[124,66,100,35,133,168][n];
        const twinkle=(.7+.3*sin(t*4+n*2))*(end?1:.5);
        let c=blend(read(x,y),'b0ced0',twinkle*.4);
        rect(x-1,y,3,1,c);rect(x,y-1,1,3,c);
        pix(x,y,blend(read(x,y),'fff0ac',twinkle));
    }
    glow(465,298,140,'ffbc52',end?.36:.75);
    glow(465,298,91,'ffb644',end?.37:.64);
    glow(465,298,44,'fff4a8',end?.47:.79);
    disk(465,end?303:289,22,end?'ffc766':'fff6b8');
    // Distant wisps follow the horizon
    for(let [x,y,w] of [[52,245,65],[148,262,51],[327,269,51],[394,275,95],[471,283,66],[412,287,68],[201,279,42],[30,273,139],[511,261,64],[579,238,70]]){
        let lum=blend(read(x,y),'ffd483',end?.2:.37);
        rect(x,y,w,1,lum);rect(x+w*.2,y-2,w*.63,1,lum);
        rect(x+w*.69,y+2,w*.17,1,lum);
    }
    ridge(end?'71383c':'b05232',0,253,47,251,62,256,77,281,118,289,152,283,164,279,182,279,205,296,239,297,253,292,279,291,293,302,325,299,342,303,358,308,394,296,401,296,409,287,412,276,420,276,425,285,430,284,433,295,443,297,451,307,497,302,518,294,528,285,533,268,554,268,559,263,561,259,566,258,579,279,640,258);
    ridge(end?'442637':'803739',0,213,39,214,45,227,49,236,64,241,68,263,81,285,99,289,117,302,139,301,161,299,174,309,178,308,205,319,263,307,278,308,294,313,319,307,342,309,355,315,375,309,387,309,396,303,421,299,442,307,468,309,483,301,496,301,519,290,540,287,551,268,558,268,562,252,576,251,583,245,589,269,606,267,640,213);
    const c=end?'281e2d':'452433', rim=end?'733941':'a34738';
    ridge(c,0,180,24,176,28,186,44,187,45,225,48,234,50,251,68,266,77,285,88,286,90,297,112,303,133,316,178,312,200,318,228,320,251,316,302,322,350,312,381,319,422,310,449,312,478,309,511,309,553,288,574,283,585,266,596,258,600,231,609,227,616,204,622,204,628,214,640,213);
    ink(rim,24,177,28,186,44,187,45,225,48,234,50,251,68,266);
    ink(rim,596,258,600,231,609,227,616,204,622,204,624,208);
    ink(rim,19,182,27,191,38,191,39,231);
    ink(rim,44,250,51,260,65,269);
    ink(rim,32,236,38,248);
    ink(rim,606,232,604,248,603,253);
    const dark='141b24';
    pole(565,155,6,170,dark,'8f433c');
    pole(497,239,3,92,dark,'713b36');
    pole(455,276,2,43,dark,'683337');
    pole(428,292,2,28,dark,'5d3033');
    wire(dark,556,157,639,64,15);
    wire(dark,557,161,639,75,15);
    wire(dark,579,157,639,98,8);
    wire(dark,492,241,556,157,18);
    wire(dark,505,241,579,157,21);
    wire(dark,452,278,492,241,11);
    wire(dark,460,278,505,241,9);
    wire(dark,425,294,452,278,6);
    wire(dark,431,294,460,278,7);
    wire(dark,392,304,425,294,5);
    wire(dark,396,303,431,294,5);
    // Last ridge and raking highway
    ridge(dark,0,272,81,304,134,321,185,326,258,324,317,329,388,320,445,318,520,325,561,315,602,299,640,288);
    ridge('101723',0,318,131,341,213,343,280,333,384,324,478,337,540,338,640,322);
    for(let i=0;i<53;i++) {
        let x=round(rand()*640),y=round(rand()*14+338-(x<110?(110-x)*.26:(x>540?(x-540)*.23:0)));
        if(x>230&&x<469)continue;
        bush(x,y,round(rand()*9+4),dark,rim);
    }
    let verge='0d151e';
    for(let [x,y,w] of [[17,352,32],[77,340,19],[109,362,32],[195,355,15],[558,357,24],[607,355,36],[638,345,20]])bush(x,y,w,verge,rim);
    for(let j=0;j<130;j++){
        let x=round((rand()*640+(.5+rand())*t*15)%640), y=round(rand()*61+278+sin(t*3+j)*2);
        let val=.14+rand()*.45;
        rect(x,y,rand()>.86?3:1,1,blend(read(x,y),'feb86a',val));
    }
}


// Original 5x7 pixel alphabet.
const glyphs={
 A:[14,17,17,31,17,17,17],B:[30,17,17,30,17,17,30],C:[15,16,16,16,16,16,15],
 D:[30,17,17,17,17,17,30],E:[31,16,16,30,16,16,31],F:[31,16,16,30,16,16,16],
 G:[15,16,16,23,17,17,15],H:[17,17,17,31,17,17,17],I:[31,4,4,4,4,4,31],
 K:[17,18,20,24,20,18,17],M:[17,27,21,21,17,17,17],N:[17,25,25,21,19,19,17],
 O:[14,17,17,17,17,17,14],P:[30,17,17,30,16,16,16],R:[30,17,17,30,20,18,17],
 S:[15,16,16,14,1,1,30],T:[31,4,4,4,4,4,4],U:[17,17,17,17,17,17,14],W:[17,17,17,21,21,21,10],
 a:[0,0,14,1,15,17,15],d:[1,1,15,17,17,17,15],e:[0,0,14,17,31,16,15],g:[0,0,15,17,17,15,1,14],
 i:[4,0,12,4,4,4,14],k:[16,16,18,20,24,20,18],n:[0,0,30,17,17,17,17],r:[0,0,23,24,16,16,16],
 'Н':[17,17,17,31,17,17,17],'Ь':[16,16,16,30,17,17,30],'Ю':[18,21,21,29,21,21,18],
 'М':[17,27,21,21,17,17,17],'Е':[31,16,16,30,16,16,31],'К':[17,18,20,24,20,18,17],
 'С':[15,16,16,16,16,16,15],'И':[17,17,19,21,25,17,17],'О':[14,17,17,17,17,17,14],
 'Д':[14,10,10,10,10,31,17],'Я':[15,17,17,15,5,9,17],'Ф':[4,14,21,21,21,14,4],
 'А':[14,17,17,31,17,17,17],'Т':[31,4,4,4,4,4,4],'В':[30,17,17,30,17,17,30],
 'Р':[30,17,17,30,16,16,16],'-':[0,0,0,14,0,0,0],'·':[0,0,0,4,0,0,0],' ':[0,0,0,0,0,0,0],
 0:[14,17,19,21,25,17,14],1:[4,12,4,4,4,4,14],2:[14,17,1,6,8,16,31],3:[30,1,1,14,1,1,30],
 5:[31,16,30,1,1,17,14],6:[14,16,16,30,17,17,14]
};
function type(s,x,y,size,color,track=1,bold=0){
    for(let i=0;i<s.length;i++) {
        const g=glyphs[s[i]];
        if(!g)throw Error(s[i]);
        for(let l=0;l<g.length;l++)for(let j=0;j<5;j++)if(g[l]&(16>>j))rect(x+j*size,y+l*size,size+bold,size,typeof color==='function'?color(l):color);
        x+=5*size+track;
    }
}
function centre(s,y,size,color,track=1,bold=0){
    type(s,320-round(((size*5+track)*s.length-track+bold)/2),y,size,color,track,bold);
}
function tile(x,y,el,id){
    rect(x,y+3,68,56,'101823');rect(x,y,68,56,'b1e6b5');rect(x+1,y+1,66,54,'143932');
    for(let i=0;i<52;i++)rect(x+2,y+2+i,64,1,blend('47865c','123d34',i/52));
    type(el,x+7,y+14,5,'fbffe1',4,0);
    type(id,x+52,y+4,1,'c4efc6',1);
}
function endTitle(t){
    if(t<.083)return;
    tile(185,42,'Br','35');
    if(t<.165)return;
    type('eaking',259,59,5,'101c23',5,0);
    type('eaking',259,56,5,'fff1d2',5,0);
    tile(318,102,'Ba','56');
    type('d',392,119,5,'101c23',5);
    type('d',392,116,5,'fff1d2',5);
    if(t<.33)return;
    const title='DESERT RUN';
    centre(title,186,6,'141d24',9,3);
    centre(title,183,6,'854030',9,3);
    centre(title,180,6,j=>blend('ffdf80','f6a342',j/6),9,3);
}
function seven(x,y,n,on,off){
    const mask=[0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f][n];
    const seg=(i,o,h,r)=>{
        const c=mask&(1<<i)?on:off;
        for(let k=0;k<8;k++) {
            let taper=abs(k-3.5)-.5;
            if(r)rect(x+o+k,y+h+taper,1,29-taper*2,c);
            else rect(x+o+taper,y+h+k,30-taper*2,1,c);
        }
    };
    seg(0,5,0,false);seg(1,32,5,true);seg(2,32,37,true);seg(3,5,63,false);
    seg(4,0,37,true);seg(5,0,5,true);seg(6,5,31,false);
}
function opening(t){
    const line1='НЬЮ-МЕКСИКО';
    centre(line1,82,2,'ffc774',6,0);
    rect(196,88,25,1,'bb7140');rect(419,88,25,1,'bb7140');
    const on=t<.16?'765544':t<.24?'e38b45':'ffdb86';
    let x=211,y=126;
    for(let [n,o] of [[1,-10],[7,40],[1,102],[5,152]]) {
        glow(x+o+20,y+35,53,'ff9c4a',t<.16?.02:.08);
        seven(x+o,y,n,on,'3d3840');
    }
    const dots=(t%1)<.70?on:'3d3840';
    rect(316,y+19,8,8,dots);rect(316,y+44,8,8,dots);
}
function frame(end,t) {
    sky(end,t);
    if(end)endTitle(t);else opening(t);
}
if(process.argv.includes('--logo')){makeLogo();process.exit(0);}
const preview=process.argv.includes('--preview');
for(const end of [false,true]) {
   const filename=path.join(__dirname,(end?'out':'in')+(preview?'.rgb':'.seq'));
   const h=fs.openSync(filename,'w');
   for(let i=0;i<(preview?1:36);i++){
       frame(end,preview?1.2:i/12);
       fs.writeSync(h,b);
   }
   fs.closeSync(h);
}






// Smaller master, redrawn in native pixels for the game menu. The transparent 
// 210 x 90 grid is intentionally separate from video compression and scaling.
function makeLogo(){
    const zlib=require("node:zlib");
    function cell(x,y,el,id){
        rect(x,y+2,40,31,'07171b');
        rect(x,y,40,31,'b1e6b5');
        rect(x+1,y+1,38,29,'143932');
        for(let i=0;i<27;i++)rect(x+2,y+2+i,36,1,blend('47865c','123d34',i/27));
        type(el,x+4,y+7,3,'fbffe1',2,0);
        const digits={'3':[7,1,3,1,7],'5':[7,4,7,1,7],'6':[7,4,7,5,7]};
        for(let k=0;k<2;k++)for(let r=0;r<5;r++)for(let i=0;i<3;i++)if(digits[id[k]][r]&(4>>i))pix(x+30+4*k+i,y+2+r,'c4efc6');
    }
    b.fill(0);
    cell(30,0,'Br','35');
    type('eaking',74,11,3,'07171b',3,0);
    type('eaking',74,9,3,'fff1d2',3,0);
    cell(106,33,'Ba','56');
    type('d',150,44,3,'07171b',3,0);
    type('d',150,42,3,'fff1d2',3,0);
    type('DESERT RUN',7,69,3,'07171b',5,1);
    type('DESERT RUN',7,68,3,'854030',5,1);
    type('DESERT RUN',7,67,3,j=>blend('ffdf80','f6a342',j/6),5,1);
    let png=[];
    const uint=i=>{const a=Buffer.alloc(4);a.writeUInt32BE(i);return a;};
    function chunk(code,data) {
        const payload=Buffer.concat([Buffer.from(code,'ascii'),data]);
        png.push(uint(data.length),payload,uint(zlib.crc32(payload)));
    }
    const w=210,h=90;
    png.push(Buffer.from([137,80,78,71,13,10,26,10]));
    chunk('IHDR',Buffer.concat([uint(w),uint(h),Buffer.from([8,6,0,0,0])]));
    const out=Buffer.alloc(h*(1+w*4));
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){
        const color=read(x,y),i=y*(w*4+1)+1+x*4;
        out[i]=ch(color,2);out[i+1]=ch(color,1);out[i+2]=ch(color,0);out[i+3]=color?255:0;
    }
    chunk('IDAT',zlib.deflateSync(out));
    chunk('IEND',Buffer.alloc(0));
    fs.writeFileSync(path.join(__dirname,'Wordmark.png'),Buffer.concat(png));
}

