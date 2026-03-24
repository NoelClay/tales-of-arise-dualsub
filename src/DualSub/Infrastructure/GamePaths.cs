namespace DualSub.Infrastructure;

public static class GamePaths
{
    public const string PaksSubPath = @"Arise\Content\Paks";
    public const string ModsSubPath = @"Arise\Content\Paks\~mods";
    public const string ModFileName = "TalesOfArise_DualSub_P.pak";
    public static readonly string[] PakChunks = {
        "pakchunk0-WindowsNoEditor.pak",
        "pakchunk1-WindowsNoEditor.pak",
        "pakchunk2-WindowsNoEditor.pak",
        "pakchunk3-WindowsNoEditor.pak"
    };

    public static string LocalizeTextPath(string lang) => $"Arise/Content/Localize/Text/{lang}";
    public static string PaksDir(string gameDir) => Path.Combine(gameDir, PaksSubPath);
    public static string ModsDir(string gameDir) => Path.Combine(gameDir, ModsSubPath);
    public static string ModPakPath(string gameDir) => Path.Combine(ModsDir(gameDir), ModFileName);
}
