# YouMonit API: Python examples

Working Python examples for the API of [YouMonit](https://www.youmonit.com), a service that watches your websites, APIs, servers and AI agents and alerts you when something breaks.

The client is one file and uses only the standard library, so there is nothing to install. Copy `youmonit.py` into your project, or read it as a reference for writing your own.

## What is here

| File | What it does |
| --- | --- |
| `youmonit.py` | The client: monitors, checks, uptime, incidents. |
| `list_monitors.py` | Prints every monitor with its current state. |
| `create_monitor.py` | Creates a website monitor. |
| `uptime_report.py` | Uptime of every monitor over a period, as a table or CSV. |
| `pause_during_deploy.py` | Pauses tagged monitors around a deploy command and resumes them after. |

## Before you start

1. Sign in to [YouMonit](https://www.youmonit.com).
2. In the app open **Integrations & API** and create an API key. It starts with `ymk_live_` and is shown once.
3. Give the key only the scopes you need:

| Scope | Needed for |
| --- | --- |
| `read:monitors` | Listing monitors, checks and uptime |
| `write:monitors` | Creating, changing, pausing and deleting monitors |
| `read:incidents` | Listing incidents |
| `write:incidents` | Acknowledging incidents |
| `read:members` | `me()`, the workspace the key belongs to |

You need Python 3.9 or newer.

## Run the examples

```bash
export YOUMONIT_API_KEY=ymk_live_your_key

python list_monitors.py                 # all monitors
python list_monitors.py offline         # only those that are down
python create_monitor.py https://shop.example.com "Storefront"
python uptime_report.py 30d --csv > uptime.csv
python pause_during_deploy.py --tag production -- ./deploy.sh
```

## Use the client in your code

```python
from youmonit import YouMonit, YouMonitError

ym = YouMonit()   # reads YOUMONIT_API_KEY, or pass the key as the first argument

# What is down right now?
for monitor in ym.all_monitors(status="offline"):
    print(monitor["name"], "is down")

# Uptime over the last 30 days.
print(ym.uptime(123, "30d")["uptime_pct"], "%")

# Errors carry the HTTP status.
try:
    ym.create_monitor(type="web", name="Storefront", target="https://shop.example.com")
except YouMonitError as e:
    print(e.status, e)
```

## Errors

A failed call raises `YouMonitError`. Its `status` is the HTTP status and its text is what the API returned.

| Status | Meaning |
| --- | --- |
| 401 | The key is missing, wrong or revoked. |
| 403 | The key lacks the scope the call needs. The message names the scope. |
| 404 | No such monitor or incident in this workspace. |
| 422 | Invalid input, or a limit of your plan was reached. |

## Good to know

- Lists are paged, at most 100 items per page. `all_monitors()` walks the pages for you.
- Which monitor types and how short an interval you can use depends on your [plan](https://www.youmonit.com/pricing).
- Keep the key out of your repository. The examples read it from the environment.
- If you write your own client with `urllib`, set a `User-Agent`. Requests with the default `Python-urllib` one are refused. `youmonit.py` sets one.

## Links

- [YouMonit](https://www.youmonit.com)
- [API reference](https://www.youmonit.com/docs) and the [OpenAPI file](https://www.youmonit.com/openapi.json)
- [PHP examples](https://github.com/youmonit/youmonit-api-php)
- [Webhook receiver in PHP](https://github.com/youmonit/youmonit-webhook-php)
- [MCP examples](https://github.com/youmonit/youmonit-mcp-example)
- Questions: support@youmonit.com

## License

MIT
