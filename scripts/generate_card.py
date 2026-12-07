#!/usr/bin/env python3

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import config
import render

ROOT = Path(__file__).resolve().parent.parent

DEMO = {
    "created_at": "2018-06-12T09:30:00Z",
    "followers": 2,
    "contributed": 7,
    "repos": 15,
    "stars": 21,
    "commits": 418,
    "loc_added": 64231,
    "loc_deleted": 12044,
    "loc": 52187,
}


def uptime(created_at: str) -> str:
    if config.BIRTHDAY:
        start = dt.date(*config.BIRTHDAY)
    else:
        start = dt.datetime.fromisoformat(created_at.replace("Z", "+00:00")).date()
    today = dt.date.today()

    years = today.year - start.year
    months = today.month - start.month
    days = today.day - start.day
    if days < 0:
        months -= 1
        previous_month = today.month - 1 or 12
        previous_year = today.year if today.month > 1 else today.year - 1
        import calendar
        days += calendar.monthrange(previous_year, previous_month)[1]
    if months < 0:
        years -= 1
        months += 12

    parts = [f"{years} year{'s' * (years != 1)}", f"{months} month{'s' * (months != 1)}"]
    parts.append(f"{days} day{'s' * (days != 1)}")
    return ", ".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="render with sample numbers")
    parser.add_argument("--include-forks", action="store_true", help="count forked repos too")
    args = parser.parse_args()

    if args.demo:
        stats = dict(DEMO)
    else:
        token = os.environ.get("ACCESS_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            print("No ACCESS_TOKEN in the environment. Use --demo to render sample data.",
                  file=sys.stderr)
            return 1
        import github_stats
        stats = github_stats.collect(
            token, config.GITHUB_USER, args.include_forks, config.INCLUDE_PRIVATE
        )
        print(f"{stats['api_calls']} API calls")

    context = {
        "uptime": uptime(stats["created_at"]),
        "repos": f"{stats['repos']:,}",
        "stars": f"{stats['stars']:,}",
        "commits": f"{stats['commits']:,}",
        "followers": f"{stats['followers']:,}",
        "contributed": f"{stats['contributed']:,}",
        "loc": f"{stats['loc']:,}",
        "loc_added": f"{stats['loc_added']:,}",
        "loc_deleted": f"{stats['loc_deleted']:,}",
    }

    sections = [
        (title, [(label, value.format(**context)) for label, value in entries])
        for title, entries in config.SECTIONS
    ]
    header = f"{config.HANDLE_LEFT}@{config.HANDLE_RIGHT}"
    rows = render.build_rows(sections, header)

    for theme in ("dark", "light"):
        target = ROOT / f"{theme}_mode.svg"
        target.write_text(render.render(rows, theme), encoding="utf-8")
        print(f"wrote {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
