"""Download Eurostat's organic crop area table (org_cropar) and the EU estimates in its yearly report on the UN goals.
    python3 scripts/fetch.py        (standard library only)

Writes archive/org_cropar.json (JSON-stat), archive/sdg2.xlsx and archive/sources.json.

org_cropar has no EU total after 2020, because Austria and later Greece stopped appearing in it. Eurostat estimates the
missing years for "SDG 2 - Zero hunger", so the workbook behind that article is fetched too. Its address changes with
each edition and is read from the article. If the article can't be reached, the copy in archive/ is kept.
"""
import datetime, hashlib, json, pathlib, re, time, urllib.parse, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
# The EU, its members, EFTA and the candidate countries. Eurostat doesn't allow commercial reuse of figures for
# countries outside those groups, so the United Kingdom (to 2019) and any other country in the table are not requested.
GEO = "EU27_2020 BE BG CZ DK DE EE IE EL ES FR HR IT CY LV LT LU HU MT NL AT PL PT RO SI SK FI SE IS NO CH AL ME MK RS TR"
TABLE = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/org_cropar?format=JSON&lang=en"
         "&crops=UAAXK0000&unit=HA&unit=PC_UAA&agprdmet=TOTAL&agprdmet=FCONV&agprdmet=UCONV"
         + "".join(f"&geo={g}" for g in GEO.split()))
ARTICLE = "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=SDG_2_-_Zero_hunger"


def get(url, tries=5):
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == tries:
                raise RuntimeError(f"{url}: {e}")
            time.sleep(8 * attempt)


def entry(name, url, body, **more):
    return {"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), **more}


today = datetime.date.today().isoformat()
try:
    table = get(TABLE)
except RuntimeError as e:
    raise SystemExit(f"fetch: {e}")
d = json.loads(table)
if not d.get("value"):
    raise SystemExit("fetch: Eurostat returned no values")
log = [entry("org_cropar.json", TABLE, table, updatedByEurostat=d["updated"], retrieved=today)]
ARCHIVE.mkdir(exist_ok=True)
book = ARCHIVE / "sdg2.xlsx"
try:
    link = re.search(r'href="([^"]+/SDG_2_[^"]*\.xlsx)"', get(ARTICLE, 3).decode("utf-8", "replace"))
    if not link:
        raise RuntimeError("no workbook link in the article")
    url = urllib.parse.urljoin(ARTICLE, link.group(1))
    body = get(url, 3)
    if body[:2] != b"PK":
        raise RuntimeError(f"{url} is not a workbook")
    book.write_bytes(body)
    log.append(entry("sdg2.xlsx", url, body, retrieved=today))
except RuntimeError as e:
    if not book.exists():
        raise SystemExit(f"fetch: {e}")
    print("fetch: kept the archived SDG workbook:", e)
    log += [f for f in json.loads((ARCHIVE / "sources.json").read_text())["files"] if f["name"] == "sdg2.xlsx"]
(ARCHIVE / "org_cropar.json").write_bytes(table)
(ARCHIVE / "sources.json").write_text(json.dumps({"retrieved": today, "userAgent": UA, "files": log}, indent=2) + "\n")
print([(f["name"], f["bytes"], f.get("updatedByEurostat", "")) for f in log])
