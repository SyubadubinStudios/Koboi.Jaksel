using KoboiJaksel.Blazor;
using KoboiJaksel.Blazor.Services;
using KoboiJaksel.Gameplay;
using KoboiJaksel.Web;
using Microsoft.AspNetCore.Components.WebAssembly.Hosting;

var builder = WebAssemblyHostBuilder.CreateDefault(args);
builder.RootComponents.Add<KoboiApp>("#app");
builder.Services.AddKoboiJaksel(new HostInfo("web") { Origin = builder.HostEnvironment.BaseAddress });
builder.Services.AddScoped<BrowserStore>();
builder.Services.AddScoped<IProfileStore>(s => s.GetRequiredService<BrowserStore>());
builder.Services.AddScoped<ILeaderboard>(s => s.GetRequiredService<BrowserStore>());
builder.Services.AddScoped<ILevelStore>(s => s.GetRequiredService<BrowserStore>());
await builder.Build().RunAsync();
