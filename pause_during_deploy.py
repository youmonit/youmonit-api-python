"""Pause monitors while you deploy, then resume them.

Use it as a wrapper around your deploy command, so a planned restart does
not open an incident and wake somebody up:

    python pause_during_deploy.py --tag production -- ./deploy.sh

Everything after `--` is the command to run. Monitors with the given tag
are paused before it starts and resumed when it ends, also when it fails.
The key needs the scope write:monitors.
"""
import subprocess
import sys

from youmonit import YouMonit, YouMonitError


def main() -> int:
    argv = sys.argv[1:]
    if "--" not in argv or "--tag" not in argv:
        print("Usage: python pause_during_deploy.py --tag <tag> -- <command...>", file=sys.stderr)
        return 1
    tag = argv[argv.index("--tag") + 1]
    command = argv[argv.index("--") + 1:]

    ym = YouMonit()
    try:
        # Leave alone what somebody paused by hand.
        ids = [m["id"] for m in ym.all_monitors(tag=tag) if not m["is_paused"]]
        for mid in ids:
            ym.pause_monitor(mid)
    except YouMonitError as e:
        print(f"YouMonit API error {e.status}: {e}", file=sys.stderr)
        return 1
    print(f"Paused {len(ids)} monitor(s) tagged '{tag}'.")

    try:
        code = subprocess.call(command)
    finally:
        for mid in ids:
            try:
                ym.resume_monitor(mid)
            except YouMonitError as e:
                print(f"Could not resume monitor {mid}: {e}", file=sys.stderr)
        print(f"Resumed {len(ids)} monitor(s).")
    return code


if __name__ == "__main__":
    sys.exit(main())
