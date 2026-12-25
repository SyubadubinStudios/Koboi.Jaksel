using System.Globalization;
using KoboiJaksel.Core;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Gameplay;
using Microsoft.Data.Sqlite;

namespace KoboiJaksel.Persistence;

/// <summary>One SQLite file for saves, scores and custom levels. Used by the desktop hosts and the server.</summary>
public sealed class SqliteStore : IProfileStore, ILeaderboard, ILevelStore
{
    private const int KeepPerBoard = 500;
    private readonly string _connection;

    public SqliteStore(string path)
    {
        if (Path.GetDirectoryName(Path.GetFullPath(path)) is { } folder) Directory.CreateDirectory(folder);
        _connection = new SqliteConnectionStringBuilder { DataSource = path, Mode = SqliteOpenMode.ReadWriteCreate, DefaultTimeout = 10 }.ToString();
        using var c = new SqliteConnection(_connection);
        c.Open();
        using var cmd = c.CreateCommand();
        cmd.CommandText = """
            PRAGMA journal_mode = WAL;
            CREATE TABLE IF NOT EXISTS profiles (id TEXT PRIMARY KEY, json TEXT NOT NULL, updated TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS scores (id INTEGER PRIMARY KEY, board TEXT NOT NULL, name TEXT NOT NULL, score INTEGER NOT NULL, rank TEXT NOT NULL, character TEXT NOT NULL, at TEXT NOT NULL);
            CREATE INDEX IF NOT EXISTS ix_scores ON scores (board, score DESC);
            CREATE TABLE IF NOT EXISTS levels (id TEXT PRIMARY KEY, json TEXT NOT NULL, updated TEXT NOT NULL);
            """;
        cmd.ExecuteNonQuery();
    }

    /// <summary>Per-user data folder on Windows, macOS and Linux.</summary>
    public static string DefaultPath => Path.Combine(
        Environment.GetEnvironmentVariable("KOBOI_DATA") is { Length: > 0 } custom ? custom
            : Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData, Environment.SpecialFolderOption.Create), "KoboiJaksel"), "koboi.db");

    public async Task<Profile?> LoadAsync()
    {
        var rows = await QueryAsync("SELECT json FROM profiles ORDER BY updated DESC LIMIT 1", r => r.GetString(0));
        return rows.Count == 0 ? null : GameJson.Read<Profile>(rows[0]);
    }

    public Task SaveAsync(Profile profile) => RunAsync("INSERT INTO profiles (id, json, updated) VALUES ($id, $json, $at) ON CONFLICT (id) DO UPDATE SET json = $json, updated = $at", ("$id", profile.Id.ToString()), ("$json", GameJson.Write(profile)), ("$at", Now()));

    public async Task<IReadOnlyList<ScoreEntry>> TopAsync(string board, int count) => await QueryAsync(
        "SELECT board, name, score, rank, character, at FROM scores WHERE board = $board ORDER BY score DESC, id LIMIT $count",
        r => new ScoreEntry { Board = r.GetString(0), Name = r.GetString(1), Score = r.GetInt64(2), Rank = r.GetString(3), Character = r.GetString(4), At = DateTime.Parse(r.GetString(5), CultureInfo.InvariantCulture, DateTimeStyles.RoundtripKind) },
        ("$board", board), ("$count", count));

    public Task SubmitAsync(ScoreEntry entry) => RunAsync("""
        INSERT INTO scores (board, name, score, rank, character, at) VALUES ($board, $name, $score, $rank, $character, $at);
        DELETE FROM scores WHERE board = $board AND id NOT IN (SELECT id FROM scores WHERE board = $board ORDER BY score DESC, id LIMIT $keep);
        """, ("$board", entry.Board), ("$name", entry.Name), ("$score", entry.Score), ("$rank", entry.Rank), ("$character", entry.Character), ("$at", Now()), ("$keep", KeepPerBoard));

    async Task<IReadOnlyList<LevelDef>> ILevelStore.AllAsync() => await QueryAsync("SELECT json FROM levels ORDER BY updated DESC", r => GameJson.Read<LevelDef>(r.GetString(0)));
    Task ILevelStore.SaveAsync(LevelDef level) => RunAsync("INSERT INTO levels (id, json, updated) VALUES ($id, $json, $at) ON CONFLICT (id) DO UPDATE SET json = $json, updated = $at", ("$id", level.Id), ("$json", GameJson.Write(level)), ("$at", Now()));
    Task ILevelStore.DeleteAsync(string id) => RunAsync("DELETE FROM levels WHERE id = $id", ("$id", id));

    private static string Now() => DateTime.UtcNow.ToString("O", CultureInfo.InvariantCulture);

    private async Task RunAsync(string sql, params (string Name, object Value)[] args)
    {
        await using var c = new SqliteConnection(_connection);
        await c.OpenAsync();
        await using var cmd = c.CreateCommand();
        cmd.CommandText = sql;
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        await cmd.ExecuteNonQueryAsync();
    }

    private async Task<List<T>> QueryAsync<T>(string sql, Func<SqliteDataReader, T> map, params (string Name, object Value)[] args)
    {
        await using var c = new SqliteConnection(_connection);
        await c.OpenAsync();
        await using var cmd = c.CreateCommand();
        cmd.CommandText = sql;
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        await using var r = await cmd.ExecuteReaderAsync();
        var rows = new List<T>();
        while (await r.ReadAsync()) rows.Add(map(r));
        return rows;
    }
}
