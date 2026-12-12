#!/usr/bin/env python3
"""Build the carbon pricing CSVs from the World Carbon Pricing Database v2025.0.0 raw files.

Input: archive/wcpd-v2025.0.0/ (scheme_description.csv and price/*.csv from the
release tarball https://github.com/g-dolphin/WorldCarbonPricingDatabase/archive/refs/tags/v2025.0.0.tar.gz).
WCPD's release also bundles ICAP Allowance Price Explorer data (EU, China, Korea, New Zealand ETS);
ICAP's terms require its prior written permission to redistribute, so those prices, and any row in WCPD's
own price files whose source cites ICAP, are left out.
"""
import csv, glob, os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "archive", "wcpd-v2025.0.0")
OUT = os.path.join(ROOT, "data")

COUNTRY = {
    "arg": "Argentina", "aus": "Australia", "aut": "Austria", "can": "Canada", "che": "Switzerland",
    "chl": "Chile", "chn": "China", "col": "Colombia", "deu": "Germany", "dnk": "Denmark",
    "esp": "Spain", "est": "Estonia", "eu": "European Union", "fin": "Finland", "fra": "France",
    "gbr": "United Kingdom", "hun": "Hungary", "idn": "Indonesia", "irl": "Ireland", "isl": "Iceland",
    "jpn": "Japan", "kaz": "Kazakhstan", "kor": "South Korea", "lie": "Liechtenstein",
    "lux": "Luxembourg", "lva": "Latvia", "mex": "Mexico", "mne": "Montenegro", "nld": "Netherlands",
    "nor": "Norway", "nzl": "New Zealand", "pol": "Poland", "prt": "Portugal", "sgp": "Singapore",
    "slo": "Slovenia", "swe": "Sweden", "twn": "Taiwan", "ukr": "Ukraine", "ury": "Uruguay",
    "usa": "United States", "zaf": "South Africa",
}
SUBNATIONAL = {
    ("can", "ab"): "Alberta", ("can", "bc"): "British Columbia", ("can", "nb"): "New Brunswick",
    ("can", "nl"): "Newfoundland and Labrador", ("can", "ns"): "Nova Scotia",
    ("can", "nt"): "Northwest Territories", ("can", "on"): "Ontario", ("can", "pe"): "Prince Edward Island",
    ("can", "qc"): "Quebec", ("can", "sk"): "Saskatchewan",
    ("chn", "bj"): "Beijing", ("chn", "cq"): "Chongqing", ("chn", "fj"): "Fujian", ("chn", "gd"): "Guangdong",
    ("chn", "hb"): "Hubei", ("chn", "sh"): "Shanghai", ("chn", "sz"): "Shenzhen", ("chn", "tj"): "Tianjin",
    ("jpn", "sai"): "Saitama", ("jpn", "tok"): "Tokyo",
    ("mex", "bc"): "Baja California", ("mex", "dg"): "Durango", ("mex", "gj"): "Guanajuato",
    ("mex", "qe"): "Querétaro", ("mex", "sm"): "State of Mexico", ("mex", "tm"): "Tamaulipas",
    ("mex", "yu"): "Yucatán", ("mex", "za"): "Zacatecas",
    ("usa", "ca"): "California", ("usa", "ma"): "Massachusetts", ("usa", "or"): "Oregon",
    ("usa", "va"): "Virginia", ("usa", "wa"): "Washington",
}
# Schemes covering several jurisdictions
MULTI = {"usa_rggi": "Northeastern US states (RGGI)"}
# Price-file scheme ids that differ from the scheme list
ALIAS = {"can_qc_cat": "can_qc_ets", "usa_wa_ets": "usa_wa_car", "kax_ets": "kaz_ets", "mex_em_tax": "mex_sm_tax"}
# Schemes priced in WCPD's own files but missing from scheme_description.csv
EXTRA = {
    "idn_ets": ("Indonesia ETS (power sector)", "ets"),
    "mex_qe_tax": ("Querétaro carbon tax", "tax"),
    "mex_sm_tax": ("State of Mexico carbon tax", "tax"),
}
# Corrections to WCPD, each checked against the scheme's official record (see README)
NAME = {
    "usa_wa_car": "Washington Cap-and-Invest Program",  # WCPD labels it "Washington CAR"; its prices are cap-and-invest auctions from 2023
    "can_ab_ets": "Alberta SGER, CCIR and TIER",  # successive industrial schemes; prices from 2007
}
START = {"mne_ets": "2020", "can_ab_ets": "2007", "can_nb_tax": "2020", "can_ns_ets_II": "2023", "mex_qe_tax": "2022"}
JURISDICTION = {"can_tax_I": "Canada (most provinces)", "can_tax_II": "Canada (Yukon and Nunavut)"}
# Years whose price belongs to another scheme: Alberta's provincial levy ended in May 2019 (the federal
# charge applied from 2020); New Brunswick's 2019 fuel price and its 2019-2020 industrial price were federal.
DROP_YEARS = {"can_ab_tax": range(2020, 2100), "can_nb_tax": range(2019, 2020), "can_nb_ets": range(2019, 2021),
              "mne_ets": range(2023, 2024)}  # WCPD records 0 for Montenegro's 2023 auctions, which cleared at 24 euros


