"""Print the values behind the claims in README.md, datapackage.json and the promotion pack."""
import csv, pathlib
R = list(csv.DictReader(open(pathlib.Path(__file__).resolve().parent.parent / "data" / "organic-farmland.csv")))
S = {(r["country"], int(r["year"])): float(r["organic_share_percent"]) for r in R if r["organic_share_percent"]}
H = {(r["country"], int(r["year"])): [int(r[c]) if r[c] else None for c in ("organic_hectares", "fully_converted_hectares", "under_conversion_hectares")] for r in R}
EU, OUT = "European Union", {"Albania", "Iceland", "Montenegro", "North Macedonia", "Norway", "Serbia", "Switzerland", "Türkiye"}
names = sorted({r["country"] for r in R} - {EU})
members = [c for c in names if c not in OUT]
print(len(R), "rows;", len(names), "countries,", len(members), "of them EU members")
print("EU share", [(y, S[EU, y]) for y in range(2012, 2025)], "| gain since 2012", round(S[EU, 2024] - S[EU, 2012], 1), "| still to go to 25%", round(25 - S[EU, 2024], 1))
print("2024 ranking", sorted(((S[c, 2024], c) for c in names if (c, 2024) in S), reverse=True))
last = {c: max(y for (n, y) in S if n == c) for c in names}
print("last year before 2024", {c: (y, S[c, y]) for c, y in last.items() if y < 2024})
print("2020 top", sorted(((S[c, 2020], c) for c in names if (c, 2020) in S), reverse=True)[:4])
for c in ("Sweden", "Portugal", "Ireland", "Estonia", "Norway", "Türkiye", "Poland"):
    print(c, {y: (S.get((c, y)), H[c, y]) for y in range(2012, 2025) if (c, y) in H})
print("Sweden: change 2019-2024, hectares", H["Sweden", 2024][0] - H["Sweden", 2019][0], f"{H['Sweden', 2024][0] / H['Sweden', 2019][0] - 1:.1%}", "| highest year", max((S["Sweden", y], y) for y in range(2012, 2025)))
print("Ireland: under conversion in 2024", f"{H['Ireland', 2024][2] / H['Ireland', 2024][0]:.0%}", "| area 2024 / 2019", round(H["Ireland", 2024][0] / H["Ireland", 2019][0], 2))
print("Portugal: growth 2020-21, all and under conversion", H["Portugal", 2021][0] - H["Portugal", 2020][0], H["Portugal", 2021][2] - H["Portugal", 2020][2])
both = [c for c in members if (c, 2023) in S and (c, 2024) in S]
print("share down 2023-24:", len(d := [c for c in both if S[c, 2024] < S[c, 2023]]), "of", len(both), d)
for a in (2012, 2019):
    print(f"share lower in 2024 than in {a}:", [(c, S[c, a], S[c, 2024]) for c in names if (c, a) in S and (c, 2024) in S and S[c, 2024] < S[c, a]])
print("most hectares 2024", sorted(((H[c, 2024][0], c) for c in names if (c, 2024) in H and H[c, 2024][0]), reverse=True)[:5])
print("under 1% at the latest figure", [(c, last[c], S[c, last[c]]) for c in names if S[c, last[c]] < 1])
print("starts after 2012", {c: min(y for (n, y) in S if n == c) for c in names if (c, 2012) not in S})
print("gaps", {c: g for c in names if (g := [y for y in range(min(y for (n, y) in S if n == c), last[c]) if (c, y) not in S])})
print("no split into parts", {c: n for c in names if (n := sum(H[k][1] is None for k in H if k[0] == c))})
print("parts off by more than 2 ha", [(k, v) for k, v in H.items() if None not in v and abs(v[1] + v[2] - v[0]) > 2])
