using Xunit;
using DualSub.Core;
namespace DualSub.Tests;

public class ClassifierTests
{
    [Fact]
    public void DefaultRule_WhenNoMatch()
    {
        var c = new Classifier(new Dictionary<string, MergeRule>(), MergeRule.DualLine);
        Assert.Equal(MergeRule.DualLine, c.Classify("some/random/path.uasset"));
    }

    [Fact]
    public void MatchesPattern()
    {
        var rules = new Dictionary<string, MergeRule>
        {
            ["*/Battle/*"] = MergeRule.SingleLine,
            ["*/System/*"] = MergeRule.SecondaryOnly,
        };
        var c = new Classifier(rules, MergeRule.DualLine);
        Assert.Equal(MergeRule.SingleLine, c.Classify("Arise/String/Battle/STR_BATTLE.uasset"));
        Assert.Equal(MergeRule.SecondaryOnly, c.Classify("Arise/String/System/STR_MENU.uasset"));
        Assert.Equal(MergeRule.DualLine, c.Classify("Arise/String/Game/Items.uasset"));
    }
}
