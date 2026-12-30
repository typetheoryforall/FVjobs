#!/usr/bin/env python3
"""Build the static GitHub Pages site from data/jobs.yml and data/archive.yml.

Writes _site/index.html (every role pre-rendered, so the page works without
JavaScript) and _site/analytics.html (graphs from data/history.csv, see
scripts/analytics.py), copies the assets from site/, publishes the data as
_site/jobs.json, and the open roles as an RSS feed in _site/feed.xml, with
robots.txt and sitemap.xml for search engines. The Pages workflow runs this; locally:

    python3 scripts/site.py && python3 -m http.server -d _site
"""
import datetime as dt
import email.utils
import html
import json
import pathlib
import re
import shutil
import urllib.parse
import xml.etree.ElementTree as ET

import yaml

import analytics
from ranking import sort_by_focus
from regions import REGION_LABEL, WORLDWIDE, regions as region_set

REMOTE_LABEL = {
    "onsite": "On-site",
    "hybrid": "Hybrid",
    "remote": "Remote",
    "remote-worldwide": "Remote (anywhere)",
}
# The "Work arrangement" filter, from least to most flexible. "Some countries"
# and "anywhere" keep these apart from the Region filter.
ARRANGEMENT_LABEL = {
    "onsite": "On-site",
    "hybrid": "Hybrid",
    "remote": "Remote (some countries)",
    "remote-worldwide": "Remote (anywhere)",
}
SENIORITY_LABEL = {
    "intern": "Intern",
    "phd": "PhD",
    "postdoc": "Postdoc",
    "engineer": "Engineer",
    "research-engineer": "Research engineer",
    "research-scientist": "Research scientist",
    "senior": "Senior",
    "principal": "Principal",
    "lead": "Lead",
    "any": "Various",
}
# In the order the filter offers them.
CATEGORY_LABEL = {
    "academic": "Academic",
    "ai-for-proof": "AI for proof & autoformalization",
    "software": "Software",
    "hardware": "Hardware",
    "cryptocurrency": "Cryptocurrency",
}
# Postings name the same tool in different ways. Cards keep the posting's
# wording; the proof-stack filter files each spelling under one name.
STACK_ALIAS = {
    "Coq": "Rocq",
    "Isabelle/HOL": "Isabelle",
    "Jasper": "JasperGold",
    "Lean 4": "Lean",
    "mathlib": "Mathlib",
    "model checkers": "model checking",
    "SystemVerilog Assertions": "SVA",
    "theorem provers": "theorem proving",
}

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "site"
OUT = ROOT / "_site"
REPO = "https://github.com/typetheoryforall/FVjobs"
SITE = "https://jobs.typetheoryforall.com/"


def load(name):
    """Load a data file, normalising YAML dates to ISO strings (see validate.py)."""
    path = ROOT / "data" / name
    if not path.exists():
        return []
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    for entry in entries:
        for key in ("posted", "last_verified", "closed"):
            if isinstance(entry.get(key), dt.date):
                entry[key] = entry[key].isoformat()
    return sorted(entries, key=lambda e: (e["company"].lower(), e["role"].lower()))


def esc(text):
    return html.escape(str(text), quote=True)


def chips(items, cls):
    return "".join(f'<li class="{cls}">{esc(i)}</li>' for i in items)


def details(e):
    rows = [
        ("Pay", e.get("compensation")),
        ("Work authorization", e.get("work_authorization")),
        ("Notes", e.get("notes")),
    ]
    rows = [(k, v) for k, v in rows if v]
    if not rows:
        return ""
    body = "".join(f"<dt>{k}</dt><dd>{esc(v)}</dd>" for k, v in rows)
    return f'<details><summary>Pay, eligibility and notes</summary><dl>{body}</dl></details>'


def report(e):
    """Link to the stale-job issue form, filled in with this listing."""
    query = urllib.parse.urlencode(
        {"template": "stale-job.yml", "title": f"[stale] {e['id']} {e['company']} — {e['role']}",
         "listing": e["id"]},
        quote_via=urllib.parse.quote,
    )
    label = f"Report a problem with {e['role']} at {e['company']}"
    return (f'<a class="report" href="{esc(REPO)}/issues/new?{esc(query)}" target="_blank" rel="noopener"'
            f' aria-label="{esc(label)}">Report a problem</a>')


