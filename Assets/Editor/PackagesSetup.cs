using UnityEditor;
using UnityEditor.PackageManager;
using UnityEngine;

public static class PackagesSetup
{
    public static void Install()
    {
        var settings = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]);
        settings.FindProperty("activeInputHandler").intValue = 2;
        settings.ApplyModifiedPropertiesWithoutUndo();
        AssetDatabase.SaveAssets();
        var request = Client.AddAndRemove(new[] { "com.unity.services.multiplayer", "com.unity.netcode.gameobjects", "com.unity.services.authentication" }, new string[0]);
        double end = EditorApplication.timeSinceStartup + 480;
        EditorApplication.update += () => {
            if (request.IsCompleted) {
                if (request.Error != null) Debug.LogError(request.Error.message);
                EditorApplication.Exit(request.Error == null ? 0 : 1);
            }
            else if (EditorApplication.timeSinceStartup > end) EditorApplication.Exit(2);
        };
    }
}
