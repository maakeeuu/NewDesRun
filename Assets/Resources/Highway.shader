Shader "DesertRun/Highway"
{
 Properties { _MainTex("Scene",2D)="white"{} _Van("Vehicle",2D)="black"{} }
 SubShader
 {
  Tags { "RenderPipeline"="HDRenderPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
  Pass
  {
   Name "ForwardOnly"
   Tags { "LightMode"="ForwardOnly" }
   Cull Off ZWrite On ZTest LEqual
   HLSLPROGRAM
   #pragma target 4.5
   #pragma vertex vert
   #pragma fragment frag
   #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
   #include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"
   struct App {float3 p:POSITION;float2 uv:TEXCOORD0;};
   struct Pixel {float4 p:SV_POSITION;float2 uv:TEXCOORD0;};
   TEXTURE2D(_MainTex);SAMPLER(sampler_MainTex);
   TEXTURE2D(_Van);SAMPLER(sampler_Van);
   CBUFFER_START(UnityPerMaterial)
   float4 _Ride;
   float4 _Env;
   float4 _Light;
   CBUFFER_END
   Pixel vert(App a)
   {
    Pixel v;
    v.p=TransformWorldToHClip(TransformObjectToWorld(a.p));v.uv=a.uv;return v;
   }
   float glow(float2 p,float2 q,float2 r)
   {
     float2 d=(p-q)/r;
     return pow(saturate(1-dot(d,d)),3);
   }
   float4 frag(Pixel i):SV_Target
   {
    float2 p=floor(float2(i.uv.x,1-i.uv.y)*float2(640,360))+.5;
    float t=_Env.x,night=_Env.y,wind=_Env.z,scene=_Env.w;
    float2 q=p;
    if(scene==2 && p.y>100 && p.y<174)
        q.x+=round(sin(q.y*.48+t*2)*.65*_Light.z);
    if(scene==4 && p.y>223)
        q.x=fmod(q.x+floor(t*120),640);
    float3 c=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,float2(q.x/640,1-q.y/360)).rgb;
    if(scene==4 && p.y>=247 && p.y<308) {
        c=lerp(float3(.061,.040,.045),c,.08);
        if(p.y<249 || p.y>305)c=float3(.62,.35,.095);
        if(abs(p.y-288)<1.9 && fmod(p.x+t*215,105)<58)c=float3(.95,.60,.21);
    }
    if(_Ride.z>0)
    {
        float2 local=(p-_Ride.xy)/_Ride.z;
        if(all(local>=0)&&all(local<float2(306,132)))
        {
            float4 a=SAMPLE_TEXTURE2D(_Van,sampler_Van,float2(local.x/306,1-local.y/132));
            c=lerp(c,a.rgb,a.a);
        }
        float flicker=.90+.08*sin(t*4.5)+.02*sin(t*27);
        float lamp=glow(local,float2(242,91),float2(19,15))+glow(local,float2(291,91),float2(18,14));
        c+=lamp*flicker*float3(.56,.29,.04);
        float glass=glow(local,float2(44,52),float2(30,18))+glow(local,float2(114,52),float2(25,19));
        c+=glass*flicker*float3(.09,.038,.006);
        if(local.x>296 && abs(local.y-92)<3+(local.x-296)*.22)
          c+=saturate(1-(local.x-296)/96)*float3(.11,.065,.016);
    }
    if(scene==2 || scene==4)
    {
        c*=lerp(float3(1,1,1),float3(.16,.29,.54),night);
        c+=glow(p,float2(519,163),float2(87,79))*float3(.25,.125,.02)*night;
        c=lerp(c,float3(.69,.36,.15),wind*.28);
    }
    if(scene==1)
    {
        c*=lerp(float3(1,1,1),float3(.61,.71,.86),night);
        c+=glow(p,float2(268,129),float2(97,68))*float3(.005,.16,.135)*(.44+.15*sin(t*2.7)+_Light.x*.15);
        c+=glow(p,float2(469,110),float2(85,104))*float3(.17,.066,.005)*(1-night);
        c+=glow(p,float2(150,176),float2(24,16))*(_Light.y>.5?float3(.21,.02,.004)*step(.25,sin(t*4)):float3(.01,.20,.062));
    }
    return float4(c,1);
   }
   ENDHLSL
  }
  Pass
  {
   Tags{ "LightMode"="DepthForwardOnly" }
   Cull Off ZWrite On ColorMask 0
   HLSLPROGRAM
   #pragma target 4.5
   #pragma vertex vert
   #pragma fragment frag
   #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
   #include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"
   float4 vert(float3 positionOS:POSITION):SV_POSITION{return TransformWorldToHClip(TransformObjectToWorld(positionOS));}
   float4 frag():SV_Target{return 0;}
   ENDHLSL
  }
 }
}