def job(e, closed=False):
    kind = CATEGORY_LABEL.get(e["category"], e["category"])
    data = {
        "stack": "|".join(dict.fromkeys(STACK_ALIAS.get(s, s) for s in e["stack"])),
        "remote": e["remote"],
        "regions": "|".join(sorted(region_set(e))),
        "seniority": e["seniority"],
        "category": e["category"],
        "big": "1" if "big-company" in e.get("tags", []) else "0",
        "company": e["company"],
        "posted": e.get("posted", ""),
        "text": " ".join([e["id"], e["company"], e["role"], kind, e["location"], *e["stack"], *e["domain"]]).lower(),
    }
    if not closed:
        data["company"] = e["company"]
        data["role"] = e["role"]
        data["focus"] = e.get("fv_focus", "")
    attrs = " ".join(f'data-{k}="{esc(v)}"' for k, v in data.items())
    when = (
        f'Closed <time datetime="{e["closed"]}">{e["closed"]}</time>'
        if closed
        else f'Checked <time datetime="{e["last_verified"]}">{e["last_verified"]}</time>'
    )
    if e.get("posted"):
        when = f'Posted <time datetime="{e["posted"]}">{e["posted"]}</time><br>{when}'
    when = f'<a class="ref" href="#{esc(e["id"])}" title="Link to this role">{esc(e["id"])}</a><br>{when}'
    return f"""
<li class="job" id="{esc(e["id"])}" {attrs}>
  <div class="job-head">
    <p class="company">{esc(e["company"])} <span class="kind kind-{esc(e["category"])}">{esc(kind)}</span></p>
    <h3><a href="{esc(e["url"])}" target="_blank" rel="noopener">{esc(e["role"])}</a></h3>
  </div>
  <p class="where"><span class="remote remote-{esc(e["remote"])}">{esc(REMOTE_LABEL.get(e["remote"], e["remote"]))}</span>
    {esc(e["location"])}</p>
  <p class="level">{esc(SENIORITY_LABEL.get(e["seniority"], e["seniority"]))}</p>
  <ul class="stack" aria-label="Proof stack">{chips(e["stack"], "tool")}</ul>
  <ul class="domain" aria-label="Domain">{chips(e["domain"], "area")}</ul>
  <p class="checked">{when}</p>
  {details(e)}
  {"" if closed else report(e)}
</li>"""


def categories(jobs):
    """The kind-of-verification radios, with how many open roles each has."""
    def option(value, label, n, checked=""):
        return (f'<label><input type="radio" name="category" value="{value}"{checked}>'
                f'<span>{esc(label)}<small>{n}</small></span></label>')
    counts = {c: sum(e["category"] == c for e in jobs) for c in CATEGORY_LABEL}
    return option("", "All", len(jobs), " checked") + "".join(
        option(c, label, counts[c]) for c, label in CATEGORY_LABEL.items() if counts[c]
    )


def focus_options(jobs):
    """Count the curated tiers, leaving unclassified roles under Any."""
    labels = {"core": "Core", "mixed": "Mixed", "peripheral": "Peripheral (nice-to-have)"}
    def option(value, label, n, checked=""):
        return (f'<label><input type="checkbox" name="focus" value="{value}"{checked}>'
                f'<span>{esc(label)}<small>{n}</small></span></label>')
    counts = {tier: sum(e.get("fv_focus") == tier for e in jobs) for tier in labels}
    return option("", "Any", len(jobs), " checked") + "".join(
        option(tier, label, counts[tier]) for tier, label in labels.items() if counts[tier]
    )


def arrangements(jobs):
    """The Work arrangement radios, with how many open roles each has."""
    def option(value, label, n, checked=""):
        return (f'<label><input type="checkbox" name="remote" value="{value}"{checked}>'
                f'<span>{esc(label)}<small>{n}</small></span></label>')
    counts = {a: sum(e["remote"] == a for e in jobs) for a in ARRANGEMENT_LABEL}
    return option("", "Any", len(jobs), " checked") + "".join(
        option(a, label, counts[a]) for a, label in ARRANGEMENT_LABEL.items() if counts[a]
    )


