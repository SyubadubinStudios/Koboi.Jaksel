using System.Collections.Concurrent;
using System.Security.Cryptography;
using KoboiJaksel.Core.Contracts;

namespace KoboiJaksel.Server;

public sealed class Room(string code)
{
    public const int MaxSeats = 4;
    private readonly Lock _gate = new();
    private readonly List<Occupant> _seats = [];
    private sealed record Occupant(string Connection, string Token) { public required Seat Seat { get; set; } public string? Stream { get; set; } }

    public string Code { get; } = code;
    public string Level { get; private set; } = "";
    public bool Playing { get; private set; }
    public DateTime Touched { get; private set; } = DateTime.UtcNow;
    /// <summary>Renderer connection of the player who simulates the match.</summary>
    public string? HostStream { get { lock (_gate) return _seats.FirstOrDefault(s => s.Seat.Index == 0)?.Stream; } }

    public RoomInfo Info() { lock (_gate) return new RoomInfo { Code = Code, Level = Level, Seats = [.. _seats.Select(s => s.Seat)] }; }

    public Ticket? Join(string connection, Seat wanted)
    {
        lock (_gate)
        {
            if (Playing || _seats.Count >= MaxSeats) return null;
            var token = Convert.ToHexString(RandomNumberGenerator.GetBytes(16));
            var id = Guid.NewGuid().ToString("N")[..8];
            _seats.Add(new Occupant(connection, token) { Seat = wanted with { Id = id, Index = _seats.Count, Ready = _seats.Count == 0 } });
            Touched = DateTime.UtcNow;
            return new Ticket { Token = token, SeatId = id, Room = new RoomInfo { Code = Code, Level = Level, Seats = [.. _seats.Select(s => s.Seat)] } };
        }
    }

    public void Update(string connection, Seat seat) { lock (_gate) if (_seats.Find(s => s.Connection == connection) is { } o) o.Seat = seat with { Id = o.Seat.Id, Index = o.Seat.Index }; }
    public bool IsHost(string connection) { lock (_gate) return _seats.Count > 0 && _seats[0].Connection == connection; }
    public void Choose(string level) => Level = level;
    public bool Start() { lock (_gate) { if (_seats.Count < 2 || !_seats.All(s => s.Seat.Ready)) return false; Playing = true; Touched = DateTime.UtcNow; return true; } }
    public void Finish() { lock (_gate) { Playing = false; foreach (var s in _seats) s.Stream = null; CloseUp(); } }
    private void CloseUp() { for (var n = 0; n < _seats.Count; n++) _seats[n].Seat = _seats[n].Seat with { Index = n }; }

    /// <returns>Seat index when the token is valid.</returns>
    public int? Claim(string token, string stream) { lock (_gate) { if (_seats.Find(s => s.Token == token) is not { } o) return null; o.Stream = stream; Touched = DateTime.UtcNow; return o.Seat.Index; } }

    /// <returns>True when the room has to close: it is empty, or the simulating host left.</returns>
    public bool Leave(string connection)
    {
        lock (_gate)
        {
            var i = _seats.FindIndex(s => s.Connection == connection);
            if (i < 0) return false;
            _seats.RemoveAt(i);
            if (i == 0 || _seats.Count == 0) return true;
            // Seat numbers are player numbers during a match, so they only close up in the lobby.
            if (!Playing) CloseUp();
            return false;
        }
    }
}

public sealed class RoomRegistry
{
    private const int MaxRooms = 500;
    // No vowels or lookalikes: codes are easy to read aloud and never spell anything.
    private const string Alphabet = "BCDFGHJKLMNPQRSTVWXZ";
    private static readonly TimeSpan Idle = TimeSpan.FromHours(2);
    private readonly ConcurrentDictionary<string, Room> _rooms = new(StringComparer.OrdinalIgnoreCase);

    public int Count => _rooms.Count;
    public Room? Find(string code) => _rooms.GetValueOrDefault(code.Trim());
    public void Close(string code) => _rooms.TryRemove(code, out _);

    public Room? Create()
    {
        foreach (var (k, r) in _rooms) if (DateTime.UtcNow - r.Touched > Idle) _rooms.TryRemove(k, out _);
        for (var i = 0; i < 20 && _rooms.Count < MaxRooms; i++)
        {
            var room = new Room(RandomNumberGenerator.GetString(Alphabet, 4));
            if (_rooms.TryAdd(room.Code, room)) return room;
        }
        return null;
    }
}
