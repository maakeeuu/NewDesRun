using UnityEngine;
using static DesertRun.Ink;
using static UnityEngine.TextAnchor;

namespace DesertRun
{
    public sealed partial class Road
    {
        const string Gold="FFC262",Cream="FFF2D0",Mint="9DE5BC",InkDark="0B2022",Steel="BDD4C7";
        Texture2D title,cabin,bench,actors,items,portraits,logo;
        readonly Texture2D[] places=new Texture2D[3];
        Material stage;
        Camera lens;
        float lastWidth;
        readonly Vector2[] positions=new Vector2[2];
        readonly int[] lastRoom={-1,-1};
        static Texture2D Art(string name)=>Resources.Load<Texture2D>("Art/"+name);
        void SetupStage()
        {
            lens=Camera.main;
            stage=new Material(Resources.Load<Shader>("Highway"));
            stage.SetTexture("_Van",Art("Bounder"));
            GameObject.Find("Pixel stage").GetComponent<Renderer>().sharedMaterial=stage;
            title=Art("Title");cabin=Art("Cabin");bench=Art("Bench");
            places[0]=Art("Desert");places[1]=Art("Route66");places[2]=Art("Sandia");
            actors=Art("Actors");items=Art("Items");portraits=Art("Faces");logo=Art("Wordmark");
        }
        void Item(int n,float x,float y,float size=46)
        {
            Crop(items,x,y,size,size,n/12f,0,1f/12,1);
        }
        void Face(int n,float x,float y,float size=112)
        {
            Crop(portraits,x,y,size,size,n/3f,0,1f/3,1);
        }
        float Atmosphere=>stopMotion?0:animation;
        void PaintStage()
        {
            float ratio=Screen.width/(float)Screen.height;
            if(ratio!=lastWidth){lens.orthographicSize=Mathf.Max(180,320/ratio);lastWidth=ratio;}
            float t=Atmosphere;
            bool ride=page==View.Drive;
            int mode=InMenu?0:ride?4:page==View.Lab?3:Home?1:2;
            Texture tex=mode==0?title:mode==1?cabin:mode==3?bench:mode==4?title:places[trip.stop];
            stage.SetTexture("_MainTex",tex?tex:places[0]);
            float night=trip.clock<6?1:Mathf.Clamp01((trip.clock-18)/2)+Mathf.Clamp01((7-trip.clock)/1);
            if(trip.stop==1)night*=.42f;
            float wind=trip.weather==1?1:trip.weather==3?.28f:0;
            stage.SetVector("_Env",new Vector4(t,night,wind,mode));
            stage.SetVector("_Light",new Vector4(trip.level,trip.damage,stopMotion?0:1,trip.stop));
            float vx=mode==0?288:mode==4?Mathf.Lerp(-260,684,age/3.4f):30;
            float vy=mode==0?155:mode==4?156+Mathf.Round(Mathf.Sin(t*24)):80;
            stage.SetVector("_Ride",new Vector4(vx,vy,mode==1||mode==3?0:1,0));
            if(mode==3)return;
            if(mode==0||mode==4)
            {
                if(!stopMotion)Sky(vx,vy,mode==4);
                if(mode==0){Sprite(0,346,298,0,Idle(0));Sprite(1,386,302,3,Idle(1));}
            }
            if(mode==1)
            {
                for(int i=0;i<3;i++)
                {
                    Box(628+i*7,300,5,8,trip.level>i?Mint:"305B55");
                    if(i<trip.level)Box(623+i*7,296,14,15,"ADFFB416");
                }
                Box(296,357,7,5,trip.damage==0?Mint:Mathf.Sin(t*4)>0?"E85936":"95392D");
                for(int j=0;j<6;j++)
                {
                    float q=Mathf.Repeat(t*.57f+j*.333f,1);
                    Box(505+(j%3)*5+Mathf.Round(Mathf.Sin(t+j)*3),290-q*26,3,3,"C9FFF6AD");
                }
            }
            if(mode==2||mode==1)
            {
                Spot? closest=Route.Nearest(trip,actor);
                var list=Home?Route.Cabin:Route.Outside;
                foreach(var s in list)
                {
                    if(!Route.Visible(trip,s))continue;
                    if(s.icon>=0)
                    {
                        Shadow(s.x,s.y,27);
                        Item(s.icon,s.x*2-32,s.y*2-58,64);
                    }
                }
                if(mode==2)Sprite(2,520,232,0,Idle(2));
                int first=trip.walt.y<trip.jesse.y?0:1;
                TravelerSprite(first);TravelerSprite(1-first);
                if(page==View.Play)
                {
                    foreach(var s in list)
                    {
                        if(!Route.Visible(trip,s))continue;
                        bool active=closest?.cmd==s.cmd;
                        float x=s.x*2, y=s.y*2-(Home?174:s.icon>=0?82:s.cmd==ActionId.Door?162:143);
                        if(active)y-=6;
                        Marker(x,y,active,Mathf.Round(Mathf.Sin(t*3+s.x)*3));
                    }
                    if(destination.HasValue&&!planned.HasValue)
                    {
                        var p=destination.Value*2;
                        Box(p.x-9,p.y-2,18,4,Gold);Box(p.x-2,p.y-9,4,18,Gold);
                    }
                }
            }
            if(!stopMotion&&mode!=3)
            {
                int n=mode==1?15:mode==2&&trip.weather==1?98:34;
                for(int i=1;i<=n;i++)
                {
                    float x=Mathf.Repeat(i*131.45f-t*(mode==1?10:48+wind*246)*(1+i%4*.37f),1280);
                    float y=mode==1?160+Mathf.Repeat(i*71+t*7,401):
                       236+Mathf.Repeat(i*181.1f+Mathf.Sin(i+t)*7,464);
                    Box(x,y,1+(i%3)*2+(mode==2?wind*14:0),2,i%4==0?"FFE39D77":"FFDC9040");
                }
            }
        }
        void Sky(float x,float y,bool drive)
        {
            for(int i=0;i<20;i++)
            {
                float k=Mathf.Repeat(Atmosphere*.21f+i*.05f,1);
                float wx=(x+125)*2-80*k-140*k*k+Mathf.Sin(k*8+Atmosphere*.9f)*22*k;
                float wy=(y+7)*2-k*164;
                Box(wx,wy,5+Mathf.Round(k*23),7+Mathf.Round(k*11),k>.67?"A4EDC424":"A4EDC544");
                if(drive)Box(x*2-k*160,(y+111)*2-k*20,24,7,"FFCE7B70");
            }
            for(int j=0;j<4;j++)
            {
                float u=Mathf.Repeat(Atmosphere*13+j*26,700)+518;
                float v=172-j*12+Mathf.Sin(Atmosphere+j)*5;
                float rise=Mathf.Sin(Atmosphere*5+j)*4;
                Line(u-7,v-rise,u,v,2,"443134");Line(u,v,u+7,v-rise,2,"443134");
            }
        }
        void Marker(float x,float y,bool active,float bob)
        {
            y+=bob;
            string c=active?Gold:"FFF2C6";
            for(int k=0;k<4;k++)
            {
                float w=(4-k)*4;
                Box(x-w/2-2,y+k*2-2,w+4,6,"271E20CF");
            }
            for(int k=0;k<4;k++)Box(x-(4-k)*2,y+k*2,(4-k)*4,2,c);
        }
        int Idle(int i)=>Mathf.Repeat(Atmosphere+i*1.52f,3.8f)<.16f?1:0;
        void TravelerSprite(int id)
        {
            var a=trip.Who(id);
            if(a.cabin!=Me.cabin)return;
            float step=Time.unscaledDeltaTime*19;
            if(lastRoom[id]!=a.cabin||Vector2.Distance(positions[id],a.Position)>50||!linked||id==0&&!guest)
                positions[id]=a.Position;
            else positions[id]=Vector2.Lerp(positions[id],a.Position,step);
            lastRoom[id]=a.cabin;
            int frame=a.walking>0?2+(int)(animation*(a.walking>1?13:9))%6:Idle(id);
            if(a.busy==1)frame=8;
            if(id==actor&&touchClock>0)frame=touchClock>.18f?9:8;
            var point=positions[id];
            Sprite(id,point.x,point.y,a.face,frame);
            if(id==actor&&page==View.Play)
            {
                float x=2*Mathf.Round(point.x),y=2*Mathf.Round(point.y);
                Box(x-15,y+4,30,4,"2C211F");Box(x-12,y+4,24,2,Gold);
            }
        }
        static void Shadow(float x,float y,float width)
        {
            Box(x*2-width,y*2-4,width*2,8,"1E191F62");
            Box(x*2-width+6,y*2-6,width*2-12,10,"1E191F60");
        }
        void Sprite(int id,float x,float y,int facing,int frame)
        {
            x=Mathf.Round(x);y=Mathf.Round(y);
            Shadow(x,y,24);
            Crop(actors,x*2-40,y*2-124,80,128,frame*.1f,(id*4+facing)/12f,.1f,1/12f);
        }
        static string Clock(float hour)=>Mathf.FloorToInt(hour).ToString("00")+":"+Mathf.FloorToInt((hour%1)*60).ToString("00");
        void Hud()
        {
            Box(0,0,1280,83,"091B1EF7");
            Face(actor,18,6,76);
            Text(actor==0?"Уолтер":"Джесси",110,9,24,Cream,UpperLeft,true);
            Text("Жажда",110,46,16,Steel);
            Box(177,54,94,8,"44544A");Box(177,54,94*Me.thirst/100,8,Me.thirst>75?"FF7C53":Mint);
            Text((Home?"Фургон":"Стоянка")+"   /   "+Route.Names[trip.stop],315,9,23,Gold);
            string hint=trip.Mission(actor);
            if(guest&&trip.BothHome&&trip.deals>0&&trip.damage==0&&trip.fuel>=2)hint="Маршрут выбирает Уолтер";
            Text(hint,315,43,19,Cream);
            Item(6,891,12,48);Text(trip.fuel.ToString(),942,37,24,Cream,MiddleLeft);
            Text("$"+trip.cash,1004,37,24,Mint,MiddleLeft);
            Text(Clock(trip.clock),1252,9,24,Cream,UpperRight);
            Text("День "+trip.day,1252,43,18,Steel,UpperRight);
            Box(0,650,1280,70,"0A1D20F3");
            Text("WASD  Ходьба     Shift  Бег",24,685,18,Cream,MiddleLeft);
            Text((linked?"":"Tab  Смена героя     ")+"I  Рюкзак     Esc  Меню",1254,685,18,Cream,MiddleRight);
            var active=Route.Nearest(trip,actor);
            if(active.HasValue)
            {
                string a=active.Value.label;
                if(active.Value.cmd==ActionId.Begin&&Me.busy==2)a="Забрать лоток";
                Box(444,663,352,44,"F8BC5B");Box(452,669,34,32,InkDark);
                Text("E",469,684,22,Gold,MiddleCenter,true);Text(a,638,684,21,InkDark,MiddleCenter,true);
                if(!waiting&&Ink.Hit(444,663,352,44)&&Input.GetMouseButtonDown(0))Interact();
            }
            else Text(Home?"Подойдите к прибору":"Подойдите к отметке",640,684,19,Gold,MiddleCenter);
            if(linked)
            {
                Box(17,97,253,38,"0B2022EF");
                Text(guest?"В сети  ·  Джесси":(net.Pair?"Вдвоём":"Код")+"   "+net.Code,30,115,19,Mint,MiddleLeft);
            }
            if(Me.busy==2)
            {
                Box(1006,98,253,38,InkDark);
                Text(Table.Cold>=1?"Лоток готов":"Холодильник   "+(int)(100*Table.Cold)+"%",1132,117,18,Mint,MiddleCenter);
            }
        }
    }
}