def region_options(jobs):
    """The Region radios, with how many open roles each shows. A role open to
    remote workers anywhere counts in every region."""
    def option(value, label, n, checked=""):
        return (f'<label><input type="checkbox" name="region" value="{value}"{checked}>'
                f'<span>{esc(label)}<small>{n}</small></span></label>')
    sets = [region_set(e) for e in jobs]
    counts = {r: sum(r in s or WORLDWIDE in s for s in sets) for r in REGION_LABEL}
    placed = any(s - {WORLDWIDE} for s in sets)
    return option("", "Anywhere", len(jobs), " checked") + "".join(
        option(r, label, counts[r]) for r, label in REGION_LABEL.items()
        if placed and any(r in s for s in sets)
    )


def newest_first(jobs):
    """Open roles by the employer's posting date, newest first. Roles with no
    posting date go last. The sort is stable, so roles posted the same day stay
    in company order. The board renders "Most relevant" (sort_by_focus) by
    default; the page's script applies this order when it is chosen."""
    dated = sorted((e for e in jobs if e.get("posted")), key=lambda e: e["posted"], reverse=True)
    return dated + [e for e in jobs if not e.get("posted")]


def rfc822(day):
    """An ISO date as the RFC 822 date RSS wants, at midnight UTC."""
    when = dt.datetime.fromisoformat(day).replace(tzinfo=dt.timezone.utc)
    return email.utils.format_datetime(when)


def feed(jobs, latest):
    """RSS 2.0 feed of the open roles, newest listing first.

    Listing IDs are assigned in the order roles join the board, so they order
    the feed and serve as the guid. pubDate is the employer's posting date and
    is left out when the posting gives none.
    """
    ET.register_namespace("atom", "http://www.w3.org/2005/Atom")
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = "FVjobs — formal verification jobs"
    ET.SubElement(channel, "link").text = SITE
    ET.SubElement(channel, "description").text = (
        "Open roles in formal verification across hardware, software, AI for proof, "
        "academia and cryptocurrency."
    )
    ET.SubElement(channel, "language").text = "en"
    ET.SubElement(channel, "{http://www.w3.org/2005/Atom}link",
                  href=SITE + "feed.xml", rel="self", type="application/rss+xml")
    if latest:
        ET.SubElement(channel, "lastBuildDate").text = rfc822(latest)
    for e in sorted(jobs, key=lambda e: int(e["id"].removeprefix("FV-")), reverse=True):
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = f"{e['role']} at {e['company']}"
        ET.SubElement(item, "link").text = f"{SITE}#{e['id']}"
        ET.SubElement(item, "guid", isPermaLink="false").text = e["id"]
        if e.get("posted"):
            ET.SubElement(item, "pubDate").text = rfc822(e["posted"])
        ET.SubElement(item, "category").text = CATEGORY_LABEL.get(e["category"], e["category"])
        rows = [
            ("Where", f"{e['location']} · {REMOTE_LABEL.get(e['remote'], e['remote'])}"),
            ("Level", SENIORITY_LABEL.get(e["seniority"], e["seniority"])),
            ("Proof stack", ", ".join(e["stack"])),
            ("Domain", ", ".join(e["domain"])),
            ("Pay", e.get("compensation")),
            ("Work authorization", e.get("work_authorization")),
            ("Notes", e.get("notes")),
        ]
        body = "".join(f"<dt>{k}</dt><dd>{esc(v)}</dd>" for k, v in rows if v)
        ET.SubElement(item, "description").text = (
            f'<dl>{body}</dl><p><a href="{esc(e["url"])}">Read the posting</a></p>'
        )
    ET.indent(rss)
    return ET.tostring(rss, encoding="unicode", xml_declaration=True)


def sitemap(updated):
    """The board and its analytics page, dated by the last time a role was checked or closed."""
    urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for loc in (SITE, SITE + "analytics.html"):
        url = ET.SubElement(urlset, "url")
        ET.SubElement(url, "loc").text = loc
        if updated:
            ET.SubElement(url, "lastmod").text = updated
    ET.indent(urlset)
    return ET.tostring(urlset, encoding="unicode", xml_declaration=True)


