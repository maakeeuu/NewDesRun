using System;
using UnityEngine;
using Unity.Netcode;

namespace DesertRun
{
    [Serializable]
    public struct Traveler
    {
        public float x,y,thirst;
        public int cabin,face,walking,busy;
        public Vector2 Position => new Vector2(x,y);
        public void Place(bool home,float px,float py)
        {
            cabin=home?1:0; x=px;y=py;walking=face=0;
        }
    }

    [Serializable]
    public struct Journey : INetworkSerializeByMemcpy, IEquatable<Journey>
    {
        public Traveler walt,jesse;
        public int day,stop,seed,weather,cash,fuel,parts,water,food,kits,bee,quality,batches;
        public int damage,level,searched,sales,endless,ending,deals,best,price,visit;
        public float clock;
        public Traveler Who(int n)=> n==0?walt:jesse;
        public void Put(int n, Traveler p){ if(n==0)walt=p;else jesse=p; }
        public bool BothHome=>walt.cabin+jesse.cabin==2;
        public bool Equals(Journey o)=>walt.Equals(o.walt)&&jesse.Equals(o.jesse)&&day==o.day&&stop==o.stop&&seed==o.seed&&weather==o.weather&&cash==o.cash&&fuel==o.fuel&&parts==o.parts&&water==o.water&&food==o.food&&kits==o.kits&&bee==o.bee&&quality==o.quality&&batches==o.batches&&damage==o.damage&&level==o.level&&searched==o.searched&&sales==o.sales&&endless==o.endless&&ending==o.ending&&deals==o.deals&&best==o.best&&price==o.price&&visit==o.visit&&clock==o.clock;
        public static Journey New(bool endless)
        {
            var j=new Journey{day=1,clock=17.25f,water=3,food=2,fuel=1,damage=1,price=40,
                seed=UnityEngine.Random.Range(19,1000000), endless=endless?1:0};
            j.walt.Place(true,385,254);j.jesse.Place(true,452,251);
            return j;
        }
        public void Tick(float dt)
        {
            clock+=dt/90;
            if(clock>=24)
            {
                int days=Mathf.FloorToInt(clock/24);
                clock-=days*24;day+=days;
            }
        }
        public void Move(int id, Vector2 v, float dt)
        {
            var a=Who(id);
            if(a.busy==1||ending!=0||!float.IsFinite(v.sqrMagnitude))v=Vector2.zero;
            if(v.sqrMagnitude>.01f)
            {
                a.face=Mathf.Abs(v.x)>Mathf.Abs(v.y)?(v.x>0?2:3):(v.y>0?0:1);
                a.walking=v.magnitude>1.1f?2:1;
                float speed=(id==0?83:96)*(a.thirst>=100?.55f:1);
                v=Vector2.ClampMagnitude(v,1.52f)*speed*dt;
                a.x=Mathf.Clamp(a.x+v.x,25,615);
                a.y=Mathf.Clamp(a.y+v.y,a.cabin==1?214:207,a.cabin==1?297:318);
                a.thirst=Mathf.Min(100,a.thirst+v.magnitude*(a.cabin==1?.005f:weather==1?.027f:.014f));
            }
            else a.walking=0;
            Put(id,a);
        }
        public int StoryTarget=>endless==0&&visit<2 ? visit+1 : -1;
        public int BarterBonus=>endless==0&&visit==1 ? 25 : 0;
        public int SaleBonus=>endless==0&&visit==2&&quality>=85 ? 30 : 0;
        public int Value(int id)=>price+quality+(id==1?18:0)+bee*8+SaleBonus;
        public string Mission(int id)
        {
            if(ending>0)return "Конец рейса";
            var me=Who(id);
            var partner=Who(1-id);
            if(me.busy==1)return "Закончите работу с образцом";
            if(me.busy==2)return "Вернитесь за лотком в лабораторию фургона";
            if(me.thirst>=95)
            {
                if(water>0)return "Выпейте воды из рюкзака [I]";
                if(food>0)return "Перекусите из рюкзака [I]";
                if(Unsearched(ActionId.Crate))return "В ящике у дороги осталась вода";
                if(cash>=5)return "Купите воду у Розы за $5";
            }
            if(damage>0&&parts==0&&Unsearched(ActionId.Crate))return "Обыщите ящик у дороги";
            bool needBatch=deals==0&&batches==0;
            if(needBatch&&kits==0&&Unsearched(ActionId.Case))return "Найдите зелёный чемодан на стоянке";
            if(me.cabin==0&&fuel<2&&Unsearched(ActionId.Pump))return "Проверьте бензоколонку";
            if(deals==0&&batches>0)
            {
                if(BarterBonus>0)return "Роза доплатит $25 за обмен партии";
                if(SaleBonus>0)return "Продайте партию Розе с доплатой $30";
                return "Доставьте партию Розе у заправки";
            }
            if(damage>0&&parts>0)return "Почините двигатель у инструментов в фургоне";
            if(needBatch)
            {
                if(kits>0)
                {
                    if(endless==0&&visit==1&&bee==0)return "У заправки есть бочка с пчелой. Готовьте партию в фургоне";
                    if(endless==0&&visit==2)return "Соберите партию. За качество от 85 Роза доплатит $30";
                    return "Соберите партию в лаборатории фургона";
                }
                if(partner.busy!=0)return "Напарник готовит партию";
                return "Купите набор у Розы за $25";
            }
            if(damage>0)return "Купите запчасть у Розы за $15";
            if(fuel<2)return Unsearched(ActionId.Pump)?"Проверьте бензоколонку":"Купите бензин у Розы";
            if(me.cabin==0)return "Вернитесь в фургон";
            if(partner.busy!=0)return "Дождитесь напарника у руля";
            if(partner.cabin==0)return "Напарнику пора вернуться в фургон";
            if(StoryTarget==1)return "Садитесь за руль и выезжайте на трассу 66";
            if(StoryTarget==2)return "Езжайте к ущелью Сандия";
            return endless==0?"За рулём решите судьбу фургона":"Садитесь за руль и выберите маршрут";
        }
        bool Unsearched(ActionId item)=>(searched&Route.Mask(item))==0;
    }

