using KoboiJaksel.Core;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Gameplay;
using Microsoft.JSInterop;

namespace KoboiJaksel.Web;

/// <summary>Saves in the browser's localStorage, using the same JSON documents as the desktop database.</summary>
internal sealed class BrowserStore(IJSRuntime js) : IProfileStore, ILeaderboard, ILevelStore
{
    private const string ProfileKey = "koboi.profile", ScoresKey = "koboi.scores", LevelPrefix = "koboi.level.";
    private const int KeepPerBoard = 50;

    public async Task<Profile?> LoadAsync() => await Get(ProfileKey) is { } json ? GameJson.Read<Profile>(json) : null;
    public Task SaveAsync(Profile profile) => Set(ProfileKey, GameJson.Write(profile));

    public async Task<IReadOnlyList<ScoreEntry>> TopAsync(string board, int count) => [.. (await Scores()).Where(e => e.Board == board).OrderByDescending(e => e.Score).Take(count)];
    public async Task SubmitAsync(ScoreEntry entry)
    {
        var all = await Scores();
        all.Add(entry);
        await Set(ScoresKey, GameJson.Write(all.GroupBy(e => e.Board).SelectMany(g => g.OrderByDescending(e => e.Score).Take(KeepPerBoard)).ToList()));
    }
    private async Task<List<ScoreEntry>> Scores() => await Get(ScoresKey) is { } json ? GameJson.Read<List<ScoreEntry>>(json) : [];

    async Task<IReadOnlyList<LevelDef>> ILevelStore.AllAsync()
    {
        var levels = new List<LevelDef>();
        var count = await js.GetValueAsync<int>("localStorage.length");
        for (var i = 0; i < count; i++)
            if (await js.InvokeAsync<string?>("localStorage.key", i) is { } key && key.StartsWith(LevelPrefix, StringComparison.Ordinal) && await Get(key) is { } json) levels.Add(GameJson.Read<LevelDef>(json));
        return levels;
    }
    Task ILevelStore.SaveAsync(LevelDef level) => Set(LevelPrefix + level.Id, GameJson.Write(level));
    Task ILevelStore.DeleteAsync(string id) => js.InvokeVoidAsync("localStorage.removeItem", LevelPrefix + id).AsTask();

    private ValueTask<string?> Get(string key) => js.InvokeAsync<string?>("localStorage.getItem", key);
    private Task Set(string key, string value) => js.InvokeVoidAsync("localStorage.setItem", key, value).AsTask();
}
