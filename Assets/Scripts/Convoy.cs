using System;
using Unity.Netcode;
using UnityEngine;

namespace DesertRun
{
    // One instance per trip. Only the server writes the complete checkpoint.
    public sealed class Convoy : NetworkBehaviour
    {
        public readonly NetworkVariable<Journey> Checkpoint=new NetworkVariable<Journey>();
        public static Convoy Current { get; private set; }
        public static event Action<ActionId,bool,string> Reply;
        public static event Action<ulong,ActionId,int> Requested;
        public Vector2 Direction {get; private set;}
        float lastDrive;
        public override void OnNetworkSpawn(){Current=this;}
        public override void OnNetworkDespawn(){if(Current==this)Current=null;}
        [Rpc(SendTo.Server,InvokePermission=RpcInvokePermission.Everyone,Delivery=RpcDelivery.Unreliable)]
        public void WalkRpc(Vector2 motion,RpcParams context=default)
        {
            if(context.Receive.SenderClientId==0||!(motion.sqrMagnitude<=2.4f))return;
            Direction=motion;
            lastDrive=Time.unscaledTime;
        }
        public Vector2 Movement=>Time.unscaledTime-lastDrive>.35f?Vector2.zero:Direction;
        [Rpc(SendTo.Server,InvokePermission=RpcInvokePermission.Everyone)]
        public void AskRpc(ActionId c,int arg,RpcParams context=default)
        {
            if(context.Receive.SenderClientId!=0)Requested?.Invoke(context.Receive.SenderClientId,c,arg);
        }
        [Rpc(SendTo.NotServer,InvokePermission=RpcInvokePermission.Server)]
        public void AnswerRpc(ActionId c,bool success,string message){Reply?.Invoke(c,success,message);}
    }
}
