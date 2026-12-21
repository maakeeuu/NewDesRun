using System;
using UnityEngine;
using static DesertRun.Ink;

namespace DesertRun
{
    public sealed partial class Road:MonoBehaviour
    {
        enum View {Title,New,Slots,Confirm,Online,Join,Connecting,Play,Intro,Dialogue,Pack,Garage,Trade,Map,Lab,Drive,Ending,Pause,Settings,Help,Closing}
        View page,back;
        Journey trip;
        readonly Online net=new Online();
        readonly Lab[] tables={new Lab(),new Lab()};
        readonly Journey[] stored=new Journey[3];
        readonly int[] savedActor=new int[3];
        readonly bool[] has=new bool[3];
        int actor,slot=1,selectedSlot,lineIndex,lastVisit;
        float age,animation,saveClock,sendClock,stepClock,toastClock,touchClock;
        bool playing,linked,guest,wasPaired,loadingSlots,startOnline,sandbox,waiting,stopMotion;
        string toast="",code="",lastSound="";
        Vector2? destination;
        Vector2 motion;
        ActionId? planned;
        DesertAudio music;
        float volume,sfx;
        Traveler Me=>trip.Who(actor);
        Lab Table=>tables[actor];
        bool Home=>Me.cabin!=0;
        bool Story=>trip.endless==0;
        bool InMenu=>!playing||page==View.Ending;
        public static Road Instance {get;private set;}

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if(GameObject.Find("Pixel stage")&&!Instance)new GameObject("Desert Run").AddComponent<Road>();
        }
        void Awake()
        {
            Instance=this;
            Application.runInBackground=true;
            Application.targetFrameRate=60;
            QualitySettings.vSyncCount=0;
            Init();
            music=gameObject.AddComponent<DesertAudio>();
            volume=PlayerPrefs.GetFloat("music",.72f);sfx=PlayerPrefs.GetFloat("effects",.85f);
            stopMotion=PlayerPrefs.GetInt("reduced",0)==1;
            music.Volume(volume,sfx);Sound=music.Play;
            Convoy.Requested+=Remote;
            Convoy.Reply+=Resolved;
            SetupStage();
            RefreshSlots();
            ScreenTo(View.Title);
        }
        void OnDestroy()
        {
            Convoy.Requested-=Remote;
            Convoy.Reply-=Resolved;
            foreach(var t in tables)t.Release();
            if(Instance==this)Instance=null;
        }
        void OnApplicationQuit(){Save();}
        void RefreshSlots()
        {
            for(int i=0;i<3;i++)has[i]=TripStore.Load(i+1,out stored[i],out savedActor[i]);
        }
        void Save(bool show=false)
        {
            if(!playing||guest||slot<1||trip.ending!=0)return;
            bool ok=TripStore.Save(slot,trip,actor);
            if(!ok||show)Notify(ok?"Рейс сохранён в слоте "+slot:"Не удалось сохранить рейс");
            saveClock=0;
        }
        void Notify(string msg)
        {
            if(string.IsNullOrEmpty(msg))return;
            toast=msg;toastClock=3.1f;
        }
        void ScreenTo(View next)
        {
            page=next;age=0;ResetFocus();
            motion=Vector2.zero;destination=null;planned=null;
            if(next==View.Title){RefreshSlots();startOnline=false;loadingSlots=false;guest=linked=false;}
            if(next==View.Play)stepClock=0;
            if(next==View.Dialogue||next==View.Intro){lineIndex=0;spoken=0;skipTyping=false;}
            ChangeAudio();
        }
        void ChangeAudio()
        {
            string key=InMenu?"menu":page==View.Drive?"drive":page==View.Lab?"lab":Home?"cabin":"outside";
            if(key!=lastSound){music.Scene(key);lastSound=key;}
        }
        void ChooseSlot(bool load)
        {
            RefreshSlots();loadingSlots=load;ScreenTo(View.Slots);
        }
        void Pick(int n)
        {
            if(loadingSlots&&!has[n-1]){Notify("Здесь ещё нет сохранения");return;}
            selectedSlot=n;
            if(!loadingSlots&&has[n-1]){ScreenTo(View.Confirm);return;}
            Launch();
        }
        void Launch()
        {
            slot=selectedSlot;
            trip=loadingSlots?stored[slot-1]:Journey.New(sandbox);
            actor=loadingSlots?savedActor[slot-1]:0;
            if(startOnline){actor=0;trip.jesse.Place(true,452,251);Connect("");}
            else StartTrip(!loadingSlots);
        }
        void StartTrip(bool intro)
        {
            playing=true;lastVisit=trip.visit;waiting=false;wasPaired=linked&&net.Pair;
            toastClock=saveClock=sendClock=touchClock=0;
            ScreenTo(trip.ending>0?View.Ending:intro?View.Intro:View.Play);
            if(!loadingSlots)Save();
        }
        async void Connect(string token)
        {
            if(net.Busy)return;
            guest=!string.IsNullOrWhiteSpace(token);
            ScreenTo(View.Connecting);
            bool ok=await net.Open(token,trip,guest?"desert_guest":"desert_host");
            if(!this)return;
            if(!ok)
            {
                guest=linked=false;ScreenTo(View.Online);Notify(net.Status);return;
            }
            linked=true;
            if(guest){actor=1;slot=0;trip=Convoy.Current.Checkpoint.Value;}
            StartTrip(!guest&&!loadingSlots);
            if(guest)Notify("Вы играете за Джесси");
        }
        async void Leave(bool quit=false,string reason=null)
        {
            if(page==View.Closing)return;
            Save();playing=false;waiting=false;
            ScreenTo(View.Closing);
            if(linked||net.Manager)await net.Leave();
            if(!this)return;
            ScreenTo(View.Title);Notify(reason);
            if(quit)Application.Quit();
        }
        void Remote(ulong uid,ActionId c,int arg)
        {
            if(!playing||!linked||guest||!net.Pair||!Convoy.Current||!net.Manager.ConnectedClients.ContainsKey(uid))return;
            if(c==ActionId.Drive){Convoy.Current.AnswerRpc(c,false,"Маршрут выбирает водитель");return;}
            string msg=Route.Apply(ref trip,1,c,arg,out bool ok);
            Convoy.Current.Checkpoint.Value=trip;
            Convoy.Current.AnswerRpc(c,ok,msg);
            if(ok)
            {
                if(c==ActionId.Finish||c==ActionId.Sell||c==ActionId.Barter||Route.Mask(c)>0)
                    Notify("Джесси · "+msg);
                Save();
            }
        }
        void Execute(ActionId command,int arg=0)
        {
            if(waiting)return;
            if(guest)
            {
                if(!Convoy.Current)return;
                waiting=true;Convoy.Current.AskRpc(command,arg);return;
            }
            string message=Route.Apply(ref trip,actor,command,arg,out bool ok);
            if(ok&&linked&&Convoy.Current)Convoy.Current.Checkpoint.Value=trip;
            Resolved(command,ok,message);
            if(ok)Save();
        }
        void Resolved(ActionId cmd,bool success,string message)
        {
            waiting=false;
            if(!success){music.Play("fail");Notify(message);return;}
            switch(cmd)
            {
                case ActionId.Door: music.Play("door");ScreenTo(View.Play);break;
                case ActionId.Begin:
                    Table.Start(actor,trip.level,trip.bee!=0,music.Play,q=>Execute(ActionId.Finish,q),
                        ()=>Execute(Table.CanLeave?ActionId.Cool:ActionId.Cancel));
                    ScreenTo(View.Lab);break;
                case ActionId.Resume:Table.Resume();ScreenTo(View.Lab);break;
                case ActionId.Cool:case ActionId.Cancel:case ActionId.Finish:
                    ScreenTo(View.Play);music.Play(cmd==ActionId.Finish?"success":"click");break;
                case ActionId.Drive: Depart();break;
                case ActionId.Rest:music.Play("door");break;
                case ActionId.Repair:case ActionId.Upgrade:
                    music.Play("repair");ScreenTo(View.Play);touchClock=.52f;break;
                case ActionId.Food:case ActionId.Water:music.Play("bubble");break;
                case ActionId.Barrel:music.Play("rare");touchClock=.48f;break;
                default:
                    if(cmd>=ActionId.Sell&&cmd<=ActionId.BuyParts)music.Play("coin");
                    else {music.Play("loot");touchClock=.4f;}
                    break;
            }
            Notify(message);
        }
        void Depart()
        {
            lastVisit=trip.visit;music.Play("engine");ScreenTo(View.Drive);
        }
        void Interact()
        {
            var near=Route.Nearest(trip,actor);
            if(!near.HasValue){Notify("Подойдите к отметке или щёлкните по ней");return;}
            switch(near.Value.cmd)
            {
                case ActionId.Repair:ScreenTo(View.Garage);break;
                case ActionId.Water:ScreenTo(View.Pack);break;
                case ActionId.Sell:ScreenTo(View.Dialogue);break;
                case ActionId.Drive:
                    if(guest)Notify("Маршрут выбирает Уолтер");
                    else ScreenTo(View.Map);
                    break;
                case ActionId.Begin:Execute(Me.busy==2?ActionId.Resume:ActionId.Begin);break;
                default:Execute(near.Value.cmd);break;
            }
        }
        static bool Down(KeyCode k)=>Input.GetKeyDown(k);
        void Walk()
        {
            if(Down(KeyCode.Escape)){ScreenTo(View.Pause);return;}
            if(Down(KeyCode.I)){ScreenTo(View.Pack);return;}
            if(Down(KeyCode.F1)){back=View.Play;ScreenTo(View.Help);return;}
            if(Down(KeyCode.Tab)&&!linked)
            {
                actor=1-actor;motion=Vector2.zero;destination=null;planned=null;
                music.Play("click");Notify(actor==0?"Уолтер · точная настройка приборов":"Джесси · быстрее ходит и выгоднее торгуется");
            }
            if(Down(KeyCode.E)||Down(KeyCode.Return)||Down(KeyCode.Space))
            {
                destination=null;planned=null;motion=Vector2.zero;Interact();return;
            }
            float x=(Input.GetKey(KeyCode.D)||Input.GetKey(KeyCode.RightArrow)?1:0)-
                (Input.GetKey(KeyCode.A)||Input.GetKey(KeyCode.LeftArrow)?1:0);
            float y=(Input.GetKey(KeyCode.S)||Input.GetKey(KeyCode.DownArrow)?1:0)-
                (Input.GetKey(KeyCode.W)||Input.GetKey(KeyCode.UpArrow)?1:0);
            Vector2 v=new Vector2(x,y);
            if(v.sqrMagnitude>0){destination=null;planned=null;}
            if(Input.GetMouseButtonDown(0)&&Mouse.y>103&&Mouse.y<644&&Mouse.x>=0&&Mouse.x<1280)
            {
                Vector2 cursor=Mouse/2;
                destination=new Vector2(Mathf.Clamp(cursor.x,25,615),Mathf.Clamp(cursor.y,Home?214:207,Home?297:318));planned=null;
                float closest=1000;
                foreach(var s in Home?Route.Cabin:Route.Outside)
                {
                    if(!Route.Visible(trip,s))continue;
                    float dx=Mathf.Abs(cursor.x-s.x);
                    bool inside=dx<(Home?43:s.icon>=0?27:33)&&cursor.y>=s.y-(Home?137:s.cmd==ActionId.Door?115:74)&&cursor.y<s.y+13;
                    if(inside&&dx<closest){closest=dx;destination=new Vector2(s.x,s.y+8);planned=s.cmd;}
                }
            }
            if(destination.HasValue)
            {
                var delta=destination.Value-Me.Position;
                if((planned.HasValue&&delta.magnitude<29&&Route.Nearest(trip,actor)?.cmd==planned)||delta.magnitude<(guest?11:4))
                {
                    destination=null;motion=Vector2.zero;
                    if(planned.HasValue&&Route.Nearest(trip,actor)?.cmd==planned)Interact();
                    planned=null;return;
                }
                v=delta;
            }
            motion=v.normalized*(Input.GetKey(KeyCode.LeftShift)||Input.GetKey(KeyCode.RightShift)?1.5f:1f);
        }
        void UpdateWorld(float dt)
        {
            if(linked&&(!Convoy.Current||!net.Manager||!net.Manager.IsListening))
            {Leave(false,"Связь прервалась. Можно войти снова по коду.");return;}
            if(guest)
            {
                trip=Convoy.Current.Checkpoint.Value;
                if(trip.visit!=lastVisit)Depart();
                sendClock+=dt;
                if(sendClock>=.05f){sendClock=0;Convoy.Current.WalkRpc(motion);}
            }
            else
            {
                if(linked&&net.Pair!=wasPaired)
                {
                    wasPaired=net.Pair;
                    if(!wasPaired)
                    {
                        if(trip.jesse.busy!=0){trip.kits++;trip.jesse.busy=0;}
                        trip.jesse.Place(true,452,251);
                    }
                    Notify(wasPaired?"Джесси на связи":"Джесси отключился. Можно ехать дальше.");
                    music.Play("beep");
                }
                if(page!=View.Pause&&page!=View.Settings&&page!=View.Help||linked)trip.Tick(dt);
                trip.Move(actor,motion,dt);
                trip.Move(1-actor,linked&&net.Pair?Convoy.Current.Movement:Vector2.zero,dt);
                if(linked)Convoy.Current.Checkpoint.Value=trip;
                saveClock+=dt;if(saveClock>=45)Save();
            }
            if(page==View.Play&&Me.walking!=0)
            {
                stepClock-=dt;
                if(stepClock<=0){stepClock=Me.walking>1?.21f:.31f;music.Play(Home?"metal":"step");}
            }
        }
        void Update()
        {
            float dt=Mathf.Min(.08f,Time.unscaledDeltaTime);
            age+=dt;animation+=dt;toastClock-=dt;touchClock-=dt;
            Begin(page!=View.Lab&&page!=View.Play);
            motion=Vector2.zero;
            if(age>dt&&!waiting)
            {
                if(page==View.Play)Walk();
                else if(page==View.Lab)Table.Tick(dt);
                else if(page==View.Drive&&age>3.4f)ScreenTo(trip.ending!=0?View.Ending:View.Play);
                else if(page==View.Join)EditCode();
                if(Down(KeyCode.Escape)&&page!=View.Lab&&page!=View.Play&&age>0)Escape();
                if(page==View.Pack&&Down(KeyCode.I)&&age>0)ScreenTo(View.Play);
            }
            if(playing&&page!=View.Ending)UpdateWorld(dt);
        }
        void LateUpdate()
        {
            ChangeAudio();
            PaintStage();
            PaintMenu();
            if(toastClock>0&&page!=View.Lab&&page!=View.Drive)
            {
                float width=Mathf.Clamp(toast.Length*12+46,220,1220);
                float y=page==View.Play?104:646;
                Box(640-width/2,y,width,42,"0A1D20FA");Text(toast,640,y+20,20,"FFDC92",TextAnchor.MiddleCenter);
            }
            End();
        }
    }
}
