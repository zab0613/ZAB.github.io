#!/usr/bin/env python3
"""Refresh Google Scholar citations for the author configured in _config.yml.

Never substitute another provider's totals for the Google Scholar number.
The optional snapshot is used only for the first deployment if Scholar is
unavailable. It retains its actual timestamp. Later failures leave the
published branch intact. OpenAlex helpers are for independent checks only.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from urllib.parse import quote

from pathlib import Path
from html import unescape
from urllib.parse import parse_qs, urlsplit
import subprocess

HERE = Path(__file__).resolve().parent
CONFIG = (HERE.parent / "_config.yml").read_text(encoding="utf-8")

def setting(key, indent=""):
    # Read the simple quoted scalars used by this site's Jekyll config.
    match = re.search(r"^" + indent + re.escape(key) + r"""[ \t]*:[ \t]*["']([^"'\r\n]+)["']""",
                      CONFIG, re.MULTILINE)
    if not match:
        raise ValueError(f"Missing {key} in _config.yml")
    return match.group(1).strip()

SCHOLAR_ID = setting("google_scholar_id")
NAME = setting("name", "  ")
ORCID = setting("orcid", "  ").rstrip("/").rsplit("/", 1)[-1]
MAILTO = setting("email", "  ")
if not re.fullmatch(r"[a-zA-Z0-9_-]{12}", SCHOLAR_ID):
    raise ValueError("Check google_scholar_id in _config.yml")
if parse_qs(urlsplit(setting("googlescholar", "  ")).query).get("user") != [SCHOLAR_ID]:
    raise ValueError("The sidebar and google_scholar_id must refer to the same profile")
PROFILE_URL = f"https://scholar.google.com/citations?user={SCHOLAR_ID}&hl=en&pagesize=100"

RESULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

# Must stay in sync with normTitle() in _includes/fetch_google_scholar_stats.html
_NON_ALNUM = re.compile(r"[^a-z0-9]+")
_ENTITY = re.compile(r"&[a-z]+;")
_TAGS = re.compile(r"<[^>]*>")


def norm_title(value: str | None) -> str:
    if not value:
        return ""
    value = _TAGS.sub(" ", str(value))
    value = _ENTITY.sub(" ", value)
    return _NON_ALNUM.sub("", value.lower())


def log(message: str) -> None:
    print(f"[crawler] {message}", flush=True)


def http_json(url: str, attempts: int = 4, timeout: int = 45):
    """GET a JSON document with a small backoff on transient failures."""
    last_error = None
    for attempt in range(attempts):
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": f"acad-homepage-crawler/1.0 (mailto:{MAILTO})",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001 - we genuinely want to try again
            last_error = exc
            wait = 3 * (attempt + 1)
            log(f"    {type(exc).__name__}: {exc} -- retry in {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"giving up on {url}: {last_error}")


# ---------------------------------------------------------------------------
# Source 1: Google Scholar
# ---------------------------------------------------------------------------
def parse_profile(page):
    def clean(s):
        return " ".join(unescape(_TAGS.sub("", s)).split())

    profile = re.search(r'id="gsc_prf_in"[^>]*>(.*?)</div>', page, re.S)
    if not profile or clean(profile[1]).casefold() != NAME.casefold():
        raise ValueError("Missing or unexpected Scholar profile name")
    metrics = re.findall(r'<td class="gsc_rsb_std">([0-9,]+)</td>', page)
    if len(metrics) != 6:
        raise ValueError("Missing Google Scholar metrics")
    total, h_index, i10 = (int(x.replace(",", "")) for x in metrics[::2])
    pubs = {}
    for row in re.findall(r'<tr class="gsc_a_tr"[^>]*>(.*?)</tr>', page, re.S):
        key = re.search(r'citation_for_view=([\w-]+:[\w-]+)', row)
        title = re.search(r'class="gsc_a_at"[^>]*>(.*?)</a>', row, re.S)
        count = re.search(r'class="gsc_a_ac[^"]*"[^>]*>([0-9,]*)', row)
        year = re.search(r'class="gsc_a_h[^"]*"[^>]*>([0-9]{4})', row)
        if not key or not key[1].startswith(SCHOLAR_ID + ":") or not title or not count:
            raise ValueError("Unexpected publication data or author ID")
        pubs[key[1]] = {
            "bib": {"title": clean(title[1]), "pub_year": year[1] if year else ""},
            "num_citations": int(count[1].replace(",", "") or "0"),
        }
    if not pubs or not total or max(p["num_citations"] for p in pubs.values()) > total:
        raise ValueError("Incomplete profile or inconsistent counts")
    return dict(source="google_scholar", scholar_id=SCHOLAR_ID, name=NAME,
                citedby=total, hindex=h_index, i10index=i10, publications=pubs)


def from_google_scholar():
    req = urllib.request.Request(PROFILE_URL, headers={"User-Agent": "Profile-verification"})
    with urllib.request.urlopen(req, timeout=35) as response:
        page = response.read().decode(response.headers.get_content_charset() or "utf-8", "replace")
    data = parse_profile(page)
    data["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return data


# ---------------------------------------------------------------------------
# Source 2: OpenAlex (fallback)
# ---------------------------------------------------------------------------
def _works_by(filter_expression: str) -> list[dict]:
    payload = http_json(
        "https://api.openalex.org/works"
        f"?filter={filter_expression}&per_page=200&mailto={MAILTO}"
        "&select=id,doi,title,publication_year,cited_by_count"
    )
    return payload.get("results", [])


def from_openalex() -> dict | None:
    """Collect works through three filters and merge whatever they return.

    No single filter is sufficient, which is not obvious until you check:

    1. ``author.orcid`` -- misses papers whose authorship carries no ORCID.
    2. ``author.id``   -- misses papers OpenAlex never disambiguated into an
       author entity. The IJCAI 2024 paper literally has ``author.id: null`` on
       its "Ningfeng Que" authorship (OpenAlex also files it under Northeastern
       University in the US), so both of the above return 10 works and quietly
       drop it.
    3. ``raw_author_name.search`` -- a permissive byline text search, which does
       find it. It can match a namesake, but that is harmless here: the page only
       reads a citation count for titles it recognises, and a namesake will never
       share an exact normalised title with one of these papers.
    """
    log(f"  resolving OpenAlex author for ORCID {ORCID} ...")
    try:
        author_by_orcid = http_json(
            f"https://api.openalex.org/authors/https://orcid.org/{ORCID}"
            f"?mailto={MAILTO}"
        )
    except Exception as exc:  # noqa: BLE001
        log(f"  OpenAlex author lookup failed: {type(exc).__name__}: {exc}")
        return None

    author_id = (author_by_orcid.get("id") or "").rsplit("/", 1)[-1]
    display_name = (author_by_orcid.get("display_name") or "").strip()
    candidates: list[tuple[str, list[dict]]] = []

    try:
        candidates.append(("author.orcid", _works_by(f"author.orcid:{ORCID}")))
    except Exception as exc:  # noqa: BLE001
        log(f"  works-by-ORCID query failed: {type(exc).__name__}: {exc}")

    author_by_id = None
    if author_id:
        try:
            author_by_id = http_json(
                f"https://api.openalex.org/authors/{author_id}?mailto={MAILTO}"
            )
            candidates.append(
                ("author.id", _works_by(f"author.id:{author_id}"))
            )
        except Exception as exc:  # noqa: BLE001
            log(f"  works-by-author-id query failed: {type(exc).__name__}: {exc}")

    if display_name:
        try:
            candidates.append(
                (
                    "raw_author_name.search",
                    _works_by(f"raw_author_name.search:{quote(display_name)}"),
                )
            )
        except Exception as exc:  # noqa: BLE001
            log(f"  works-by-author-name query failed: {type(exc).__name__}: {exc}")

    if not candidates:
        log("  no OpenAlex query succeeded.")
        return None

    # Merge on the work identity, keeping the larger citation count when the two
    # queries disagree (e.g. a journal version and its preprint).
    merged: dict[str, dict] = {}
    for source_name, works in candidates:
        log(f"  {source_name}: {len(works)} works")
        for work in works:
            identity = (work.get("doi") or work.get("id") or "").lower()
            if not identity:
                continue
            previous = merged.get(identity)
            if previous is None or (work.get("cited_by_count") or 0) > (
                previous.get("cited_by_count") or 0
            ):
                merged[identity] = work

    publications = {}
    for work in merged.values():
        title = work.get("title") or ""
        if not title:
            continue
        key = (work.get("doi") or work.get("id") or title).rsplit("/", 1)[-1]
        publications[key] = {
            "bib": {
                "title": title,
                "pub_year": str(work.get("publication_year") or ""),
                "citation": "",
            },
            "num_citations": work.get("cited_by_count", 0) or 0,
        }

    if not publications:
        log("  OpenAlex returned no works.")
        return None

    # Prefer whichever author record knows about more work.
    author = author_by_orcid
    if author_by_id and (author_by_id.get("works_count") or 0) > (
        author_by_orcid.get("works_count") or 0
    ):
        author = author_by_id
    stats = (author or {}).get("summary_stats", {}) or {}

    log(f"  merged {len(publications)} unique works from OpenAlex.")
    return {
        "source": "openalex",
        "name": (author or {}).get("display_name", ""),
        "citedby": (author or {}).get("cited_by_count", 0),
        "hindex": stats.get("h_index", 0),
        "i10index": stats.get("i10_index", 0),
        "publications": publications,
    }


def initial_data():
    # A network error must not be confused with the absence of a branch.
    status = subprocess.run(
        ["git", "ls-remote", "--exit-code", "origin", "refs/heads/google-scholar-stats"],
        capture_output=True, timeout=30,
    )
    if status.returncode != 2:
        return None
    seed = json.loads((HERE / "scholar_snapshot.txt").read_text(encoding="utf-8"))
    if (seed.get("source") == "google_scholar" and seed.get("scholar_id") == SCHOLAR_ID
            and seed.get("name") == NAME and type(seed.get("citedby")) is int
            and seed["citedby"] > 0 and seed.get("publications")):
        return seed
    return None


def main() -> int:
    log(f"Collecting Google Scholar citations for {NAME} ({SCHOLAR_ID})")
    try:
        data = from_google_scholar()
    except (OSError, ValueError) as exc:
        print(f"::warning::Scholar refresh failed ({exc}). Preserving the last verified data.")
        data = initial_data()
        if data is None:
            return 1
        log("Initialising from the verified Scholar snapshot dated " + data["updated"])

    # Sanity check: never publish a payload that would blank out the homepage.
    titles = [p["bib"]["title"] for p in data["publications"].values()]
    matched = sum(1 for title in titles if norm_title(title))
    if matched == 0:
        log("Data has no usable titles. Refusing to publish.")
        return 1

    os.makedirs(RESULT_DIR, exist_ok=True)

    with open(os.path.join(RESULT_DIR, "gs_data.json"), "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)

    shields = {
        "schemaVersion": 1,
        "label": "citations",
        "message": str(data["citedby"]),
        "color": "9cf",
    }
    with open(
        os.path.join(RESULT_DIR, "gs_data_shieldsio.json"), "w", encoding="utf-8"
    ) as handle:
        json.dump(shields, handle, ensure_ascii=False, indent=2)

    log(
        f"wrote {len(data['publications'])} publications "
        f"(source={data['source']}, citedby={data['citedby']}, "
        f"h-index={data['hindex']}, i10={data['i10index']})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
