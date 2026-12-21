// Teaser mix. "Mile 89" and foley composed for Desert Run. No library samples.
const fs=require("node:fs"),path=require("node:path");
const args=JSON.parse(fs.readFileSync(path.join(process.argv[2],'edit.json'),'utf8'));
const src=path.resolve(__dirname,'../../Assets/Resources/Sound');
const RATE=32000,samples=x=>Math.round(x*RATE);
const {abs,sqrt,sin,max,min,PI,tanh}=Math;
const length=samples(args.frames/12);
const L=new Float32Array(length),R=L.slice(),musicCurve=L.slice().fill(1);
const S=new Map();
function read(name) {
    if(!S.has(name)) {
        const file=fs.readFileSync(path.join(src,name+'.wav'));
        if(file.readUInt16LE(34)!==16||file.readUInt32LE(24)!==RATE||file.toString('ascii',36,40)!=='data')throw Error('Expect 16-bit PCM 32kHz WAV');
        let channels=file.readUInt16LE(22);
        S.set(name,{frames:(file.length-44)/2/channels,channels,file});
    }
    return S.get(name);
}
const smooth=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
function add(name,start,vol,pan=0,duration=0,inSec=.002,outSec=.009,seek=0) {
    let {frames,channels,file}=read(name);
    let offset=samples(start);
    let n=duration?samples(duration):frames;
    let left=sqrt(1-pan)*vol,right=sqrt(1+pan)*vol;
    let attack=max(1,samples(inSec)),release=max(1,samples(outSec));
    for(let i=0;i<n;i++) {
        let j=i+offset;if(j<0||j>=length)continue;
        let f=(samples(seek)+i)%frames;
        let at=44+f*2*channels;
        let g=smooth(i/attack)*smooth((n-1-i)/release)*(name==='mile89'?musicCurve[j]:1)/32768;
        L[j]+=left*g*file.readInt16LE(at);
        R[j]+=right*g*file.readInt16LE(at+2*(channels-1));
    }
}
function duck(start,duration,amount,fade=.14) {
    for(let i=max(0,samples(start-fade));i<min(length,samples(start+duration+fade));i++) {
        musicCurve[i]*=1-amount*smooth((i/RATE-start+fade)/fade)*smooth((start+duration+fade-i/RATE)/fade);
    }
}
let finale=args.frames/12-3;
for(let event of args.duck||[])duck(...event);
duck(0,.60,.37);
duck(finale-.28,.60,.28);
add('mile89',0,.82,0,finale,.03,.24,args.offset||0);
// Resolve on the instrumental's open D phrase from the first bar.
add('mile89',finale,.83,0,3,.015,1.31,0);
add('outside',0,.41,0,3.35,.17,.59,2);
add('click',.08,.32);
add('beep',.17,.23);
add('engine',.66,.47);
for(let event of args.cues||[])add(...event);
add('outside',finale-.42,.27,0,3.42,.51,1.09,4);
add('thud',finale+.076,.66);
add('click',finale+.166,.41,.13);
add('metal',finale+.332,.48,-.14);
add('glass',finale+.336,.16,.18);
let mix=Buffer.alloc(length*4);
let peak=0,rms=0;
for(let i=0;i<length;i++){
    let g=smooth(i/samples(.016))*smooth((length-1-i)/samples(.17));
    for(let k=0;k<2;k++){
        let input=(k?R[i]:L[i])*g;
        let v=tanh(input*1.27)*.883;
        peak=max(peak,abs(v));
        rms+=v*v;
        mix.writeInt16LE(Math.round(32767*v),4*i+2*k);
    }
}
fs.writeFileSync(path.join(process.argv[2],'mix.pcm'),mix);
console.log('32 kHz stereo soundtrack',length/RATE,'s, RMS', (10*Math.log10(rms/(2*length))).toFixed(2), 'dBFS, peak', (20*Math.log10(peak)).toFixed(2),'dBFS');

