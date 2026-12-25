using System.Text.Json;
using System.Text.Json.Serialization;

namespace KoboiJaksel.Core.Contracts;

public enum Language { Id, En }

/// <summary>A player-facing string in both languages. Content files store <c>{ "id": …, "en": … }</c>.</summary>
public sealed record Text(string Id, string En)
{
    public static readonly Text Empty = new("", "");
    public string In(Language language) => language == Language.En && En.Length > 0 ? En : Id;
    public override string ToString() => Id;
}

/// <summary>
/// Writes both languages for content files, or a single string when a language is given. The renderer only
/// ever receives the player's language, so it needs no localisation of its own.
/// </summary>
public sealed class TextConverter(Language? language) : JsonConverter<Text>
{
    public override Text Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options)
    {
        if (reader.TokenType == JsonTokenType.String) { var s = reader.GetString()!; return new Text(s, s); }
        if (reader.TokenType != JsonTokenType.StartObject) throw new JsonException("Expected a string or an { id, en } object.");
        string id = "", en = "";
        while (reader.Read() && reader.TokenType != JsonTokenType.EndObject)
        {
            var name = reader.GetString();
            reader.Read();
            if (name == "id") id = reader.GetString() ?? ""; else if (name == "en") en = reader.GetString() ?? ""; else reader.Skip();
        }
        return new Text(id, en);
    }

    public override void Write(Utf8JsonWriter writer, Text value, JsonSerializerOptions options)
    {
        if (language is { } l) { writer.WriteStringValue(value.In(l)); return; }
        writer.WriteStartObject();
        writer.WriteString("id", value.Id);
        writer.WriteString("en", value.En);
        writer.WriteEndObject();
    }
}
