"""Refresh the last twelve weeks of MonsterScript's GitHub contribution garden."""

import argparse
import json
import os
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from render_garden import render

LOGIN = "MonsterScript"
VIETNAM = timezone(timedelta(hours=7))
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "garden.svg"


def graphql_counts(token):
    query = """
      query($login: String!) {
        user(login: $login) {
          contributionsCollection {
            contributionCalendar { weeks { contributionDays { date contributionCount } } }
          }
        }
      }
    """
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=25) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise ValueError("GitHub did not return a complete calendar")
    collection = payload["data"]["user"]["contributionsCollection"]
    return {
        day["date"]: day["contributionCount"]
        for week in collection["contributionCalendar"]["weeks"]
        for day in week["contributionDays"]
    }


def public_counts():
    # Some GitHub App tokens cannot read contributionsCollection. In that case,
    # match the day cells to the public profile's count labels, without a token.
    with urlopen(f"https://github.com/users/{LOGIN}/contributions", timeout=25) as response:
        html = response.read().decode()
    cells = re.findall(r'<td\b[^>]*\bdata-date="([\d-]+)"[^>]*\bid="([^"]+)"', html)
    counts = dict(re.findall(
        r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on', html
    ))
    return {
        day: 0 if counts[key] == "No" else int(counts[key].replace(",", ""))
        for day, key in cells if key in counts
    }


def window(counts, end):
    days = []
    for offset in range(83, -1, -1):
        day = (end - timedelta(days=offset)).isoformat()
        count = counts.get(day)
        if type(count) is not int or count < 0:
            raise ValueError(f"Missing or invalid contribution count for {day}")
        days.append((day, count))
    return days


def load_days(fixture):
    if fixture:
        counts = dict(json.loads(fixture.read_text(encoding="utf-8")))
        return window(counts, date.fromisoformat(max(counts)))
    yesterday = datetime.now(VIETNAM).date() - timedelta(days=1)
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        try:
            return window(graphql_counts(token), yesterday)
        except (OSError, ValueError, KeyError, TypeError):
            print("GraphQL calendar unavailable, using the public profile calendar.")
    return window(public_counts(), yesterday)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, help="Offline JSON list of [YYYY-MM-DD, count] pairs")
    days = load_days(parser.parse_args().fixture)
    svg = render(days).encode("utf-8")
    if OUTPUT.exists() and OUTPUT.read_bytes() == svg:
        print("Garden unchanged.")
        return
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_bytes(svg)
    print(f"Garden updated through {days[-1][0]}.")


if __name__ == "__main__":
    main()
