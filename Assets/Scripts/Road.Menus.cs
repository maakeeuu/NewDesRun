using System;
using UnityEngine;
using static UnityEngine.TextAnchor;
using static DesertRun.Ink;

namespace DesertRun
{
    public sealed partial class Road
    {
        void Escape()
        {
            switch(page)
            {
                case View.Title:break;
                case View.Closing:case View.Drive:break;
                case View.Ending:Leave();break;
                case View.Join:ScreenTo(View.Online);break;
                case View.Connecting:net.Cancel();break;
                case View.Settings:case View.Help:ScreenTo(back);break;
                case View.Confirm:ScreenTo(View.Slots);break;
                case View.Slots:ScreenTo(loadingSlots?(startOnline?View.Online:View.Title):View.New);break;
                case View.New:ScreenTo(startOnline?View.Online:View.Title);break;
                case View.Online:ScreenTo(View.Title);break;
                case View.Dialogue:ScreenTo(View.Trade);break;
                default:ScreenTo(View.Play);break;
            }
        }
        void EditCode()
        {
            if(Down(KeyCode.Backspace)&&code.Length>0)code=code.Substring(0,code.Length-1);
            bool paste=(Input.GetKey(KeyCode.LeftControl)||Input.GetKey(KeyCode.RightControl))&&Down(KeyCode.V);
            string input=paste?GUIUtility.systemCopyBuffer:Input.inputString;
            if(paste)code="";
            if(string.IsNullOrEmpty(input))return;
            foreach(char c in input.ToUpperInvariant())
                if(code.Length<10&&(c>='A'&&c<='Z'||c>='0'&&c<='9'))code+=c;
        }
        void PaintMenu()
        {
            switch(page)
            {
                case View.Title:TitleScreen();break;
                case View.Play:Hud();break;
                case View.Lab:Table.Draw();break;
                case View.Dialogue:case View.Intro:Dialogue();break;
                case View.Drive:
                    Box(0,0,1280,56,"071618");Box(0,632,1280,88,"071618");
                    Text(trip.ending==0?"По пути в "+Route.Names[trip.stop]:"Последние мили",640,675,27,Cream,MiddleCenter);
                    break;
                case View.Ending:Ending();break;
                case View.Pack:Inventory();break;
                case View.Garage:Workshop();break;
                case View.Trade:Trade();break;
                case View.Map:Map();break;
                case View.New:
                    Panel(startOnline?"Создать комнату":"Новый рейс",650,426);
                    Text("Выберите режим",640,240,23,Steel,MiddleCenter);
                    if(Button("Сюжет    /    Три остановки",380,287,520,59)){sandbox=false;ChooseSlot(false);}
                    if(Button("Бесконечный путь",380,364,520,59)){sandbox=true;ChooseSlot(false);}
                    if(Button("Назад",380,473,520,50))Escape();
                    break;
                case View.Slots:Slots();break;
                case View.Confirm:
                    Panel("Начать заново?",660,340);
                    Text("Сохранение в слоте "+selectedSlot+" будет заменено.",640,320,23,Cream,MiddleCenter);
                    if(Button("Отмена",374,407,238,54))Escape();
                    if(Button("Заменить",668,407,238,54))Launch();
                    break;
                case View.Online:Lobby();break;
                case View.Join:
                    Panel("Войти по коду",684,418);
                    Text("Введите код комнаты на английской раскладке",640,255,21,Steel,MiddleCenter);
                    Box(393,299,494,74,"07191C");
                    Text(code+(code.Length<6?"_":""),640,333,36,Gold,MiddleCenter,true);
                    if(Button("Подключиться",393,403,287,54))
                    {
                        if(code.Length<4)Notify("Введите код, который видит ведущий");
                        else Connect(code);
                    }
                    if(Button("Назад",702,403,185,54))Escape();
                    Text("Ctrl + V   Вставить код",640,507,18,Steel,MiddleCenter);
                    break;
                case View.Connecting:case View.Closing:
                    Panel(page==View.Closing?"Закрываем сеанс":net.Status,712,280);
                    for(int i=0;i<5;i++)Box(580+26*i,349,18,9,(int)(age*5)%5==i?Gold:"486058");
                    if(page==View.Connecting&&Button("Отменить",480,408,320,48))net.Cancel();
                    break;
                case View.Pause:Pause();break;
                case View.Settings:Settings();break;
                case View.Help:Help();break;
            }
        }
        void TitleScreen()
        {
            Pic(logo,52,61,420,180);
            int i=0;
            if(Array.IndexOf(has,true)>=0&&Row("Продолжить",i++))ChooseSlot(true);
            if(Row("Новая игра",i++)){startOnline=false;ScreenTo(View.New);}
            if(Row("Сетевая игра",i++)){startOnline=true;ScreenTo(View.Online);}
            if(Row("Управление",i++)){back=View.Title;ScreenTo(View.Help);}
            if(Row("Настройки",i++)){back=View.Title;ScreenTo(View.Settings);}
            if(Row("Выйти",i))Application.Quit();
        }
        bool Row(string text,int n)
        {
            float y=286+55*n;
            var confirm=Select(61,y,348,49,out bool on);
            if(on)
            {
                for(int j=0;j<5;j++)Box(74+j*3,y+13+j*2,3,21-j*4,Gold);
            }
            Text(text,106,y+24,29,on?Gold:Cream,MiddleLeft,on);
            return confirm;
        }
        void Panel(string heading,int width=720,int height=500)
        {
            int x=640-width/2,y=360-height/2;
            Box(0,0,1280,720,"051619AC");
            Box(x-4,y+6,width+8,height,"081519");
            Box(x,y,width,height,"527365");
            Box(x+3,y+3,width-6,height-6,"102727");
            Box(x+3,y+3,width-6,66,"183633");
            Box(x+2,y+2,11,11,Gold);Box(x+width-13,y+2,11,11,Gold);
            Text(heading,640,y+35,30,Cream,MiddleCenter,true);
        }
        void Slots()
        {
            Panel(loadingSlots?"Выберите рейс":"Куда сохранить рейс?",772,490);
            for(int i=0;i<3;i++)
            {
                Journey saved=stored[i];
                string details=has[i]?(saved.endless==0?"Сюжет":"Свободный путь")+"  ·  "+Route.Names[saved.stop]+"  ·  День "+saved.day+"  ·  $"+saved.cash:"Пусто";
                if(Button((i+1)+"     "+details,303,223+i*78,674,62))Pick(i+1);
            }
            if(Button("Назад",463,498,354,51))Escape();
        }
        void Lobby()
        {
            Panel("Сетевая игра",722,502);
            Text("Уолтер создаёт комнату. Джесси входит по коду.",640,219,22,Steel,MiddleCenter);
            if(Button("Создать комнату",378,270,524,54)){startOnline=true;ScreenTo(View.New);}
            if(Array.IndexOf(has,true)>=0&&Button("Загрузить рейс для двоих",378,337,524,54))
            {startOnline=true;ChooseSlot(true);}
            if(Button("Войти по коду",378,404,524,54)){code="";ScreenTo(View.Join);}
            if(Button("Назад",378,508,524,51))Escape();
        }
        void Pause()
        {
            Panel(linked?"Сетевой рейс":"Пауза",718,558);
            Text(linked?"Код комнаты   "+net.Code+"    ·    Время идёт":Route.Names[trip.stop]+"    ·    Слот "+slot,
                640,190,22,Mint,MiddleCenter);
            if(Button("Продолжить",378,227,524,48))ScreenTo(View.Play);
            if(linked&&Button("Скопировать код",378,285,524,48))
            {GUIUtility.systemCopyBuffer=net.Code;Notify("Код комнаты скопирован");}
            if(!linked&&Button("Сохранить рейс",378,285,524,48))Save(true);
            if(Button("Настройки",378,343,524,48)){back=View.Pause;ScreenTo(View.Settings);}
            if(Button("Управление",378,401,524,48)){back=View.Pause;ScreenTo(View.Help);}
            if(Button(guest?"Отключиться":"Сохранить и выйти в меню",378,486,524,48))Leave();
            if(Button("Закрыть игру",378,544,524,48))Leave(true);
        }
        void VolumeBar(string label,ref float value,float y)
        {
            Text(label,345,y+24,23,Cream,MiddleLeft);
            if(Button("-",586,y,58,48))value=Mathf.Max(0,value-.1f);
            if(Button("+",893,y,58,48))value=Mathf.Min(1,value+.1f);
            if(Input.GetMouseButton(0)&&Ink.Hit(663,y,210,48))value=Mathf.Clamp01((Mouse.x-663)/210);
            for(int n=0;n<10;n++)Box(663+21*n,y+14,17,20,value*10>n+.4f?Gold:"415C53");
        }
        void Settings()
        {
            Panel("Настройки",754,514);
            var prior=volume+sfx;
            VolumeBar("Музыка",ref volume,210);
            VolumeBar("Звуки",ref sfx,277);
            if(prior!=volume+sfx)
            {
                music.Volume(volume,sfx);PlayerPrefs.SetFloat("music",volume);PlayerPrefs.SetFloat("effects",sfx);
            }
            if(Button("Эффекты движения    "+(stopMotion?"Выкл.":"Вкл."),345,353,606,50))
            {stopMotion=!stopMotion;PlayerPrefs.SetInt("reduced",stopMotion?1:0);}
            if(Button(Screen.fullScreen?"Перейти в окно":"На весь экран",345,416,606,50))
            {
                if(Screen.fullScreen)Screen.SetResolution(1280,720,FullScreenMode.Windowed);
                else Screen.SetResolution(Display.main.systemWidth,Display.main.systemHeight,FullScreenMode.FullScreenWindow);
            }
            if(Button("Готово",465,522,350,48)){PlayerPrefs.Save();Escape();}
        }
        void Help()
        {
            Panel("Управление",854,560);
            string[] keys={"WASD / стрелки","Shift","E / пробел","Левая кнопка мыши","Tab","I","Esc","F1"};
            string[] acts={"Ходить","Бежать","Использовать ближайший предмет","Подойти к предмету и использовать","Сменить героя в одиночной игре","Открыть рюкзак","Назад или пауза","Открыть эту подсказку"};
            for(int n=0;n<keys.Length;n++)
            {
                Text(keys[n],261,195+n*43,20,Gold,MiddleLeft);
                Text(acts[n],523,195+n*43,20,Cream,MiddleLeft);
            }
            if(Button("Назад",464,551,352,50))Escape();
        }
    }
}
