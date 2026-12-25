using KoboiJaksel.Core.Contracts;

namespace KoboiJaksel.Content;

public sealed record LevelIssue(int Encounter, string Message);

/// <summary>Checks a level the way the renderer will read it. Used by the tests and live in the level editor.</summary>
public static class LevelValidator
{
    public static readonly string[] EncounterTypes = ["enemy_wave", "environment_event", "boss", "duel", "scare", "bonus", "branch", "dialogue"];
    public static readonly string[] Events = ["bus_crash", "statue_fall", "ferris_wheel", "container_drop", "blackout", "train_pass", "wave_surge", "quake", "lightning", "glitch"];
    public static readonly string[] Scares = ["apparition", "mirror", "whisper", "false_end"];
    public static readonly string[] Props = ["gas_melon", "crate", "glass", "gerobak_bakso", "atm", "telolet_bus"];
    public static readonly string[] Pickups = ["coffee", "coin", "ice_tea"];

    public static IReadOnlyList<LevelIssue> Check(LevelDef level, GameContent content)
    {
        var issues = new List<LevelIssue>();
        void Add(int i, string m) => issues.Add(new LevelIssue(i, m));
        if (!GameContent.RailIds.Contains(level.RailPath)) Add(-1, $"Rail '{level.RailPath}' does not exist.");
        if (!GameContent.EnvironmentIds.Contains(level.Environment)) Add(-1, $"Environment '{level.Environment}' does not exist.");
        var duration = GameContent.RailIds.Contains(level.RailPath) ? content.Rail(level.RailPath).Duration : double.MaxValue;
        if (level.Encounters.Length == 0) Add(-1, "The level has no encounters.");
        if (level.Encounters.Count(e => e.Type == "boss") > 1) Add(-1, "A level can hold only one boss.");
        for (var i = 0; i < level.Encounters.Length; i++)
        {
            var e = level.Encounters[i];
            if (!EncounterTypes.Contains(e.Type)) Add(i, $"Unknown encounter type '{e.Type}'.");
            if (e.Time < 0 || e.Time > duration) Add(i, $"Time {e.Time:0.#} is outside the rail (0–{duration:0.#} s).");
            if (i > 0 && e.Time < level.Encounters[i - 1].Time) Add(i, "Encounters must be in time order.");
            foreach (var s in e.Enemies ?? []) if (!content.Enemies.ContainsKey(s.Type)) Add(i, $"Unknown enemy '{s.Type}'.");
            foreach (var s in e.Props ?? []) if (!Props.Contains(s.Type)) Add(i, $"Unknown prop '{s.Type}'.");
            foreach (var s in e.Civilians ?? []) if (!Civilians.Contains(s.Type)) Add(i, $"Unknown civilian '{s.Type}'.");
            foreach (var s in e.Pickups ?? []) if (!Pickups.Contains(s.Type)) Add(i, $"Unknown pickup '{s.Type}'.");
            foreach (var s in (e.Enemies ?? []).Concat(e.Props ?? []).Concat(e.Civilians ?? []).Concat(e.Pickups ?? [])) if (!content.Spawns.ContainsKey(s.Spawn)) Add(i, $"Unknown spawn point '{s.Spawn}'.");
            if (e.Line is { } line && !content.Lines.ContainsKey(line)) Add(i, $"Unknown dialogue line '{line}'.");
            switch (e.Type)
            {
                case "enemy_wave" when e.Enemies is not { Length: > 0 }: Add(i, "A wave needs at least one enemy."); break;
                case "boss" when e.BossId is null || !content.Bosses.ContainsKey(e.BossId): Add(i, $"Unknown boss '{e.BossId}'."); break;
                case "duel" when e.Enemy is null || !content.Enemies.ContainsKey(e.Enemy): Add(i, $"Unknown duel opponent '{e.Enemy}'."); break;
                case "environment_event" when e.Event is null || !Events.Contains(e.Event): Add(i, $"Unknown event '{e.Event}'."); break;
                case "scare" when e.Event is { } scare && !Scares.Contains(scare): Add(i, $"Unknown scare '{scare}'."); break;
                case "branch" when e.Options is not { Length: > 1 }: Add(i, "A branch needs at least two options."); break;
                case "branch": foreach (var o in e.Options!) if (!GameContent.RailIds.Contains(o.Rail)) Add(i, $"Branch rail '{o.Rail}' does not exist."); break;
            }
        }
        return issues;
    }

    public static readonly string[] Civilians = ["tourist", "creator", "vendor", "orangutan"];
}
