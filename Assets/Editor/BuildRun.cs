using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

public class DesertImporter : AssetPostprocessor
{
    void OnPreprocessTexture()
    {
        if (!assetPath.Contains("/Resources/Art/")) return;
        var t = (TextureImporter)assetImporter;
        t.mipmapEnabled=false;
        t.filterMode=FilterMode.Point;
        t.npotScale=TextureImporterNPOTScale.None;
        t.textureCompression=TextureImporterCompression.Uncompressed;
        t.wrapMode=TextureWrapMode.Clamp;
        t.alphaIsTransparency=true;
    }
}

public static class BuildRun
{
    const string ScenePath="Assets/Scenes/Road.unity";
    [MenuItem("Desert Run/Prepare")]
    public static void Prepare()
    {
        PlayerSettings.productName="Desert Run";
        PlayerSettings.companyName="Mesquite";
        PlayerSettings.bundleVersion="0.1.0";
        PlayerSettings.defaultScreenWidth=1280;
        PlayerSettings.defaultScreenHeight=720;
        PlayerSettings.fullScreenMode=FullScreenMode.Windowed;
        PlayerSettings.resizableWindow=true;
        PlayerSettings.runInBackground=true;
        PlayerSettings.usePlayerLog=true;
        PlayerSettings.SplashScreen.show=false;
        PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Standalone,ScriptingImplementation.Mono2x);
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var camera=new GameObject("Road camera",typeof(Camera),typeof(AudioListener),typeof(HDAdditionalCameraData));
        camera.tag="MainCamera";
        var cam=camera.GetComponent<Camera>();
        cam.orthographic=true;
        cam.orthographicSize=180;
        cam.transform.position=new Vector3(0,0,-10);
        var extra=camera.GetComponent<HDAdditionalCameraData>();
        extra.clearColorMode=HDAdditionalCameraData.ClearColorMode.Color;
        extra.backgroundColorHDR=Color.black;
        extra.antialiasing=HDAdditionalCameraData.AntialiasingMode.None;
        var vol=new GameObject("Desert exposure").AddComponent<Volume>();
        vol.isGlobal=true;vol.priority=55;
        var p=ScriptableObject.CreateInstance<VolumeProfile>();
        var exposure=p.Add<Exposure>();
        exposure.mode.Override(ExposureMode.Fixed);
        exposure.fixedExposure.Override(0);
        p.Add<Tonemapping>().mode.Override(TonemappingMode.None);
        p.Add<Bloom>().intensity.Override(0.055f);
        p.Add<Vignette>().intensity.Override(0.13f);
        p.Add<Fog>().enabled.Override(false);
        string file="Assets/Settings/Road.asset";
        AssetDatabase.CreateAsset(p,file);
        foreach(var c in p.components) AssetDatabase.AddObjectToAsset(c,p);
        vol.sharedProfile=p;
        var mat=new Material(Shader.Find("HDRP/Unlit"));
        AssetDatabase.CreateAsset(mat,"Assets/Resources/Backdrop.mat");
        var field=GameObject.CreatePrimitive(PrimitiveType.Quad);
        UnityEngine.Object.DestroyImmediate(field.GetComponent<Collider>());
        field.name="Pixel stage";
        field.transform.localScale=new Vector3(640,360,1);
        field.GetComponent<Renderer>().sharedMaterial=mat;
        EditorSceneManager.SaveScene(scene,ScenePath);
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(ScenePath,true)};
        AssetDatabase.SaveAssets();
        Debug.Log("Road scene: "+GraphicsSettings.defaultRenderPipeline+" / "+cam.orthographic+" / "+vol.sharedProfile.name);
    }
    [MenuItem("Desert Run/Windows x64")]
    public static void Build()
    {
        if(!File.Exists(ScenePath)) Prepare();
        foreach (var file in Directory.GetFiles("Assets/Resources/Art","*.png"))
        {
            var path=file.Replace('\\','/');
            var importer=AssetImporter.GetAtPath(path) as TextureImporter;
            if(importer!=null && (importer.filterMode!=FilterMode.Point||importer.mipmapEnabled||
               importer.npotScale!=TextureImporterNPOTScale.None||importer.textureCompression!=TextureImporterCompression.Uncompressed))
                AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceUpdate);
        }
        const string convoy="Assets/Resources/Convoy.prefab";
        if(!File.Exists(convoy))
        {
            var go=new GameObject("Convoy", typeof(Unity.Netcode.NetworkObject),typeof(DesertRun.Convoy));
            PrefabUtility.SaveAsPrefabAsset(go,convoy);
            UnityEngine.Object.DestroyImmediate(go);
            AssetDatabase.SaveAssets();
        }
        var output=Environment.GetEnvironmentVariable("DESERT_BUILD") ?? "../Windows/DesertRun.exe";
        var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
            scenes=new[]{ScenePath},locationPathName=Path.GetFullPath(output),
            target=BuildTarget.StandaloneWindows64,options=BuildOptions.None});
        Debug.Log($"Windows build {report.summary.result}, {report.summary.totalErrors} errors, {report.summary.totalSize} bytes.");
        if(report.summary.result!=BuildResult.Succeeded) throw new Exception("Windows build failed");
    }
}
