using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Rules;

namespace KoboiJaksel.Core.Profiles;

public sealed record LevelRecord { public long Score { get; init; } public Rank Rank { get; init; } public double Seconds { get; init; } public int Combo { get; init; } public int Clears { get; init; } }
public sealed record ChallengeRecord { public double Best { get; init; } /** <summary>0 none, 1 bronze, 2 silver, 3 gold.</summary> */ public int Medal { get; init; } }

/// <summary>Options of the cabinet build, set in the operator screen.</summary>
public sealed record OperatorSettings
{
    public bool FreePlay { get; set; } = true;
    public int CoinsPerCredit { get; set; } = 1;
    public int ContinueSeconds { get; set; } = 10;
    public int AttractAfterSeconds { get; set; } = 25;
    public DifficultyPreset Difficulty { get; set; } = DifficultyPreset.Normal;
}

public sealed record GameSettings
{
    public Language Language { get; set; } = Language.Id;
    public DifficultyPreset Difficulty { get; set; } = DifficultyPreset.Normal;
    public bool DynamicDifficulty { get; set; } = true;
    public bool ReducedMotion { get; set; }
    public string ServerUrl { get; set; } = "";
    public RendererSettings Renderer { get; set; } = new();
    public OperatorSettings Operator { get; set; } = new();
}

/// <summary>Everything saved for one player. Stored as a single JSON document.</summary>
public sealed record Profile
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public string Name { get; set; } = "KOBOI";
    public string Character { get; set; } = "jaka";
    public int Coins { get; set; }
    public int Xp { get; set; }
    public string Finish { get; set; } = "standar";
    public HashSet<string> Weapons { get; set; } = ["bang_jago", "cabe_rawit", "ketoprak_blaster"];
    public string[] Loadout { get; set; } = ["bang_jago", "cabe_rawit", "ketoprak_blaster"];
    public Dictionary<string, Dictionary<UpgradeStat, int>> Upgrades { get; set; } = [];
    public Dictionary<string, LevelRecord> Levels { get; set; } = [];
    public Dictionary<string, ChallengeRecord> Challenges { get; set; } = [];
    public Dictionary<string, long> Best { get; set; } = [];
    public HashSet<string> Collectibles { get; set; } = [];
    public HashSet<string> Defeated { get; set; } = [];
    public bool TutorialSeen { get; set; }
    public GameSettings Settings { get; set; } = new();

    public int Level => Progression.LevelFor(Xp);
}

public static class Progression
{
    /// <summary>XP to go from <paramref name="level"/> to the next one.</summary>
    public static int XpFor(int level) => 400 + (level - 1) * 150;

    public static int LevelFor(int xp) { var level = 1; while (xp >= XpFor(level)) { xp -= XpFor(level); level++; } return level; }
    public static (int Into, int Needed) Progress(int xp) { var level = 1; while (xp >= XpFor(level)) { xp -= XpFor(level); level++; } return (xp, XpFor(level)); }

    public static int RankCoins(Rank rank) => rank switch { Rank.SSS => 800, Rank.SS => 500, Rank.S => 350, Rank.A => 200, Rank.B => 100, Rank.C => 50, _ => 0 };
}

/// <summary>Weapon finishes, unlocked by player level.</summary>
public sealed record Finish(string Id, Text Name, string Color, int Level)
{
    public static readonly Finish[] All =
    [
        new("standar", new("Standar pabrik", "Factory standard"), "#ffffff", 1), new("batik", new("Cokelat batik", "Batik brown"), "#b9743c", 3), new("stabilo", new("Merah muda stabilo", "Highlighter pink"), "#ff6fb0", 5),
        new("angkot", new("Hijau angkot", "Angkot green"), "#4fc06a", 8), new("transjakarta", new("Biru koridor", "Corridor blue"), "#5f8dff", 11), new("sultan", new("Emas sultan", "Sultan gold"), "#ffc93c", 15), new("glitch", new("Ungu glitch", "Glitch violet"), "#b07bff", 20),
    ];
    public static Finish Get(string id) => All.FirstOrDefault(f => f.Id == id) ?? All[0];
}

public sealed record ScoreEntry { public string Board { get; init; } = ""; public string Name { get; init; } = ""; public long Score { get; init; } public string Rank { get; init; } = ""; public string Character { get; init; } = ""; public DateTime At { get; init; } }
