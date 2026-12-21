/*
 * Desert Run. "Mile 89" and all ambient, foley, reward and text instruments.
 * Run with node score.cjs. No samples, packages or external files needed.
 */
const fs = require('node:fs'), path = require('node:path');
const dir = path.join(__dirname, "Clips");
fs.mkdirSync(dir,{recursive:true});
const R=32000, T=2*Math.PI;
const {sin, cos, exp, tanh, sqrt, abs, min, max, pow, round}=Math;
const samples=d=>round(R*d), note=n=>440*2**((n-69)/12);
let seed=341772113;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
const noise=()=>2*rand()-1;
const curve=(t,a,d)=> (1-exp(-t/a))*exp(-t/d);
const fade=(t,a)=>sin(min(1,max(0,t/a))*T/4)**2;
function low(f){
    let out=0, k=1-exp(-T*f/R);
    return x=>out+=k*(x-out);
}
function band(lo,hi) {
    const a=low(lo), b=low(hi), c=low(hi);
    return x=>b(c(x-a(x)));
}
function sound(dur,fn){
    const y=new Float32Array(samples(dur));
    for(let i=0;i<y.length;i++) y[i]=fn(i/R,i);
    return y;
}
function mix(a,x,sec=0,gain=1) {
    for(let i=0,j=(samples(sec)+a.length)%a.length;i<x.length;i++,j++){
        if(j>=a.length) j=0;
        a[j]+=gain*x[i];
    }
}
function normalize(name, tracks, rms, peak, loop=false) {
    const N=tracks[0].length,C=tracks.length;
    const bytes=2*N*C, wav=Buffer.alloc(44+bytes);
    wav.write('RIFF',0);wav.writeUInt32LE(36+bytes,4);wav.write('WAVEfmt ',8);
    wav.writeUInt32LE(16,16);wav.writeUInt16LE(1,20);wav.writeUInt16LE(C,22);
    wav.writeUInt32LE(R,24);wav.writeUInt32LE(R*2*C,28);
    wav.writeUInt16LE(C*2,32);wav.writeUInt16LE(16,34);
    wav.write('data',36);wav.writeUInt32LE(bytes,40);
    let sum=0, hi=0;
    for(const a of tracks) {
        const dc=low(23);
        if(loop) for(let j=N-R/2;j<N;j++) dc(a[j]);
        for(let i=0;i<N;i++){
            a[i]-=dc(a[i]);
            if(!loop) a[i]*=fade(i/R,.005)*fade((N-1-i)/R,.005);
            hi=max(hi,abs(a[i]));sum+=a[i]*a[i];
        }
    }
    const gain=min(rms/sqrt(sum/N/C),peak/hi);
    if(!(gain>0&&isFinite(gain))) throw Error(name);
    let k=44;
    for(let i=0;i<N;i++) for(const a of tracks) {
        wav.writeInt16LE(round(32760*a[i]*gain),k); k+=2;
    }
    fs.writeFileSync(path.join(dir,name+'.wav'),wav);
}
function room(x,stereo,decay){
    // Offset parallel combs, dark / diffuse tank. Feed the end first for a seamless tail.
    const wet=new Float32Array(x.length), filters=[.0391,.0438,.0477,.0511,.0593,.0671,.0711,.0773];
    for(let n=0;n<filters.length;n++){
        const d=samples(filters[n]+stereo*.00153*(n%3+1)), ring=new Float32Array(d), lp=low(3150+rand()*1720);
        const feedback=pow(.001,d/(R*decay));
        for(let i=-samples(decay*1.25),j=0;i<x.length;i++,j=(j+1)%d) {
            let v=lp(ring[j]);ring[j]=x[i<0?i+x.length:i]+v*feedback;
            if(i>=0) wet[i]+=v*.24;
        }
    }
    for(const ms of [3.1,7.3,11.1,2.1]) {
        const d=round((ms+.61*stereo)*R/1000), a=new Float32Array(d);
        for(let i=-R/3|0,j=0;i<wet.length;i++,j=(j+1)%d){
            const x0=wet[i<0?i+wet.length:i], feed=a[j]-.63*x0;
            a[j]=x0+.63*feed; if(i>=0) wet[i]=feed;
        }
    }
    return wet;
}
// A steel string with pick-position notches, bridge detuning, a slow bend and a felt mute.
function steel(n,len,slide=0,muted=false){
    const f=note(n), p=rand()*.04+.15, ff=band(770,4950);
    const y=sound(len,t=>ff(noise())*.39*exp(-t/.009));
    let am=0;
    for(let h=1;h<=min(33,12700/f);h++){
        const amp=sin(T*p*h/2)*cos(T*.086*h/2)/pow(h,muted?1.32:1.04);
        let phase=rand()*.12;
        const freq=T*f*h*sqrt(1+h*h*.000013);
        const d=exp(-(muted?4.7:1.33)*(1+h*.24)/R);let v=amp;
        for(let i=0;i<y.length;i++) {
            phase+=freq/R*(1+.008*exp(-i/(R*.027))+slide*exp(-i/(R*.061))+.0032*sin(T*5.15*i/R)*min(1,i/(.54*R)));
            y[i]+=v*sin(phase);v*=d;
        }
        am+=amp*amp;
    }
    for(let i=0;i<y.length;i++){
        const t=i/R;
        y[i]=tanh(y[i]/sqrt(am)*1.13)*fade(t,.0026)*fade(len-t,min(.25,len*.22))*(1+.08*cos(T*4*t));
    }
    return y;
}
function drum(kind) {
    const f=kind===2?band(3300,9100):band(400,4950);
    if(kind===0)return sound(.58,t=>tanh(1.43*sin(T*(55*t+1.79*(1-exp(-40*t)))))*curve(t,.002,.112)+.18*f(noise())*exp(-90*t));
    if(kind===1)return sound(.48,t=>(.62*sin(T*184*t)*exp(-23*t)+f(noise())*1.39)*curve(t,.002,.08));
    return sound(.163,t=>f(noise())*curve(t,.007,.026));
}
function score(){
    const b=.75, bars=16, size=samples(b*4*bars);
    const left=new Float32Array(size),right=left.slice(),send=left.slice();
    function play(src,beat,vol,pan=0,wet=.26) {
        mix(left,src,beat*b,vol*sqrt(1-pan));mix(right,src,beat*b,vol*sqrt(1+pan));
        if(wet>0)mix(send,src,beat*b,vol*wet);
    }
    // Open D minor. Wide, slowly rubbed fifths; the melody leaves space in alternate bars.
    const steps=[38,38,34,36,38,38,34,33,38,41,36,43,34,36,33,33];
    const colors=[[50,57,65],[50,57,64],[46,53,62],[48,55,64],
        [50,57,65],[50,57,64],[46,53,62],[45,52,61],
        [50,57,65],[53,60,69],[48,55,64],[55,62,70],
        [46,53,62],[48,55,64],[45,52,62],[45,52,61]];
    for(let bar=0;bar<bars;bar++){
        let at=bar*4;
        for(const [j,n] of colors[bar].entries()){
            const f=note(n), dur=b*4+1.15;
            for(const sign of [-1,1]){
                const phase=rand()*T, delta=rand()*.0021;
                const src=sound(dur,t=>{
                    let z=T*f*(t*(1+sign*delta)+.0016*sin(T*.28*t+phase)) + phase;
                    return (sin(z)+.21*sin(2*z)+.115*sin(3*z))*fade(t,1.3)*fade(dur-t,1.2);
                });
                play(src,at-.75,.032,sign*.55,.56);
            }
            if(bar%4!==3 && j!==2)play(steel(n-12,1.27,0,true),at+1.52+j*.48,.18,j===0?-.44:.38,.34);
        }
        const root=steps[bar];
        for(let [dt,interval,g] of [[0,0,.50],[2.53,7,.35],[3.58,0,.29]]){
            if(dt>0&&(bar===3||bar===7||bar===15||bar===0))continue;
            const f=note(root+interval),dur=dt===0?1.74:dt>3?.28:.59;
            const bass=sound(dur,t=>{
                let z=T*f*(t+.0002*(1-exp(-t*40)));
                return tanh(sin(z)+.46*sin(z*2)*exp(-t*4)+.29*sin(3*z)*exp(-7*t))*curve(t,.005,.72)*fade(dur-t,.15);
            });
            play(bass,at+dt+.012,g,0,.05);
        }
        if(bar>=2&&bar!==15) {
            play(drum(0),at,.5,0,.13);play(drum(1),at+2.03,.22,-.09,.37);
            if(bar%2===0)play(drum(0),at+2.54,.32,0,.08);
            if(bar>=8&&bar%2) play(drum(1),at+3.83,.11,.13,.33);
            for(let s=0;s<8;s++){
                if(!(s%2)&&bar<6)continue;
                play(drum(2),at+s*.5+(s%2?.033:0)+noise()*.01,.12+rand()*.08,s%2?.41:-.27,.18);
            }
        }
        if([0,5,8,12,15].includes(bar)){
            const a=band(900,6200);
            play(sound(1.87,t=>a(noise())*fade(t,1.71)*fade(1.87-t,.29)),at-2.16,.045,-.36,.62);
        }
    }
    const tune=[
        [.13,57,1.52,-2],[1.56,60,1.21],[2.58,62,2.63,-1],
        [5.06,69,1.45,-2],[6.02,65,1.08],[6.61,64,1.16],[7.38,62,2.61],
        [10.56,57,.67],[11.03,53,1.58],[12.35,55,1.49,-2],[13.62,52,1.92],
        [16.12,57,1.68,-2],[17.52,60,1.27],[18.54,62,2.7,-1],
        [21.54,69,.65],[22.02,72,1.63,-2],[23.53,69,1.57],[24.57,65,2.4],
        [27.53,62,1.36],[28.51,61,2.12,-1],[30.5,57,1.35],
        [32.08,74,2.5,-2],[34.53,72,1.2],[35.42,69,1.8],[36.58,65,1.76],
        [38.53,60,.75],[39.09,65,1.55],[40.17,64,2.51,-1],
        [42.50,62,1.56],[43.58,55,1.18],[44.34,58,2.6,-1],
        [47.55,62,.94],[48.08,65,2.73],[50.52,69,1.54,-2],
        [52.08,67,1.69],[53.52,64,.77],[54.1,60,1.83],[55.61,57,1.32],
        [56.56,62,2.48,-1],[59.55,61,2.1],[62.1,52,1.12],[63.08,57,.75]
    ];
    for(const [beat,n,d,bend=0] of tune){
        const src=steel(n,d,2**(bend/12)-1);
        play(src,beat,.39+rand()*.047,-.075,.65);
        play(src,beat+.77,.069,.6,0); play(src,beat+1.54,.035,-.6,0);
    }
    [left,right].forEach((ch,i)=>{
        mix(ch,room(send,i,2.72),.025,.47);
        for(let j=0;j<ch.length;j++)ch[j]=tanh(ch[j]*1.4);
    });
    normalize("mile89",[left,right],.186,.82,true);
}
score();
// Overlap the end with an extra preroll. The wind remains audible through every loop seam.
function ambience(name,dur,factory) {
    const overlap=.85;
    const stereo=[-1,1].map(side=>{
        const src=sound(dur+overlap,factory(side)), offset=samples(overlap), out=src.slice(offset);
        for(let i=0;i<offset;i++){
            const angle=T*i/offset*.25;
            out[out.length-offset+i]=out[out.length-offset+i]*cos(angle)+src[i]*sin(angle);
        }
        return out;
    });
    normalize(name,stereo,.139,.72,true);
}
function wind(side){
    const gust=band(38,160),mid=band(285,610),sand=band(1800,6800);
    return t=>{
        const sw=.51+.29*sin(T*.119*t)+.18*cos(T*.37*t+side*.37)+.19*sin(T*.045*t+1);
        const pulse=sin(T*.27*t+.32*side)**10;
        return (.36+sw)*gust(noise())+sw**2*(mid(noise())*.39+sand(noise())*.041)
          + pulse*sw*.008*sin(T*435*t+42*sin(T*.31*t)+.15*side);
    };
}
function generator(side,lab){
    const air=band(160,1500),damp=band(36,159);
    return t=>{
        const ph=T*(lab?72.7:60)*t+0.29*sin(5*t)+.25*side;
        const body=(sin(ph)+.87*sin(2*ph)+.23*sin(4*ph)+.19*sin(6*ph))*(.068+.015*sin(2*t));
        return body+damp(noise())*.54 + air(noise())*(.17+.025*sin(39*t))
        + (lab?.025*sin(T*(634.8+side*.19)*t+.28*sin(T*3.2*t)):0);
    };
}
function motor(side,start){
    const gravel=band(85,1500), rumble=band(37,130);let ph=0;
    return t=>{
        const rpm=start?20+24*fade(t-.35,.15)+41*fade(t-.58,.98):65+8*sin(T*.17*t+1)+4.8*sin(1.38*t);
        ph+=T*rpm/R;
        return ((sin(ph)+.55*sin(ph*2)+.18*sin(ph*4)+.43*sin(ph*1.5))*.14
            +gravel(noise())*(.34+.16*sin(ph+1.24))+.89*rumble(noise()))
            *(start?t<.51?.43*(1+sin(T*7*t)):.94:1);
    };
}
ambience("outside",14,wind);
ambience("cabin",7,side=>generator(side,false));
ambience("lab",6,side=>generator(side,true));
ambience("drive",7,side=>motor(side,false));

