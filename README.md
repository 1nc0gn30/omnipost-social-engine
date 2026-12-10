<div align="center">

# Omnipost Social Engine

Post formatter, thread splitter, hook generator, alt-text auditor, UTM builder, campaign exporter, and MCP server behind a loopback web workstation.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-informational?style=flat-square)](package.json)
[![Python: 3.9+](https://img.shields.io/badge/python-3.9%2B-green?style=flat-square)](pyproject.toml)
[![Deps: stdlib only](https://img.shields.io/badge/deps-stdlib_only-lightgrey?style=flat-square)](src/omnipost_social_engine/cli.py)

</div>

| Loopback | Runtime | Character limits | MCP tools |
| --- | --- | --- | --- |
| `127.0.0.1:8091` | Python 3.9+, stdlib only | X/Twitter 280 · Bluesky 300 · Threads/Mastodon 500 · LinkedIn 3000 | 12 over stdio |

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/omnipost-social-engine.git
cd omnipost-social-engine
PYTHONPATH=src python3 -m omnipost_social_engine.cli serve --host 127.0.0.1 --port 8091
```

Open `http://127.0.0.1:8091`. After `python3 -m pip install -e .`, the same endpoint starts with `omnipost serve --host 127.0.0.1 --port 8091`. `python3 server.py` and `npm start` bind the same host and port; `bin/omnipost.js` forwards `web` to the same serve command.

## Architecture

Includes a local loopback **Google Material 3** web workbench and CLI.

```mermaid
flowchart LR
    CLI[omnipost CLI<br/>src/omnipost_social_engine/cli.py] --> F[formatter / thread_splitter]
    CLI --> H[hook_generator / accessibility_synthesizer]
    CLI --> U[utm_builder / campaign_exporter]
    CLI --> M[mcp_server<br/>12 tools over stdio]
    CLI --> W[ui_server<br/>127.0.0.1:8091]
    W --> UI[public/index.html<br/>Material 3 Studio]
```

## CLI & API

| CLI command | Purpose |
| --- | --- |
| `omnipost serve --host 127.0.0.1 --port 8091` | Start the loopback Studio and HTTP API |
| `omnipost format TEXT --platform bluesky --style bold --tags a,b` | Format one post, check length, apply Unicode style |
| `omnipost split FILE --platform twitter --limit 280` | Split long copy into numbered thread segments |
| `omnipost hooks TOPIC --niche tech --count 10` | Generate hook candidates for a topic |
| `omnipost analyze TEXT --platform linkedin` | Score readability and engagement readiness (0-100) |
| `omnipost export campaign.json --format csv --preset buffer` | Export a campaign to CSV, JSON, or Markdown |
| `omnipost accessibility --alt TEXT --platform mastodon` | Audit alt text and scan for content warnings (`a11y` alias) |
| `omnipost utm --url URL --platform twitter --campaign NAME` | Build, sanitize (`--sanitize`), or fan out (`--campaign-links`) tracked URLs |
| `omnipost platform --json` | Print platform limits and diagnostics (`diagnostics` alias) |
| `omnipost mcp` / `omnipost mcp-config --client claude` | Run the stdio MCP server / print client config |
| `omnipost test` | Run the test suite |

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health`, `/api/health` | Liveness check and Python runtime version |
| `GET` | `/api/diagnostics` | Platform limits and engine diagnostics |
| `GET` | `/api/mcp/config` | Paste-ready MCP client configs |
| `POST` | `/api/format` | Format and style post text |
| `POST` | `/api/split` | Split text into thread segments |
| `GET`/`POST` | `/api/hooks` | Generate hooks by topic, niche, framework |
| `POST` | `/api/analyze` | Engagement and readability scores |
| `POST` | `/api/export` | Campaign export (`json`, `csv`, `markdown`, `txt`) |
| `GET`/`POST` | `/api/accessibility` | Alt-text and content-warning checks |
| `POST` | `/api/utm/build`, `/sanitize`, `/campaign-links`, `/tag-post`, `/vanity` | UTM build, ID strip, fan-out, post tagging, redirect page |

## Tests

```bash
PYTHONPATH=src pytest tests -v   # full suite (Makefile: make test)
omnipost test                      # same suite through the CLI
```

<details>
<summary>Project tree</summary>

```text
.
├── bin/omnipost.js                  # node launcher: web UI, Electron shell, CLI passthrough
├── server.py                        # standalone loopback server (127.0.0.1:8091)
├── src/omnipost_social_engine/
│   ├── cli.py                       # serve, format, split, hooks, analyze, export, accessibility, utm, platform, mcp, test
│   ├── ui_server.py                 # loopback HTTP API + Studio UI
│   ├── mcp_server.py                # 12-tool JSON-RPC 2.0 stdio server
│   ├── formatter.py                 # platform length checks + Unicode styles
│   ├── thread_splitter.py           # sentence-bounded segmentation
│   ├── hook_generator.py            # 9-framework hook templates
│   ├── accessibility_synthesizer.py # WCAG 2.2 alt-text audit
│   ├── utm_builder.py               # UTM build, click-ID strip, vanity redirect
│   ├── campaign_exporter.py         # Buffer/Hootsuite/Typefully CSV, JSON, Markdown
│   └── schedule_planner.py          # posting schedule planner
├── public/index.html                # Material 3 Studio UI
├── examples/developer-thread/       # sample thread draft
├── examples/launch-campaign/        # sample campaign JSON
├── examples/mcp-clients/            # sample MCP client configs
├── tests/                           # 14 pytest files
└── electron/main.cjs                # desktop shell (npm run electron)
```

</details>

## License

MIT — see [LICENSE](LICENSE). Built by **Neal Frazier Tech ([@1nc0gn30](https://github.com/1nc0gn30)) · [NullAI Platform](https://nullai.tech)**.
