namespace KoboiJaksel.Core.Rules;

public enum Rank { D, C, B, A, S, SS, SSS }

public sealed record MissionStats
{
    public int Shots { get; init; }
    public int Landed { get; init; }
    public int Defeated { get; init; }
    public int Headshots { get; init; }
    public int Disarmed { get; init; }
    public int BestCombo { get; init; }
    public double Seconds { get; init; }
    public double DamageTaken { get; init; }
    public double MaxHealth { get; init; } = 100;
    public int Civilians { get; init; }
    public int Rescued { get; init; }
    public int CiviliansHit { get; init; }
    public int Continues { get; init; }
    public int PerfectShots { get; init; }
    public double Accuracy => Shots == 0 ? 0 : 100.0 * Landed / Shots;
}

/// <summary>What a level expects of a good run. Derived from its data so new levels need no tuning table.</summary>
public sealed record RankTargets(double ParSeconds, int Combo);

public sealed record RankReport(Rank Rank, double Total, double Accuracy, double Combo, double Time, double Damage, double Rescue);

public static class RankCalculator
{
    /// <summary>Weights follow the design: accuracy, combo, time, damage taken and rescued civilians.</summary>
    public static RankReport Evaluate(MissionStats s, RankTargets targets)
    {
        var accuracy = Ratio(s.Accuracy, 78);
        var combo = Ratio(s.BestCombo, targets.Combo);
        var time = Math.Clamp(100 * (2 - s.Seconds / targets.ParSeconds), 0, 100);
        var damage = Math.Clamp(100 * (1 - s.DamageTaken / (s.MaxHealth * 1.6)), 0, 100);
        var rescue = Math.Clamp((s.Civilians == 0 ? 100 : 100.0 * s.Rescued / s.Civilians) - 30 * s.CiviliansHit, 0, 100);
        var total = accuracy * 0.3 + combo * 0.25 + time * 0.15 + damage * 0.2 + rescue * 0.1;
        var rank = total switch { >= 95 => Rank.SSS, >= 88 => Rank.SS, >= 78 => Rank.S, >= 65 => Rank.A, >= 50 => Rank.B, >= 35 => Rank.C, _ => Rank.D };
        if (s.CiviliansHit > 0 && rank > Rank.SS) rank = Rank.SS;
        if (s.Continues > 0 && rank > Rank.A) rank = Rank.A;
        return new RankReport(rank, total, accuracy, combo, time, damage, rescue);
    }

    private static double Ratio(double value, double target) => target <= 0 ? 100 : Math.Clamp(100 * value / target, 0, 100);
}
