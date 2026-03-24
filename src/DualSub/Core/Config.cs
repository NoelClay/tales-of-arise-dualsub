using YamlDotNet.Serialization;
using YamlDotNet.Serialization.NamingConventions;

namespace DualSub.Core;

public class AppConfig
{
    public string AesKey { get; set; } = "";
    public string PrimaryLanguage { get; set; } = "en-US";
    public string SecondaryLanguage { get; set; } = "ko-KR";
    public string DefaultRule { get; set; } = "dual_line";
    public string Separator { get; set; } = "\n";
    public string MultilineSeparator { get; set; } = "\n━━━\n";
    public string ItemSeparator { get; set; } = " / ";
    public string RepakPath { get; set; } = "repak";
    public Dictionary<string, string> Rules { get; set; } = new();

    public MergeRule GetDefaultMergeRule() => ParseRule(DefaultRule);

    public Dictionary<string, MergeRule> GetClassifierRules() =>
        Rules.ToDictionary(kv => kv.Key, kv => ParseRule(kv.Value));

    private static MergeRule ParseRule(string s) => s switch
    {
        "single_line" => MergeRule.SingleLine,
        "secondary_only" => MergeRule.SecondaryOnly,
        _ => MergeRule.DualLine,
    };

    public static AppConfig Load(string? path = null)
    {
        if (path == null)
        {
            // Try relative to working directory first, then relative to binary
            var candidates = new[]
            {
                Path.Combine(Directory.GetCurrentDirectory(), "config", "default.yaml"),
                Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "config", "default.yaml"),
                Path.Combine(AppContext.BaseDirectory, "config", "default.yaml"),
            };
            path = candidates.FirstOrDefault(File.Exists) ?? candidates[0];
        }
        if (!File.Exists(path))
            return new AppConfig();
        var yaml = File.ReadAllText(path);
        var deserializer = new DeserializerBuilder()
            .WithNamingConvention(UnderscoredNamingConvention.Instance)
            .IgnoreUnmatchedProperties()
            .Build();
        return deserializer.Deserialize<AppConfig>(yaml) ?? new AppConfig();
    }
}
