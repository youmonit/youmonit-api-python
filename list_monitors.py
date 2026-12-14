"""Print every monitor with its current state.

    python list_monitors.py            all monitors
    python list_monitors.py offline    only those that are down
"""
import sys

from youmonit import YouMonit, YouMonitError


def main() -> int:
    ym = YouMonit()
    filters = {"status": sys.argv[1]} if len(sys.argv) > 1 else {}
    try:
        print(f"Workspace: {ym.me()['name']}\n")
        print(f"{'ID':<6} {'STATE':<9} {'TYPE':<8} {'MS':>8}  NAME")
        n = 0
        for m in ym.all_monitors(**filters):
            ms = m["last_response_ms"] if m["last_response_ms"] is not None else "-"
            paused = "  (paused)" if m["is_paused"] else ""
            print(f"{m['id']:<6} {m['last_status']:<9} {m['type']:<8} {ms:>8}  {m['name']}{paused}")
            n += 1
        print(f"\n{n} monitor(s)")
    except YouMonitError as e:
        print(f"YouMonit API error {e.status}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
