"""Read production and reservations from GitHub. Never dispatch or change asset status."""
import argparse
import collections
import json
import re
import subprocess
import sys

BASE = "production/map001/integration"
ROOT = "work/map001/production/manifest/"
LOCK = "collaboration/studio-jobs/"
CLAIMS = "collaboration/claims.py"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def read(rev, name):
    return json.loads(git("show", rev + ":" + ROOT + name + ".json"))


def inventory(rev):
    index = read(rev, "index")
    rows = {}
    counts = index["category_actual_counts"]
    if set(counts) != set("ABCDEFGHIJKLMNOPQRS"):
        raise SystemExit("Unexpected categories. Reconcile with the integrator.")
    for category, count in counts.items():
        group = read(rev, category)
        if len(group) != count:
            raise SystemExit("Count mismatch in " + category)
        for row in group:
            key = row["id"]
            if (key in rows or not key.startswith(category + "-")
                    or not re.fullmatch("[A-Z0-9_-]+", key)):
                raise SystemExit("Duplicate or unexpected ID " + key)
            rows[key] = row
    states = collections.Counter(x["current_status"] for x in rows.values())
    if len(rows) != index["baseline_total"] or dict(states) != index["baseline_status"]:
        raise SystemExit("Manifest disagrees with categories. Stop and reconcile.")
    return index, rows


def reservations(*args):
    return subprocess.check_output([sys.executable, "-B", CLAIMS, *args], text=True)


def summary(rev, index, rows, claims):
    print("Production", rev, "| recorded policy", index.get("execution_hold", {}))
    print("Category totals", index["baseline_status"])
    print("Reported assignments (confirm freshness)", index.get("actual_in_flight", {}))
    print("Reservations (including work awaiting review)")
    held = set()
    for branch, item in sorted(claims.items()):
        print(branch, item["started"], *item["paths"])
        held.update(p.casefold() for p in item["paths"])
    print("Review leads only. Check latest evidence, existing reviews and owners first.")
    for lane, queue in sorted(index["ready_queues"].items()):
        leads = sorted(k for k, r in rows.items()
                       if r["assigned_agent"] == lane and r["current_status"] == "REVIEW_PENDING"
                       and LOCK + k.lower() not in held)
        print(lane, index["roles"][str(int(lane))], "| recorded queue", queue,
              "| review leads", len(leads), *leads)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claim", metavar="ID", action="append", default=[])
    parser.add_argument("--path", action="append", default=[], help="additional literal write path")
    args = parser.parse_args()
    rev = git("rev-parse", "origin/" + BASE)
    if git("ls-remote", "--exit-code", "origin", "refs/heads/" + BASE).split()[0] != rev:
        raise SystemExit("Stale production ref. Fetch origin and reconsider.")
    index, rows = inventory(rev)
    if not args.claim:
        if args.path:
            parser.error("--path requires --claim")
        summary(rev, index, rows, json.loads(reservations("list")))
        return
    branch = git("branch", "--show-current")
    match = re.fullmatch(r"agent/([a-z0-9][a-z0-9-]*)/([a-z0-9][a-z0-9._-]*)", branch)
    if not match or git("rev-parse", "HEAD") != rev or git("status", "--porcelain"):
        raise SystemExit("Use a fresh clean agent/<owner>/<task> at the live production SHA.")
    if git("ls-remote", "--heads", "origin", "refs/heads/" + branch):
        raise SystemExit("Remote branch already exists. Inspect previous work.")
    keys = [k.upper() for k in args.claim]
    if len(set(keys)) != len(keys) or any(k not in rows for k in keys):
        raise SystemExit("Duplicate or unknown Map 001 ID.")
    folder = "work/" + "/".join(match.groups())
    if git("ls-tree", "HEAD", "--", folder):
        raise SystemExit("Work folder already exists. Use a new task name.")
    # Same ID collides across different owners, folders and job types.
    paths = [LOCK + k.lower() for k in keys] + [folder] + args.path
    print(reservations("claim", *paths), end="")
    print("Reserved only. No approval or status change.", folder)


if __name__ == "__main__":
    main()
