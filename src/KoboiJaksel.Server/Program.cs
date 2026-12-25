using System.Text.RegularExpressions;
using System.Threading.RateLimiting;
using KoboiJaksel.Content;
using KoboiJaksel.Core;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Core.Rules;
using KoboiJaksel.Gameplay;
using KoboiJaksel.Persistence;
using KoboiJaksel.Server;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddSingleton(GameContent.Default);
builder.Services.AddSingleton<RoomRegistry>();
builder.Services.AddSingleton<ILeaderboard>(_ => new SqliteStore(builder.Configuration["Database"] ?? Path.Combine(builder.Environment.ContentRootPath, "data", "server.db")));
builder.Services.ConfigureHttpJsonOptions(o => o.SerializerOptions.TypeInfoResolverChain.Insert(0, GameJsonContext.Default));
builder.Services.AddSignalR(o => { o.MaximumReceiveMessageSize = 512 * 1024; o.EnableDetailedErrors = builder.Environment.IsDevelopment(); }).AddJsonProtocol(o => o.PayloadSerializerOptions.TypeInfoResolverChain.Insert(0, GameJsonContext.Default));
builder.Services.AddRateLimiter(o =>
{
    o.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
    o.AddPolicy("scores", c => RateLimitPartition.GetFixedWindowLimiter(c.Connection.RemoteIpAddress?.ToString() ?? "local", _ => new FixedWindowRateLimiterOptions { PermitLimit = 20, Window = TimeSpan.FromMinutes(1) }));
});
// The desktop apps call from their own origin. Nothing here uses cookies, so any origin may call without credentials.
builder.Services.AddCors(o => o.AddDefaultPolicy(p => p.AllowAnyHeader().AllowAnyMethod().AllowAnyOrigin()));

var app = builder.Build();
app.UseCors();
app.UseRateLimiter();

app.MapGet("/api/health", () => Results.Ok("ok"));
app.MapGet("/api/scores/{board}", async (string board, int? count, ILeaderboard scores) => Boards.Valid(board) ? Results.Ok((await scores.TopAsync(board, Math.Clamp(count ?? 20, 1, 100))).ToList()) : Results.BadRequest());
app.MapPost("/api/scores", async (ScoreEntry e, ILeaderboard scores, GameContent content) =>
{
    if (!Boards.Valid(e.Board) || e.Score is < 0 or > 5_000_000 || !Enum.TryParse<Rank>(e.Rank, out _)) return Results.BadRequest();
    await scores.SubmitAsync(e with { Name = Names.Clean(e.Name), Character = content.Character(e.Character).Id });
    return Results.NoContent();
}).RequireRateLimiting("scores");
app.MapHub<CoopHub>("/hub/coop");

app.MapStaticAssets();
app.MapFallbackToFile("index.html");
app.Run();

namespace KoboiJaksel.Server
{
    public static partial class Boards
    {
        [GeneratedRegex(@"^[a-z_]{3,20}(:[a-z0-9_\-]{1,60})?$")] private static partial Regex Pattern { get; }
        public static bool Valid(string board) => Pattern.IsMatch(board);
    }

    public static partial class Names
    {
        [GeneratedRegex(@"[^\p{L}\p{N} _\-\.]")] private static partial Regex Unwanted { get; }
        public static string Clean(string name) { var s = Unwanted.Replace(name, "").Trim(); return s.Length == 0 ? "KOBOI" : s[..Math.Min(s.Length, 16)]; }
    }
}

public partial class Program;
