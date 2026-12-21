using System;
using System.Threading;
using System.Threading.Tasks;
using UnityEngine;
using Unity.Netcode;
using Unity.Netcode.Transports.UTP;
using Unity.Services.Core;
using Unity.Services.Authentication;
using Unity.Services.Multiplayer;

namespace DesertRun
{
    public sealed class Online
    {
        public NetworkManager Manager { get; private set; }
        public ISession Room { get;private set; }
        public bool Host=> Manager!=null&&Manager.IsHost;
        public bool Pair=> Host&&Manager.ConnectedClientsIds.Count>1;
        public bool Busy { get;private set; }
        public string Status { get;private set; }
        public string Code=>Room?.Code ?? "";
        CancellationTokenSource attempt;

        public async Task<bool> Open(string code,Journey initial,string profile)
        {
            if(Busy||Manager!=null)return false;
            Busy=true;attempt=new CancellationTokenSource(TimeSpan.FromSeconds(55));
            var token=attempt.Token;
            try
            {
                Status="Вход в Unity Services…";
                if(UnityServices.State!=ServicesInitializationState.Initialized)
                    await UnityServices.InitializeAsync(new InitializationOptions().SetProfile(profile));
                token.ThrowIfCancellationRequested();
                if(!AuthenticationService.Instance.IsSignedIn)
                    await AuthenticationService.Instance.SignInAnonymouslyAsync();
                token.ThrowIfCancellationRequested();
                var root=new GameObject("Convoy transport");
                var transport=root.AddComponent<UnityTransport>();
                Manager=root.AddComponent<NetworkManager>();
                Manager.NetworkConfig=new NetworkConfig {NetworkTransport=transport,EnableSceneManagement=false,
                    TickRate=20,ProtocolVersion=1,AutoSpawnPlayerPrefabClientSide=false};
                var prefab=Resources.Load<GameObject>("Convoy");
                Manager.AddNetworkPrefab(prefab);
                if(string.IsNullOrEmpty(code))
                {
                    Status="Создаём закрытую комнату…";
                    var options=new SessionOptions{MaxPlayers=2,IsPrivate=true,Name="Desert Run"}.WithRelayNetwork();
                    Room=await MultiplayerService.Instance.CreateSessionAsync(options,token);
                    var go=UnityEngine.Object.Instantiate(prefab);
                    go.GetComponent<NetworkObject>().Spawn();
                    go.GetComponent<Convoy>().Checkpoint.Value=initial;
                }
                else
                {
                    Status="Подключаемся к фургону…";
                    Room=await MultiplayerService.Instance.JoinSessionByCodeAsync(code.Trim().ToUpperInvariant(),new JoinSessionOptions(),token);
                    while(!Convoy.Current||Convoy.Current.Checkpoint.Value.day<1)await Task.Delay(50,token);
                }
                Status="";
                return true;
            }
            catch(Exception e)
            {
                Status=token.IsCancellationRequested?"Соединение прервано":string.IsNullOrEmpty(code)?"Не удалось открыть комнату. Проверьте сеть и доступ Unity.":"Нет связи. Проверьте код и свободное место.";
                Debug.LogWarning("Session: "+e.GetType().Name+" "+e.Message);
                await Leave();
                return false;
            }
            finally{Busy=false;attempt.Dispose();attempt=null;}
        }
        public void Cancel()=>attempt?.Cancel();
        public async Task Leave()
        {
            Busy=true;
            var old=Room;Room=null;
            try
            {
                if(old!=null)
                {
                    var exit=old.LeaveAsync();
                    if(await Task.WhenAny(exit,Task.Delay(5000))==exit)await exit;
                }
            }
            catch(Exception e){Debug.LogWarning("Session close: "+e.Message);}
            if(Manager)
            {
                if(Manager.IsListening) Manager.Shutdown();
                UnityEngine.Object.Destroy(Manager.gameObject);
                Manager=null;
            }
            Busy=false;
        }
    }
}
