using KoboiJaksel.Content;
using KoboiJaksel.Core;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Core.Rules;
using KoboiJaksel.Gameplay;

namespace KoboiJaksel.Blazor.Services;

public enum View { Boot, Menu, Map, Modes, Coop, Armory, Album, Scores, Settings, Calibration, Credits, Editor, Cabinet, Operator, Loading, Playing, Results }

/// <summary>Application state: the saved profile, the current screen and the run in progress.</summary>
public sealed class GameState : IDisposable
{
    private readonly IProfileStore _profiles;
    private readonly ILeaderboard _scores;
    private readonly List<StageResult> _stages = [];
    private IReadOnlyList<PlayerSetup> _players = [];
    private bool _finishing;

    public GameState(GameContent content, IProfileStore profiles, ILeaderboard scores, GameBridge bridge, OnlineScores online, CoopClient coop, HostInfo host)
    {
        (Content, _profiles, _scores, Bridge, Online, Coop, Host) = (content, profiles, scores, bridge, online, coop, host);
        Planner = new RunPlanner(content);
        Factory = new MissionFactory(content);
        Progress = new ProgressService(content, Planner);
        bridge.Progress += OnProgress;
        bridge.Frame += OnFrame;
        bridge.PauseRequested += OnPauseRequested;
        coop.Started += OnCoopStarted;
        coop.Changed += OnCoopChanged;
    }

    public GameContent Content { get; }
    public GameBridge Bridge { get; }
    public OnlineScores Online { get; }
    public CoopClient Coop { get; }
    public HostInfo Host { get; }
    public RunPlanner Planner { get; }
    public MissionFactory Factory { get; }
    public ProgressService Progress { get; }

    /// <summary>A screen changed or something slow happened. The HUD listens to <see cref="Frame"/> instead.</summary>
    public event Action? Changed;
    public event Action<FrameBatch, IReadOnlyList<ScoreNote>>? Frame;

    public Profile P { get; private set; } = new();
    public Language Lang => P.Settings.Language;
    public View View { get; private set; } = View.Boot;
    public View Previous { get; private set; } = View.Menu;
    /// <summary>Level the map or briefing should focus.</summary>
    public string? Focus { get; set; }

    public RunPlan? Plan { get; private set; }
    public GameSession? Session { get; private set; }
    public IReadOnlyList<StageResult> Stages => _stages;
    public Rewards? Rewards { get; private set; }
    public string? SubmittedBoard { get; private set; }
    public bool Paused { get; private set; }
    public double Loading { get; private set; }
    public bool InCoopMatch => _coopMatch;
    private bool _coopMatch;
    /// <summary>Credits in the cabinet build.</summary>
    public int Coins { get; set; }

    public string T(string id, string en) => Lang == Language.En ? en : id;
    public string T(Text text) => text.In(Lang);

    public async Task InitAsync()
    {
        try { P = await _profiles.LoadAsync() ?? new Profile(); }
        catch (System.Text.Json.JsonException) { P = new Profile(); }
        await Online.ConnectAsync(P.Settings.ServerUrl);
    }

    public Task SaveAsync() => _profiles.SaveAsync(P);
    public void Notify() => Changed?.Invoke();

    public void Go(View view)
    {
        if (view == View) return;
        if (View is not (View.Loading or View.Playing or View.Boot)) Previous = View;
        View = view;
        Notify();
    }

    public async Task SettingsChangedAsync()
    {
        await Bridge.ApplyAsync(P.Settings.Renderer);
        await Bridge.SetLanguageAsync(Lang, P.Settings.ReducedMotion);
        await SaveAsync();
        Notify();
    }

    // ------------------------------------------------------------ runs
    public Task PlayAsync(RunPlan plan, IReadOnlyList<PlayerSetup>? players = null)
    {
        _coopMatch = false;
        _players = players ?? [PlayerSetup.From(P)];
        _stages.Clear();
        return StageAsync(plan, 0);
    }

    private async Task StageAsync(RunPlan plan, int stage, bool autopilot = false)
    {
        (Plan, Rewards, SubmittedBoard, Paused, Loading, _finishing) = (plan, null, null, false, 0, false);
        var preset = plan.Mode == GameMode.Cabinet ? P.Settings.Operator.Difficulty : P.Settings.Difficulty;
        var config = Factory.Create(plan, stage, _players, Lang, preset, autopilot);
        Session = new GameSession(plan, stage, config, P.Settings.DynamicDifficulty);
        if (plan.Mode != GameMode.Attract) Go(View.Loading);
        await Bridge.StartAsync(config, Lang, null);
        if (plan.Mode != GameMode.Attract && View == View.Loading) Go(View.Playing);
    }

    public Task AttractAsync()
    {
        _coopMatch = false;
        _players = [PlayerSetup.Guest(Content.Characters[Random.Shared.Next(Content.Characters.Count)])];
        _stages.Clear();
        return StageAsync(RunPlanner.Attract(Content.Levels[Random.Shared.Next(Content.Levels.Count)], (uint)Random.Shared.Next()), 0, true);
    }

    public Task NextStageAsync() => StageAsync(Plan!, _stages.Count);
    public Task RetryAsync() => _coopMatch ? Task.CompletedTask : PlayAsync(Plan!, _players);

