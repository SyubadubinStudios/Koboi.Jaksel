using KoboiJaksel.Content;
using KoboiJaksel.Core.Contracts;

namespace KoboiJaksel.Tests;

public class ContentTests
{
    private static readonly GameContent Content = GameContent.Default;
    public static TheoryData<string> LevelIds => [.. Content.Levels.Select(l => l.Id)];

    [Fact]
    public void The_campaign_has_ten_chapters_thirty_levels_and_thirty_bosses()
    {
        Assert.Equal(Enumerable.Range(1, 30), Content.Levels.Select(l => l.Number));
        Assert.Equal(10, Content.Levels.Select(l => l.Chapter).Distinct().Count());
        Assert.Equal(30, Content.Levels.Select(l => Content.BossOf(l).Id).Distinct().Count());
        Assert.Equal(12, Content.Weapons.Count);
        Assert.Equal(4, Content.Characters.Count);
        Assert.True(Content.Challenges.Count >= 20);
    }

    [Theory, MemberData(nameof(LevelIds))]
    public void Level_is_valid(string id)
    {
        var level = Content.Level(id);
        Assert.Empty(LevelValidator.Check(level, Content));
        Assert.Contains(level.Encounters, e => e.Type == "boss");
        Assert.NotNull(level.Collectible);
        Assert.NotEqual(default, Content.Environment(level.Environment).ValueKind);
    }

    [Fact]
    public void Every_boss_has_three_phases_and_a_finisher()
    {
        foreach (var b in Content.Bosses.Values)
        {
            Assert.Equal(3, b.Phases.Length);
            Assert.True(b.Finisher, b.Id);
            Assert.Equal(1, b.Phases.Sum(p => p.Share), 2);
            Assert.All(b.Phases, p => { Assert.NotEmpty(p.WeakPoints); Assert.NotEmpty(p.Attacks); Assert.All(p.Minions ?? [], m => Assert.Contains(m, Content.Enemies.Keys)); });
        }
    }

    [Fact]
    public void Player_facing_text_exists_in_both_languages()
    {
        IEnumerable<(string Where, Text Text)> all =
        [
            .. Content.Levels.SelectMany(l => new[] { (l.Id, l.Name), (l.Id + ".brief", l.Brief), (l.Id + ".collectible", l.Collectible!.Name) }), .. Content.Levels.SelectMany(l => l.Encounters).SelectMany(e => e.Options ?? []).Select(o => ("branch " + o.Id, o.Label)),
            .. Content.Enemies.Values.Select(e => (e.Id, e.Name)), .. Content.Bosses.Values.SelectMany(b => new[] { (b.Id, b.Name), (b.Id, b.Title), (b.Id, b.Intro), (b.Id, b.Defeat) }.Concat(b.Phases.Select(p => (b.Id, p.Name)))),
            .. Content.Weapons.SelectMany(w => new[] { (w.Id, w.Name), (w.Id, w.Description) }), .. Content.Lines.Select(l => (l.Key, l.Value.Text)), .. Content.Challenges.Select(c => (c.Id, c.Name)), .. Content.Mutators.SelectMany(m => new[] { (m.Key, m.Value.Name), (m.Key, m.Value.Text) }),
            .. Content.Characters.SelectMany(c => new[] { (c.Id, c.Alias), (c.Id, c.Style), (c.Id, c.SpecialName), (c.Id, c.SpecialText), (c.Id, c.Quote) }),
        ];
        Assert.All(all, x => Assert.False(string.IsNullOrWhiteSpace(x.Text.Id) || string.IsNullOrWhiteSpace(x.Text.En), x.Where));
    }

    [Fact]
    public void References_between_files_resolve()
    {
        Assert.All(Content.Characters, c => Assert.All(c.Loadout, w => Content.Weapon(w)));
        Assert.All(Content.Challenges, c => { Content.Level(c.Level); Assert.All(c.Mutators, m => Assert.Contains(m, Content.Mutators.Keys)); Assert.Equal(3, c.Medals.Length); });
        Assert.All(Content.Enemies.Values.Where(e => e.Minion is not null), e => Assert.Contains(e.Minion!, Content.Enemies.Keys));
    }

    [Fact]
    public void The_validator_reports_mistakes_an_author_would_make()
    {
        var level = Content.Level(1);
        var broken = level with { Encounters = [new() { Type = "enemy_wave", Time = 9999, Enemies = [new() { Type = "nobody", Spawn = "nowhere" }] }, new() { Type = "boss", Time = 1, BossId = "x" }, new() { Type = "party", Time = 2 }] };
        var messages = string.Join("\n", LevelValidator.Check(broken, Content).Select(i => i.Message));
        foreach (var expected in new[] { "outside the rail", "'nobody'", "'nowhere'", "'x'", "'party'", "time order" }) Assert.Contains(expected, messages, StringComparison.Ordinal);
    }
}
