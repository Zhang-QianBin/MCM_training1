"""Reproduce annual academic participation and geographical affiliation counts."""
import argparse
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "data/local/notable_ai_models(1950-2026).csv"


def write_table(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def countries(row):
    return list(dict.fromkeys(item.strip() for item in row["countries"].split(";") if item.strip()))


def summary(rows, period):
    n = len(rows)
    known_type = sum(bool(r["organization_type"].strip()) for r in rows)
    academic = sum(r["has_academia"].lower() == "true" for r in rows)
    known_country = sum(bool(countries(r)) for r in rows)
    multi = sum(len(countries(r)) > 1 for r in rows)
    return dict(period=period, n=n, academia=academic, organization_known=known_type,
                academia_pct_all=100*academic/n, academia_pct_known=100*academic/known_type if known_type else None,
                country_known=known_country, country_missing=n-known_country,
                multinational=multi, multinational_pct_known=100*multi/known_country if known_country else None)


def geography(rows, period):
    fractional, first, involvement = Counter(), Counter(), Counter()
    n = len(rows)
    known_country = sum(bool(countries(row)) for row in rows)
    missing_first = 0
    for row in rows:
        names = countries(row)
        primary = row["primary_country"].strip()
        missing_first += not bool(primary)
        if names:
            for name in names:
                fractional[name] += 1/len(names)
                involvement[name] += 1
        if primary:
            first[primary] += 1
    assert abs(sum(fractional.values())-known_country) < 1e-8
    return [dict(period=period, country=name, model_fraction=fractional[name],
                 fraction_pct_known=100*fractional[name]/known_country if known_country else None,
                 models_involving_country=involvement[name], first_country_models=first[name],
                 first_country_pct_known=100*first[name]/(n-missing_first) if n > missing_first else None,
                 n=n, country_known=known_country, first_country_known=n-missing_first)
            for name in sorted(fractional.keys() | first.keys(), key=lambda name: (-fractional[name], name))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--out", type=Path, default=ROOT/"outputs/q5")
    args = parser.parse_args()
    with args.source.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    args.out.mkdir(parents=True, exist_ok=True)
    years = sorted({int(r["publication_year"]) for r in rows})
    periods = {"all": rows}
    for start, end in [(1990, 2014), (2015, 2019), (2020, 2022), (2023, 2025), (2026, 2026)]:
        periods[f"{start}-{end}"] = [r for r in rows if start <= int(r["publication_year"]) <= end]
    annual = {str(year): [r for r in rows if int(r["publication_year"]) == year] for year in years}
    write_table(args.out/"annual_academia.csv", [summary(group, label) for label, group in annual.items()])
    write_table(args.out/"period_summary.csv", [summary(group, label) for label, group in periods.items()])
    write_table(args.out/"country_period.csv", [record for label, group in periods.items() for record in geography(group, label)])
    write_table(args.out/"country_annual.csv", [record for label, group in annual.items() for record in geography(group, label)])
    write_table(args.out/"country_academia_period.csv", [record for label, group in periods.items()
               for record in geography([r for r in group if r["has_academia"].lower()=="true"], label)])
    print(f"Processed {len(rows)} models, annual periods {len(years)}. Tables: {args.out}")


if __name__ == "__main__":
    main()
