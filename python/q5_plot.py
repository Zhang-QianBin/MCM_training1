"""Plot the annual affiliation statistics calculated by q5.py."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/q5"
FIGURES = ROOT / "figures"
plt.rcParams.update({"font.family": "sans-serif", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})

def read(name):
    with (OUT / name).open(encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))

annual = {int(r["period"]): r for r in read("annual_academia.csv")}
geo = [r for r in read("country_period.csv") if r["period"] == "all"][:8]
years = list(range(1990, 2027))
academic_pct = [float(annual.get(y, {}).get("academia_pct_known") or "nan") for y in years]
multi_pct = [float(annual.get(y, {}).get("multinational_pct_known") or "nan") for y in years]
fig, axes = plt.subplots(1, 2, figsize=(12, 5.5), layout="constrained", gridspec_kw={"width_ratios": [1.25, 1]})
ax = axes[0]
ax.plot(years, academic_pct, marker=".", color="#196e88", label="Academic participation")
ax.plot(years, multi_pct, marker=".", color="#bc6c25", label="Multinational affiliation")
ax.axvspan(2025.5, 2026.5, color="#d9d9d9", alpha=.6, label="2026 through Nov 10")
ax.set(xlabel="Publication year", ylabel="Share of records with known status (%)", ylim=(0, 105),
       title="A  Annual academic and multinational participation")
ax.legend(loc="upper right", frameon=False, fontsize=9)
ax.grid(axis="y", alpha=.2)
ax = axes[1]
labels = [r["country"].replace("United States of America", "United States") for r in geo]
y = list(range(len(geo)))
ax.barh([i-.17 for i in y], [float(r["fraction_pct_known"]) for r in geo], height=.32, color="#196e88", label="Fractional affiliation")
ax.barh([i+.17 for i in y], [float(r["first_country_pct_known"]) for r in geo], height=.32, color="#bc6c25", label="First country")
ax.set_yticks(y, labels)
ax.invert_yaxis()
ax.set(xlabel="Share of all 1,082 known-country models (%)", title="B  Geography, 1950–2026")
ax.legend(loc="lower right", frameon=False, fontsize=9)
ax.grid(axis="x", alpha=.2)
FIGURES.mkdir(exist_ok=True)
fig.savefig(FIGURES / "q5_affiliation.png", dpi=220)
