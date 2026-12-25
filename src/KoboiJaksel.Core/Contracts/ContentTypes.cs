using System.Text.Json;

namespace KoboiJaksel.Core.Contracts;

// Shapes of the JSON in KoboiJaksel.Content/Data. They mirror src/KoboiJaksel.Renderer/src/contracts.ts.

public sealed record EnemyDef
{
    public required string Id { get; init; }
    public required Text Name { get; init; }
    public required string Model { get; init; }
    public string Rig { get; init; } = "humanoid";
    public required string Archetype { get; init; }
    public required string Kind { get; init; }
    public required string Attack { get; init; }
    public double Hp { get; init; }
    public double Speed { get; init; }
    public double Damage { get; init; }
    public double Height { get; init; }
    public int Score { get; init; }
    public double? Hover { get; init; }
    public bool? Armed { get; init; }
    public string? Projectile { get; init; }
    public string? Tint { get; init; }
    public string? Minion { get; init; }
}

public sealed record WeakPointDef { public required string Bone { get; init; } public required double[] At { get; init; } public double Radius { get; init; } }

public sealed record BossPhaseDef
{
    public required Text Name { get; init; }
    public double Share { get; init; }
    public required string[] Attacks { get; init; }
    public required WeakPointDef[] WeakPoints { get; init; }
    public double Open { get; init; }
    public double Tempo { get; init; }
    public string? Model { get; init; }
    public string[]? Minions { get; init; }
    public string? Projectile { get; init; }
}

public sealed record BossDef
{
    public required string Id { get; init; }
    public required Text Name { get; init; }
    public required Text Title { get; init; }
    public required string Model { get; init; }
    public string Rig { get; init; } = "humanoid";
    public required string Kind { get; init; }
    public double Hp { get; init; }
    public double Height { get; init; }
    public double Distance { get; init; }
    public double? Hover { get; init; }
    public double Damage { get; init; }
    public int Score { get; init; }
    public required BossPhaseDef[] Phases { get; init; }
    public bool Finisher { get; init; }
    public required Text Intro { get; init; }
    public required Text Defeat { get; init; }
}

public sealed record SpawnSocket { public required string Id { get; init; } public required double[] At { get; init; } public string? Cover { get; init; } public required string Entry { get; init; } }
public sealed record SpawnEntry { public required string Type { get; init; } public required string Spawn { get; init; } public double? Delay { get; init; } }
public sealed record BranchOption { public required string Id { get; init; } public required Text Label { get; init; } public required string Rail { get; init; } }

public sealed record EncounterDef
{
    public double Time { get; init; }
    public required string Type { get; init; }
    public int? MaxActive { get; init; }
    public SpawnEntry[]? Enemies { get; init; }
    public SpawnEntry[]? Props { get; init; }
    public SpawnEntry[]? Civilians { get; init; }
    public SpawnEntry[]? Pickups { get; init; }
    public string? Event { get; init; }
    public string? BossId { get; init; }
    public string? Enemy { get; init; }
    public string? Line { get; init; }
    public string? Branch { get; init; }
    public BranchOption[]? Options { get; init; }
    public double? Duration { get; init; }
}

public sealed record CollectibleDef { public required string Id { get; init; } public required Text Name { get; init; } public required string Spawn { get; init; } public double Time { get; init; } }

public sealed record LevelDef
{
    public required string Id { get; init; }
    public int Number { get; init; }
    public required Text Name { get; init; }
    public int Chapter { get; init; }
    public Text Brief { get; init; } = Text.Empty;
    public required string Environment { get; init; }
    public required string RailPath { get; init; }
    public string Difficulty { get; init; } = "normal";
    public required string Music { get; init; }
    public double Horror { get; init; }
    public CollectibleDef? Collectible { get; init; }
    public required EncounterDef[] Encounters { get; init; }
}

public sealed record RailDef { public required string Id { get; init; } public double Duration { get; init; } public double EyeHeight { get; init; } public required double[][] Points { get; init; } }
public sealed record ChapterDef { public int Number { get; init; } public required Text Name { get; init; } }
public sealed record MutatorDef { public required Text Name { get; init; } public required Text Text { get; init; } }
public sealed record LineDef { public required string Speaker { get; init; } public required Text Text { get; init; } }

public sealed record ChallengeDef
{
    public required string Id { get; init; }
    public required Text Name { get; init; }
    public required string Level { get; init; }
    public required string[] Mutators { get; init; }
    /// <summary>score, accuracy, combo or time.</summary>
    public required string Metric { get; init; }
    /// <summary>Bronze, silver and gold thresholds. For <c>time</c> lower is better.</summary>
    public required double[] Medals { get; init; }
}

public sealed record WeaponDef
{
    public required string Id { get; init; }
    public required Text Name { get; init; }
    public string Class { get; init; } = "";
    public required string Model { get; init; }
    public required string Sound { get; init; }
    public required string Element { get; init; }
    public double Damage { get; init; }
    public double FireRate { get; init; }
    public int Magazine { get; init; }
    public double Reload { get; init; }
    public double Spread { get; init; }
    public int Pellets { get; init; }
    public bool Automatic { get; init; }
    public double Crit { get; init; }
    public double? Splash { get; init; }
    public int? Chain { get; init; }
    public int Price { get; init; }
    public Text Description { get; init; } = Text.Empty;
}

public sealed record CharacterDef
{
    public required string Id { get; init; }
    public required string Name { get; init; }
    public required Text Alias { get; init; }
    public required Text Style { get; init; }
    public required string Special { get; init; }
    public required Text SpecialName { get; init; }
    public required Text SpecialText { get; init; }
    public int MaxHealth { get; init; }
    public double HeadshotBonus { get; init; }
    public double SpiritBonus { get; init; }
    public double FearResist { get; init; }
    public double CoverBonus { get; init; }
    public required string[] Loadout { get; init; }
    /// <summary>Campaign level that must be cleared first; 0 means available from the start.</summary>
    public int Unlock { get; init; }
    public required Text Quote { get; init; }
}
