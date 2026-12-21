using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace DesertRun
{
    // One screen-space Canvas. The draw list reuses its RectTransforms between frames.
    public static class Ink
    {
        static readonly List<RawImage> images=new List<RawImage>();
        static readonly List<Text> labels=new List<Text>();
        static readonly Dictionary<string,Color32> colors=new Dictionary<string,Color32>();
        static RectTransform root;
        static Font font;
        static int pics,texts,order,choice,count,oldCount;
        static bool confirm,pressed,mouseMoved,taken;
        static Vector2 previous;
        public static Vector2 Mouse { get;private set; }
        public static Action<string> Sound;
        public static float Scale {get;private set;}
        public static int FocusIndex=>choice;
        public static void Init()
        {
            images.Clear();labels.Clear();
            var canvas=new GameObject("Interface",typeof(Canvas)).GetComponent<Canvas>();
            canvas.renderMode=RenderMode.ScreenSpaceOverlay;
            canvas.pixelPerfect=true;
            root=new GameObject("1280 x 720",typeof(RectTransform)).GetComponent<RectTransform>();
            root.SetParent(canvas.transform,false);
            root.sizeDelta=new Vector2(1280,720);
            font=Resources.Load<Font>("Fonts/PixelifySans");
            if(!font||!font.HasCharacter('Я')) font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        }
        public static void ResetFocus(){choice=0;oldCount=0;confirm=false;pressed=false;}
        public static void Begin(bool keys)
        {
            Scale=Mathf.Min(Screen.width/1280f,Screen.height/720f);
            root.localScale=Vector3.one*Scale;
            Vector3 p=Input.mousePosition;
            Mouse=new Vector2(640+(p.x-Screen.width*.5f)/Scale,360-(p.y-Screen.height*.5f)/Scale);
            mouseMoved=(Mouse-previous).sqrMagnitude>.5f;
            previous=Mouse;
            pics=texts=order=count=0;
            pressed=Input.GetMouseButtonDown(0);taken=false;
            confirm=keys&&(Input.GetKeyDown(KeyCode.Return)||Input.GetKeyDown(KeyCode.KeypadEnter)||Input.GetKeyDown(KeyCode.Space));
            if(keys&&oldCount>0)
            {
                int delta=Input.GetKeyDown(KeyCode.Tab)?(Input.GetKey(KeyCode.LeftShift)||Input.GetKey(KeyCode.RightShift)?-1:1):
                   Input.GetKeyDown(KeyCode.DownArrow)?1:Input.GetKeyDown(KeyCode.UpArrow)?-1:0;
                if(delta!=0){choice=(choice+delta+oldCount)%oldCount;Sound?.Invoke("click");}
            }
        }
        public static void End()
        {
            for(int i=pics;i<images.Count&&images[i].enabled;i++) images[i].enabled=false;
            for(int i=texts;i<labels.Count&&labels[i].enabled;i++) labels[i].enabled=false;
            oldCount=count;
            if(choice>=count)choice=0;
        }
        public static Color32 C(string hex)
        {
            if(colors.TryGetValue(hex,out var c))return c;
            if(!ColorUtility.TryParseHtmlString("#"+hex,out var parsed))parsed=Color.white;
            c=parsed;colors[hex]=c;return c;
        }
        static T Add<T>() where T:Graphic
        {
            var g=new GameObject(typeof(T).Name,typeof(RectTransform),typeof(CanvasRenderer),typeof(T)).GetComponent<T>();
            var rt=g.rectTransform;rt.SetParent(root,false);
            rt.anchorMin=rt.anchorMax=new Vector2(0,1);
            g.raycastTarget=false;g.maskableIfPossible();
            return g;
        }
        static void maskableIfPossible(this Graphic g){if(g is MaskableGraphic m)m.maskable=false;}
        static void Put(Graphic g,float x,float y,float w,float h,Vector2 pivot,Color32 col,float angle=0)
        {
            var r=g.rectTransform;
            if(r.GetSiblingIndex()!=order)r.SetSiblingIndex(order);
            order++;
            if(!g.enabled)g.enabled=true;
            if(r.pivot!=pivot)r.pivot=pivot;
            var size=new Vector2(w,h);if(r.sizeDelta!=size)r.sizeDelta=size;
            var pos=new Vector2(Mathf.Round(x),-Mathf.Round(y));
            if(r.anchoredPosition!=pos)r.anchoredPosition=pos;
            var rot=angle==0?Quaternion.identity:Quaternion.Euler(0,0,-angle);
            if(r.localRotation!=rot)r.localRotation=rot;
            if(g.color!=(Color)col)g.color=col;
        }
        static RawImage GraphicFor(Texture tex,Rect uv)
        {
            if(pics==images.Count)images.Add(Add<RawImage>());
            var g=images[pics++];g.texture=tex;
            if(g.uvRect!=uv)g.uvRect=uv;return g;
        }
        public static void Pic(Texture tex,float x,float y,float w,float h,string tint="FFFFFF")
            =>Crop(tex,x,y,w,h,0,0,1,1,tint);
        public static void Crop(Texture tex,float x,float y,float w,float h,float u,float v,float du,float dv,string tint="FFFFFF")
        {
            if(w<=0||h<=0)return;
            Put(GraphicFor(tex,new Rect(u,1-v-dv,du,dv)),x,y,w,h,Vector2.up,C(tint));
        }
        public static void Box(float x,float y,float w,float h,string hex)
            =>Pic(Texture2D.whiteTexture,x,y,w,h,hex);
        public static void Line(float x,float y,float x2,float y2,float thickness,string hex)
        {
            var delta=new Vector2(x2-x,y2-y);
            Put(GraphicFor(Texture2D.whiteTexture,new Rect(0,0,1,1)),x,y,delta.magnitude,thickness,
                new Vector2(0,.5f),C(hex),Mathf.Atan2(delta.y,delta.x)*Mathf.Rad2Deg);
        }
        public static void Text(string s,float x,float y,float size,string hex,TextAnchor align=TextAnchor.UpperLeft,bool bold=false)
        {
            if(texts==labels.Count)
            {
                var added=Add<UnityEngine.UI.Text>();
                added.font=font;added.horizontalOverflow=HorizontalWrapMode.Overflow;
                added.verticalOverflow=VerticalWrapMode.Overflow;added.supportRichText=false;
                labels.Add(added);
            }
            var t=labels[texts++];t.alignment=align;t.fontSize=(int)size;t.fontStyle=bold?FontStyle.Bold:FontStyle.Normal;
            if(t.text!=s)t.text=s;
            int a=(int)align;
            Put(t,x,y,1240,Mathf.Ceil(size*1.35f),new Vector2(a%3*.5f,1f-(a/3)*.5f),C(hex));
        }
        public static bool Hit(float x,float y,float w,float h)=>new Rect(x,y,w,h).Contains(Mouse);
        public static bool Select(float x,float y,float w,float h,out bool on)
        {
            int index=count++;
            bool hover=Hit(x,y,w,h);
            if(hover&&(mouseMoved||pressed))choice=index;
            on=index==choice;
            if(taken||!(hover&&pressed||confirm&&on))return false;
            taken=true;Sound?.Invoke("click");return true;
        }
        public static bool Button(string s,float x,float y,float w,float h,bool active=false)
        {
            bool yes=Select(x,y,w,h,out bool on);
            Box(x,y+3,w,h,"07171B");
            Box(x,y,w,h,on?"F8BB56":active?"365D4F":"203F3B");
            Box(x+2,y,w-4,2,on?"FFE395":"487061");
            Text(s,x+w/2,y+h/2-1,22,on?"132A27":"FAF0D2",TextAnchor.MiddleCenter);
            if(on)Box(x+8,y+h/2-3,6,6,"162D27");
            return yes;
        }
    }
}
