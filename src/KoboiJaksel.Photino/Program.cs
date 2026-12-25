using KoboiJaksel.Blazor;
using KoboiJaksel.Blazor.Services;
using KoboiJaksel.Gameplay;
using KoboiJaksel.Persistence;
using Microsoft.Extensions.DependencyInjection;
using Photino.Blazor;

namespace KoboiJaksel.Photino;

internal static class Program
{
    [STAThread]
    private static void Main(string[] args)
    {
        PhotinoBlazorApp? app = null;
        var builder = PhotinoBlazorAppBuilder.CreateDefault(args);
        builder.RootComponents.Add<KoboiApp>("#app");
        builder.Services.AddKoboiJaksel(new HostInfo("photino")
        {
            Exit = () => app?.MainWindow.Close(),
            ToggleFullscreen = () => app?.MainWindow.SetFullScreen(!app.MainWindow.FullScreen),
        });
        var store = new SqliteStore(SqliteStore.DefaultPath);
        builder.Services.AddSingleton<IProfileStore>(store).AddSingleton<ILeaderboard>(store).AddSingleton<ILevelStore>(store);

        app = builder.Build();
        var window = app.MainWindow.SetLogVerbosity(0).SetTitle("Koboi Jaksel").SetUseOsDefaultSize(false).SetSize(1280, 760).Center().SetMediaAutoplayEnabled(true).SetContextMenuEnabled(false);
        // Linux window managers want a png; there the desktop entry provides the icon instead.
        var icon = Path.Combine(AppContext.BaseDirectory, "favicon.ico");
        if (OperatingSystem.IsWindows() && File.Exists(icon)) window.SetIconFile(icon);
        AppDomain.CurrentDomain.UnhandledException += (_, e) => app.MainWindow.ShowMessage("Koboi Jaksel", e.ExceptionObject.ToString());
        app.Run();
    }
}
