using KoboiJaksel.Core.Contracts;

namespace KoboiJaksel.Core.Rules;

public sealed class PlayerScore { public long Points { get; internal set; } public int Shots { get; internal set; } public int Landed { get; internal set; } public int Defeated { get; internal set; } }

/// <summary>Something worth telling the player about, produced by <see cref="ScoreKeeper"/>.</summary>
public readonly record struct ScoreNote(string Kind, int Value, int Player);

/// <summary>Turns simulation events into score, combo, coins and mission statistics. Pure and deterministic.</summary>
public sealed class ScoreKeeper(int players, double maxHealth)
{
    private const double BossDamagePerCombo = 60;
    private readonly PlayerScore[] _players = [.. Enumerable.Range(0, players).Select(_ => new PlayerScore())];
    private readonly List<ScoreNote> _notes = [];
    private double _bossDamage, _damageTaken;
    private int _headshots, _disarmed, _rescued, _civilians, _civiliansHit, _continues, _perfect;

    public ComboTracker Combo { get; } = new();
    public IReadOnlyList<PlayerScore> Players => _players;
    public long Score => _players.Sum(p => p.Points);
    public int CoinsFound { get; private set; }
    public int Wave { get; private set; }
    public List<string> Collectibles { get; } = [];
    public IReadOnlyList<ScoreNote> Notes => _notes;

    public void ClearNotes() => _notes.Clear();

    public void Apply(GameEvent e, double now)
    {
        var p = _players[Math.Clamp(e.Player, 0, _players.Length - 1)];
        var value = e.Value ?? 0;
        switch (e.Type)
        {
            case "shot": p.Shots++; if (e.Flag == true) p.Landed++; break;
            case "defeat":
                p.Defeated++;
                if (e.Zone == "head") _headshots++;
                Streak(e.Player, now);
                Add(p, value * (e.Zone == "head" ? 1.5 : 1) + (e.Extra ?? 0) * 2 + (e.Flag == true ? 100 : 0));
                break;
            case "disarm": _disarmed++; Streak(e.Player, now); Add(p, 75); break;
            case "intercept": Streak(e.Player, now); Add(p, 40); break;
            case "boss_hit":
                Add(p, value);
                if (e.Zone != "weak") break;
                for (_bossDamage += value; _bossDamage >= BossDamagePerCombo; _bossDamage -= BossDamagePerCombo) Streak(e.Player, now);
                break;
            case "boss_down": if (e.Flag == true) _perfect++; Add(p, value * (e.Flag == true ? 1.5 : 1)); Combo.Hold(); break;
            case "duel": if (e.Flag == true) { Streak(e.Player, now, 2); Add(p, 1000 + Math.Max(0, 800 - value)); Note("duel", (int)value, e.Player); } break;
            case "destroy": Add(p, 25); break;
            case "rescue": _rescued++; _civilians++; Streak(e.Player, now); Add(p, 500); Note("rescue", 500, e.Player); break;
            case "civilian_hit": _civiliansHit++; _civilians++; Combo.Break(true); p.Points = Math.Max(0, p.Points - 500); Note("civilian_hit", -500, e.Player); break;
            case "pickup":
                if (e.Zone == "coin") CoinsFound += 10;
                if (e.Zone == "collectible" && e.Id is { } id && !Collectibles.Contains(id)) { Collectibles.Add(id); Note("collectible", 0, e.Player); }
                Add(p, 50);
                break;
            case "steal": CoinsFound = Math.Max(0, CoinsFound - (int)value); Note("steal", -(int)value, e.Player); break;
            case "player_hit": _damageTaken += value; Combo.Break(false); break;
            case "player_down": Combo.Break(true); break;
            case "wave_start": case "boss_start": Combo.Resume(now); break;
            case "wave_clear": Combo.Hold(); Add(p, 150); break;
            case "survival_wave": Wave = (int)value; Combo.Hold(); Add(p, 250 * value); Note("wave", (int)value, 0); break;
        }
    }

    public void Tick(double now) { if (Combo.Expire(now)) Note("combo_break", 0, 0); }
    public void Continue() => _continues++;

    public MissionStats Stats(double seconds) => new()
    {
        Shots = _players.Sum(p => p.Shots), Landed = _players.Sum(p => p.Landed), Defeated = _players.Sum(p => p.Defeated), Headshots = _headshots, Disarmed = _disarmed,
        BestCombo = Combo.Best, Seconds = seconds, DamageTaken = _damageTaken, MaxHealth = maxHealth, Civilians = _civilians, Rescued = _rescued, CiviliansHit = _civiliansHit,
        Continues = _continues, PerfectShots = _perfect,
    };

    private void Streak(int player, double now, int amount = 1) { if (Combo.Add(now, amount)) Note("combo", Combo.Tier, player); }
    private void Add(PlayerScore p, double points) => p.Points += (long)Math.Round(points * Combo.Multiplier);
    private void Note(string kind, int value, int player) => _notes.Add(new ScoreNote(kind, value, player));
}
