#!/usr/bin/env python3
"""Conservative publication discovery for the Surajit Das academic website.

Sources: OpenAlex (verified author identity through known DOI bylines)
and Crossref (exact byline plus known coauthors). Never publishes directly.
Python standard library only. Network operations are skipped in --test mode.
"""
import argparse
import datetime as dt
import difflib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "site.json"
REPORT = ROOT / "publication-discovery.md"
NAME = "surajit das"
SEEDS = (
    "10.1088/1361-6501/aebdbb",
    "10.1088/1361-6501/ae7745",
    "10.1109/IMPACT63555.2024.10818918",
)
MAX_ADDITIONS = 12


def normalized(value):
    return re.sub(r"[^a-z0-9]+", "", html.unescape(str(value or "")).lower())


def clean(value):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", str(value or ""))).split())


def doi_key(value):
    return re.sub(r"^https?://(?:dx\.)?doi\.org/", "", str(value or "").strip(), flags=re.I).lower().strip()


def same_name(value):
    return normalized(value) == normalized(NAME)


def request_json(url, params=None):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "SurajitNTU-academic-site-publication-checker/1.0 (GitHub: SurajitNTU/surajitntu.github.io)",
    })
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as response:
                return json.load(response)
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            if attempt == 2:
                raise RuntimeError("Publication metadata endpoint unavailable") from exc
            time.sleep(2 ** attempt)
    raise RuntimeError("Unreachable")


def parse_date(value, precision=None):
    try:
        parts = [int(x) for x in str(value).split("-")]
        y = parts[0]
        if not (1990 <= y <= dt.date.today().year + 1):
            return None
        # If only the year is known, avoid displaying a fictitious January.
        m = parts[1] if len(parts) > 1 and precision not in ("year",) else None
        day = parts[2] if len(parts) > 2 and precision == "day" else None
        if m is not None and not 1 <= m <= 12:
            m = None
        return y, m, day
    except (TypeError, ValueError, IndexError):
        return None


def known_coauthors(works):
    names = set()
    for p in works:
        if doi_key(p.get("doi")) in SEEDS:
            names.update(normalized(n) for n in p.get("authors", []) if not same_name(n))
    return names


def known_existing(works):
    dois = {doi_key(p.get("doi")) for p in works if p.get("doi")}
    titles = [normalized(p.get("title")) for p in works]
    return dois, titles


def is_duplicate(title, doi, existing_dois, existing_titles):
    norm = normalized(title)
    if not norm or len(norm) < 20:
        return True
    if doi and doi_key(doi) in existing_dois:
        return True
    return any(difflib.SequenceMatcher(None, norm, old).ratio() >= 0.90 for old in existing_titles)


def parse_openalex(work, author_ids, coworkers):
    authorships = work.get("authorships") or []
    author_names = [clean(a.get("author", {}).get("display_name")) for a in authorships]
    exact = [a for a in authorships if same_name(a.get("author", {}).get("display_name"))]
    matches = any(a.get("author", {}).get("id", "").split("/")[-1] in author_ids for a in exact)
    if not matches:
        return None
    title = clean(work.get("display_name") or work.get("title"))
    doi = doi_key(work.get("doi"))
    parsed = parse_date(work.get("publication_date"), work.get("publication_date_precision"))
    if not parsed or not title or not doi:
        return None
    venue = clean((work.get("primary_location") or {}).get("source", {}).get("display_name") if (work.get("primary_location") or {}).get("source") else "")
    authors = [x for x in author_names if x]
    if not any(same_name(x) for x in authors):
        return None
    year, month, day = parsed
    out = {"year": year, "title": title, "authors": authors, "venue": venue or "Publication", "doi": doi,
           "link": "https://doi.org/" + doi, "source": "OpenAlex"}
    if month:
        out["month"] = month
    if day:
        out["day"] = day
    return out


def parse_crossref(work, coworkers):
    authors = [clean((a.get("given", "") + " " + a.get("family", "")).strip()) for a in work.get("author", [])]
    if not any(same_name(x) for x in authors):
        return None
    # Names are not unique. Require two independently known collaborators.
    overlap = {normalized(x) for x in authors if not same_name(x)} & coworkers
    if len(overlap) < 2:
        return None
    titles = work.get("title") or []
    title = clean(titles[0] if titles else "")
    doi = doi_key(work.get("DOI"))
    date = work.get("published-online") or work.get("published-print") or work.get("published") or {}
    parts = (date.get("date-parts") or [[]])[0]
    parsed = parse_date("-".join(str(x) for x in parts)) if parts else None
    if not parsed or not doi or not title:
        return None
    y, m, day = parsed
    out = {"year": y, "title": title, "authors": authors, "venue": clean((work.get("container-title") or [""])[0]) or "Publication",
           "doi": doi, "link": "https://doi.org/" + doi, "source": "Crossref"}
    if m:
        out["month"] = m
    if day:
        out["day"] = day
    return out


