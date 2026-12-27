#!/usr/bin/env python3
"""How much stock US factories, wholesalers and shops hold, and how much they sell, by month since 1992, from the US Census
Bureau's Manufacturing and Trade Inventories and Sales report (MTIS), with the kinds of wholesaler and shop from its
monthly wholesale (MWTS) and retail (MRTS) surveys.

python3 scripts/build.py            fetch, save in archive/, build data/
python3 scripts/build.py --offline  rebuild from archive/
Then python3 scripts/guard.py ... (see .github/workflows/update.yml) compares with the published version.
Python standard library only.
"""
import csv, datetime, gzip, io, re, sys, time, urllib.request, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
URL = "https://www.census.gov/econ_getzippedfile/?programCode="
RAW = ROOT / "archive" / "census-inventories.csv.gz"
TYPES = {"SM": ("Sales - Monthly", "MLN$"), "IM": ("Inventories - Monthly", "MLN$"), "IR": ("Inventories/Sales Ratio", "RATIO")}
# report: {code: (words in the source's name, our name, sector)}
W, R = "Wholesalers", "Retailers"
GROUPS = {
 "MTIS": {"TOTBUS": ("total business", "All businesses", "All"), "MNFCTR": ("manufacturers", "Manufacturers", "Manufacturers"), "WHLSLR": ("merchant wholesalers", "All wholesalers", W), "RETAIL": ("retailers", "All retailers", R)},
 "MWTS": {"4231": ("motor vehicle", "Cars and parts wholesalers", W), "4232": ("furniture", "Furniture wholesalers", W), "4233": ("lumber", "Lumber and building material wholesalers", W), "4234": ("professional and commercial equipment", "Computer, office and medical equipment wholesalers", W),
          "4235": ("metals and minerals", "Metal wholesalers", W), "4236": ("household appliances and electrical", "Electrical and electronic goods wholesalers", W), "4237": ("hardware", "Hardware, plumbing and heating wholesalers", W), "4238": ("machinery", "Machinery wholesalers", W),
          "4239": ("miscellaneous durable", "Other durable goods wholesalers", W), "4241": ("paper", "Paper wholesalers", W), "4242": ("drugs", "Drug wholesalers", W), "4243": ("apparel", "Clothing wholesalers", W), "4244": ("grocery", "Grocery wholesalers", W),
          "4245": ("farm product", "Farm product wholesalers", W), "4246": ("chemicals", "Chemical wholesalers", W), "4247": ("petroleum", "Oil and fuel wholesalers", W), "4248": ("beer, wine", "Beer, wine and spirits wholesalers", W), "4249": ("miscellaneous nondurable", "Other nondurable goods wholesalers", W)},
 "MRTS": {"441": ("motor vehicle and parts dealers", "Car and parts dealers", R), "4423X": ("furniture, home furn, electronics", "Furniture and electronics stores", R), "444": ("building mat. and garden", "Building material and garden stores", R), "445": ("food and beverage", "Food and drink stores", R),
          "448": ("clothing", "Clothing stores", R), "452": ("general merchandise", "General merchandise stores", R), "4522": ("department stores", "Department stores", R)}}
def fetch(code):
    for i in range(5):
        try: b = urllib.request.urlopen(urllib.request.Request(URL + code, headers={"User-Agent": "DataHub (+https://datahub.io)"}), timeout=300).read(); break
        except OSError:
            if i == 4: raise
            time.sleep(15 * (i + 1))
    z = zipfile.ZipFile(io.BytesIO(b)); text = z.read(next(n for n in z.namelist() if n.lower().endswith(".csv"))).decode("latin-1")
    part, at = {}, None
    for line in text.splitlines():
        line = line.strip()
        if re.fullmatch(r"[A-Z ]+", line): at = line; continue
        if line: part.setdefault(at, []).append(line)
    table = lambda k: list(csv.DictReader(part[k])); want = GROUPS[code]
    cats = {r["cat_idx"]: (r["cat_code"], r["cat_desc"].lower()) for r in table("CATEGORIES")}; types = {r["dt_idx"]: (r["dt_code"], r["dt_desc"], r["dt_unit"]) for r in table("DATA TYPES")}
    for c, (words, *_) in want.items(): assert any(k == c and words in d for k, d in cats.values()), ("group renamed or gone", code, c)
    for t, (name, unit) in TYPES.items(): assert (t, name, unit) in types.values(), ("kind of figure renamed or new unit", code, t)
    per = {r["per_idx"]: datetime.datetime.strptime(r["per_name"], "%b-%Y").strftime("%Y-%m-01") for r in table("TIME PERIODS")}; out = {}
    for r in table("DATA"):
        if r["dt_idx"] not in types: continue   # sampling errors
        c, t = cats[r["cat_idx"]][0], types[r["dt_idx"]][0]
        if r["is_adj"] == "1" and r["geo_idx"] == "1" and c in want and t in TYPES and re.fullmatch(r"[\d.]+", r["val"]):
            k = (per[r["per_idx"]], c, t); assert k not in out, ("figure twice", k); out[k] = r["val"]
    return out
live = "--offline" not in sys.argv
if live:
    V = {}
    for code in GROUPS: V.update(fetch(code)); time.sleep(3)
    RAW.write_bytes(gzip.compress("".join(["month,group,kind,value\n", *(f"{m},{c},{t},{v}\n" for (m, c, t), v in sorted(V.items()))]).encode(), 9, mtime=0))
else: V = {(r["month"], r["group"], r["kind"]): r["value"] for r in csv.DictReader(gzip.open(RAW, "rt"))}
months = sorted({m for m, c, t in V if c == "TOTBUS" and t == "IM"}); num = lambda m: int(m[:4]) * 12 + int(m[5:7])
assert months[0] == "1992-01-01" and len(months) >= 418 and all(num(b) - num(a) == 1 for a, b in zip(months, months[1:])), ("a month missing", months[0], len(months))
if live: assert (datetime.date.today() - datetime.date.fromisoformat(months[-1])).days <= 125, ("source has stopped", months[-1])
rows = []; f = lambda m, c, t: float(V[m, c, t])
for m in months:
    for t in ("SM", "IM"): assert abs(sum(f(m, c, t) for c in ("MNFCTR", "WHLSLR", "RETAIL")) - f(m, "TOTBUS", t)) <= 3, ("parts do not add up", m, t)
    for t in ("SM", "IM"): assert abs(sum(f(m, c, t) for c in GROUPS["MWTS"]) / f(m, "WHLSLR", t) - 1) < 0.06, ("wholesale survey does not match the total", m, t)   # the yearly revision reaches the survey some weeks before the combined report
    for report in GROUPS.values():
        for c, (_, name, sector) in report.items():
            s, i, r = f(m, c, "SM"), f(m, c, "IM"), f(m, c, "IR"); assert s > 0 and i > 0 and abs(i / s - r) <= 0.006 + (0.02 * r if r > 5 else 0), ("ratio does not match", m, c, i / s, r)
            rows.append({"month": m, "group": name, "sector": sector, "inventories_billion_dollars": f"{i / 1000:.2f}", "sales_billion_dollars": f"{s / 1000:.2f}", "months_of_stock": V[m, c, "IR"]})
with open(ROOT / "data" / "monthly.csv", "w", newline="") as h: w = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "rows,", sum(map(len, GROUPS.values())), "groups, to", months[-1])
