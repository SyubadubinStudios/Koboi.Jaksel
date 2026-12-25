namespace KoboiJaksel.Core.Contracts;

/// <summary>Id stays with a player; Index is the player number and may close up when somebody leaves the lobby.</summary>
public sealed record Seat { public string Id { get; init; } = ""; public int Index { get; init; } public string Name { get; init; } = ""; public string Character { get; init; } = "jaka"; public string[] Loadout { get; init; } = []; public bool Ready { get; init; } }
public sealed record RoomInfo { public string Code { get; init; } = ""; public string Level { get; init; } = ""; public Seat[] Seats { get; init; } = []; }
/// <summary>Answer to creating or joining a room. The token lets the renderer's own connection claim the seat.</summary>
public sealed record Ticket { public string Token { get; init; } = ""; public string SeatId { get; init; } = ""; public required RoomInfo Room { get; init; } }
