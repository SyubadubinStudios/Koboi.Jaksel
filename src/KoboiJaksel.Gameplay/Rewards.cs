using KoboiJaksel.Content;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Core.Rules;

namespace KoboiJaksel.Gameplay;

public sealed record Rewards
{
    public int CoinsFound { get; init; }
    public int CoinsScore { get; init; }
    public int CoinsRank { get; init; }
    public int CoinsFirstClear { get; init; }
    public int Coins => CoinsFound + CoinsScore + CoinsRank + CoinsFirstClear;
    public int Xp { get; init; }
    public int LevelBefore { get; init; }
    public int LevelAfter { get; init; }
    public bool NewBest { get; init; }
    public int Medal { get; init; }
    public LevelDef? UnlockedLevel { get; init; }
    public CharacterDef? UnlockedCharacter { get; init; }
    public int? UnlockedSecret { get; init; }
    public IReadOnlyList<Finish> UnlockedFinishes { get; init; } = [];
    public IReadOnlyList<string> NewCollectibles { get; init; } = [];
}

/// <summary>Applies results to a profile and sells things. All progression changes go through here.</summary>
public sealed class ProgressService(GameContent content, RunPlanner planner)
{
    public static bool LevelOpen(Profile p, LevelDef level, GameContent content) => level.Number == 1 || p.Levels.ContainsKey(content.Level(level.Number - 1).Id);
    public bool CharacterOpen(Profile p, CharacterDef c) => c.Unlock == 0 || p.Levels.ContainsKey(content.Level(c.Unlock).Id);

    /// <param name="stages">Every finished stage of the run, in order.</param>
    public Rewards Apply(Profile p, RunPlan plan, IReadOnlyList<StageResult> stages)
    {
        var last = stages[^1];
        var score = stages.Sum(s => s.Score);
        int before = p.Level, chapter = last.Level.Chapter;
        var secretBefore = planner.SecretOpen(p, chapter);
        var souvenirs = stages.SelectMany(s => s.Collectibles).Where(p.Collectibles.Add).ToArray();
        foreach (var d in stages.SelectMany(s => s.Defeated)) p.Defeated.Add(d);

        var newBest = false;
        LevelDef? opened = null;
        CharacterDef? hero = null;
        var first = 0;
        if (plan.Mode is GameMode.Campaign && last.Cleared)
        {
            var old = p.Levels.GetValueOrDefault(last.Level.Id);
            newBest = old is null || score > old.Score;
            p.Levels[last.Level.Id] = new LevelRecord
            {
                Score = Math.Max(score, old?.Score ?? 0), Rank = old is null || last.Report.Rank > old.Rank ? last.Report.Rank : old.Rank,
                Seconds = old is null ? last.Stats.Seconds : Math.Min(old.Seconds, last.Stats.Seconds), Combo = Math.Max(old?.Combo ?? 0, last.Stats.BestCombo), Clears = (old?.Clears ?? 0) + 1,
            };
            if (old is null)
            {
                first = 300 + last.Level.Number * 20;
                opened = last.Level.Number < content.Levels.Count ? content.Level(last.Level.Number + 1) : null;
                hero = content.Characters.FirstOrDefault(c => c.Unlock == last.Level.Number);
            }
        }
        else if (plan.Board is { } board)
        {
            newBest = score > p.Best.GetValueOrDefault(board);
            if (newBest) p.Best[board] = score;
        }
        var medal = plan.ChallengeId is { } id && last.Cleared ? Challenge(p, content.Challenges.First(c => c.Id == id), last) : 0;

        // Attract mode and unfinished runs pay for what was found and scored, never for a rank.
        var rank = last.Cleared && !plan.Endless ? stages.Sum(s => Progression.RankCoins(s.Report.Rank)) : 0;
        var coins = new Rewards { CoinsFound = stages.Sum(s => s.CoinsFound), CoinsScore = (int)Math.Min(score / 250, 3000), CoinsRank = rank, CoinsFirstClear = first };
        var xp = (int)Math.Min(score / 60, 6000) + (last.Cleared ? 150 : 0);
        p.Coins += coins.Coins;
        p.Xp += xp;
        return coins with
        {
            Xp = xp, LevelBefore = before, LevelAfter = p.Level, NewBest = newBest, Medal = medal, UnlockedLevel = opened, UnlockedCharacter = hero, NewCollectibles = souvenirs,
            UnlockedSecret = !secretBefore && planner.SecretOpen(p, chapter) ? chapter : null, UnlockedFinishes = [.. Finish.All.Where(f => f.Level > before && f.Level <= p.Level)],
        };
    }

    public static double Metric(ChallengeDef c, StageResult r) => c.Metric switch { "accuracy" => Math.Round(r.Stats.Accuracy, 1), "combo" => r.Stats.BestCombo, "time" => Math.Round(r.Stats.Seconds, 1), _ => r.Score };
    public static int MedalFor(ChallengeDef c, double value) => c.Metric == "time" ? c.Medals.Count(m => value <= m) : c.Medals.Count(m => value >= m);

    private static int Challenge(Profile p, ChallengeDef c, StageResult r)
    {
        var value = Metric(c, r);
        var medal = MedalFor(c, value);
        var old = p.Challenges.GetValueOrDefault(c.Id);
        var better = old is null || (c.Metric == "time" ? value < old.Best : value > old.Best);
        p.Challenges[c.Id] = new ChallengeRecord { Best = better ? value : old!.Best, Medal = Math.Max(medal, old?.Medal ?? 0) };
        return medal;
    }

    public static bool Buy(Profile p, WeaponDef w)
    {
        if (p.Weapons.Contains(w.Id) || p.Coins < w.Price) return false;
        p.Coins -= w.Price;
        p.Weapons.Add(w.Id);
        return true;
    }

    public static int UpgradeLevel(Profile p, string weapon, UpgradeStat stat) => p.Upgrades.GetValueOrDefault(weapon)?.GetValueOrDefault(stat) ?? 0;

    public static bool Upgrade(Profile p, WeaponDef w, UpgradeStat stat)
    {
        var level = UpgradeLevel(p, w.Id, stat);
        var cost = Upgrades.Cost(w, level);
        if (!p.Weapons.Contains(w.Id) || !Upgrades.Applies(w, stat) || level >= Upgrades.MaxLevel || p.Coins < cost) return false;
        p.Coins -= cost;
        if (!p.Upgrades.TryGetValue(w.Id, out var levels)) p.Upgrades[w.Id] = levels = [];
        levels[stat] = level + 1;
        return true;
    }

    /// <summary>Puts a weapon in a slot. A weapon already carried elsewhere swaps places.</summary>
    public static bool Equip(Profile p, string weapon, int slot)
    {
        if (!p.Weapons.Contains(weapon) || slot < 0 || slot >= p.Loadout.Length) return false;
        var other = Array.IndexOf(p.Loadout, weapon);
        if (other >= 0) p.Loadout[other] = p.Loadout[slot];
        p.Loadout[slot] = weapon;
        return true;
    }
}
