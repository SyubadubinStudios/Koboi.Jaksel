using KoboiJaksel.Core;
using KoboiJaksel.Core.Contracts;
using Microsoft.AspNetCore.Components;
using Microsoft.JSInterop;

namespace KoboiJaksel.Blazor.Services;

/// <summary>
/// The only door between C# and the renderer. Missions go in as one JSON document; events and HUD numbers come back
/// in batches about 15 times a second. Transforms never cross.
/// </summary>
public sealed class GameBridge(IJSRuntime js) : IAsyncDisposable
{
    private IJSObjectReference? _module;
    private DotNetObjectReference<GameBridge>? _self;

    public event Action<double>? Progress;
    public event Action<FrameBatch>? Frame;
    public event Action? PauseRequested;
    public event Action<int, double>? Fps;

    /// <summary>webgpu or webgl2, once the renderer runs.</summary>
    public string Backend { get; private set; } = "";
    public string? Failure { get; private set; }
    public bool Ready => Backend.Length > 0;

    public async Task BootAsync(ElementReference host, RendererSettings settings)
    {
        _module = await js.InvokeAsync<IJSObjectReference>("import", "./_content/KoboiJaksel.Blazor/bridge.js");
        _self = DotNetObjectReference.Create(this);
        try { Backend = await _module.InvokeAsync<string>("boot", host, _self, GameJson.Write(settings)); }
        catch (JSException e) { Failure = e.Message; }
    }

    public Task StartAsync(MissionConfig config, Language language, CoopOptions? coop) => Call("start", GameJson.Write(config, GameJson.For(language)), coop is null ? null : GameJson.Write(coop));
    public Task StartAsync(string configJson, CoopOptions coop) => Call("start", configJson, GameJson.Write(coop));
    public Task StopAsync() => Call("stop");
    public Task PauseAsync(bool on) => Call("pause", on);
    public Task ReviveAsync() => Call("revive");
    public Task ActionAsync(string name, bool down) => Call("action", name, down);
    public Task DifficultyAsync(DifficultySettings d) => Call("difficulty", GameJson.Write(d));
    public Task ApplyAsync(RendererSettings s) => Call("apply", GameJson.Write(s));
    public Task SoundAsync(string name) => Call("sound", name);
    public Task VoiceAsync(string key, string speaker, int letters) => Call("voice", key, speaker, letters);
    public Task MusicAsync(string? theme) => Call("music", theme);
    public Task PreviewAsync(string kind, string model, string rig, double height, bool silhouette = false) => Call("preview", kind, model, rig, height, silhouette);
    public Task HidePreviewAsync() => Call("hidePreview");
    public Task SetLanguageAsync(Language l, bool reducedMotion) => Call("page", l == Language.En ? "en" : "id", reducedMotion);
    public Task DownloadAsync(string file, string text) => Call("download", file, text);
    public Task FullscreenAsync() => Call("fullscreen");
    public async Task<double[]> ViewportAsync() => _module is null ? [1, 1] : await _module.InvokeAsync<double[]>("viewport");
    public async Task<double[]?> HomographyAsync(double[] points) => _module is null ? null : await _module.InvokeAsync<double[]?>("calibrate", points);

    [JSInvokable] public void OnProgress(double value) => Progress?.Invoke(value);
    [JSInvokable] public void OnFrame(string json) => Frame?.Invoke(GameJson.Read<FrameBatch>(json));
    [JSInvokable] public void OnPauseRequested() => PauseRequested?.Invoke();
    [JSInvokable] public void OnFps(int fps, double scale) => Fps?.Invoke(fps, scale);

    private Task Call(string method, params object?[] args) => _module is null || !Ready ? Task.CompletedTask : _module.InvokeVoidAsync(method, args).AsTask();

    public async ValueTask DisposeAsync()
    {
        try { if (_module is not null) { await _module.InvokeVoidAsync("dispose"); await _module.DisposeAsync(); } }
        catch (JSDisconnectedException) { }
        _self?.Dispose();
    }
}
