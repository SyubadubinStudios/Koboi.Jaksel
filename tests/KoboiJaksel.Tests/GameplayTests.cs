using System.Runtime.CompilerServices;
using System.Text.Json;
using KoboiJaksel.Content;
using KoboiJaksel.Core;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Core.Rules;
using KoboiJaksel.Gameplay;
using Xunit.Abstractions;

namespace KoboiJaksel.Tests;

public class GameplayTests(ITestOutputHelper output)
{
    private static readonly GameContent Content = GameContent.Default;
    private readonly RunPlanner _planner = new(Content);
    private readonly MissionFactory _factory = new(Content);
    private ProgressService Progress => new(Content, _planner);

    private static string Fixture(string name, [CallerFilePath] string here = "") => Path.Combine(Path.GetDirectoryName(here)!, "..", "fixtures", name);
    private MissionConfig Mission(RunPlan plan, int stage = 0, int players = 1) => _factory.Create(plan, stage, [.. Enumerable.Range(0, players).Select(i => PlayerSetup.Guest(Content.Characters[i]))], Language.Id, DifficultyPreset.Normal);

    private StageResult Replay(string file, RunPlan plan)
    {
        var s = new GameSession(plan, 0, Mission(plan), dynamicDifficulty: true);
        foreach (var line in File.ReadLines(Fixture(file)))
        {
            s.Process(GameJson.Read<FrameBatch>(line));
            if (s.State == SessionState.Down) s.Continue();
        }
        Assert.Equal(SessionState.Complete, s.State);
        var r = s.Result();
        output.WriteLine($"{file}: rank {r.Report.Rank} total {r.Report.Total:0} acc {r.Stats.Accuracy:0} combo {r.Stats.BestCombo}/{r.Targets.Combo} time {r.Stats.Seconds:0}/{r.Targets.ParSeconds:0} dmg {r.Stats.DamageTaken:0} rescue {r.Stats.Rescued}/{r.Stats.Civilians} cont {r.Stats.Continues} score {r.Score} coins {r.CoinsFound}");
        return r;
    }

    /// <summary>The runs were recorded from the real TypeScript simulation, so this covers the whole event contract.</summary>
    [Theory]
    [InlineData("jakarta_sudirman_01", 100), InlineData("jakarta_sudirman_01", 55), InlineData("betawi_pasar_malam_04", 100), InlineData("kalimantan_orangutan_16", 100), InlineData("nusantara_glitch_30", 100)]
    public void Recorded_runs_are_scored(string level, int skill)
    {
        var r = Replay($"run_{level}_{skill}.jsonl", RunPlanner.Campaign(Content.Level(level), 77));
        Assert.True(r.Score > 5000);
        Assert.True(r.Stats.BestCombo >= 5);
        Assert.InRange(r.Stats.Accuracy, 20, 100);
        Assert.Contains(Content.BossOf(Content.Level(level)).Id, r.Defeated);
        if (skill == 100) Assert.True(r.Report.Rank >= Rank.B, r.Report.ToString());
    }

    /// <summary>The renderer's test suite plays these files, which proves both sides agree on the MissionConfig shape.</summary>
    [Theory]
    [InlineData("campaign"), InlineData("boss_rush"), InlineData("survival"), InlineData("coop")]
    public void Mission_json_matches_the_fixture_the_renderer_plays(string name)
    {
        var level = Content.Level(1);
        var config = name switch { "boss_rush" => Mission(_planner.BossRush(1), 2), "survival" => Mission(_planner.Survival(level, 5)), "coop" => Mission(RunPlanner.Campaign(level, 9), 0, 2), _ => Mission(RunPlanner.Campaign(level, 77)) };
        var json = GameJson.Write(config, GameJson.For(Language.Id));
        var path = Fixture($"mission_{name}.json");
        if (Environment.GetEnvironmentVariable("UPDATE_FIXTURES") is not null || !File.Exists(path)) File.WriteAllText(path, json);
        Assert.Equal(File.ReadAllText(path), json);
        using var doc = JsonDocument.Parse(json);
        Assert.Equal(JsonValueKind.String, doc.RootElement.GetProperty("level").GetProperty("name").ValueKind);
    }

    [Fact]
    public void Every_plan_produces_a_mission_with_all_its_references()
    {
        RunPlan[] plans = [_planner.BossRush(1), _planner.HorrorNight(2), _planner.ComedyChaos(3), _planner.Survival(Content.Level(5), 4), _planner.Daily(new DateOnly(2026, 12, 25)), .. Content.Challenges.Select(_planner.Challenge), .. Content.Chapters.Select(c => _planner.Secret(c.Number, 1)), .. Content.Levels.Select(RunPlanner.Arcade)];
        foreach (var plan in plans)
            for (var i = 0; i < plan.Stages.Count; i++)
            {
                var m = Mission(plan, i);
                Assert.All(m.Level.Encounters.SelectMany(e => e.Enemies ?? []), s => Assert.True(m.Enemies.ContainsKey(s.Type)));
                Assert.All(m.Bosses.Values.SelectMany(b => b.Phases).SelectMany(p => p.Minions ?? []), s => Assert.True(m.Enemies.ContainsKey(s)));
                Assert.True(m.Rails.ContainsKey(m.Level.RailPath));
                Assert.InRange(m.Players[0].Weapons.Length, 1, 3);
            }
        Assert.Equal(30, plans[0].Stages.Count);
    }

