using System.Globalization;
using KoboiJaksel.Blazor.Services;
using KoboiJaksel.Core.Contracts;
using Microsoft.AspNetCore.Components;

namespace KoboiJaksel.Blazor.Shared;

/// <summary>Common ground for every screen: game state, both languages and Indonesian number formatting.</summary>
public abstract class ScreenBase : ComponentBase, IDisposable
{
    private static readonly NumberFormatInfo Dots = new() { NumberGroupSeparator = ".", NumberDecimalSeparator = "," };

    [Inject] protected GameState G { get; set; } = null!;

    protected string T(string id, string en) => G.T(id, en);
    protected string T(Text text) => G.T(text);
    protected string N(double value, int decimals = 0) => value.ToString("N" + decimals, G.Lang == Language.En ? CultureInfo.InvariantCulture.NumberFormat : Dots);
    protected static string Clock(double seconds) => $"{(int)seconds / 60}:{(int)seconds % 60:00}";
    protected static string Asset(string path) => "_content/KoboiJaksel.Blazor/assets/" + path;
    /// <summary>CSS numbers must not follow the UI language.</summary>
    protected static string Css(double v) => v.ToString("0.###", CultureInfo.InvariantCulture);

    protected override void OnInitialized() => G.Changed += Refresh;
    protected void Refresh() => _ = InvokeAsync(StateHasChanged);

    public void Dispose()
    {
        G.Changed -= Refresh;
        Disposed();
        GC.SuppressFinalize(this);
    }
    protected virtual void Disposed() { }
}
