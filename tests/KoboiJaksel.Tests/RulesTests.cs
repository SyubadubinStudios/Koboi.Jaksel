using KoboiJaksel.Content;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Core.Rules;

namespace KoboiJaksel.Tests;

public class RulesTests
{
    private static GameEvent E(string type, double? value = null, string? zone = null, bool? flag = null, string? id = null, int player = 0) => new() { Type = type, Value = value, Zone = zone, Flag = flag, Id = id, Player = player };

    [Theory]
    [InlineData(2, -1), InlineData(3, 0), InlineData(5, 1), InlineData(10, 2), InlineData(20, 3), InlineData(30, 4), InlineData(50, 5)]
    public void Combo_tiers_follow_the_design(int hits, int tier)
    {
        var c = new ComboTracker();
        for (var i = 0; i < hits; i++) c.Add(1);
        Assert.Equal(tier, c.Tier);
    }

    [Fact]
    public void Combo_expires_only_while_there_is_something_to_shoot()
    {
        var c = new ComboTracker();
        c.Add(0, 4);
        c.Hold();
        Assert.False(c.Expire(100));
        c.Resume(100);
        Assert.False(c.Expire(104));
        Assert.True(c.Expire(105.1));
        Assert.Equal((0, 4), (c.Count, c.Best));
    }

    [Fact]
    public void Getting_hit_halves_the_combo_and_a_civilian_clears_it()
    {
        var s = new ScoreKeeper(1, 100);
        for (var i = 0; i < 10; i++) s.Apply(E("defeat", 100, "body"), i * 0.1);
        s.Apply(E("player_hit", 12), 1);
        Assert.Equal(5, s.Combo.Count);
        s.Apply(E("civilian_hit"), 1);
        Assert.Equal(0, s.Combo.Count);
        Assert.Equal(1, s.Stats(10).CiviliansHit);
    }

    [Fact]
    public void Headshots_and_combo_raise_the_score()
    {
        ScoreKeeper body = new(1, 100), head = new(1, 100);
        body.Apply(E("defeat", 100, "body"), 0);
        head.Apply(E("defeat", 100, "head"), 0);
        Assert.Equal(104, body.Score);
        Assert.Equal(156, head.Score);
    }

    [Fact]
    public void Players_are_scored_separately()
    {
        var s = new ScoreKeeper(2, 100);
        s.Apply(E("defeat", 100, "body", player: 0), 0);
        s.Apply(E("defeat", 200, "body", player: 1), 0);
        Assert.True(s.Players[1].Points > s.Players[0].Points);
        Assert.Equal(s.Score, s.Players.Sum(p => p.Points));
    }

    [Fact]
    public void A_flawless_run_is_SSS_and_a_continue_caps_the_rank_at_A()
    {
        var perfect = new MissionStats { Shots = 100, Landed = 95, BestCombo = 40, Seconds = 90, Civilians = 2, Rescued = 2 };
        var t = new RankTargets(120, 25);
        Assert.Equal(Rank.SSS, RankCalculator.Evaluate(perfect, t).Rank);
        Assert.Equal(Rank.A, RankCalculator.Evaluate(perfect with { Continues = 1 }, t).Rank);
        Assert.Equal(Rank.D, RankCalculator.Evaluate(new MissionStats { Shots = 100, Landed = 5, Seconds = 400, DamageTaken = 300, Civilians = 2 }, t).Rank);
    }

    [Fact]
    public void Upgrades_improve_every_stat_and_never_change_what_does_not_apply()
    {
        var max = Upgrades.All.ToDictionary(s => s, _ => Upgrades.MaxLevel);
        foreach (var w in GameContent.Default.Weapons)
        {
            var u = Upgrades.Apply(w, max);
            Assert.True(u.Damage > w.Damage && u.FireRate > w.FireRate && u.Reload < w.Reload && u.Reload > 0, w.Id);
            Assert.True(u.Spread <= w.Spread && u.Crit >= w.Crit && u.Magazine >= w.Magazine, w.Id);
            if (w.Magazine == 1) Assert.Equal(1, u.Magazine);
            Assert.True(Upgrades.Cost(w, 4) > Upgrades.Cost(w, 0));
        }
    }

    [Fact]
    public void Dynamic_difficulty_eases_off_when_the_player_struggles_and_stays_bounded()
    {
        var b = Difficulty.For(DifficultyPreset.Normal, 10, 1);
        var d = new DynamicDifficulty(b);
        DifficultySettings? last = null;
        for (var t = 1; t < 80; t++) { d.Observe(E("shot", flag: false)); d.Observe(E("player_hit", 12)); last = d.Update(t, 0, 100) ?? last; }
        Assert.NotNull(last);
        Assert.Equal(-1, d.Pressure, 3);
        Assert.True(last.EnemyDamage < b.EnemyDamage && last.Telegraph > b.Telegraph && last.Attackers >= 1);
    }

    [Fact]
    public void Difficulty_presets_get_harder_in_order()
    {
        var all = Enum.GetValues<DifficultyPreset>().Select(p => Difficulty.For(p, 5, 1)).ToArray();
        for (var i = 1; i < all.Length; i++) Assert.True(all[i].EnemyDamage > all[i - 1].EnemyDamage && all[i].Telegraph < all[i - 1].Telegraph && all[i].Attackers > all[i - 1].Attackers);
    }

    [Fact]
    public void Player_level_is_consistent_with_its_progress_bar()
    {
        for (var xp = 0; xp < 60000; xp += 137)
        {
            var (into, needed) = Progression.Progress(xp);
            Assert.InRange(into, 0, needed - 1);
            Assert.Equal(needed, Progression.XpFor(Progression.LevelFor(xp)));
        }
    }
}