    public enum ActionId { Door,Rest,Repair,Upgrade,Begin,Finish,Cancel,Cool,Resume,Water,Food,Crate,Case,Pump,Barrel,Sell,Barter,BuyWater,BuyFuel,BuyKit,BuyParts,Drive }
    public struct Spot
    {
        public int x,y,icon;
        public string label;
        public ActionId cmd;
        public Spot(int x,int y,string text,ActionId cmd,int icon=-1)
        { this.x=x;this.y=y;label=text;this.cmd=cmd;this.icon=icon; }
        public float Distance(Traveler a)=>Vector2.Distance(new Vector2(x,y),a.Position);
    }
    public static class Route
    {
        public static readonly Spot[] Cabin={
            new Spot(62,222,"Отдохнуть",ActionId.Rest),
            new Spot(151,221,"Инструменты",ActionId.Repair),
            new Spot(270,222,"Лаборатория",ActionId.Begin),
            new Spot(372,223,"Запасы",ActionId.Water),
            new Spot(465,225,"Выйти",ActionId.Door),
            new Spot(565,224,"За руль",ActionId.Drive)};
        public static readonly Spot[] Outside={
            new Spot(177,218,"В фургон",ActionId.Door),
            new Spot(78,286,"Обыскать ящик",ActionId.Crate,3),
            new Spot(333,280,"Взять чемодан",ActionId.Case,10),
            new Spot(410,219,"Проверить колонку",ActionId.Pump),
            new Spot(520,232,"Роза",ActionId.Sell),
            new Spot(587,299,"Бочка с пчелой",ActionId.Barrel,5)};
        public static int Mask(ActionId c)=>c==ActionId.Crate?1:c==ActionId.Case?2:c==ActionId.Pump?4:c==ActionId.Barrel?8:0;
        public static bool Visible(Journey j,Spot s)=> (j.searched&Mask(s.cmd))==0&&(s.cmd!=ActionId.Barrel || (j.bee==0&&j.visit>0&&j.visit%3==1));
        public static Spot? Nearest(Journey j,int id)
        {
            var a=j.Who(id);float min=52; Spot? result=null;
            foreach(var s in a.cabin==1?Cabin:Outside)
                if(Visible(j,s)&&s.Distance(a)<min){min=s.Distance(a);result=s;}
            return result;
        }
        public static readonly string[] Names={"Тохаджили","Трасса 66","Ущелье Сандия"};
        public static readonly string[] Forecast={"Штиль","Песчаная буря","Прохлада","Встречный ветер"};
        public static string Apply(ref Journey j,int id,ActionId c,int arg,out bool ok)
        {
            ok=false;
            if(id<0||id>1)return "Неизвестный игрок";
            if(j.ending!=0)return "Рейс окончен";
            var a=j.Who(id);
            var target=c;
            if(c==ActionId.Upgrade)target=ActionId.Repair;
            if(c>=ActionId.Sell&&c<=ActionId.BuyParts)target=ActionId.Sell;
            if(c==ActionId.Resume)target=ActionId.Begin;
            if(c!=ActionId.Food&&c!=ActionId.Water&&c!=ActionId.Finish&&c!=ActionId.Cancel&&c!=ActionId.Cool
                && Nearest(j,id)?.cmd!=target)return "Подойдите ближе";
            if(a.busy==1&&c!=ActionId.Cancel&&c!=ActionId.Finish&&c!=ActionId.Cool)return "Закончите работу с образцом";
            string msg="";
            switch(c)
            {
                case ActionId.Door:
                    if(a.cabin==1)a.Place(false,178,231);else a.Place(true,465,239);
                    break;
                case ActionId.Rest:
                    if(j.food==0)return (j.searched&Mask(ActionId.Crate))==0?"Проверьте ящик у дороги. Нужна еда.":"Для отдыха нужна еда";
                    j.food--;a.thirst=Mathf.Max(0,a.thirst-35);j.clock+=4;j.Tick(0);msg="Четыре часа сна. Снаружи тихо.";break;
                case ActionId.Repair:
                    if(j.damage==0)return "Мотор уже в порядке";
                    if(j.parts<1)return (j.searched&Mask(ActionId.Crate))==0?"Нужна запчасть из ящика у дороги":"Роза продаёт запчасти за $15";
                    j.damage--;j.parts--;msg="Двигатель снова заводится";break;
                case ActionId.Upgrade:
                    int cost=40+j.level*30;
                    if(j.level>=3)return "Установлен лучший модуль";
                    if(j.cash<cost)return "Не хватает денег";
                    j.cash-=cost;j.level++;msg="Модуль установлен. Приборы работают быстрее.";break;
                case ActionId.Begin:
                    if(a.busy!=0)return "Заберите лоток";
                    if(j.kits==0)return (j.searched&Mask(ActionId.Case))==0?"Нужен зелёный чемодан со стоянки":"Роза продаёт наборы за $25";
                    j.kits--;a.busy=1;break;
                case ActionId.Cool:
                    if(a.busy!=1)return "Нет образца";
                    a.busy=2;break;
                case ActionId.Resume:
                    if(a.busy!=2)return "Нет лотка";
                    a.busy=1;break;
                case ActionId.Cancel:
                    if(a.busy==0)return "Нет образца";
                    a.busy=0;j.kits++;msg="Набор вернули в рюкзак";break;
                case ActionId.Finish:
                    if(a.busy!=1)return "Нет образца";
                    arg=Mathf.Clamp(arg,0,j.bee>0?100:94);
                    a.busy=0;j.quality=(j.quality*j.batches+arg)/(j.batches+1);j.batches++;j.best=Mathf.Max(j.best,arg);
                    msg="Партия упакована. Качество "+arg+" из 100";break;
                case ActionId.Water:
                    if(j.water<=0)return "Вода кончилась";
                    if(a.thirst<1)return "Пока пить не хочется";
                    j.water--;a.thirst=Mathf.Max(0,a.thirst-65);msg="Жажда отступила";break;
                case ActionId.Food:
                    if(j.food<=0)return "Нет еды";
                    if(a.thirst<1)return "Оставим на потом";
                    a.thirst=Mathf.Max(0,a.thirst-15);j.food--;msg="Перекус на ходу";break;
                case ActionId.Crate:
                    j.parts++;j.water++;j.food++;j.cash+=id==1?20:10;
                    msg="Запчасть, вода, еда и "+(id==1?"$20":"$10");break;
                case ActionId.Case:
                    j.kits+=2;msg="Два комплекта для лаборатории";break;
                case ActionId.Pump:
                    j.fuel+=2;msg="Нашлось две канистры бензина";break;
                case ActionId.Barrel:
                    j.bee=1;msg="Чёрная бочка! Доступно легендарное качество.";break;
                case ActionId.Sell: case ActionId.Barter:
                    if(j.batches<=0)return "Сначала подготовьте партию";
                    int value=j.Value(id);
                    j.batches--;j.sales++;j.deals++;
                    if(c==ActionId.Sell){j.cash+=value;msg="Роза заплатила $"+value;}
                    else
                    {
                        j.fuel+=3;j.water+=2;j.parts+=2;j.cash+=j.BarterBonus;
                        msg="Бензин ×3, вода ×2, запчасти ×2"+(j.BarterBonus>0?", $"+j.BarterBonus:"");
                    }
                    if(j.batches==0)j.quality=0;break;
                case ActionId.BuyWater:case ActionId.BuyFuel:case ActionId.BuyKit:case ActionId.BuyParts:
                    int charge=c==ActionId.BuyWater?5:c==ActionId.BuyFuel?12:c==ActionId.BuyKit?25:15;
                    if(j.cash<charge)return "Не хватает денег";
                    j.cash-=charge;
                    if(c==ActionId.BuyWater)j.water++;
                    if(c==ActionId.BuyFuel)j.fuel++;
                    if(c==ActionId.BuyKit)j.kits++;
                    if(c==ActionId.BuyParts)j.parts++;
                    msg="Покупка в рюкзаке";break;
                case ActionId.Drive:
                    if(arg<0||arg>2)return "Выберите маршрут";
                    if(j.damage>0)return "Сначала почините двигатель";
                    if(j.fuel<2)return "Нужно две канистры бензина";
                    if(j.walt.busy+j.jesse.busy>0)return "Завершите работу в лаборатории";
                    if(!j.BothHome)return "Оба напарника должны быть в фургоне";
                    if(j.deals==0)return "Роза ждёт партию";
                    if(j.StoryTarget>=0&&arg!=j.StoryTarget)
                        return j.StoryTarget==1?"Сначала выезжайте на трассу 66":"Следующая остановка у ущелья Сандия";
                    bool final=j.endless==0&&j.visit>=2;
                    j.fuel-=2;j.visit++;j.deals=0;
                    if(final){j.ending=arg+1;break;}
                    j.stop=arg;j.clock+=arg==0?4:7;j.Tick(0);
                    var rng=new System.Random(j.seed+j.visit*47+arg);
                    j.weather=rng.Next(4);j.searched=0;j.price=rng.Next(30,75);
                    j.damage=(j.weather==3||rng.Next(3)==0)?1:0;
                    j.walt.thirst=Mathf.Min(100,j.walt.thirst+18);
                    j.jesse.thirst=Mathf.Min(100,j.jesse.thirst+18);
                    msg=j.damage==1?"На ухабе слетел ремень. Снова чинить.":"Поступил новый заказ. Оплата от $"+j.price;
                    ok=true;return msg;
                default:return "Действие недоступно";
            }
            j.Put(id,a);j.searched|=Mask(c);ok=true;return msg;
        }
    }
}
