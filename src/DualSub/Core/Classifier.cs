using System.Text.RegularExpressions;
namespace DualSub.Core;

public class Classifier
{
    private readonly List<(Regex Pattern, MergeRule Rule)> _rules;
    private readonly MergeRule _defaultRule;

    public Classifier(Dictionary<string, MergeRule> rules, MergeRule defaultRule)
    {
        _defaultRule = defaultRule;
        _rules = rules.Select(kv =>
        {
            var pattern = "^" + Regex.Escape(kv.Key).Replace("\\*", ".*") + "$";
            return (new Regex(pattern, RegexOptions.IgnoreCase), kv.Value);
        }).ToList();
    }

    public MergeRule Classify(string filePath)
    {
        var normalized = filePath.Replace('\\', '/');
        foreach (var (pattern, rule) in _rules)
            if (pattern.IsMatch(normalized))
                return rule;
        return _defaultRule;
    }
}