def run_log():
    """The rows of the run log table in docs/search-playbook.md, oldest first,
    as dicts keyed by the table's own column headings."""
    playbook = ROOT / "docs" / "search-playbook.md"
    if not playbook.exists():
        return []
    _, _, section = playbook.read_text(encoding="utf-8").partition("## Run log")
    lines = [l.strip() for l in section.splitlines() if l.startswith("|")]
    if not lines:
        return []
    cells = lambda l: [c.strip() for c in l.strip("|").split("|")]
    header = cells(lines[0])
    rows = [dict(zip(header, cells(l))) for l in lines[1:]]
    return sorted((r for r in rows if re.fullmatch(r"\d{4}-\d{2}-\d{2}", r.get("Date", ""))),
                  key=lambda r: r["Date"])


def runner(name):
    """A GitHub username from the run log, linked to its profile."""
    name = name.strip().lstrip("@")
    return f'<a href="https://github.com/{urllib.parse.quote(name)}">{esc(name)}</a>'


def last_search():
    """The line under the role count: the last deep search, how many roles it
    added, and who has run the searches so far. The added count is left out
    while the maintainer has not decided on the run yet. site/app.js rewrites
    the first sentence as a call for help once the last run is over a week old."""
    runs = run_log()
    if not runs:
        return ""
    last = runs[-1]
    day = last["Date"]
    # Two people can run a search on the same day: count what all of that day's runs added.
    counts = [re.match(r"\d+", r.get("Added to the board", "")) for r in runs if r["Date"] == day]
    added = sum(int(m.group()) for m in counts if m)
    tally = f", adding {added} roles" if added else ""
    names = {}
    for r in runs:
        name = r.get("Run by", "").strip().lstrip("@")
        if name:
            names[name] = names.get(name, 0) + 1
    by = ", ".join(f"{runner(n)} ({k})" for n, k in
                   sorted(names.items(), key=lambda nk: (-nk[1], nk[0].lower())))
    credits = f' <span class="credits">{len(runs)} searches so far, run by {by}.</span>' if by else ""
    return (f'<p class="stats searches" data-last="{day}">'
            f'<span class="when">Last deep search: <time datetime="{day}">{day}</time>{tally}.</span> '
            f'<a class="next" href="{REPO}/blob/main/CONTRIBUTING.md#running-the-deep-search-with-your-ai">Run the next one with your AI</a>.{credits}</p>')


def main():
    jobs, archive = load("jobs.yml"), load("archive.yml")
    latest = max((e["last_verified"] for e in jobs), default="")
    updated = max([latest, *(e["closed"] for e in archive)])
    template = (SRC / "index.html").read_text(encoding="utf-8")
    page = (
        template.replace("{{site}}", SITE)
        .replace("{{count}}", str(len(jobs)))
        .replace("{{companies}}", str(len({e["company"] for e in jobs})))
        .replace("{{latest}}", latest)
        .replace("{{last_search}}", last_search())
        .replace("{{categories}}", categories(jobs))
        .replace("{{focus}}", focus_options(jobs))
        .replace("{{regions}}", region_options(jobs))
        .replace("{{arrangements}}", arrangements(jobs))
        .replace("{{repo}}", REPO)
        .replace("{{jobs}}", "".join(job(e) for e in sort_by_focus(jobs)))
        .replace("{{archive_count}}", str(len(archive)))
        .replace("{{archive}}", "".join(job(e, closed=True) for e in archive))
    )
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns("index.html", "analytics.html"))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    template = (SRC / "analytics.html").read_text(encoding="utf-8")
    for page in analytics.RANGES:
        stats = analytics.render(template, jobs, archive, CATEGORY_LABEL, SITE, REPO, page)
        (OUT / page).write_text(stats, encoding="utf-8")
    (OUT / "jobs.json").write_text(
        json.dumps({"jobs": jobs, "archive": archive}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (OUT / "feed.xml").write_text(feed(jobs, latest), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(sitemap(updated), encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}/ with {len(jobs)} roles and {len(archive)} archived")


if __name__ == "__main__":
    main()