def discover(works, api_key=""):
    coworkers = known_coauthors(works)
    if len(coworkers) < 2:
        raise RuntimeError("Not enough confirmed coauthors for safe discovery.")
    params = {"per_page": 100}
    if api_key:
        params["api_key"] = api_key
    # Anchor the OpenAlex author ID to the same named author appearing on at least two trusted DOI records.
    id_occurrences = {}
    for doi in SEEDS:
        try:
            work = request_json("https://api.openalex.org/works/" + urllib.parse.quote("https://doi.org/" + doi, safe=""), params={"api_key": api_key} if api_key else None)
        except RuntimeError:
            continue
        for a in work.get("authorships", []):
            if same_name(a.get("author", {}).get("display_name")):
                identifier = a.get("author", {}).get("id", "").split("/")[-1]
                if re.fullmatch(r"A[0-9]+", identifier):
                    id_occurrences.setdefault(identifier, set()).add(doi)
    author_ids = {identifier for identifier, anchors in id_occurrences.items() if len(anchors) >= 2}
    discovered = []
    if author_ids:
        for identifier in sorted(author_ids):
            q = dict(params)
            q.update({"filter": "authorships.author.id:" + identifier, "sort": "-publication_date"})
            response = request_json("https://api.openalex.org/works", q)
            for w in response.get("results", []):
                p = parse_openalex(w, author_ids, coworkers)
                if p:
                    discovered.append(p)
    else:
        print("No author ID confirmed from two DOI records; using conservative Crossref coauthor matching.", file=sys.stderr)

    # Crossref provides complementary DOI metadata, but only with an exact byline
    # plus at least two collaborators from trusted seed papers.
    now = dt.date.today()
    crossref = request_json("https://api.crossref.org/works", {
        "query.author": "Surajit Das", "rows": 100,
        "filter": "from-pub-date:" + str(now.year - 3) + "-01-01",
        "select": "DOI,title,author,container-title,published-online,published-print,published",
    })
    for w in crossref.get("message", {}).get("items", []):
        p = parse_crossref(w, coworkers)
        if p:
            discovered.append(p)
    return discovered


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Offline test with fake metadata")
    args = parser.parse_args()
    original = json.loads(DATA.read_text(encoding="utf-8"))
    pubs = original.get("publications") or []
    if args.test:
        c = known_coauthors(pubs)
        assert len(c) >= 2
        assert parse_crossref({"DOI": "10.1234/testing", "title": ["New Surajit Das article"],
            "author": [{"given":"Surajit","family":"Das"},{"given":"Liang-Chia","family":"Chen"},{"given":"Tan-Phuc","family":"Le"}],
            "published":{"date-parts":[[2026,12,1]]}},c)
        assert not parse_crossref({"DOI": "10.1234/testing", "title": ["Another paper"],
            "author": [{"given":"Surajit","family":"Das"},{"given":"Unrelated","family":"Author"}],
            "published":{"date-parts":[[2026,12,1]]}},c)
        dois, titles = known_existing(pubs)
        assert is_duplicate(pubs[0]["title"], pubs[0].get("doi"), dois, titles)
        assert parse_date("2026-01-01","year") == (2026,None,None)
        print("Publication matching tests passed.")
        return 0
    discovered = discover(pubs, os.environ.get("OPENALEX_API_KEY", ""))
    old_dois, old_titles = known_existing(pubs)
    additions = []
    for p in sorted(discovered,key=lambda x:(x["year"],x.get("month",0),x.get("day",0)),reverse=True):
        if is_duplicate(p["title"],p["doi"],old_dois,old_titles):
            continue
        if len(additions) >= MAX_ADDITIONS:
            break
        old_dois.add(doi_key(p["doi"]))
        old_titles.append(normalized(p["title"]))
        p.pop("source", None)
        additions.append(p)
    if not additions:
        print("No new confidently matched publications; no files changed.")
        return 0
    original["publications"] = pubs + additions
    DATA.write_text(json.dumps(original,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report = ["# Proposed publication updates", "", "Please review these records and their author lists before merging.", ""]
    for p in additions:
        date = f'{p["year"]}' + (f'-{p["month"]:02d}' if p.get("month") else "")
        report += [f'## {p["title"]}', "", f'- Publication date: {date}', f'- Authors: {", ".join(p["authors"])}',
                   f'- Venue: {p["venue"]}', f'- DOI: https://doi.org/{p["doi"]}', ""]
    REPORT.write_text("\n".join(report)+"\n",encoding="utf-8")
    print(f"Proposed {len(additions)} new publications; human review required.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
