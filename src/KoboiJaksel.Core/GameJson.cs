using System.Text.Json;
using System.Text.Json.Serialization;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;

namespace KoboiJaksel.Core;

/// <summary>Source-generated metadata: no reflection, so the WebAssembly build can be trimmed safely.</summary>
[JsonSourceGenerationOptions(PropertyNamingPolicy = JsonKnownNamingPolicy.CamelCase, DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull, GenerationMode = JsonSourceGenerationMode.Metadata, UseStringEnumConverter = true)]
[JsonSerializable(typeof(MissionConfig))]
[JsonSerializable(typeof(FrameBatch))]
[JsonSerializable(typeof(CoopOptions))]
[JsonSerializable(typeof(RendererSettings))]
[JsonSerializable(typeof(DifficultySettings))]
[JsonSerializable(typeof(Profile))]
[JsonSerializable(typeof(List<ScoreEntry>))]
[JsonSerializable(typeof(ScoreEntry))]
[JsonSerializable(typeof(LevelDef))]
[JsonSerializable(typeof(RailDef))]
[JsonSerializable(typeof(EnemyDef[]))]
[JsonSerializable(typeof(BossDef[]))]
[JsonSerializable(typeof(WeaponDef[]))]
[JsonSerializable(typeof(CharacterDef[]))]
[JsonSerializable(typeof(SpawnSocket[]))]
[JsonSerializable(typeof(ChallengeDef[]))]
[JsonSerializable(typeof(ChapterDef[]))]
[JsonSerializable(typeof(Dictionary<string, MutatorDef>))]
[JsonSerializable(typeof(Dictionary<string, LineDef>))]
[JsonSerializable(typeof(Ticket))]
[JsonSerializable(typeof(RoomInfo))]
[JsonSerializable(typeof(JsonElement))]
public sealed partial class GameJsonContext : JsonSerializerContext;

public static class GameJson
{
    /// <summary>For content files, saves and the level editor: text keeps both languages.</summary>
    public static readonly JsonSerializerOptions Content = Create(null, false);
    public static readonly JsonSerializerOptions Pretty = Create(null, true);
    private static readonly JsonSerializerOptions Indonesian = Create(Language.Id, false), English = Create(Language.En, false);

    /// <summary>For the renderer: text is reduced to one language.</summary>
    public static JsonSerializerOptions For(Language language) => language == Language.En ? English : Indonesian;

    public static string Write<T>(T value, JsonSerializerOptions? options = null) => JsonSerializer.Serialize(value, (System.Text.Json.Serialization.Metadata.JsonTypeInfo<T>)(options ?? Content).GetTypeInfo(typeof(T)));
    public static T Read<T>(string json) => JsonSerializer.Deserialize(json, (System.Text.Json.Serialization.Metadata.JsonTypeInfo<T>)Content.GetTypeInfo(typeof(T))) ?? throw new JsonException($"Empty {typeof(T).Name} document.");
    public static T Read<T>(Stream json) => JsonSerializer.Deserialize(json, (System.Text.Json.Serialization.Metadata.JsonTypeInfo<T>)Content.GetTypeInfo(typeof(T))) ?? throw new JsonException($"Empty {typeof(T).Name} document.");

    private static JsonSerializerOptions Create(Language? language, bool indented)
    {
        var o = new JsonSerializerOptions(GameJsonContext.Default.Options) { WriteIndented = indented, NewLine = "\n", Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping, TypeInfoResolver = GameJsonContext.Default };
        o.Converters.Add(new TextConverter(language));
        o.MakeReadOnly();
        return o;
    }
}
