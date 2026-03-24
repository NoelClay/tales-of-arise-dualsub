namespace DualSub.Core;

public enum MergeRule { DualLine, SingleLine, SecondaryOnly }

public static class TextMerger
{
    public static string Merge(string primary, string secondary, MergeRule rule,
        string separator, string multilineSeparator, string itemSeparator)
    {
        if (string.IsNullOrEmpty(primary) && string.IsNullOrEmpty(secondary))
            return "";
        if (rule == MergeRule.SecondaryOnly)
            return !string.IsNullOrEmpty(secondary) ? secondary : primary;
        if (string.IsNullOrEmpty(secondary)) return primary;
        if (string.IsNullOrEmpty(primary)) return secondary;
        if (primary == secondary) return primary;
        if (rule == MergeRule.SingleLine)
            return $"{primary}{itemSeparator}{secondary}";
        if (primary.Contains('\n') || secondary.Contains('\n'))
            return $"{primary}{multilineSeparator}{secondary}";
        return $"{primary}{separator}{secondary}";
    }
}
