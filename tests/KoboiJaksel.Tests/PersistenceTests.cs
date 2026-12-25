using KoboiJaksel.Content;
using KoboiJaksel.Core;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Core.Rules;
using KoboiJaksel.Gameplay;
using KoboiJaksel.Persistence;
using Microsoft.Data.Sqlite;

namespace KoboiJaksel.Tests;

public sealed class PersistenceTests : IDisposable
{
    private readonly string _path = Path.Combine(Path.GetTempPath(), $"koboi-{Guid.NewGuid():N}.db");
    public void Dispose() { SqliteConnection.ClearAllPools(); foreach (var f in new[] { "", "-wal", "-shm" }) File.Delete(_path + f); }

    [Fact]
    public async Task A_profile_survives_a_restart()
    {
        var p = new Profile { Name = "Citra", Coins = 1234, Collectibles = ["miniatur_monas"], Levels = { ["jakarta_sudirman_01"] = new LevelRecord { Score = 99, Rank = Rank.SSS } }, Upgrades = { ["bang_jago"] = new() { [UpgradeStat.Crit] = 3 } } };
        p.Settings.Language = Language.En;
        p.Settings.Renderer = p.Settings.Renderer with { Quality = "high", Calibration = [1, 0, 0, 0, 1, 0, 0, 0, 1] };
        await new SqliteStore(_path).SaveAsync(p);
        await new SqliteStore(_path).SaveAsync(p);
        var back = await new SqliteStore(_path).LoadAsync();
        Assert.Equal(GameJson.Write(p), GameJson.Write(back!));
        Assert.Equal(Rank.SSS, back!.Levels["jakarta_sudirman_01"].Rank);
    }

    [Fact]
    public async Task Leaderboards_are_sorted_and_separate()
    {
        var s = new SqliteStore(_path);
        foreach (var (board, score) in new[] { ("a", 10L), ("a", 30), ("b", 99), ("a", 20) }) await s.SubmitAsync(new ScoreEntry { Board = board, Name = "x", Score = score, Rank = "A", Character = "jaka" });
        Assert.Equal([30, 20], (await s.TopAsync("a", 2)).Select(e => e.Score));
        Assert.Empty(await s.TopAsync("c'; DROP TABLE scores; --", 5));
        Assert.Single(await s.TopAsync("b", 5));
    }

    [Fact]
    public async Task Custom_levels_keep_both_languages()
    {
        ILevelStore s = new SqliteStore(_path);
        var level = GameContent.Default.Level(3) with { Id = "buatan_sendiri" };
        await s.SaveAsync(level);
        var back = Assert.Single(await s.AllAsync());
        Assert.Equal(level.Name, back.Name);
        Assert.Equal(GameJson.Write(level), GameJson.Write(back));
        await s.DeleteAsync(level.Id);
        Assert.Empty(await s.AllAsync());
    }
}
