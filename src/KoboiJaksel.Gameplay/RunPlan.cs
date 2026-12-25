using KoboiJaksel.Content;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;

namespace KoboiJaksel.Gameplay;

public enum GameMode { Campaign, Secret, Arcade, Challenge, Daily, BossRush, Survival, HorrorNight, ComedyChaos, Cabinet, Custom, Attract }

/// <summary>One mission inside a run.</summary>
public sealed record Stage(LevelDef Level)
{
    public string[] Mutators { get; init; } = [];
    public string[]? SurvivalPool { get; init; }
    public double? StartTime { get; init; }
    /// <summary>Replaces every loadout, for modes that hand out odd weapons.</summary>
    public string[]? Weapons { get; init; }
}

/// <summary>What the player chose to play: one stage for a level, many for Boss Rush.</summary>
public sealed record RunPlan(GameMode Mode, IReadOnlyList<Stage> Stages, uint Seed)
{
    public string? ChallengeId { get; init; }
    /// <summary>Leaderboard this run counts for, or null.</summary>
    public string? Board { get; init; }

    /// <summary>Ranked runs use factory weapons and a fixed difficulty, so every score is comparable.</summary>
    public bool Ranked => Board is not null;
    public bool Endless => Stages[0].SurvivalPool is not null;
}

public sealed class RunPlanner(GameContent content)
{
    private static readonly string[] ComedyMutators = ["big_enemies", "tiny_enemies", "low_gravity", "explosive_enemies", "fast_enemies"];
    private static readonly string[] ComedyWeapons = ["angkot_launcher", "rendang_cannon", "seblak_inferno", "es_cendol_freeze", "sambal_nuklir", "ketoprak_blaster"];

    public static RunPlan Campaign(LevelDef level, uint seed) => new(GameMode.Campaign, [new Stage(level)], seed);
    public static RunPlan Arcade(LevelDef level) => new(GameMode.Arcade, [new Stage(level)], Hash(level.Id)) { Board = "arcade:" + level.Id };
    public static RunPlan Custom(LevelDef level) => new(GameMode.Custom, [new Stage(level)], 1);
    public static RunPlan Cabinet(LevelDef level, uint seed) => new(GameMode.Cabinet, [new Stage(level)], seed) { Board = "cabinet" };
    public static RunPlan Attract(LevelDef level, uint seed) => new(GameMode.Attract, [new Stage(level)], seed);

    public RunPlan Challenge(ChallengeDef c) => new(GameMode.Challenge, [new Stage(content.Level(c.Level)) { Mutators = c.Mutators }], Hash(c.Id)) { ChallengeId = c.Id, Board = "challenge:" + c.Id };

    /// <summary>Same level, mutators and seed for everyone on a given UTC day.</summary>
    public RunPlan Daily(DateOnly day)
    {
        var random = new Random(day.DayNumber);
        var level = content.Levels[random.Next(content.Levels.Count)];
        var mutators = content.Mutators.Keys.Order(StringComparer.Ordinal).Where(m => m != "no_reload").ToArray();
        random.Shuffle(mutators);
        var pair = mutators[..2];
        if (pair.Contains("big_enemies") && pair.Contains("tiny_enemies")) pair = [pair[0], mutators[2]];
        return new RunPlan(GameMode.Daily, [new Stage(level) { Mutators = pair }], (uint)day.DayNumber) { Board = $"daily:{day:yyyy-MM-dd}" };
    }

    /// <summary>A chapter's hidden route opens once all of its souvenirs have been found.</summary>
    public RunPlan Secret(int chapter, uint seed) => new(GameMode.Secret, [new Stage(ChapterLevels(chapter).Last()) { Mutators = chapter % 2 == 0 ? ["darkness", "fast_enemies"] : ["explosive_enemies", "bullet_hell"] }], seed ^ 0x5EC2E7);
    public bool SecretOpen(Profile p, int chapter) => ChapterLevels(chapter).All(l => l.Collectible is null || p.Collectibles.Contains(l.Collectible.Id));

    public RunPlan BossRush(uint seed) => new(GameMode.BossRush, [.. content.Levels.Select(BossOnly)], seed) { Board = "boss_rush" };

    public RunPlan Survival(LevelDef arena, uint seed)
    {
        var pool = ChapterLevels(arena.Chapter).SelectMany(l => l.Encounters).SelectMany(e => e.Enemies ?? []).Select(e => e.Type).Distinct().ToArray();
        return new RunPlan(GameMode.Survival, [new Stage(arena) { SurvivalPool = pool }], seed) { Board = "survival:" + arena.Id };
    }

    public RunPlan HorrorNight(uint seed)
    {
        var random = new Random((int)seed);
        var pool = content.Levels.Where(l => l.Horror >= 0.5).ToArray();
        random.Shuffle(pool);
        return new RunPlan(GameMode.HorrorNight, [.. pool.Take(3).OrderBy(l => l.Horror).Select(l => new Stage(l with { Horror = 1, Music = "horror" }) { Mutators = ["darkness"] })], seed) { Board = "horror_night" };
    }

    public RunPlan ComedyChaos(uint seed)
    {
        var random = new Random((int)seed);
        var pool = content.Levels.Where(l => l.Horror <= 0.4).ToArray();
        random.Shuffle(pool);
        return new RunPlan(GameMode.ComedyChaos, [.. pool.Take(3).Select(l => { random.Shuffle(ComedyMutators); random.Shuffle(ComedyWeapons); return new Stage(l with { Music = "dangdut" }) { Mutators = ComedyMutators[..2], Weapons = ComedyWeapons[..3] }; })], seed) { Board = "comedy_chaos" };
    }

    public LevelDef[] ChapterLevels(int chapter) => [.. content.Levels.Where(l => l.Chapter == chapter)];

    private static Stage BossOnly(LevelDef level)
    {
        var boss = level.Encounters.Last(e => e.Type == "boss");
        return new Stage(level with { Encounters = [boss], Collectible = null }) { StartTime = Math.Max(0, boss.Time - 2.5) };
    }

    /// <summary>FNV-1a. string.GetHashCode is randomised per process and would change ranked seeds.</summary>
    internal static uint Hash(string s) => s.Aggregate(2166136261u, (h, c) => (h ^ c) * 16777619u);
}
