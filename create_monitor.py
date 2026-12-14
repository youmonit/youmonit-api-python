"""Create a website monitor.

    python create_monitor.py https://shop.example.com "Storefront"

The key needs the scope write:monitors.
"""
import sys
from urllib.parse import urlparse

from youmonit import YouMonit, YouMonitError


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python create_monitor.py <url> [name]", file=sys.stderr)
        return 1
    url = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else urlparse(url).hostname

    ym = YouMonit()
    try:
        monitor = ym.create_monitor(
            type="web",              # a website check over HTTP/HTTPS
            name=name,
            target=url,
            interval_seconds=300,    # not below the minimum of your plan
        )
    except YouMonitError as e:
        # 422 means invalid input or a limit of the plan (number of monitors,
        # shortest interval, monitor type). The message says which.
        print(f"YouMonit API error {e.status}: {e}", file=sys.stderr)
        return 1

    print(f"Created monitor #{monitor['id']} \"{monitor['name']}\"")
    print(f"Open it: https://www.youmonit.com/app/monitors/{monitor['id']}")
    # Later, for a planned maintenance:
    #   ym.pause_monitor(monitor["id"]);  ym.resume_monitor(monitor["id"])
    # And to remove it for good:
    #   ym.delete_monitor(monitor["id"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
