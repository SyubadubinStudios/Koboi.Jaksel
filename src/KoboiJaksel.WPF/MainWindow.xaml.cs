using System.IO;
using System.Windows;
using KoboiJaksel.Blazor.Services;
using KoboiJaksel.Gameplay;
using KoboiJaksel.Persistence;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Web.WebView2.Core;

namespace KoboiJaksel.WPF;

public partial class MainWindow : Window
{
    public MainWindow()
    {
        var services = new ServiceCollection();
        services.AddWpfBlazorWebView();
#if DEBUG
        services.AddBlazorWebViewDeveloperTools();
#endif
        services.AddKoboiJaksel(new HostInfo("wpf") { Exit = Close, ToggleFullscreen = ToggleFullscreen });
        var store = new SqliteStore(SqliteStore.DefaultPath);
        services.AddSingleton<IProfileStore>(store).AddSingleton<ILeaderboard>(store).AddSingleton<ILevelStore>(store);
        InitializeComponent();
        Web.Services = services.BuildServiceProvider();
        Web.BlazorWebViewInitializing += (_, e) =>
        {
            // Music may start on the menu before the first click; browser data stays next to the save file.
            e.EnvironmentOptions = new CoreWebView2EnvironmentOptions("--autoplay-policy=no-user-gesture-required");
            e.UserDataFolder = Path.Combine(Path.GetDirectoryName(SqliteStore.DefaultPath)!, "WebView2");
        };
        Web.BlazorWebViewInitialized += (_, e) =>
        {
            e.WebView.DefaultBackgroundColor = System.Drawing.Color.FromArgb(0x14, 0x14, 0x3a);
            e.WebView.CoreWebView2.Settings.AreBrowserAcceleratorKeysEnabled = false;
            e.WebView.CoreWebView2.Settings.IsZoomControlEnabled = false;
        };
    }

    private void ToggleFullscreen()
    {
        var full = WindowStyle != WindowStyle.None;
        // Leaving the maximised state first makes Windows recompute the size so the taskbar is covered.
        WindowState = WindowState.Normal;
        WindowStyle = full ? WindowStyle.None : WindowStyle.SingleBorderWindow;
        ResizeMode = full ? ResizeMode.NoResize : ResizeMode.CanResize;
        if (full) WindowState = WindowState.Maximized;
    }
}
