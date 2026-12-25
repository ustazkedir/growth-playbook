"""Copy the current AI brief into history/ and keep the previous 30 days.

Run from the repo root: python3 scripts/archive.py
Backfill from git history: python3 scripts/archive.py --backfill
"""
import datetime as dt, html, json, pathlib, re, subprocess, sys

KEEP_DAYS = 30
SRC = "tabs/ai-news.html"
OUT = pathlib.Path("history")


def text(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", s)).split())


def brief_date(article, ref):
    """Date from the heading ('AI Brief · Thu Dec 24'); the year is the one closest to ref."""
    m = re.search(r"<h2>.*?\b([A-Z][a-z]{2})[a-z]* (\d{1,2})\s*</h2>", article, re.S)
    if not m:
        sys.exit("No date found in the brief heading, nothing archived.")
    found = []
    for y in (ref.year - 1, ref.year, ref.year + 1):
        try:
            found.append(dt.datetime.strptime(f"{m[1]} {m[2]} {y}", "%b %d %Y").date())
        except ValueError:
            pass
    if not found:
        sys.exit("Unreadable date in the brief heading, nothing archived.")
    return min(found, key=lambda d: abs(d - ref))


def save(page, ref):
    m = re.search(r'<article class="report">.*?</article>', page, re.S)
    if not m:
        sys.exit("No brief found in " + SRC + ", nothing archived.")
    day = brief_date(m[0], ref)
    OUT.mkdir(exist_ok=True)
    (OUT / f"{day}.html").write_text(m[0] + "\n", encoding="utf-8")
    return day


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout


if "--backfill" in sys.argv:
    for line in git("log", "--reverse", "--format=%h %as", "--", SRC).splitlines():
        h, d = line.split()
        page = git("show", f"{h}:{SRC}")
        if "<article" in page:
            save(page, dt.date.fromisoformat(d))

current = save(pathlib.Path(SRC).read_text(encoding="utf-8"), dt.datetime.now(dt.timezone.utc).date())

entries = []
for f in sorted(OUT.glob("????-??-??.html"), reverse=True):
    day = dt.date.fromisoformat(f.stem)
    if day < current - dt.timedelta(days=KEEP_DAYS):
        f.unlink()
        continue
    lead = re.search(r'<p class="lead">(.*?)</p>', f.read_text(encoding="utf-8"), re.S)
    entries.append({"date": f.stem, "lead": text(lead[1]) if lead else ""})
(OUT / "index.json").write_text(
    json.dumps({"current": str(current), "briefs": entries}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"current {current}, {len(entries)} briefs kept")
