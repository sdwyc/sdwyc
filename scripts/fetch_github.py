"""Fetch GitHub data (repos, languages, contribution calendar) into data/*.json."""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import common as C  # noqa: E402

CONTRIB_QUERY = """
query { user(login: "%s") { contributionsCollection {
  totalCommitContributions
  totalPullRequestContributions
  totalIssueContributions
  totalPullRequestReviewContributions
  restrictedContributionsCount
  contributionCalendar {
    totalContributions
    weeks { contributionDays { date contributionCount } }
  }
} } }
"""


# Repos whose bytes must not count towards "languages I use": the profile repo,
# the personal homepage (an al-folio template: 5.5 MB of generated HTML/SCSS),
# and a re-uploaded algorithm book.
EXCLUDE_REPOS = {"sdwyc", "sdwyc.github.io", "hello-algo"}

# Markup / docs languages that say nothing about the languages actually written.
DOC_LANGS = {"HTML", "CSS", "SCSS", "Less", "TeX", "Markdown", "Liquid", "Ruby"}


def fetch_profile():
    print("· fetching repositories")
    repos = C.get(f"{C.API}/users/{C.USER}/repos?per_page=100&sort=updated")
    repos = [r for r in repos if not r["fork"]]
    repos.sort(key=lambda r: -r["stargazers_count"])

    out = []
    languages = {}
    for i, r in enumerate(repos, 1):
        langs = C.get(f"{C.API}/repos/{C.USER}/{r['name']}/languages")
        if r["name"] not in EXCLUDE_REPOS:
            for name, nbytes in langs.items():
                if name not in DOC_LANGS:
                    languages[name] = languages.get(name, 0) + nbytes
        out.append(
            {
                "name": r["name"],
                "description": r["description"] or "",
                "html_url": r["html_url"],
                "stars": r["stargazers_count"],
                "forks": r["forks_count"],
                "language": r["language"],
                "topics": r.get("topics", []),
                "updated_at": r["updated_at"][:10],
                "created_at": r["created_at"][:10],
                "languages": langs,
                "homepage": r.get("homepage") or "",
            }
        )
        print(f"    {i:2d}/{len(repos)}  {r['name']}  {r['stargazers_count']}★")
        time.sleep(0.05)

    total_bytes = sum(languages.values()) or 1
    lang_list = [
        {"name": k, "bytes": v, "pct": v / total_bytes * 100}
        for k, v in sorted(languages.items(), key=lambda kv: -kv[1])
    ]

    profile = {
        "login": C.USER,
        "name": "Yinchuan Wang",
        "totals": {
            "repos": len(out),
            "stars": sum(r["stars"] for r in out),
            "forks": sum(r["forks"] for r in out),
        },
        "languages": lang_list,
        "repos": out,
    }
    C.save_json(os.path.join(C.DATA, "profile.json"), profile)
    print(f"  → {profile['totals']['repos']} repos, {profile['totals']['stars']} stars, "
          f"{len(lang_list)} languages")
    return profile


def fetch_stars(repos):
    """Every `starred_at` timestamp, so the star curve can be drawn locally.

    The public star-history service plots one line per repository; we want a
    single combined line, so the raw timestamps are cached here instead.
    """
    print("· fetching stargazer timestamps")
    out = []
    for r in repos:
        if not r["stars"]:
            continue
        stamps, page = [], 1
        while True:
            batch = C.get(
                f"{C.API}/repos/{C.USER}/{r['name']}/stargazers?per_page=100&page={page}",
                headers={"Accept": "application/vnd.github.star+json"},
            )
            if not batch:
                break
            stamps += [x["starred_at"] for x in batch if "starred_at" in x]
            if len(batch) < 100:
                break
            page += 1
            time.sleep(0.05)
        out.append({"name": r["name"], "stars": r["stars"], "starred_at": sorted(stamps)})
        print(f"    {r['name']:<38}{r['stars']:>4}★  {len(stamps)} timestamps")
        time.sleep(0.05)

    C.save_json(os.path.join(C.DATA, "star_history.json"), {"repos": out})
    print(f"  → {sum(x['stars'] for x in out)} stars across {len(out)} repositories")
    return out


def fetch_contributions():
    print("· fetching contributions")
    res = C.graphql(CONTRIB_QUERY % C.USER)
    if "errors" in res:
        raise SystemExit("GraphQL error: %s" % res["errors"])
    data = res["data"]
    coll = data["user"]["contributionsCollection"]
    cal = coll["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]

    streak = best = 0
    for d in days:
        if d["contributionCount"] > 0:
            streak += 1
            best = max(best, streak)
        else:
            streak = 0
    current = 0
    for d in reversed(days):
        if d["contributionCount"] > 0:
            current += 1
        else:
            break

    out = {
        "days": days,
        "total": cal["totalContributions"],
        "commits": coll["totalCommitContributions"],
        "prs": coll["totalPullRequestContributions"],
        "issues": coll["totalIssueContributions"],
        "reviews": coll["totalPullRequestReviewContributions"],
        "restricted": coll["restrictedContributionsCount"],
        "longest_streak": best,
        "current_streak": current,
    }
    C.save_json(os.path.join(C.DATA, "contributions.json"), out)
    print(f"  → {out['total']} contributions, {out['commits']} commits, "
          f"longest streak {best}d")
    return out


def main():
    os.makedirs(C.DATA, exist_ok=True)
    if not C.token():
        print("!! GH_TOKEN / GITHUB_TOKEN not set — GraphQL step will fail", file=sys.stderr)
    profile = fetch_profile()
    try:
        fetch_stars(profile["repos"])
    except Exception as exc:  # noqa: BLE001 - rate limit or a deleted repo
        if not os.path.exists(os.path.join(C.DATA, "star_history.json")):
            raise
        print(f"!! star history refresh failed ({exc}); reusing cached data", file=sys.stderr)
    if os.environ.get("SKIP_CONTRIBUTIONS") == "1":
        # The workflow runs with the repo-scoped GITHUB_TOKEN when no PROFILE_TOKEN
        # secret is configured; that token cannot see private contributions, so
        # refreshing would silently downgrade the heatmap. Keep the cached data.
        print("· contributions refresh skipped (SKIP_CONTRIBUTIONS=1), using cache")
        return
    try:
        fetch_contributions()
    except Exception as exc:  # noqa: BLE001 - the token may not allow this query
        cached = os.path.join(C.DATA, "contributions.json")
        if not os.path.exists(cached):
            raise
        print(f"!! contributions refresh failed ({exc}); reusing cached data", file=sys.stderr)


if __name__ == "__main__":
    main()
