using System.Collections.Frozen;
using System.Reflection;
using System.Text.Json;
using KoboiJaksel.Core;
using KoboiJaksel.Core.Contracts;

namespace KoboiJaksel.Content;

/// <summary>Read-only catalogue of everything in <c>Data/</c>. Levels, rails and environments are parsed on first use.</summary>
public sealed class GameContent
{
    private static readonly Lazy<GameContent> Shared = new(() => new GameContent());
    public static GameContent Default => Shared.Value;

    private static readonly Assembly Source = typeof(GameContent).Assembly;
    private readonly Dictionary<string, RailDef> _rails = [];
    private readonly Dictionary<string, JsonElement> _environments = [];
    private readonly Lazy<IReadOnlyList<LevelDef>> _levels;

    public GameContent()
    {
        Enemies = Load<EnemyDef[]>("enemies").ToFrozenDictionary(x => x.Id);
        Bosses = Load<BossDef[]>("bosses").ToFrozenDictionary(x => x.Id);
        Weapons = Load<WeaponDef[]>("weapons");
        Characters = Load<CharacterDef[]>("characters");
        Spawns = Load<SpawnSocket[]>("spawns").ToFrozenDictionary(x => x.Id);
        Challenges = Load<ChallengeDef[]>("challenges");
        Chapters = Load<ChapterDef[]>("chapters");
        Mutators = Load<Dictionary<string, MutatorDef>>("mutators").ToFrozenDictionary();
        Lines = Load<Dictionary<string, LineDef>>("lines").ToFrozenDictionary();
        _levels = new(() => [.. Names("levels/").Select(Load<LevelDef>).OrderBy(l => l.Number)]);
    }

    public FrozenDictionary<string, EnemyDef> Enemies { get; }
    public FrozenDictionary<string, BossDef> Bosses { get; }
    public IReadOnlyList<WeaponDef> Weapons { get; }
    public IReadOnlyList<CharacterDef> Characters { get; }
    public FrozenDictionary<string, SpawnSocket> Spawns { get; }
    public IReadOnlyList<ChallengeDef> Challenges { get; }
    public IReadOnlyList<ChapterDef> Chapters { get; }
    public FrozenDictionary<string, MutatorDef> Mutators { get; }
    public FrozenDictionary<string, LineDef> Lines { get; }
    public IReadOnlyList<LevelDef> Levels => _levels.Value;
    public static IEnumerable<string> RailIds => Names("rails/").Select(n => n["rails/".Length..]);
    public static IEnumerable<string> EnvironmentIds => Names("environments/").Select(n => n["environments/".Length..]);

    public LevelDef Level(string id) => Levels.FirstOrDefault(l => l.Id == id) ?? throw new KeyNotFoundException($"Unknown level '{id}'.");
    public LevelDef Level(int number) => Levels[number - 1];
    public WeaponDef Weapon(string id) => Weapons.FirstOrDefault(w => w.Id == id) ?? throw new KeyNotFoundException($"Unknown weapon '{id}'.");
    public CharacterDef Character(string id) => Characters.FirstOrDefault(c => c.Id == id) ?? Characters[0];
    public BossDef BossOf(LevelDef level) => Bosses[level.Encounters.Last(e => e.Type == "boss").BossId!];

    public RailDef Rail(string id) { lock (_rails) { if (!_rails.TryGetValue(id, out var r)) _rails[id] = r = Load<RailDef>("rails/" + id); return r; } }
    public JsonElement Environment(string id) { lock (_environments) { if (!_environments.TryGetValue(id, out var e)) _environments[id] = e = Load<JsonElement>("environments/" + id); return e; } }

    private static IEnumerable<string> Names(string prefix) => Source.GetManifestResourceNames().Where(n => n.StartsWith(prefix, StringComparison.Ordinal)).Order(StringComparer.Ordinal);
    private static T Load<T>(string name)
    {
        using var s = Source.GetManifestResourceStream(name) ?? throw new KeyNotFoundException($"Content file '{name}.json' does not exist.");
        try { return GameJson.Read<T>(s); } catch (JsonException e) { throw new JsonException($"{name}.json: {e.Message}", e); }
    }
}
