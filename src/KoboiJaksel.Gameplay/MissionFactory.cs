using KoboiJaksel.Content;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Core.Rules;

namespace KoboiJaksel.Gameplay;

/// <summary>One gun on screen.</summary>
public sealed record PlayerSetup(string Character, string[] Loadout)
{
    public string Finish { get; init; } = "standar";
    public IReadOnlyDictionary<string, Dictionary<UpgradeStat, int>>? Upgrades { get; init; }

    public static PlayerSetup From(Profile p) => new(p.Character, p.Loadout) { Finish = p.Finish, Upgrades = p.Upgrades };
    public static PlayerSetup Guest(CharacterDef c) => new(c.Id, c.Loadout);
}

public sealed class MissionFactory(GameContent content)
{
    public MissionConfig Create(RunPlan plan, int stageIndex, IReadOnlyList<PlayerSetup> players, Language language, DifficultyPreset preset, bool autopilot = false)
    {
        var stage = plan.Stages[stageIndex];
        var level = stage.Level;
        var types = new HashSet<string>(stage.SurvivalPool ?? []);
        foreach (var e in level.Encounters)
        {
            foreach (var s in e.Enemies ?? []) types.Add(s.Type);
            if (e.Enemy is { } duel) types.Add(duel);
            if (e.BossId is { } b) foreach (var m in content.Bosses[b].Phases.SelectMany(p => p.Minions ?? [])) types.Add(m);
        }
        foreach (var minion in types.Select(t => content.Enemies[t].Minion).OfType<string>().ToArray()) types.Add(minion);
        var rails = level.Encounters.SelectMany(e => e.Options ?? []).Select(o => o.Rail).Prepend(level.RailPath).Distinct();

        return new MissionConfig
        {
            MissionId = $"{plan.Mode}:{level.Id}:{stageIndex}", Mode = plan.Mode.ToString(), Seed = plan.Seed + (uint)stageIndex * 7919, Language = language == Language.En ? "en" : "id",
            Level = level, Rails = rails.ToDictionary(r => r, content.Rail), Environment = content.Environment(level.Environment), Spawns = content.Spawns.ToDictionary(),
            Enemies = types.ToDictionary(t => t, t => content.Enemies[t]), Bosses = level.Encounters.Where(e => e.BossId is not null).ToDictionary(e => e.BossId!, e => content.Bosses[e.BossId!]),
            Players = [.. players.Select(p => Player(p, plan, stage))], Difficulty = Difficulty.For(plan.Ranked ? DifficultyPreset.Normal : preset, level.Number, players.Count),
            Mutators = stage.Mutators, SurvivalPool = stage.SurvivalPool, StartTime = stage.StartTime, Autopilot = autopilot ? true : null,
        };
    }

    private PlayerConfig Player(PlayerSetup setup, RunPlan plan, Stage stage)
    {
        var c = content.Character(setup.Character);
        // Enemy health climbs through the campaign. This base growth keeps factory weapons viable; upgrades come on top.
        var growth = 1 + (stage.Level.Number - 1) * 0.02;
        var weapons = stage.Weapons ?? (setup.Loadout.Length > 0 ? setup.Loadout : c.Loadout);
        return new PlayerConfig
        {
            Character = c.Id, Special = c.Special, MaxHealth = c.MaxHealth, HeadshotBonus = c.HeadshotBonus, SpiritBonus = c.SpiritBonus, FearResist = c.FearResist, CoverBonus = c.CoverBonus,
            Finish = Core.Profiles.Finish.Get(setup.Finish).Color,
            Weapons = [.. weapons.Select(content.Weapon).Select(w => plan.Ranked ? w : Upgrades.Apply(w, setup.Upgrades?.GetValueOrDefault(w.Id))).Select(w => w with { Damage = Math.Round(w.Damage * growth, 2) })],
        };
    }

    /// <summary>What a strong run of this level looks like, estimated from its length, enemies and boss.</summary>
    public static RankTargets Targets(MissionConfig config)
    {
        var enemies = config.Level.Encounters.Sum(e => e.Enemies?.Length ?? 0);
        var boss = config.Bosses.Values.Sum(b => b.Hp);
        var rail = config.Rails[config.Level.RailPath].Duration - (config.StartTime ?? 0);
        return new RankTargets(Math.Round(rail + enemies * 1.2 + boss / 50), Math.Max(6, (int)Math.Round(enemies * 0.7 + boss / 60 * 0.5)));
    }
}
