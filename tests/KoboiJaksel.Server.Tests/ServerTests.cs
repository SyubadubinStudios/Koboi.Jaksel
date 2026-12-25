using System.Net;
using System.Net.Http.Json;
using System.Text.RegularExpressions;
using KoboiJaksel.Core;
using KoboiJaksel.Core.Contracts;
using KoboiJaksel.Core.Profiles;
using KoboiJaksel.Server;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http.Connections;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.SignalR.Client;
using Microsoft.Extensions.DependencyInjection;

namespace KoboiJaksel.Server.Tests;

public sealed class ServerFixture : WebApplicationFactory<Program>
{
    private readonly string _folder = Directory.CreateTempSubdirectory("koboi-server-").FullName;
    protected override void ConfigureWebHost(IWebHostBuilder builder) => builder.UseSetting("Database", Path.Combine(_folder, "scores.db"));

    public async Task<HubConnection> ConnectAsync()
    {
        var hub = new HubConnectionBuilder()
            .WithUrl(new Uri(Server.BaseAddress, "hub/coop"), o =>
            {
                // Same transport as the game, but through the in-memory server.
                (o.Transports, o.SkipNegotiation) = (HttpTransportType.WebSockets, true);
                o.WebSocketFactory = async (context, cancel) => await Server.CreateWebSocketClient().ConnectAsync(context.Uri, cancel);
            })
            .AddJsonProtocol(o => o.PayloadSerializerOptions.TypeInfoResolverChain.Insert(0, GameJsonContext.Default)).Build();
        await hub.StartAsync();
        return hub;
    }
}

public sealed class ScoreApiTests(ServerFixture server) : IClassFixture<ServerFixture>
{
    private static ScoreEntry Entry(int score, string name = "RARA", string board = "boss_rush", string rank = "S") => new() { Board = board, Name = name, Score = score, Rank = rank, Character = "rara", At = DateTime.UtcNow };
    private static JsonContent Body(ScoreEntry e) => JsonContent.Create(e, GameJsonContext.Default.ScoreEntry);

    [Fact]
    public async Task Scores_come_back_highest_first_with_unsafe_name_characters_removed()
    {
        var http = server.CreateClient();
        Assert.Equal(HttpStatusCode.NoContent, (await http.PostAsync("/api/scores", Body(Entry(100)))).StatusCode);
        Assert.Equal(HttpStatusCode.NoContent, (await http.PostAsync("/api/scores", Body(Entry(900, "<b>Bang Udin</b>")))).StatusCode);
        var top = GameJson.Read<List<ScoreEntry>>(await http.GetStringAsync("/api/scores/boss_rush?count=5"));
        Assert.Equal([900, 100], top.Select(e => e.Score));
        Assert.Equal("bBang Udinb", top[0].Name);
    }

    [Theory]
    [InlineData(-1, "boss_rush", "S")]
    [InlineData(99_000_000, "boss_rush", "S")]
    [InlineData(10, "../secrets", "S")]
    [InlineData(10, "boss_rush", "ZZZ")]
    public async Task Impossible_scores_are_refused(int score, string board, string rank) =>
        Assert.Equal(HttpStatusCode.BadRequest, (await server.CreateClient().PostAsync("/api/scores", Body(Entry(score, board: board, rank: rank)))).StatusCode);

    [Fact]
    public async Task The_game_page_is_served()
    {
        var http = server.CreateClient();
        var html = await http.GetStringAsync("/");
        // Every script and stylesheet must exist under the exact name written in the page.
        var files = Regex.Matches(html, "(?:src|href)=\"(_[^\"]+)\"").Select(m => m.Groups[1].Value).ToList();
        Assert.Contains("_framework/blazor.webassembly.js", files);
        foreach (var file in files) Assert.Equal(HttpStatusCode.OK, (await http.GetAsync(file)).StatusCode);
    }
}

public sealed class CoopHubTests(ServerFixture server) : IClassFixture<ServerFixture>
{
    private static readonly TimeSpan Wait = TimeSpan.FromSeconds(5);
    private static Seat Player(string name) => new() { Name = name, Character = "jaka", Loadout = ["bang_jago", "cheat_gun"], Ready = true };
    private static Task<T> Next<T>(HubConnection hub, string method)
    {
        var done = new TaskCompletionSource<T>(TaskCreationOptions.RunContinuationsAsynchronously);
        hub.On<T>(method, v => done.TrySetResult(v));
        return done.Task.WaitAsync(Wait);
    }

