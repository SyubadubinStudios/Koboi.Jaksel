namespace KoboiJaksel.Core.Rules;

/// <summary>Counts consecutive successes on the mission clock, so pausing or slow motion never costs a combo.</summary>
public sealed class ComboTracker
{
    public const double Window = 5;
    public static readonly (int Count, string Name)[] Tiers = [(3, "Nice Shot"), (5, "Sharp Shooter"), (10, "Bang Jago"), (20, "Sultan Trigger"), (30, "Raja Koboi"), (50, "Nusantara Legend")];

    private double _expires;
    private bool _held;

    public int Count { get; private set; }
    public int Best { get; private set; }
    public double Multiplier => 1 + Math.Min(Count, 50) * 0.04;
    /// <summary>Index into <see cref="Tiers"/>, or -1 below the first tier.</summary>
    public int Tier => Array.FindLastIndex(Tiers, t => Count >= t.Count);
    public double TimeLeft(double now) => _held ? 1 : Math.Clamp((_expires - now) / Window, 0, 1);

    /// <returns>True when this success reached a new named tier.</returns>
    public bool Add(double now, int amount = 1)
    {
        var before = Tier;
        Count += amount;
        Best = Math.Max(Best, Count);
        _expires = now + Window;
        _held = false;
        return Tier > before;
    }

    /// <summary>Freezes the timer between waves, when there is nothing to shoot.</summary>
    public void Hold() => _held = Count > 0;
    public void Resume(double now) { if (_held) { _held = false; _expires = now + Window; } }

    /// <summary>Getting hit costs half the combo; shooting a civilian costs all of it.</summary>
    public void Break(bool completely) => Count = completely ? 0 : Count / 2;

    public bool Expire(double now)
    {
        if (_held || Count == 0 || now < _expires) return false;
        Count = 0;
        return true;
    }
}