    [Fact]
    public void The_daily_glitch_is_the_same_for_everyone_and_changes_by_day()
    {
        var days = Enumerable.Range(0, 40).Select(i => new DateOnly(2026, 1, 1).AddDays(i)).ToArray();
        string Key(RunPlan p) => p.Stages[0].Level.Id + string.Join('+', p.Stages[0].Mutators);
        Assert.All(days, d => Assert.Equal(Key(_planner.Daily(d)), Key(new RunPlanner(new GameContent()).Daily(d))));
        Assert.True(days.Select(d => Key(_planner.Daily(d))).Distinct().Count() > 25);
        Assert.All(days, d => Assert.Equal(2, _planner.Daily(d).Stages[0].Mutators.Distinct().Count()));
    }

    [Fact]
    public void Ranked_runs_ignore_upgrades_and_dynamic_difficulty()
    {
        var setup = new PlayerSetup("jaka", ["bang_jago"]) { Upgrades = new Dictionary<string, Dictionary<UpgradeStat, int>> { ["bang_jago"] = new() { [UpgradeStat.Damage] = 5 } } };
        double Damage(RunPlan p) => _factory.Create(p, 0, [setup], Language.Id, DifficultyPreset.Kiamat).Players[0].Weapons[0].Damage;
        var level = Content.Level(1);
        Assert.Equal(17, Damage(RunPlanner.Arcade(level)));
        Assert.Equal(23.8, Damage(RunPlanner.Campaign(level, 1)), 3);
        Assert.Equal(1.0, _factory.Create(RunPlanner.Arcade(level), 0, [setup], Language.Id, DifficultyPreset.Kiamat).Difficulty.EnemyDamage);
    }

    [Fact]
    public void Clearing_a_level_pays_out_and_unlocks_the_next_one()
    {
        var p = new Profile();
        Assert.False(ProgressService.LevelOpen(p, Content.Level(2), Content));
        var plan = RunPlanner.Campaign(Content.Level(1), 77);
        var r = Progress.Apply(p, plan, [Replay("run_jakarta_sudirman_01_100.jsonl", plan)]);
        Assert.True(ProgressService.LevelOpen(p, Content.Level(2), Content));
        Assert.Equal(2, r.UnlockedLevel!.Number);
        Assert.True(r.NewBest && r.Coins > 300 && p.Coins == r.Coins && p.Xp == r.Xp && r.CoinsFirstClear > 0);
        Assert.Equal(0, Progress.Apply(p, plan, [Replay("run_jakarta_sudirman_01_55.jsonl", plan)]).CoinsFirstClear);
        Assert.Equal(2, p.Levels["jakarta_sudirman_01"].Clears);
    }

    [Fact]
    public void Citra_joins_after_level_four_and_souvenirs_open_the_secret_route()
    {
        var p = new Profile();
        var plan = RunPlanner.Campaign(Content.Level(4), 77);
        var stage = Replay("run_betawi_pasar_malam_04_100.jsonl", plan);
        var souvenirs = _planner.ChapterLevels(2).Select(l => l.Collectible!.Id).ToArray();
        var r = Progress.Apply(p, plan, [stage with { Collectibles = souvenirs }]);
        Assert.Equal("citra", r.UnlockedCharacter!.Id);
        Assert.Equal(2, r.UnlockedSecret);
        Assert.Equal(souvenirs.Order(), r.NewCollectibles.Order());
    }

    [Fact]
    public void The_shop_never_oversells()
    {
        var p = new Profile { Coins = 700 };
        var w = Content.Weapon("santuy");
        Assert.True(ProgressService.Buy(p, w));
        Assert.False(ProgressService.Buy(p, w));
        Assert.Equal(100, p.Coins);
        Assert.False(ProgressService.Upgrade(p, w, UpgradeStat.Damage));
        p.Coins = 100_000;
        for (var i = 0; i < Upgrades.MaxLevel; i++) Assert.True(ProgressService.Upgrade(p, w, UpgradeStat.Damage));
        Assert.False(ProgressService.Upgrade(p, w, UpgradeStat.Damage));
        Assert.False(ProgressService.Upgrade(p, w, UpgradeStat.Element));
        Assert.True(ProgressService.Equip(p, "santuy", 0));
        Assert.True(ProgressService.Equip(p, "cabe_rawit", 0));
        Assert.Equal(["cabe_rawit", "santuy", "ketoprak_blaster"], p.Loadout);
        Assert.False(ProgressService.Equip(p, "sambal_nuklir", 0));
    }

    [Theory]
    [InlineData(500, 0), InlineData(420, 1), InlineData(300, 2), InlineData(200, 3)]
    public void Time_challenges_reward_faster_runs(double seconds, int medal) => Assert.Equal(medal, ProgressService.MedalFor(Content.Challenges.First(c => c.Id == "nyawa_tipis"), seconds));
}
