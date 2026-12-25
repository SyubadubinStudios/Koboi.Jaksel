using KoboiJaksel.Core.Contracts;

namespace KoboiJaksel.Core.Rules;

public enum DifficultyPreset { Santai, Normal, Jagoan, Kiamat }

public static class Difficulty
{
    /// <summary>Preset, scaled gently by campaign position and by the number of guns on screen.</summary>
    public static DifficultySettings For(DifficultyPreset preset, int levelNumber, int players)
    {
        var ramp = (Math.Clamp(levelNumber, 1, 30) - 1) / 29.0;
        var (damage, accuracy, health, telegraph, attackers) = preset switch
        {
            DifficultyPreset.Santai => (0.6, 0.6, 0.85, 1.35, 1),
            DifficultyPreset.Jagoan => (1.3, 0.92, 1.15, 0.85, 3),
            DifficultyPreset.Kiamat => (1.7, 1.0, 1.35, 0.7, 4),
            _ => (1.0, 0.8, 1.0, 1.0, 2),
        };
        return new DifficultySettings
        {
            EnemyDamage = Math.Round(damage * (1 + ramp * 0.25), 3), EnemyAccuracy = Math.Round(Math.Min(1, accuracy + ramp * 0.1), 3),
            EnemyHealth = Math.Round(health * (1 + (players - 1) * 0.55), 3), Telegraph = Math.Round(telegraph * (1 - ramp * 0.1), 3), Attackers = attackers + (players - 1),
        };
    }
}

/// <summary>
/// Optional assistance that eases off or pushes back a little, based on accuracy, damage, continues and combo.
/// Never active in ranked modes, so leaderboard runs all face the same enemies.
/// </summary>
public sealed class DynamicDifficulty(DifficultySettings baseline)
{
    private const double Every = 6;
    private double _next = Every, _damage;
    private int _shots, _landed;

    /// <summary>-1 (struggling) to +1 (dominating).</summary>
    public double Pressure { get; private set; }

    public void Observe(GameEvent e)
    {
        switch (e.Type)
        {
            case "shot": _shots++; if (e.Flag == true) _landed++; break;
            case "player_hit": _damage += e.Value ?? 0; break;
            case "player_down": Pressure = Math.Max(-1, Pressure - 0.5); _next = 0; break;
        }
    }

    /// <returns>New settings when they changed enough to matter, otherwise null.</returns>
    public DifficultySettings? Update(double now, int combo, double maxHealth)
    {
        if (now < _next) return null;
        _next = now + Every;
        var accuracy = _shots < 5 ? 0.5 : (double)_landed / _shots;
        var step = Math.Clamp((accuracy - 0.5) * 0.4 + Math.Min(combo, 20) * 0.008 - _damage / maxHealth * 0.9, -0.3, 0.18);
        var before = Pressure;
        Pressure = Math.Clamp(Pressure + step, -1, 1);
        (_shots, _landed, _damage) = (0, 0, 0);
        return Math.Abs(Pressure - before) < 0.02 ? null : Apply(baseline, Pressure);
    }

    public static DifficultySettings Apply(DifficultySettings b, double pressure) => b with
    {
        EnemyDamage = Math.Round(b.EnemyDamage * (1 + pressure * 0.3), 3), EnemyAccuracy = Math.Round(Math.Clamp(b.EnemyAccuracy * (1 + pressure * 0.2), 0.3, 1), 3),
        Telegraph = Math.Round(b.Telegraph * (1 - pressure * 0.2), 3), Attackers = Math.Max(1, b.Attackers + (pressure > 0.6 ? 1 : pressure < -0.5 ? -1 : 0)),
    };
}
