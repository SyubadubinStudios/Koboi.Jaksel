using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;

namespace KoboiJaksel.Gameplay;

/// <summary>Where saves live: SQLite on the desktop, browser storage on the web.</summary>
public interface IProfileStore
{
    Task<Profile?> LoadAsync();
    Task SaveAsync(Profile profile);
}

public interface ILeaderboard
{
    Task<IReadOnlyList<ScoreEntry>> TopAsync(string board, int count);
    Task SubmitAsync(ScoreEntry entry);
}

/// <summary>Levels made in the level editor.</summary>
public interface ILevelStore
{
    Task<IReadOnlyList<LevelDef>> AllAsync();
    Task SaveAsync(LevelDef level);
    Task DeleteAsync(string id);
}
