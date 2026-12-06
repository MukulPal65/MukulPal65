"""
Refresh tools/github_data.json with your real GitHub numbers.

  python tools/fetch_github.py            (works without a token for a public profile;
                                           set GITHUB_TOKEN to avoid API rate limits)
Then run:  python tools/build.py
"""
import datetime as dt
import json
import os
import re
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
USER = os.environ.get("GH_USER", "MukulPal65")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def get(url, accept="application/vnd.github+json"):
    headers = {"Accept": accept, "User-Agent": "profile-readme-builder"}
    if TOKEN and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def api(path):
    return json.loads(get("https://api.github.com" + path))


def pretty(iso):
    d = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return f"{d:%b} {d.day}" if d.year == dt.date.today().year else f"{d:%b} {d.year}"


def parse_contributions(page):
    """Parse GitHub's public contribution calendar HTML -> [{date,count,level}] sorted by date."""
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        n = re.match(r"\s*(\d+)\s+contribution", m.group(2))
        tips[m.group(1)] = int(n.group(1)) if n else 0
    days = []
    for tag in re.findall(r"<td\b[^>]*data-date=[^>]*>", page):
        date = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        if not date:
            continue
        cid = re.search(r'\bid="([^"]+)"', tag)
        lvl = re.search(r'data-level="(\d)"', tag)
        cnt = re.search(r'data-count="(\d+)"', tag)
        count = int(cnt.group(1)) if cnt else tips.get(cid.group(1) if cid else "", 0)
        days.append({"date": date.group(1), "count": count, "level": int(lvl.group(1)) if lvl else 0})
    days.sort(key=lambda d: d["date"])
    return days


def to_weeks(days):
    """Group days into Sunday-first weeks of 7 counts."""
    weeks, cur = [], []
    for d in days:
        wd = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7  # Sunday = 0
        if wd == 0 and cur:
            weeks.append(cur + [0] * (7 - len(cur)))
            cur = []
        cur.append(d["count"])
    if cur:
        weeks.append(cur + [0] * (7 - len(cur)))
    return weeks


def main():
    out_file = HERE / "github_data.json"
    data = json.loads(out_file.read_text(encoding="utf-8")) if out_file.exists() else {}

    u = api(f"/users/{USER}")
    repos = api(f"/users/{USER}/repos?per_page=100&type=owner&sort=pushed")
    own = [r for r in repos if not r["fork"]]
    langs, stars_by_repo, meta = {}, {}, {}
    for r in repos:
        meta[r["name"]] = {"desc": r.get("description") or "", "lang": r.get("language") or "",
                           "stars": r["stargazers_count"], "forks": r["forks_count"],
                           "updated": pretty(r["pushed_at"])}
    for r in own:
        if r["stargazers_count"] > 0:
            stars_by_repo[r["name"]] = r["stargazers_count"]
        try:
            for k, v in api(f"/repos/{USER}/{r['name']}/languages").items():
                langs[k] = langs.get(k, 0) + v
        except Exception as e:
            print("languages failed for", r["name"], e)

    # fork timeline (last 30 days, cumulative)
    today = dt.date.today()
    start = today - dt.timedelta(days=29)
    fork_dates = []
    for r in own:
        if r["forks_count"] > 0:
            try:
                fork_dates += [dt.date.fromisoformat(f["created_at"][:10]) for f in api(f"/repos/{USER}/{r['name']}/forks?per_page=100")]
            except Exception as e:
                print("forks failed for", r["name"], e)
    before = sum(1 for d in fork_dates if d < start)
    forks_cum = [before + sum(1 for d in fork_dates if start <= d <= start + dt.timedelta(days=i)) for i in range(30)]

    data.update({
        "followers": u["followers"], "following": u["following"], "public_repos": u["public_repos"],
        "stars": sum(r["stargazers_count"] for r in own), "forks": sum(r["forks_count"] for r in own),
        "languages": langs, "stars_by_repo": stars_by_repo, "forks_cum": forks_cum, "repos": meta,
        "updated": f"{today:%b} {today.day}",
    })

    try:
        days = parse_contributions(get(f"https://github.com/users/{USER}/contributions", "text/html"))
        if days:
            data["days"], data["weeks"] = days, to_weeks(days)
            data["contributions"] = sum(d["count"] for d in days)
        else:
            print("Could not parse the contribution calendar - keeping old values.")
    except Exception as e:
        print("contributions failed:", e)

    out_file.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print("Wrote", out_file)


if __name__ == "__main__":
    main()
