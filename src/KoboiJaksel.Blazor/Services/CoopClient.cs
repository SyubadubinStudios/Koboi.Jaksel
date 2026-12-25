using KoboiJaksel.Core;
using KoboiJaksel.Core.Contracts;
using Microsoft.AspNetCore.SignalR.Client;
using Microsoft.Extensions.DependencyInjection;

namespace KoboiJaksel.Blazor.Services;

/// <summary>Lobby side of online co-op. Once a match starts the renderer opens its own stream with the ticket.</summary>
public sealed class CoopClient(OnlineScores online) : IAsyncDisposable
{
    private HubConnection? _hub;
    public event Action? Changed;
    public event Action<string>? Started;
    /// <summary>The last room ended because its host left.</summary>
    public bool HostLeft { get; private set; }

    public RoomInfo? Room { get; private set; }
    public Ticket? Ticket { get; private set; }
    public bool IsHost => Mine?.Index == 0;
    public Seat? Mine => Room?.Seats.FirstOrDefault(s => s.Id == Ticket?.SeatId);

    public Task<bool> CreateAsync(Seat seat) => EnterAsync(h => h.InvokeAsync<Ticket?>("CreateRoom", seat));
    public Task<bool> JoinAsync(string code, Seat seat) => EnterAsync(h => h.InvokeAsync<Ticket?>("JoinRoom", code, seat));

    private async Task<bool> EnterAsync(Func<HubConnection, Task<Ticket?>> enter)
    {
        await LeaveAsync();
        HostLeft = false;
        var hub = new HubConnectionBuilder().WithUrl(online.HubUrl).AddJsonProtocol(o => o.PayloadSerializerOptions.TypeInfoResolverChain.Insert(0, GameJsonContext.Default)).Build();
        hub.On<RoomInfo>("Room", r => { Room = r; Changed?.Invoke(); });
        hub.On<string>("Started", json => Started?.Invoke(json));
        hub.On("Closed", () => { HostLeft = true; Room = null; Ticket = null; Changed?.Invoke(); });
        hub.Closed += _ => { Room = null; Ticket = null; Changed?.Invoke(); return Task.CompletedTask; };
        try
        {
            await hub.StartAsync();
            Ticket = await enter(hub);
        }
        catch (Exception e) when (e is HttpRequestException or Microsoft.AspNetCore.SignalR.HubException or InvalidOperationException or OperationCanceledException or System.Net.WebSockets.WebSocketException) { Ticket = null; }
        if (Ticket is null) { await hub.DisposeAsync(); return false; }
        (_hub, Room) = (hub, Ticket.Room);
        return true;
    }

    public Task UpdateAsync(Seat seat) => _hub?.InvokeAsync("UpdateSeat", seat) ?? Task.CompletedTask;
    public Task ChooseAsync(string level) => _hub?.InvokeAsync("ChooseLevel", level) ?? Task.CompletedTask;
    public Task<bool> StartAsync(string configJson) => _hub?.InvokeAsync<bool>("StartMission", configJson) ?? Task.FromResult(false);
    public Task EndedAsync() => _hub is { State: HubConnectionState.Connected } && IsHost ? _hub.InvokeAsync("MissionEnded") : Task.CompletedTask;
    public CoopOptions Options() => new() { Url = online.HubUrl, Room = Room!.Code, Token = Ticket!.Token, Host = IsHost, Index = Mine!.Index };

    public async Task LeaveAsync()
    {
        var hub = _hub;
        (_hub, Room, Ticket) = (null, null, null);
        if (hub is not null) await hub.DisposeAsync();
    }
    public async ValueTask DisposeAsync() => await LeaveAsync();
}
