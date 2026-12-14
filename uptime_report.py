"""Uptime of every monitor over a period, as a table or as CSV.

    python uptime_report.py              last 7 days
    python uptime_report.py 30d          24h, 7d, 30d or 90d
    python uptime_report.py 30d --csv > uptime.csv
"""
import csv
import sys

from youmonit import YouMonit, YouMonitError


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    period = args[0] if args else "7d"
    as_csv = "--csv" in sys.argv

    ym = YouMonit()
    try:
        rows = []
        for m in ym.all_monitors():
            u = ym.uptime(m["id"], period)
            rows.append((m["id"], m["name"], m["type"], u["uptime_pct"], u["avg_ms"], u["count"]))
        open_incidents = ym.incidents(status="open")["incidents"]
    except YouMonitError as e:
        print(f"YouMonit API error {e.status}: {e}", file=sys.stderr)
        return 1

    if as_csv:
        out = csv.writer(sys.stdout)
        out.writerow(["id", "name", "type", "uptime_pct", "avg_ms", "checks"])
        out.writerows(rows)
        return 0

    print(f"Uptime, last {period}\n")
    print(f"{'MONITOR':<36} {'UPTIME':>9} {'AVG MS':>9} {'CHECKS':>8}")
    for _id, name, _type, pct, avg, count in rows:
        avg = avg if avg is not None else "-"
        print(f"{name[:36]:<36} {pct:>8.2f}% {avg:>9} {count:>8}")

    print(f"\nOpen incidents: {len(open_incidents)}")
    for i in open_incidents:
        print(f"  #{i['id']}  {i['monitor_name']}  since {i['started_at']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