    private async Task<(HubConnection Host, HubConnection Guest, Ticket HostTicket, Ticket GuestTicket)> RoomOfTwo()
    {
        var (host, guest) = (await server.ConnectAsync(), await server.ConnectAsync());
        var h = await host.InvokeAsync<Ticket?>("CreateRoom", Player("Host"));
        var g = await guest.InvokeAsync<Ticket?>("JoinRoom", h!.Room.Code, Player("Guest"));
        await guest.InvokeAsync("UpdateSeat", Player("Guest"));
        return (host, guest, h, g!);
    }

    [Fact]
    public async Task Unknown_weapons_are_dropped_and_only_the_host_chooses_the_level()
    {
        var (host, guest, h, g) = await RoomOfTwo();
        Assert.Equal(["bang_jago"], g.Room.Seats[1].Loadout);
        await guest.InvokeAsync("ChooseLevel", "jawa_keraton_09");
        var changed = Next<RoomInfo>(guest, "Room");
        await host.InvokeAsync("ChooseLevel", "jakarta_mall_02");
        Assert.Equal("jakarta_mall_02", (await changed).Level);
        Assert.NotEqual(h.Token, g.Token);
    }

    [Fact]
    public async Task A_match_relays_snapshots_and_refuses_aim_for_another_seat()
    {
        var (host, guest, h, g) = await RoomOfTwo();
        var started = Next<string>(guest, "Started");
        Assert.False(await guest.InvokeAsync<bool>("StartMission", "{}"));
        Assert.True(await host.InvokeAsync<bool>("StartMission", "{\"seed\":7}"));
        Assert.Equal("{\"seed\":7}", await started);

        var (hs, gs) = (await server.ConnectAsync(), await server.ConnectAsync());
        var code = h.Room.Code;
        Assert.False(await gs.InvokeAsync<bool>("JoinStream", code, "not-a-token"));
        Assert.True(await hs.InvokeAsync<bool>("JoinStream", code, h.Token));
        Assert.True(await gs.InvokeAsync<bool>("JoinStream", code, g.Token));

        var snapshot = Next<string>(gs, "Snapshot");
        await gs.InvokeAsync("Snapshot", code, "forged");
        await hs.InvokeAsync("Snapshot", code, "real");
        Assert.Equal("real", await snapshot);

        var input = Next<string>(hs, "Input");
        await gs.InvokeAsync("Input", code, "[0,0.5,0.5]");
        await gs.InvokeAsync("Input", code, "[1,0.5,0.5]");
        Assert.Equal("[1,0.5,0.5]", await input);
    }

    [Fact]
    public async Task Seats_close_up_when_somebody_leaves_the_lobby()
    {
        var (host, second, h, _) = await RoomOfTwo();
        var third = await server.ConnectAsync();
        var t = await third.InvokeAsync<Ticket?>("JoinRoom", h.Room.Code, Player("Third"));
        Assert.Equal(2, t!.Room.Seats.Single(s => s.Id == t.SeatId).Index);
        var changed = Next<RoomInfo>(third, "Room");
        await second.DisposeAsync();
        Assert.Equal(1, (await changed).Seats.Single(s => s.Id == t.SeatId).Index);
        await host.DisposeAsync();
    }

    [Fact]
    public async Task The_room_closes_with_its_host_and_holds_four_at_most()
    {
        var (host, guest, h, _) = await RoomOfTwo();
        for (var i = 0; i < 2; i++) Assert.NotNull(await (await server.ConnectAsync()).InvokeAsync<Ticket?>("JoinRoom", h.Room.Code, Player("More")));
        Assert.Null(await (await server.ConnectAsync()).InvokeAsync<Ticket?>("JoinRoom", h.Room.Code, Player("Fifth")));
        var closed = new TaskCompletionSource();
        guest.On("Closed", closed.SetResult);
        await host.DisposeAsync();
        await closed.Task.WaitAsync(Wait);
        Assert.Null(await (await server.ConnectAsync()).InvokeAsync<Ticket?>("JoinRoom", h.Room.Code, Player("Late")));
    }
}
