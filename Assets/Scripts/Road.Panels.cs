using System;
using UnityEngine;
using static UnityEngine.TextAnchor;
using static DesertRun.Ink;

namespace DesertRun
{
    public sealed partial class Road
    {
        static readonly string[] Names={"Уолтер Уайт","Джесси Пинкман","Роза Моралес"};
        static readonly string[] IntroLines={
            "Скажите, что этот звук был в радио.",
            "Это ремень. Мотору нужен новый.\nПроверь ящик у дороги, Джесси.",
            "А чем мы заплатим за бензин?",
            "Роза возьмёт партию со стенда.\nЗелёный чемодан остался снаружи."};
        static readonly string[] RosaLines={
            "Третий раз за месяц. Я уже узнаю ваш фургон\nпо звуку, с которым он глохнет.",
            "У мотеля есть бочка с пчелой. Забирайте.\nЗа обмен партии я доплачу двадцать пять.",
            "Дальше только карьер. Если у вас качество\nот восьмидесяти пяти, я накину тридцатку."};
        static readonly int[] Speakers={1,0,1,0};
        int spoken;
        bool skipTyping;
        void Dialogue()
        {
            bool first=page==View.Intro;
            int character=first?Speakers[lineIndex]:2;
            string speech=first?IntroLines[lineIndex]:trip.deals>0?"Сдачи не будет. Зато есть вода и бензин.":RosaLines[trip.stop];
            int letters=skipTyping||stopMotion?speech.Length:Mathf.Min(speech.Length,(int)(age*34));
            if(letters>spoken&&letters<speech.Length)music.Talk(character);
            spoken=letters;
            Box(0,0,1280,56,"07191CF1");
            Text(first?"Нью-Мексико    /    Последняя передача":Route.Names[trip.stop],640,27,21,Cream,MiddleCenter);
            Box(0,489,1280,231,"08191AF9");
            Box(0,488,1280,3,"C99951");
            Face(character,42,509,192);
            Text(Names[character],270,514,26,Gold,UpperLeft,true);
            Text(speech.Substring(0,letters),270,564,23,Cream);
            if(Button(first?"Дальше":"К обмену",1007,636,232,52)||Down(KeyCode.E))
            {
                if(letters<speech.Length)skipTyping=true;
                else
                {
                    spoken=0;age=0;skipTyping=false;
                    if(!first)ScreenTo(View.Trade);
                    else if(++lineIndex>=IntroLines.Length)ScreenTo(View.Play);
                }
            }
        }
        void Inventory()
        {
            Panel("Общий рюкзак",914,568);
            int[] icons={0,1,2,6,10,4,5,8};
            int[] amount={trip.water,trip.food,trip.parts,trip.fuel,trip.kits,trip.batches,trip.bee,trip.cash};
            string[] names={"Вода","Еда","Запчасти","Бензин","Наборы","Партии","Бочка с пчелой","Деньги"};
            for(int i=0;i<8;i++)
            {
                float x=231+i%2*432,y=167+i/2*72;
                Item(icons[i],x,y,58);Text(names[i],x+74,y+27,21,Cream,MiddleLeft);
                Text(amount[i].ToString(),x+351,y+27,24,amount[i]>0?Mint:Steel,MiddleRight);
                Box(x,y+63,353,2,"2A4740");
            }
            Text("Жажда    "+(int)Me.thirst+" / 100",237,475,21,Gold,MiddleLeft);
            Text(trip.batches>0?"Среднее качество    "+trip.quality+" / 100":"Лучшее качество    "+trip.best+" / 100",663,475,21,Gold,MiddleLeft);
            if(Button("Выпить воду",233,540,236,54))Execute(ActionId.Water);
            if(Button("Перекусить",505,540,236,54))Execute(ActionId.Food);
            if(Button("Закрыть",778,540,261,54))Escape();
        }
        void Workshop()
        {
            Panel("Верстак",756,486);
            Item(7,316,230,82);
            Text(trip.damage>0?"Ремень порван":"Двигатель исправен",430,232,26,Cream);
            Text("Запчасти    "+trip.parts+"       Деньги    $"+trip.cash,430,273,21,Mint);
            Text("Лаборатория    "+trip.level+" / 3",640,350,23,Gold,MiddleCenter);
            Text("Модуль ускоряет работу и упрощает настройку.",640,390,20,Steel,MiddleCenter);
            if(trip.damage>0&&Button("Ремонт за 1 деталь",313,434,305,54))Execute(ActionId.Repair);
            if(trip.level<3&&Button("Модуль за $"+(40+trip.level*30),661,434,305,54))Execute(ActionId.Upgrade);
            if(Button("Отойти",482,512,316,50))Escape();
        }
        void Trade()
        {
            Panel("У Розы",940,564);
            Face(2,212,166,100);
            Text("Партии    "+trip.batches+"      Качество    "+trip.quality+" / 100",340,189,23,Cream);
            Text("В рюкзаке    $"+trip.cash,340,223,21,Mint);
            if(Button("Продать за $"+trip.Value(actor),223,285,367,55))Execute(ActionId.Sell);
            if(Button("Обменять"+(trip.BarterBonus>0?" с доплатой $25":""),631,285,422,55))Execute(ActionId.Barter);
            Text(trip.batches==0?"Требуется готовая партия":"Цена за одну партию",407,372,19,Steel,MiddleCenter);
            Text("3 бензина, 2 воды, 2 запчасти",840,372,19,Steel,MiddleCenter);
            Box(226,403,820,2,"466259");
            Text("Купить",222,419,23,Gold);
            if(Button("Вода  $5",223,466,191,51))Execute(ActionId.BuyWater);
            if(Button("Бензин  $12",436,466,191,51))Execute(ActionId.BuyFuel);
            if(Button("Набор  $25",649,466,191,51))Execute(ActionId.BuyKit);
            if(Button("Деталь  $15",862,466,191,51))Execute(ActionId.BuyParts);
            if(Button("Попрощаться",465,556,350,50))Escape();
        }
        void Map()
        {
            bool finale=Story&&trip.visit>=2;
            Panel(finale?"Последний поворот":"Маршрут",902,536);
            Text("Бензин    "+trip.fuel+" / 2      Мотор    "+(trip.damage==0?"исправен":"нужен ремонт")+"      Заказ    "+(trip.deals==0?"открыт":"выполнен"),640,194,20,Cream,MiddleCenter);
            if(finale)
            {
                Text("До развязки один бак. Куда теперь?",640,264,24,Gold,MiddleCenter);
                string[] choices={"В город. Сдать ключи и разойтись","На склад. Выкупить всё оборудование","Через высохшее русло. Уйти от погони"};
                for(int i=0;i<3;i++)if(Button(choices[i],289,307+i*65,702,52))Execute(ActionId.Drive,i);
            }
            else
            {
                for(int i=0;i<3;i++)
                {
                    int x=226+i*282;
                    int stop=i;
                    var art=places[stop];
                    Crop(art?art:places[0],x,236,260,134,.44f,0,.54f,.50f);
                    if(trip.stop==stop){Box(x,341,260,29,InkDark);Text("Вы здесь",x+130,355,17,Mint,MiddleCenter);}
                    if(trip.StoryTarget==-1||trip.StoryTarget==stop)
                    {
                        if(Button(Route.Names[stop],x,381,260,52))Execute(ActionId.Drive,stop);
                    }
                    else Text(Route.Names[stop],x+130,407,20,Steel,MiddleCenter);
                }
                Text(Story?"Поездка израсходует две канистры бензина.":"На каждой остановке появится новый заказ.",640,490,20,Steel,MiddleCenter);
            }
            if(Button("Вернуться",463,538,354,52))Escape();
        }
        void Ending()
        {
            string[] headline={"","Две связки ключей","Собственное дело","Сухое русло"};
            string[] epilogue={"","Роза забрала фургон. Джесси уехал на автобусе.\nУолтер ещё долго носил в кармане запасной ключ.",
                "В понедельник на складе загорелся свет.\nВо вторник Роза попросила свою долю.",
                "Воды в русле и правда не было.\nДо дна фургон добрался за три секунды."};
            int i=trip.ending;
            Box(0,0,1280,720,"051619B3");
            Text(headline[i],640,199,57,Gold,MiddleCenter,true);
            Text(epilogue[i],640,327,26,Cream,MiddleCenter);
            Text("Сделки    "+trip.sales+"       Касса    $"+trip.cash+"       Лучшее качество    "+trip.best+" / 100",640,456,21,Mint,MiddleCenter);
            if(Button("В главное меню",455,538,370,54))Leave();
        }
    }
}
