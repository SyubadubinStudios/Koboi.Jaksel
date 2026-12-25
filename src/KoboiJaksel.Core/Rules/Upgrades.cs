using KoboiJaksel.Core.Contracts;

namespace KoboiJaksel.Core.Rules;

public enum UpgradeStat { Damage, Accuracy, FireRate, Reload, Magazine, Crit, Element }

public static class Upgrades
{
    public const int MaxLevel = 5;
    public static readonly UpgradeStat[] All = Enum.GetValues<UpgradeStat>();

    /// <summary>Weapons without an element have nothing to boost there, and single-shot magazines stay single.</summary>
    public static bool Applies(WeaponDef w, UpgradeStat stat) => stat switch { UpgradeStat.Element => w.Element != "none", UpgradeStat.Magazine => w.Magazine > 1, UpgradeStat.Accuracy => w.Spread > 0, UpgradeStat.Crit => w.Crit > 0, _ => true };

    public static int Cost(WeaponDef w, int currentLevel) => (int)(Math.Round((150 + w.Price * 0.08) * Math.Pow(1.7, currentLevel) / 10) * 10);

    public static WeaponDef Apply(WeaponDef w, IReadOnlyDictionary<UpgradeStat, int>? levels)
    {
        if (levels is null) return w;
        int L(UpgradeStat s) => Applies(w, s) ? Math.Clamp(levels.GetValueOrDefault(s), 0, MaxLevel) : 0;
        return w with
        {
            Damage = Math.Round(w.Damage * (1 + 0.08 * L(UpgradeStat.Damage)) * (1 + 0.06 * L(UpgradeStat.Element)), 2), Spread = Math.Round(w.Spread * (1 - 0.12 * L(UpgradeStat.Accuracy)), 5),
            FireRate = Math.Round(w.FireRate * (1 + 0.05 * L(UpgradeStat.FireRate)), 3), Reload = Math.Round(w.Reload * (1 - 0.08 * L(UpgradeStat.Reload)), 3),
            Magazine = w.Magazine + (int)Math.Ceiling(w.Magazine * 0.1 * L(UpgradeStat.Magazine)), Crit = Math.Round(Math.Min(0.6, w.Crit + 0.025 * L(UpgradeStat.Crit)), 3),
            Splash = w.Splash is { } s ? Math.Round(s * (1 + 0.05 * L(UpgradeStat.Element)), 2) : null, Chain = w.Chain is { } c ? c + L(UpgradeStat.Element) / 2 : null,
        };
    }
}
