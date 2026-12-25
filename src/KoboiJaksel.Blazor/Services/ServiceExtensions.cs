using KoboiJaksel.Content;
using Microsoft.Extensions.DependencyInjection;

namespace KoboiJaksel.Blazor.Services;

public static class ServiceExtensions
{
    /// <summary>Registers the game. The host adds its stores (IProfileStore, ILeaderboard, ILevelStore) and a HostInfo.</summary>
    public static IServiceCollection AddKoboiJaksel(this IServiceCollection services, HostInfo host)
    {
        services.AddSingleton(host);
        services.AddSingleton(GameContent.Default);
        services.AddScoped(_ => new HttpClient());
        services.AddScoped<GameBridge>();
        services.AddScoped<OnlineScores>();
        services.AddScoped<CoopClient>();
        services.AddScoped<GameState>();
        return services;
    }
}
