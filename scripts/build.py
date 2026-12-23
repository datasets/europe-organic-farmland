"""Build data/organic-farmland.csv from archive/: organic farmland by European country and year.
    python3 scripts/build.py        (standard library only)
"""
import csv, json, pathlib, xml.etree.ElementTree as ET, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = {"EU27_2020": "European Union"}
FLAGS = {"e": "estimated", "p": "provisional", "b": "break in series", "d": "definition differs"}
EXPECTED = 36  # 35 countries and the EU
# Years where Eurostat's two parts don't add up to its total. Anything new stops the build.
KNOWN_GAPS = {("FR", 2012), ("PL", 2012), ("NL", 2012), ("NL", 2013)}


def stop(msg):
    raise SystemExit("build: " + msg)


def table():
    d = json.load(open(ROOT / "archive" / "org_cropar.json"))
    ids, size = d["id"], d["size"]
    if ids != ["freq", "unit", "crops", "agprdmet", "geo", "time"]:
        stop(f"the table's layout has changed: {ids}")
    codes = {k: sorted(v["category"]["index"], key=v["category"]["index"].get) for k, v in d["dimension"].items()}
    if codes["crops"] != ["UAAXK0000"] or set(codes["unit"]) != {"HA", "PC_UAA"} or set(codes["agprdmet"]) != {"TOTAL", "FCONV", "UCONV"}:
        stop("the table's codes have changed")
    out = {}
    for i, v in d["value"].items():
        n, key = int(i), []
        for k, s in zip(reversed(ids), reversed(size)):
            key.append(codes[k][n % s])
            n //= s
        _, unit, _, method, geo, year = key[::-1]
        out[unit, method, geo, int(year)] = v, d.get("status", {}).get(i, "")
    return out, d["dimension"]["geo"]["category"]["label"]


def eu_estimates():
    """The EU row behind the organic farming figure in Eurostat's 'SDG 2 - Zero hunger': {year: share}."""
    m = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(ROOT / "archive" / "sdg2.xlsx")
    text = ["".join(t.text or "" for t in si.iter(m + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    for name in z.namelist():
        if not name.startswith("xl/worksheets/sheet"):
            continue
        rows = []
        for row in ET.fromstring(z.read(name)).iter(m + "row"):
            cells = {}
            for c in row.iter(m + "c"):
                v = c.find(m + "v")
                if v is not None and v.text:
                    cells["".join(ch for ch in c.get("r") if ch.isalpha())] = text[int(v.text)] if c.get("t") == "s" else v.text
            rows.append(cells)
        years = next((r for r in rows if "agprdmet" in " ".join(r.values()) and "2020" in r.values()), None)
        eu = next((r for r in rows if "A,PC_UAA,UAAXK0000,TOTAL,EU27_2020" in r.values()), None)
        if years and eu and len(eu) > 10:
            return {int(y): float(eu[col]) for col, y in years.items() if y.isdigit() and col in eu and eu[col].replace(".", "", 1).isdigit()}
    stop("the EU row is not in the SDG workbook")


data, labels = table()
eu = eu_estimates()
name = lambda g: NAMES.get(g, labels[g])
rows = []
for g in sorted({k[2] for k in data}, key=name):
    years = {k[3] for k in data if k[2] == g}
    if g == "EU27_2020":
        for y in years & set(eu):  # the two sources must agree where both have a figure (small revisions apart)
            if abs(data["PC_UAA", "TOTAL", g, y][0] - eu[y]) > 0.05:
                stop(f"EU {y}: the table and the SDG report disagree")
        years |= {y for y in eu if y > max(years)}
    for y in sorted(years):
        share, flag = data.get(("PC_UAA", "TOTAL", g, y), (None, ""))
        total, flag2 = data.get(("HA", "TOTAL", g, y), (None, ""))
        full, conv = (data.get(("HA", m, g, y), (None, ""))[0] for m in ("FCONV", "UCONV"))
        source = "org_cropar"
        if share is None and g == "EU27_2020":
            share, flag, source = eu[y], "e", "SDG report"
        if share is None and total is None:
            print(f"skipped {g} {y}: only part of the area is given ({full}, {conv})")
            continue
        if share is not None and not 0 <= share <= 40:
            stop(f"{g} {y}: share {share}")
        if None not in (total, full, conv) and abs(full + conv - total) > 2 and (g, y) not in KNOWN_GAPS:
            stop(f"{g} {y}: the parts don't add up to the total")
        flags = "".join(sorted(set(flag + flag2)))
        if set(flags) - set(FLAGS):
            stop(f"{g} {y}: new flag {flags}")
        num = lambda v: "" if v is None else round(v)
        rows.append([name(g), g, y, num(total), num(full), num(conv), "" if share is None else f"{share:.2f}" if source == "org_cropar" else f"{share:g}",
                     "; ".join(FLAGS[f] for f in flags), source])
if len({r[1] for r in rows}) < EXPECTED:
    stop("countries are missing")
if max(r[2] for r in rows if r[1] == "EU27_2020") < max(r[2] for r in rows) - 1:
    stop("the EU's share is more than a year behind the countries': look for a newer SDG report")
(ROOT / "data").mkdir(exist_ok=True)
with open(ROOT / "data" / "organic-farmland.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["country", "country_code", "year", "organic_hectares", "fully_converted_hectares", "under_conversion_hectares",
                "organic_share_percent", "flag", "source"])
    w.writerows(rows)
print(len(rows), "rows,", len({r[1] for r in rows}), "places,", min(r[2] for r in rows), "to", max(r[2] for r in rows))