def read(path):
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    return list(csv.DictReader(text.splitlines()))


def num(v):
    v = (v or "").strip()
    if v in ("", "NA", "nan"):
        return None
    return float(v)


def jurisdiction(sid):
    if sid in MULTI:
        return MULTI[sid], "subnational"
    if sid in JURISDICTION:
        return JURISDICTION[sid], "national"
    parts = sid.split("_")
    country = COUNTRY[parts[0]]
    if len(parts) > 2 or (len(parts) == 2 and (parts[0], parts[1]) in SUBNATIONAL):
        sub = SUBNATIONAL.get((parts[0], parts[1]))
        if sub:
            return f"{sub}, {country}", "subnational"
    if parts[0] == "eu":
        return country, "supranational"
    return country, "national"


def fmt(x):
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return s


def main():
    schemes = {}
    for r in read(os.path.join(SRC, "scheme_description.csv")):
        schemes[r["scheme_id"]] = {
            "name": NAME.get(r["scheme_id"], r["scheme_name"].strip()),
            "type": r["scheme_type"].strip(),
            "start": START.get(r["scheme_id"], r["implementation_year"].strip()),
            "gases": r["ghg"].strip(),
        }
    for sid, (name, typ) in EXTRA.items():
        schemes.setdefault(sid, {"name": name, "type": typ, "start": START.get(sid, ""), "gases": ""})

    tax_rows, ets_rows = [], []
    for f in sorted(glob.glob(os.path.join(SRC, "price", "[a-z]*_prices.csv"))):
        for r in read(f):
            sid = ALIAS.get(r["scheme_id"].strip(), r["scheme_id"].strip())
            assert sid in schemes, (f, sid)
            year = int(float(r["year"]))
            if year in DROP_YEARS.get(sid, ()):
                continue
            if "icap" in (r.get("source") or "").lower():  # taken from ICAP, which needs its permission to redistribute
                continue
            if "rate" in r:
                rate = num(r["rate"])
                if rate is None:
                    continue
                product = (r["product"] or "").strip()
                product = {"Natural Gas": "Natural gas", "NA": "All covered fuels and gases", "": "All covered fuels and gases"}.get(product, product)
                tax_rows.append([sid, year, (r.get("ghg") or "").strip() or "CO2", product, fmt(rate), r["currency_code"].strip()])
            else:
                p = num(r["allowance_price"])
                if p is None:
                    continue
                if sid == "usa_rggi":
                    p = p / 0.907185  # WCPD converts RGGI's short tons to metric tonnes
                ets_rows.append([sid, year, fmt(p), r["currency_code"].strip()])

    # WCPD repeats two identical rows (Durango 2024 CH4 natural gas, Singapore 2022 F-gases): keep one
    tax_rows = [list(t) for t in sorted({tuple(r) for r in tax_rows}, key=lambda r: (r[0], r[1], r[2], r[3]))]
    ets_rows.sort(key=lambda r: (r[0], r[1]))
    # duplicates check
    import collections; d=[k for k,c in collections.Counter(tuple(r[:4]) for r in tax_rows).items() if c>1]; assert not d, d
    assert len({tuple(r[:2]) for r in ets_rows}) == len(ets_rows), "duplicate ets rows"

    years = defaultdict(set)
    for r in tax_rows + ets_rows:
        years[r[0]].add(r[1])

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "carbon-pricing-schemes.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["scheme_id", "scheme", "type", "jurisdiction", "level", "start_year", "first_price_year", "last_price_year", "gases"])
        for sid in sorted(schemes):
            s = schemes[sid]
            j, level = jurisdiction(sid)
            ys = years.get(sid)
            start = s["start"] or (str(min(ys)) if ys else "")
            w.writerow([sid, s["name"], {"tax": "carbon tax", "ets": "emissions trading"}[s["type"]], j, level, start,
                        min(ys) if ys else "", max(ys) if ys else "", s["gases"]])
    with open(os.path.join(OUT, "carbon-tax-rates.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["scheme_id", "year", "gas", "fuel", "rate", "currency"])
        w.writerows(tax_rows)
    with open(os.path.join(OUT, "allowance-prices.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["scheme_id", "year", "price", "currency"])
        w.writerows(ets_rows)

    # Schemes started in each year (WCPD start year, else first year with a price), cumulative
    started = defaultdict(lambda: {"tax": 0, "ets": 0})
    for sid, s in schemes.items():
        ys = years.get(sid)
        start = int(s["start"]) if s["start"] else (min(ys) if ys else None)
        if start is not None and start <= 2024:
            started[start][s["type"]] += 1
    with open(os.path.join(OUT, "schemes-started-by-year.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["year", "type", "started", "started_to_date"])
        total = {"tax": 0, "ets": 0}
        for y in range(1990, 2025):
            for t, label in (("tax", "carbon tax"), ("ets", "emissions trading")):
                total[t] += started[y][t]
                w.writerow([y, label, started[y][t], total[t]])
    print(len(schemes), "schemes;", len(tax_rows), "tax rows;", len(ets_rows), "allowance rows")


if __name__ == "__main__":
    main()
