# Running a server

*[Bahasa Indonesia](../id/server.md)*

The server hosts the web version, the online score boards and co-op rooms. One process, one SQLite file.

```bash
dotnet publish src/KoboiJaksel.Server -c Release -o publish/server
cd publish/server
dotnet KoboiJaksel.Server.dll --urls http://0.0.0.0:5080 --Database /var/lib/koboi/server.db
```

| Setting | Default | Meaning |
|---|---|---|
| `Database` | `data/server.db` next to the app | Score database |
| `--urls` or `ASPNETCORE_URLS` | from the launch profile | Address to listen on |

Players using the desktop apps enter the server address under *Settings*, *Online*. The web version uses the server it came from.

**Use HTTPS on the internet.** Browsers only offer WebGPU on `https://` or `localhost`; without it, players get the WebGL2 version. Put a reverse proxy in front that supports WebSockets. Rooms live in memory, so run a single instance.

## Interface

| | |
|---|---|
| `GET /api/health` | `"ok"` |
| `GET /api/scores/{board}?count=20` | Best scores, highest first |
| `POST /api/scores` | Submit a score; 20 per minute per address |
| `/hub/coop` | SignalR hub for lobby and match |

## Limits you should know

- **Scores are sent by the player's own machine.** The server refuses impossible values but cannot prove a run happened. Do not attach prizes to the board without adding replay checks.
- There are no accounts. Names are free text, cleaned and cut to 16 characters.
- The match runs on the host's machine. If the host leaves, it ends for everyone.
- Behind a proxy, the rate limit sees the proxy's address unless you configure forwarded headers.