// Short events are sums of impact, surface noise, resonances and late reflections.
function fx(name,dur,recipe,rms=.123) {
    const y=new Float32Array(samples(dur));
    const add=(when,len,g,fn)=>{
        let i0=samples(when),end=min(y.length,i0+samples(len));
        for(let i=i0;i<end;i++) y[i]+=g*fn((i-i0)/R)*fade((end-i)/R,.005);
    };
    const mode=(at,f,g,decay,bend=0,attack=.00065)=>{
        add(at,decay*6,g,t=>curve(t,attack,decay)*sin(T*f*(t+bend*.018*(1-exp(-t/.018)))));
    };
    const burst=(at,lo,hi,g,d,a=.001)=>{
        const filt=band(lo,hi);
        add(at,d*7,g,t=>filt(noise())*curve(t,a,d));
    };
    function impact(at,f,g=1){
        burst(at,130,2630,g,.021);mode(at,f,g,.052,1.3);
        mode(at,f*1.68,g*.57,.034,.43);burst(at+.004,300,7800,.58*g,.006);
    }
    function ping(at,f,g=1,d=.18) {
        mode(at,f,g,d);mode(at,f*1.004,g*.45,d*.87);mode(at,f*2.52,g*.27,d*.45);
        mode(at,f*3.85,g*.17,d*.4);burst(at,2500,7900,g,.006);
    }
    function chime(at,n,g=1){
        const f=note(n);
        mode(at,f,g,.175,.038,.002);mode(at,f*2,g*.26,.094,.027);
        mode(at,f*3,g*.088,.131);mode(at+.084,f,g*.21,.19);
    }
    recipe({add,mode,burst,impact,ping,chime});
    normalize(name,[y],rms,.76);
}
fx("click",.091,({burst,mode})=>{burst(.001,2200,7900,1.18,.007);mode(.002,673,.58,.013,.72);mode(.019,1180,.25,.012);});
for(let n=0;n<3;n++) {
    fx(n?"step"+n:"step",.39,({impact,burst})=>{
        impact(.005,78+12*rand(),.69);burst(.008,134,860,2,.07);
        burst(.039,380,4400,.77,.076,.031);burst(.078,400,2200,.68,.046);
        for(let k=0;k<69;k++)burst(.004+rand()**1.5*.22,1300,6400,.09+rand()*.31,.0019);
    });
    fx(n?"metal"+n:"metal",.44,({impact,burst,mode})=>{
        const f=122+rand()*19;impact(.004,f,.85);impact(.072+rand()*.032,f,.41);
        burst(.034,810,2200,.82,.057);
        for(const [ratio,gain] of [[1.53,.29],[2.14,.28],[4.84,.13],[7.62,.052]])mode(.006,ratio*f,gain,.151/ratio**.36);
    });
}
fx("door",1.01,({add,impact,burst,mode})=>{
    impact(.005,227,.61);impact(.046,308,.46);burst(.073,160,1190,1,.28);
    let p=0;add(.081,.48,.42,t=>{
        p+=T*(362+sin(T*t*1.5)*138+19*sin(T*t*11.4)+noise()*36)/R;
        return fade(t,.083)*fade(.48-t,.14)*tanh(2.4*sin(p))*(.29+.12*sin(214*t));
    });
    impact(.591,76,1.55);mode(.599,121,.83,.089);impact(.627,289,.49);
});
fx("loot",.79,({chime,burst})=>{burst(.005,330,2850,.84,.042);chime(.009,74,.68);chime(.098,81,.57);});
fx("rare",1.71,({chime,ping,mode,burst})=>{
    burst(.002,1100,6400,1.22,.19,.075);mode(.004,146.8,1,.39,1);
    [50,57,62,65,69,76,81].forEach((n,j)=>chime(.01+j*.078,n,.97-j*.084));
    ping(.54,1174,.25,.38);ping(.69,1760,.11,.24);
});
fx("engine",2.3,({add,impact,burst})=>{
    const f=motor(0,true);
    add(.004,2.24,1,t=>f(t)*fade(t,.05)*fade(2.24-t,.68));
    impact(.003,381,.4);impact(.497,73,.56);burst(.428,325,1970,.59,.041);
});
fx("glass",.93,({ping,burst})=>{ping(.007,1270,.77,.22);ping(.052,1683,.37,.14);burst(0,2250,7800,.71,.011);});
fx("bubble",.51,({add,burst})=>{
    burst(.006,265,2800,.61,.082,.041);
    for(let i=0;i<7;i++){
        const f=260+rand()*730;
        add(i*.053+.003,.122,.52+rand()*.44,t=>sin(T*f*(t+.012*(exp(-t*48)-1)))*curve(t,.002,.025));
    }
});
fx("hammer",.74,({impact,ping,burst})=>{
    burst(0,290,3200,2,.026,.016);impact(.033,77,2.1);impact(.049,139,.98);
    burst(.035,400,8400,2.95,.021);ping(.036,785,.46,.101);
    for(let i=0;i<17;i++)ping(.064+rand()**1.5*.33,1570+rand()*1870,.11+rand()*.092,.034);
});
fx("fail",.61,({mode})=>{
    for(const n of [1,2.008,3.012]){mode(.007,211*n,.8/n,.075,-.077);mode(.157,144*n,1/n,.111,.16);}
});
fx("success",1.22,({chime,mode})=>{
    [62,69,74,78].forEach((n,j)=>chime(.013+.105*j,n,.8-.11*j));mode(.322,146.8,.54,.23);
});
fx("coin",.7,({ping,burst})=>{
    for(const [s,f,g] of [[.008,1692,.5],[.053,2510,.39],[.118,1680,.45],[.195,1950,.26]]){
        ping(s,f,g,.09);burst(s,1430,7200,g,.01);
    }
});
fx("repair",.89,({impact,mode,burst})=>{
    for(let i=0;i<9;i++){
        const s=.006+i*.026+i*i*.00065;
        mode(s,672+22*rand(),.5,.012,.09);burst(s,1150,6600,1.12,.011);
    }
    impact(.32,150);impact(.49,309,.75);mode(.49,714,.34,.087);
});
fx("thud",.57,({impact,mode})=>{impact(.005,87);mode(.005,59,.82,.107,.78);impact(.108,123,.25);});
fx("pack",.52,({impact,burst})=>{
    for(let i=0;i<36;i++)burst(.004+rand()*.22,1700,7600,.45,.002+rand()*.009);
    burst(.03,360,3100,1.32,.08,.041);impact(.217,150,.36);impact(.24,320,.31);
});
fx("beep",.16,({mode})=>{mode(.009,913,.63,.033);mode(.047,1369,.25,.026);});
for(let i=0;i<4;i++)fx("talk"+i,.072,({add,burst})=>{
    const f=[235,442,353,603][i],d=[.050,.042,.049,.048][i];
    add(.001,d,.72,t=>{
        const ph=T*f*(t+.001*(1-exp(-t*155)));
        const tone=[sin(ph)+.21*sin(ph*3),tanh(sin(ph)*1.83),sin(ph)+.28*sin(ph*2),sin(ph)+.19*sin(ph*3)][i];
        return tone*fade(t,.005)*fade(d-t,.012)*exp(-t*13);
    });
    if(i===3)burst(.002,1250,4400,.76,.019);
},.104);
