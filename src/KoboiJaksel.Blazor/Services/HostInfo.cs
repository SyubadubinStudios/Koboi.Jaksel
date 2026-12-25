namespace KoboiJaksel.Blazor.Services;

/// <summary>What the surrounding host can do. Host-specific code stays in the host project.</summary>
public sealed record HostInfo(string Name)
{
    /// <summary>Closes the application, or null where that makes no sense (the web).</summary>
    public Action? Exit { get; init; }
    public Action? ToggleFullscreen { get; init; }
    /// <summary>Server that delivered the page, when there is one.</summary>
    public string? Origin { get; init; }
}
