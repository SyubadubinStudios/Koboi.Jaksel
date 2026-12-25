using System.Net.Http.Json;
using KoboiJaksel.Core;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Gameplay;

namespace KoboiJaksel.Blazor.Services;

/// <summary>Optional online leaderboard. Every failure is silent to the game: local scores always work.</summary>
public sealed class OnlineScores(HttpClient http, HostInfo host)
{
    public string BaseUrl { get; private set; } = "";
    public bool Connected { get; private set; }
    public string HubUrl => BaseUrl + "/hub/coop";

    public async Task ConnectAsync(string configured)
    {
        BaseUrl = (configured.Length > 0 ? configured : host.Origin ?? "").TrimEnd('/');
        Connected = false;
        if (!Uri.TryCreate(BaseUrl, UriKind.Absolute, out var uri) || uri.Scheme is not ("http" or "https")) return;
        try
        {
            using var cts = new CancellationTokenSource(TimeSpan.FromSeconds(4));
            var r = await http.GetAsync(new Uri(BaseUrl + "/api/health"), cts.Token);
            Connected = r.IsSuccessStatusCode && r.Content.Headers.ContentType?.MediaType == "application/json";
        }
        catch (Exception e) when (e is HttpRequestException or OperationCanceledException) { }
    }

    public async Task<IReadOnlyList<ScoreEntry>?> TopAsync(string board, int count)
    {
        if (!Connected) return null;
        try { return await http.GetFromJsonAsync(new Uri($"{BaseUrl}/api/scores/{board}?count={count}"), GameJsonContext.Default.ListScoreEntry); }
        catch (Exception e) when (e is HttpRequestException or OperationCanceledException or System.Text.Json.JsonException) { return null; }
    }

    public async Task<bool> SubmitAsync(ScoreEntry entry)
    {
        if (!Connected) return false;
        try { return (await http.PostAsJsonAsync(new Uri(BaseUrl + "/api/scores"), entry, GameJsonContext.Default.ScoreEntry)).IsSuccessStatusCode; }
        catch (Exception e) when (e is HttpRequestException or OperationCanceledException) { return false; }
    }
}