    public async Task PauseAsync(bool on)
    {
        if (Session is null || View != View.Playing || _coopMatch) return;
        Paused = on;
        await Bridge.PauseAsync(on);
        Notify();
    }

    public async Task ContinueAsync()
    {
        Session?.Continue();
        await Bridge.ReviveAsync();
        Notify();
    }

    /// <summary>Ends the run early. Endless and multi-stage runs still count what was reached.</summary>
    public async Task GiveUpAsync()
    {
        if (Session is null) return;
        if (Plan!.Endless || _stages.Count > 0 || Plan.Mode == GameMode.Cabinet) { await FinishStageAsync(); return; }
        await QuitAsync(_coopMatch ? View.Coop : BackFrom(Plan.Mode));
    }

    public async Task QuitAsync(View to)
    {
        (Session, Paused) = (null, false);
        await Bridge.StopAsync();
        if (_coopMatch) { await Coop.EndedAsync(); _coopMatch = false; }
        Go(to);
    }

    public static View BackFrom(GameMode mode) => mode switch { GameMode.Campaign or GameMode.Secret => View.Map, GameMode.Custom => View.Editor, GameMode.Cabinet or GameMode.Attract => View.Cabinet, _ => View.Modes };

    private void OnProgress(double value) { Loading = value; Notify(); }
    private async void OnPauseRequested() => await PauseAsync(!Paused);

    private async void OnFrame(FrameBatch batch)
    {
        if (Session is not { } s) return;
        var before = s.State;
        s.Score.ClearNotes();
        var tuned = s.Process(batch);
        Frame?.Invoke(batch, [.. s.Score.Notes]);
        if (tuned is not null) await Bridge.DifficultyAsync(tuned);
        if (Plan!.Mode == GameMode.Attract) { if (s.State is SessionState.Complete or SessionState.Down) await AttractAsync(); return; }
        if (s.State == SessionState.Complete && !_finishing) { _finishing = true; await Task.Delay(1600); if (Session == s) await FinishStageAsync(); }
        else if (s.State != before) Notify();
    }

    private async Task FinishStageAsync()
    {
        var result = Session!.Result();
        _stages.Add(result);
        await Bridge.StopAsync();
        if (_coopMatch) await Coop.EndedAsync();
        // A multi-stage run is settled once, after its last stage.
        if (!result.Cleared || !Session.HasNextStage)
        {
            Rewards = Progress.Apply(P, Plan!, _stages);
            await SaveAsync();
            if (Plan!.Board is { } board && Plan.Mode != GameMode.Cabinet) await SubmitAsync(board, P.Name);
        }
        Session = null;
        Go(View.Results);
    }

    public async Task SubmitAsync(string board, string name)
    {
        var entry = new ScoreEntry { Board = board, Name = name, Score = _stages.Sum(s => s.Score), Rank = _stages[^1].Report.Rank.ToString(), Character = _players[0].Character, At = DateTime.UtcNow };
        SubmittedBoard = board;
        await _scores.SubmitAsync(entry);
        await Online.SubmitAsync(entry);
    }

    public async Task<IReadOnlyList<ScoreEntry>> TopAsync(string board, int count, bool online) => (online ? await Online.TopAsync(board, count) : null) ?? await _scores.TopAsync(board, count);

    // ------------------------------------------------------------ online co-op
    public async Task HostCoopAsync()
    {
        var room = Coop.Room!;
        var plan = RunPlanner.Campaign(Content.Level(room.Level), (uint)Random.Shared.Next());
        var players = room.Seats.Select(s => new PlayerSetup(s.Character, s.Loadout)).ToArray();
        var json = GameJson.Write(Factory.Create(plan, 0, players, Lang, P.Settings.Difficulty), GameJson.For(Lang));
        if (await Coop.StartAsync(json)) await CoopMatchAsync(json);
    }

    private async void OnCoopStarted(string json) => await CoopMatchAsync(json);
    /// <summary>The host simulates, so a match cannot outlive the room.</summary>
    private async void OnCoopChanged() { if (_coopMatch && Coop.Room is null && View is View.Loading or View.Playing) await QuitAsync(View.Coop); }

    private async Task CoopMatchAsync(string json)
    {
        var config = GameJson.Read<MissionConfig>(json);
        _coopMatch = true;
        _players = [.. config.Players.Select(p => new PlayerSetup(p.Character, [.. p.Weapons.Select(w => w.Id)]))];
        _stages.Clear();
        (Plan, Rewards, SubmittedBoard, Paused, Loading, _finishing) = (RunPlanner.Campaign(Content.Level(config.Level.Id), config.Seed), null, null, false, 0, false);
        Session = new GameSession(Plan, 0, config, false);
        Go(View.Loading);
        await Bridge.StartAsync(json, Coop.Options());
        if (View == View.Loading) Go(View.Playing);
    }

    public void Dispose()
    {
        Bridge.Progress -= OnProgress;
        Bridge.Frame -= OnFrame;
        Bridge.PauseRequested -= OnPauseRequested;
        Coop.Started -= OnCoopStarted;
        Coop.Changed -= OnCoopChanged;
    }
}
