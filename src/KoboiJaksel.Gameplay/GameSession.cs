using KoboiJaksel.Content;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Rules;

namespace KoboiJaksel.Gameplay;

public enum SessionState { Loading, Running, Down, Complete }

public sealed record StageResult(LevelDef Level, MissionStats Stats, RankReport Report, RankTargets Targets, long Score, int CoinsFound, IReadOnlyList<string> Collectibles, IReadOnlyList<string> Defeated, IReadOnlyList<PlayerScore> Players, int Wave, bool Cleared);

/// <summary>
/// Rules side of one mission. The renderer reports what happened; this class decides what it is worth, whether the
/// difficulty should shift, and how the mission is graded.
/// </summary>
public sealed class GameSession
{
    private readonly DynamicDifficulty? _dynamic;
    private readonly RankTargets _targets;
    private readonly HashSet<string> _defeated = [];

    public GameSession(RunPlan plan, int stage, MissionConfig config, bool dynamicDifficulty)
    {
        Plan = plan; StageIndex = stage; Config = config;
        Score = new ScoreKeeper(config.Players.Length, config.Players.Max(p => p.MaxHealth));
        _targets = MissionFactory.Targets(config);
        if (dynamicDifficulty && !plan.Ranked) _dynamic = new DynamicDifficulty(config.Difficulty);
    }

    public RunPlan Plan { get; }
    public int StageIndex { get; }
    public MissionConfig Config { get; }
    public ScoreKeeper Score { get; }
    public Vitals Vitals { get; private set; } = new();
    public SessionState State { get; private set; }
    public double Pressure => _dynamic?.Pressure ?? 0;
    public bool HasNextStage => StageIndex + 1 < Plan.Stages.Count;

    /// <returns>New difficulty for the renderer, or null when nothing changes.</returns>
    public DifficultySettings? Process(FrameBatch batch)
    {
        Vitals = batch.Vitals;
        if (State == SessionState.Loading) State = SessionState.Running;
        var now = batch.Vitals.Time;
        foreach (var e in batch.Events)
        {
            Score.Apply(e, now);
            _dynamic?.Observe(e);
            switch (e.Type)
            {
                case "defeat" or "boss_down" when e.Id is not null: _defeated.Add(e.Id); break;
                case "player_down": State = SessionState.Down; break;
                case "level_complete": State = SessionState.Complete; break;
            }
        }
        Score.Tick(now);
        return State == SessionState.Running ? _dynamic?.Update(now, Score.Combo.Count, Vitals.MaxHealth) : null;
    }

    public void Continue()
    {
        if (State != SessionState.Down) return;
        Score.Continue();
        State = SessionState.Running;
    }

    public StageResult Result()
    {
        var stats = Score.Stats(Vitals.Time);
        return new StageResult(Config.Level, stats, RankCalculator.Evaluate(stats, _targets), _targets, Score.Score, Score.CoinsFound, Score.Collectibles, [.. _defeated], Score.Players, Score.Wave, State == SessionState.Complete);
    }
}
