"""Build the 21-second pixel-art teaser with Python, PyAV 19 and Node.js."""
from pathlib import Path
from fractions import Fraction
from tempfile import TemporaryDirectory
import json, re, shutil, subprocess, sys
import av

SOURCE=Path(__file__).resolve().parent
ART=SOURCE.parents[1]/'Assets'/'Resources'/'Art'
FPS=12
SAMPLE_RATE=32000
RAW_BYTES=640*360*3
CUES=[["drive",3,.45,0,3,.12,.25],["outside",6,.34,0,3,.2,.3],
      ["door",8.92,.55],["cabin",9,.32,0,3,.2,.2],["glass",10.9,.33],
      ["coin",12.12,.42],["engine",14.75,.41],["outside",15,.25,0,3,.1,.4]]
DUCK=[[8.8,.65,.27],[12,.55,.2]]
MUSIC_OFFSET=0

def pixels(name,fmt="rgb24"):
    with av.open(str(ART/(name+".png"))) as src:
        f=next(src.decode(video=0)).reformat(format=fmt)
        plane=f.planes[0]
        stride=plane.line_size
        w=f.width*(4 if fmt=="rgba" else 3)
        data=bytes(plane)
        return b"".join(data[y*stride:y*stride+w] for y in range(f.height))

def layer(name,width):
    rgba=pixels(name,"rgba")
    rgb=pixels(name)
    def draw(dst,x,y,left=0,top=0,w=width,h=132):
        for row in range(h):
            start=((top+row)*width+left)*4
            alpha=rgba[start+3:start+w*4:4]
            for span in re.finditer(rb"[\x80-\xff]+",alpha):
                a=max(span.start(),-x)
                b=min(span.end(),640-x)
                if a>=b: continue
                pos=((y+row)*640+x+a)*3
                source=(start//4+a)*3
                length=(b-a)*3
                dst[pos:pos+length]=rgb[source:source+length]
    return draw

def titles(stem):
    with open(BASE/(stem+'.seq'),'rb') as src:
        for i in range(36):
            raw=src.read(RAW_BYTES)
            assert len(raw)==RAW_BYTES
            frame=av.VideoFrame(640,360,'rgb24')
            frame.planes[0].update(raw)
            yield frame
def play(seq):
    yield from titles("in")
    van,cast=layer("Bounder",306),layer("Actors",400)
    backgrounds=[pixels(n) for n in ("Title","Desert","Cabin","Route66","Sandia")]
    for shot,n in seq:
        canvas=bytearray(backgrounds[shot])
        def actor(who,x,y,direction,walk=False):
            frame=2+(n*3//4)%6 if walk else int(n==8+who*7)
            cast(canvas,x-20,y-62,40*frame,64*(4*who+direction),40,64)
        if shot==0:
            van(canvas,-292+26*n,156+(n%5==1))
        elif shot==2:
            actor(0,270,226,1)
            actor(1,438-n*3,263,3,True)
        else:
            van(canvas,30,80)
            actor(2,520,232,0)
            if shot==1:
                actor(0,186,223,0)
                actor(1,221+n*3,279,2,True)
            elif shot==3:
                actor(1,304,285,0)
                actor(0,379+3*n,232,2,True)
            else:
                actor(1,285,262,2)
                actor(0,348,260,3)
        frame=av.VideoFrame(640,360,"rgb24")
        frame.planes[0].update(canvas)
        yield frame
    yield from titles("out")

def publish(seq,output):
    if not (BASE/'in.seq').exists() or (BASE/'in.seq').stat().st_mtime < (BASE/'titles.cjs').stat().st_mtime:
        subprocess.run(['node',str(BASE/'titles.cjs')],check=True)
    total=72+len(seq)
    (BASE/'edit.json').write_text(json.dumps(dict(frames=total,cues=CUES,duck=DUCK,offset=MUSIC_OFFSET),indent=2),encoding='utf8')
    subprocess.run(['node',str(SOURCE/'mix.cjs'),str(BASE)],check=True)
    sound=(BASE/'mix.pcm').read_bytes()
    with av.open(str(output),'w',options={'movflags':'+faststart'}) as save:
        save.metadata['title']='Breaking Bad • Desert Run'
        save.metadata['comment']='Оригинальная музыка «Mile 89».'
        video=save.add_stream('libx264',rate=FPS,options={'crf':'14','preset':'medium','keyint':'24','threads':'4'})
        video.width=1280
        video.height=720
        video.pix_fmt='yuv420p'
        video.codec_context.color_range=1
        video.codec_context.colorspace=1
        video.codec_context.color_trc=1
        video.codec_context.color_primaries=1
        audio=save.add_stream('aac',rate=SAMPLE_RATE)
        audio.layout='stereo'
        audio.bit_rate=160000
        encoded_samples=0
        for i,frame in enumerate(play(seq)):
            encoded=frame.reformat(width=1280,height=720,format='yuv420p',interpolation='POINT',
                src_color_range='JPEG',dst_color_range='MPEG',dst_colorspace='ITU709',src_colorspace='ITU601')
            encoded.pts=i
            encoded.time_base=Fraction(1,FPS)
            for pkt in video.encode(encoded): save.mux(pkt)
            while encoded_samples < min(len(sound)//4,round((i+1)*SAMPLE_RATE/FPS)):
                block=sound[encoded_samples*4:encoded_samples*4+4096]
                src=av.AudioFrame(format='s16',layout='stereo',samples=len(block)//4)
                src.planes[0].update(block)
                src.pts=encoded_samples
                src.sample_rate=SAMPLE_RATE
                src.time_base=Fraction(1,SAMPLE_RATE)
                encoded_samples+=src.samples
                for pkt in audio.encode(src): save.mux(pkt)
        for pkt in video.encode(): save.mux(pkt)
        for pkt in audio.encode(): save.mux(pkt)
    verify(output,total)
def verify(out,expected):
    with av.open(str(out)) as f:
        v,a=f.streams.video[0],f.streams.audio[0]
        print('Video',v.name,v.width,v.height,'fps',v.average_rate,'frames',v.frames,'audio',a.name,a.layout,a.sample_rate)
        print('Video duration',float(v.duration*v.time_base),'audio duration',float(a.duration*a.time_base))
        assert v.frames==expected and v.average_rate==FPS
        assert abs(v.duration*v.time_base-a.duration*a.time_base)<.04
        nv=na=0
        for frame in f.decode():
            if isinstance(frame,av.VideoFrame): nv+=1
            else: na+=frame.samples
        assert nv==expected and abs(na/SAMPLE_RATE-expected/FPS)<.05
        print('Verified',nv,'frames and',na,'audio samples')

if __name__=='__main__':
    output=Path(sys.argv[1]) if len(sys.argv)>1 else SOURCE.parents[1]/'Media'/'DesertRun.mp4'
    output.parent.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as working:
        BASE=Path(working)
        shutil.copy(SOURCE.parent/'titles.cjs',BASE)
        publish([(shot,n) for shot in range(5) for n in range(36)],output)
