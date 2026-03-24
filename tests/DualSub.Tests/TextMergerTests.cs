using Xunit;
using DualSub.Core;
namespace DualSub.Tests;

public class TextMergerTests
{
    [Fact] public void DualLine_MergesWithNewline() =>
        Assert.Equal("Hello\n안녕", TextMerger.Merge("Hello", "안녕", MergeRule.DualLine, "\n", "\n━━━\n", " / "));
    [Fact] public void SingleLine_MergesWithSlash() =>
        Assert.Equal("Sword / 검", TextMerger.Merge("Sword", "검", MergeRule.SingleLine, "\n", "\n━━━\n", " / "));
    [Fact] public void SecondaryOnly_ReturnsSecondary() =>
        Assert.Equal("확인", TextMerger.Merge("OK", "확인", MergeRule.SecondaryOnly, "\n", "\n━━━\n", " / "));
    [Fact] public void SecondaryOnly_FallsToPrimary_WhenSecondaryEmpty() =>
        Assert.Equal("OK", TextMerger.Merge("OK", "", MergeRule.SecondaryOnly, "\n", "\n━━━\n", " / "));
    [Fact] public void BothEmpty_ReturnsEmpty() =>
        Assert.Equal("", TextMerger.Merge("", "", MergeRule.DualLine, "\n", "\n━━━\n", " / "));
    [Fact] public void PrimaryOnly_ReturnsPrimary() =>
        Assert.Equal("Hello", TextMerger.Merge("Hello", "", MergeRule.DualLine, "\n", "\n━━━\n", " / "));
    [Fact] public void SecondaryOnlyKey_ReturnsSecondary() =>
        Assert.Equal("안녕", TextMerger.Merge("", "안녕", MergeRule.DualLine, "\n", "\n━━━\n", " / "));
    [Fact] public void MultilineSource_UsesVisualSeparator() =>
        Assert.Equal("Line1\nLine2\n━━━\n줄1\n줄2", TextMerger.Merge("Line1\nLine2", "줄1\n줄2", MergeRule.DualLine, "\n", "\n━━━\n", " / "));
    [Fact] public void SameText_NoMerge() =>
        Assert.Equal("ITEM", TextMerger.Merge("ITEM", "ITEM", MergeRule.DualLine, "\n", "\n━━━\n", " / "));
}
