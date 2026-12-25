using System.Text.Json;

namespace KoboiJaksel.Core.Contracts;

public sealed record PlayerConfig
{
    public required string Character { get; init; }
    public required string Special { get; init; }
    public double MaxHealth { get; init; }
    public double HeadshotBonus { get; init; }
    public double SpiritBonus { get; init; }
    public double FearResist { get; init; }
    public double CoverBonus { get; init; }
    public required WeaponDef[] Weapons { get; init; }
    /// <summary>Weapon finish as #rrggbb.</summary>
    public string? Finish { get; init; }
}

public sealed record DifficultySettings
{
    public double EnemyDamage { get; init; } = 1;
    public double EnemyAccuracy { get; init; } = 0.8;
    public double EnemyHealth { get; init; } = 1;
    public double Telegraph { get; init; } = 1;
    public int Attackers { get; init; } = 2;
}

/// <summary>Everything the renderer needs to run one mission without asking C# again.</summary>
public sealed record MissionConfig
{
    public required string MissionId { get; init; }
    public required string Mode { get; init; }
    public uint Seed { get; init; }
    public required string Language { get; init; }
    public required LevelDef Level { get; init; }
    public required Dictionary<string, RailDef> Rails { get; init; }
    public required JsonElement Environment { get; init; }
    public required Dictionary<string, SpawnSocket> Spawns { get; init; }
    public required Dictionary<string, EnemyDef> Enemies { get; init; }
    public required Dictionary<string, BossDef> Bosses { get; init; }
    public required PlayerConfig[] Players { get; init; }
    public required DifficultySettings Difficulty { get; init; }
    public required string[] Mutators { get; init; }
    public string[]? SurvivalPool { get; init; }
    /// <summary>Seconds along the rail to start at. Boss Rush uses it to begin at the arena.</summary>
    public double? StartTime { get; init; }
    public bool? Autopilot { get; init; }
}

/// <summary>Joins the renderer to a co-op room. The realtime stream goes straight from the renderer to the hub.</summary>
public sealed record CoopOptions { public required string Url { get; init; } public required string Room { get; init; } public required string Token { get; init; } public bool Host { get; init; } public int Index { get; init; } }

/// <summary>One discrete thing that happened in the simulation.</summary>
public sealed record GameEvent
{
    public required string Type { get; init; }
    public int Player { get; init; }
    public string? Id { get; init; }
    public string? Zone { get; init; }
    public double? Value { get; init; }
    public double? Extra { get; init; }
    public bool? Flag { get; init; }
}

public sealed record PlayerVitals { public int Ammo { get; init; } public int Magazine { get; init; } public string Weapon { get; init; } = ""; public double Special { get; init; } public bool Reloading { get; init; } public bool SpecialActive { get; init; } }
public sealed record BossVitals { public string Id { get; init; } = ""; public double Health { get; init; } public int Phase { get; init; } public int Phases { get; init; } public bool Open { get; init; } }

public sealed record Vitals
{
    public double Health { get; init; }
    public double MaxHealth { get; init; }
    public double Cover { get; init; }
    public bool InCover { get; init; }
    public double Fear { get; init; }
    public double Progress { get; init; }
    public string State { get; init; } = "intro";
    public PlayerVitals[] Players { get; init; } = [];
    public BossVitals? Boss { get; init; }
    public double Time { get; init; }
}

/// <summary>Sent about 15 times a second: what happened, plus the numbers the HUD shows. Never transforms.</summary>
public sealed record FrameBatch { public GameEvent[] Events { get; init; } = []; public Vitals Vitals { get; init; } = new(); }

public sealed record RendererSettings
{
    public string Quality { get; init; } = "medium";
    public bool DynamicResolution { get; init; } = true;
    public bool ForceWebGL { get; init; }
    public double Master { get; init; } = 0.8;
    public double Music { get; init; } = 0.6;
    public double Sfx { get; init; } = 0.9;
    public double Voice { get; init; } = 0.9;
    public double Shake { get; init; } = 0.8;
    public bool Flashes { get; init; } = true;
    public double Sensitivity { get; init; } = 1;
    public double AimAssist { get; init; } = 0.5;
    public string Crosshair { get; init; } = "classic";
    public bool Subtitles { get; init; } = true;
    public double[]? Calibration { get; init; }
    public bool ShowFps { get; init; }
}
