using KoboiJaksel.Content;
using KoboiJaksel.Core.Contracts;
using Microsoft.AspNetCore.SignalR;

namespace KoboiJaksel.Server;

/// <summary>
/// Two kinds of connection meet here. The lobby is driven by the C# client. During a match every renderer opens its
/// own connection and exchanges snapshots and aim data, which this hub only relays: the host's machine simulates.
/// </summary>
public sealed class CoopHub(RoomRegistry rooms, GameContent content) : Hub
{
    private const string RoomKey = "room", SeatKey = "seat";
    private static string Stream(string code) => "stream:" + code;

    // ---- lobby
    public async Task<Ticket?> CreateRoom(Seat seat)
    {
        if (Context.Items.ContainsKey(RoomKey) || rooms.Create() is not { } room) return null;
        room.Choose(content.Levels[0].Id);
        return await Enter(room, seat);
    }

    public async Task<Ticket?> JoinRoom(string code, Seat seat) => Context.Items.ContainsKey(RoomKey) || rooms.Find(code) is not { } room ? null : await Enter(room, seat);

    private async Task<Ticket?> Enter(Room room, Seat seat)
    {
        if (room.Join(Context.ConnectionId, Clean(seat)) is not { } ticket) return null;
        Context.Items[RoomKey] = room;
        await Groups.AddToGroupAsync(Context.ConnectionId, room.Code);
        await Clients.OthersInGroup(room.Code).SendAsync("Room", ticket.Room);
        return ticket;
    }

    public async Task UpdateSeat(Seat seat)
    {
        if (Current is not { } room) return;
        room.Update(Context.ConnectionId, Clean(seat));
        await Clients.Group(room.Code).SendAsync("Room", room.Info());
    }

    public async Task ChooseLevel(string level)
    {
        if (Current is not { } room || !room.IsHost(Context.ConnectionId) || content.Levels.All(l => l.Id != level)) return;
        room.Choose(level);
        await Clients.Group(room.Code).SendAsync("Room", room.Info());
    }

    /// <summary>The host builds the mission for everybody, so all renderers load exactly the same data.</summary>
    public async Task<bool> StartMission(string configJson)
    {
        if (Current is not { } room || !room.IsHost(Context.ConnectionId) || !room.Start()) return false;
        await Clients.OthersInGroup(room.Code).SendAsync("Started", configJson);
        return true;
    }

    public async Task MissionEnded()
    {
        if (Current is not { } room || !room.IsHost(Context.ConnectionId)) return;
        room.Finish();
        await Clients.Group(room.Code).SendAsync("Room", room.Info());
    }

    // ---- realtime stream
    public async Task<bool> JoinStream(string code, string token)
    {
        if (rooms.Find(code) is not { } room || room.Claim(token, Context.ConnectionId) is not { } seat) return false;
        Context.Items[SeatKey] = seat;
        await Groups.AddToGroupAsync(Context.ConnectionId, Stream(room.Code));
        return true;
    }

    public Task Snapshot(string code, string json) => Context.Items[SeatKey] is 0 && rooms.Find(code) is { } room && room.HostStream == Context.ConnectionId ? Clients.OthersInGroup(Stream(room.Code)).SendAsync("Snapshot", json) : Task.CompletedTask;

    /// <summary>A guest may only move its own crosshair: the seat number inside the message must be the one it claimed.</summary>
    public Task Input(string code, string json) => Context.Items[SeatKey] is int seat and > 0 && json.StartsWith($"[{seat},", StringComparison.Ordinal) && rooms.Find(code)?.HostStream is { } host ? Clients.Client(host).SendAsync("Input", json) : Task.CompletedTask;
    public Task Revive(string code, string _) => Context.Items.ContainsKey(SeatKey) && rooms.Find(code)?.HostStream is { } host ? Clients.Client(host).SendAsync("Revive") : Task.CompletedTask;

    public override async Task OnDisconnectedAsync(Exception? exception)
    {
        if (Current is { } room)
        {
            if (room.Leave(Context.ConnectionId)) { rooms.Close(room.Code); await Clients.Group(room.Code).SendAsync("Closed"); }
            else await Clients.Group(room.Code).SendAsync("Room", room.Info());
        }
        await base.OnDisconnectedAsync(exception);
    }

    private Room? Current => Context.Items.TryGetValue(RoomKey, out var r) ? r as Room : null;
    private Seat Clean(Seat s) => s with { Name = Names.Clean(s.Name), Character = content.Character(s.Character).Id, Loadout = [.. s.Loadout.Where(w => content.Weapons.Any(x => x.Id == w)).Take(3)] };
}
