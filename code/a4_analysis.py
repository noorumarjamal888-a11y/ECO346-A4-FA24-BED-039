!pip -q install geopandas pyogrio mapclassify
import io, os, requests
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib, matplotlib.pyplot as plt
from matplotlib.patches import Patch
import mapclassify as mc
matplotlib.rcParams["svg.fonttype"] = "none"
os.makedirs("figures", exist_ok=True)
B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
dist = gpd.read_file(io.BytesIO(requests.get(B + "geo/pak_districts_pslm2019.gpkg").content))
hh = pd.read_csv(B + "pslm_hh_subset.csv")
codes = pd.read_csv(B + "geo/pslm2019_district_codes.csv")

N = 39; k = ((N - 1) % 126) + 1; focus = codes.iloc[k - 1]
print("Focus district:", k, focus.dist_code, focus.pslm_name)

# ---- Q1 ----
hh["fi"] = np.where(hh.fies_raw.notna(), (hh.fies_raw >= 4).astype(float), np.nan)
v = hh[hh.fies_raw.notna()].copy()
def wshare(d): return 100 * (d.hhweight * d.fi).sum() / d.hhweight.sum()
def neff(d): return d.hhweight.sum() ** 2 / (d.hhweight ** 2).sum()
res = v.groupby("dist_code").apply(
    lambda d: pd.Series({"share": wshare(d), "n_valid": len(d), "n_eff": neff(d)}),
    include_groups=False).reset_index()
res = res.merge(hh.groupby("dist_code").size().rename("n_hh").reset_index(), on="dist_code")
print("Districts:", len(res), "| households in file:", len(hh), "| with valid fies_raw:", len(v))
m = dist.merge(res, on="dist_code", how="left")
print("Map units receiving a value:", m.share.notna().sum(), "of", len(m))
low = res[res.n_hh < 50]
print("Districts with <50 households:", len(low))
print(low.merge(codes, on="dist_code")[["pslm_name", "n_hh", "share"]].to_string())

# ---- Q2 ----
PROJ = "EPSG:8857"; PN = "Equal Earth (EPSG:8857)"
S = res.share.values
q = mc.Quantiles(S, k=5); fj = mc.FisherJenks(S, k=5)
print("Quantile upper bounds:", np.round(q.bins, 2))
print("Jenks upper bounds:", np.round(fj.bins, 2))
print("Min/Max:", S.min().round(2), S.max().round(2))
print("Counts quantile:", q.counts, "| Jenks:", fj.counts)
res["q_cls"] = q.yb + 1; res["j_cls"] = fj.yb + 1
m = dist.merge(res, on="dist_code", how="left").to_crs(PROJ)
COL = ['#ffffb2', '#fecc5c', '#fd8d3c', '#f03b20', '#bd0026']

def classmap(ax, col, bins, title):
    ns = m[m.share.isna()]
    ns.plot(ax=ax, color="lightgray", edgecolor="white", linewidth=.3)
    for _, r in ns.iterrows():
        p = r.geometry.representative_point()
        ax.annotate("not surveyed", (p.x, p.y), fontsize=5, ha="center", color="#444")
    for c in range(1, 6):
        s = m[m[col] == c]
        if len(s): s.plot(ax=ax, color=COL[c - 1], edgecolor="white", linewidth=.3)
    sm = m[m.n_hh < 50]
    sm.plot(ax=ax, facecolor="none", edgecolor="black", hatch="////", linewidth=.4)
    lo = [S.min()] + list(bins[:-1])
    lab = [f"{a:.1f} to {b:.1f}" for a, b in zip(lo, bins)]
    h = [Patch(facecolor=COL[i], label=lab[i]) for i in range(5)]
    h += [Patch(facecolor="lightgray", label="Not surveyed (no data)"),
          Patch(facecolor="white", edgecolor="black", hatch="////", label="Fewer than 50 households")]
    ax.legend(handles=h, title="Food-insecure households (%)", loc="upper center",
              bbox_to_anchor=(0.5, 0.02), ncol=1, fontsize=7.5, title_fontsize=8, frameon=False)
    ax.set_title(title, fontsize=9.5); ax.axis("off")

fig, axs = plt.subplots(1, 2, figsize=(15, 7.5))
T = "Share of food-insecure households (FIES >= 4), by district, PSLM 2019-20\n"
classmap(axs[0], "q_cls", q.bins, T + "(a) Quantile breaks | Source: PBS PSLM 2019-20 | Projection: " + PN)
classmap(axs[1], "j_cls", fj.bins, T + "(b) Fisher-Jenks breaks | Source: PBS PSLM 2019-20 | Projection: " + PN)
fig.savefig("figures/q2_quantile_vs_jenks.svg", bbox_inches="tight"); plt.close()

# ---- Q3 ----
prov_names = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)", 3: "Sindh", 4: "Balochistan"}
pv = v.groupby("prov_code").apply(
    lambda d: pd.Series({"share": wshare(d), "n": len(d)}), include_groups=False)
pv.index = pv.index.map(prov_names); print(pv.round(1))
dist_p = dist.merge(res[["dist_code", "share", "n_hh"]], on="dist_code", how="left")
ps = dist_p[dist_p.share.notna()].copy(); ps["prov"] = ps.pslm_prov.map(prov_names)
pm = ps.dissolve(by="prov").reset_index(); pm["pshare"] = pm.prov.map(pv.share)
vmin, vmax = 0, float(np.ceil(S.max() / 10) * 10)

def cont(ax, gdf, col, title):
    g = gdf.to_crs(PROJ)
    dist.to_crs(PROJ)[dist.dist_code.isna()].plot(ax=ax, color="lightgray", edgecolor="white", linewidth=.3)
    g.plot(ax=ax, column=col, cmap="YlOrRd", vmin=vmin, vmax=vmax, edgecolor="white", linewidth=.3,
           legend=True, legend_kwds={"label": "Food-insecure households (%)",
                                     "orientation": "horizontal", "shrink": .5, "pad": .1})
    for _, r in dist.to_crs(PROJ)[dist.dist_code.isna()].iterrows():
        p = r.geometry.representative_point()
        ax.annotate("not surveyed", (p.x, p.y), fontsize=5, ha="center", color="#444")
    ax.legend(handles=[Patch(facecolor="lightgray", label="Not surveyed (no data)")],
              loc="upper center", bbox_to_anchor=(0.5, 0.0), fontsize=7.5, frameon=False)
    ax.set_title(title, fontsize=9.5); ax.axis("off")

fig, axs = plt.subplots(1, 2, figsize=(15, 7.5))
cont(axs[0], pm, "pshare", "Share of food-insecure households (FIES >= 4), by province, PSLM 2019-20\nSource: PBS PSLM 2019-20 | Projection: " + PN)
cont(axs[1], dist_p[dist_p.share.notna()], "share", "Share of food-insecure households (FIES >= 4), by district, PSLM 2019-20\nSource: PBS PSLM 2019-20 | Projection: " + PN)
fig.savefig("figures/q3_province_vs_district.svg", bbox_inches="tight"); plt.close()

res["prov"] = res.dist_code.map(dist_p.drop_duplicates("dist_code").set_index("dist_code").pslm_prov).map(prov_names)
res["gap"] = res.share - res.prov.map(pv.share)
res["name"] = res.dist_code.map(codes.set_index("dist_code").pslm_name)
cols = ["name", "prov", "share", "n_hh", "gap"]
print(res[res.n_hh >= 50].sort_values("gap")[cols].round(1).head(5).to_string())
print(res[res.n_hh >= 50].sort_values("gap")[cols].round(1).tail(5).to_string())

# ---- Q4 ----
f = res[res.dist_code == focus.dist_code].iloc[0]
print("FOCUS:", focus.pslm_name, "share", round(f.share, 1), "n_hh", int(f.n_hh),
      "n_eff", round(f.n_eff, 1), "quantile class", int(f.q_cls), "jenks class", int(f.j_cls))

def wilson(p, n, z=1.96):
    p = p / 100; d = 1 + z * z / n; c = p + z * z / (2 * n)
    a = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return 100 * (c - a) / d, 100 * (c + a) / d

res["lo"], res["hi"] = wilson(res.share.values, res.n_eff.values)
print("Focus 95% CI:", round(f.share, 1), [round(float(x), 1) for x in wilson(f.share, f.n_eff)])
print("CI width: median", round(float((res.hi - res.lo).median()), 1), "max", round(float((res.hi - res.lo).max()), 1))
# ---- Q5 redesign: confidence-interval plot ----
r = res.sort_values("share").reset_index(drop=True)
pc = {"Khyber Pakhtunkhwa": "#1b9e77", "Punjab (incl. Islamabad)": "#d95f02",
      "Sindh": "#7570b3", "Balochistan": "#e7298a"}
fig, ax = plt.subplots(figsize=(8, 16))
for i, row in r.iterrows():
    ax.plot([row.lo, row.hi], [i, i], color=pc[row.prov], lw=1.2, alpha=.8 if row.n_hh >= 50 else .35)
    ax.plot(row.share, i, "o", ms=3.5 if row.n_hh >= 50 else 4,
            mfc=pc[row.prov] if row.n_hh >= 50 else "white", mec=pc[row.prov])
fi = r.index[r.dist_code == focus.dist_code][0]
ax.annotate(focus.pslm_name.title() + " (focus)", (r.share[fi], fi),
            xytext=(r.share[fi] + 12, fi), arrowprops=dict(arrowstyle="-", lw=.6), fontsize=8)
ax.set_yticks(range(len(r))); ax.set_yticklabels(r.name.str.title(), fontsize=5)
ax.set_xlabel("Food-insecure households (%), weighted, with 95% confidence interval")
ax.set_title("Food-insecure households (FIES >= 4) by district, PSLM 2019-20\nSource: PBS PSLM 2019-20 | Hollow markers: fewer than 50 households\n7 districts not surveyed (not shown)", fontsize=9)
ax.legend(handles=[Patch(color=c, label=n) for n, c in pc.items()], loc="lower right", fontsize=8)
ax.grid(axis="x", alpha=.3)
fig.savefig("figures/q5_redesign_ci_plot.svg", bbox_inches="tight"); plt.close()
cut = np.array(q.bins[:-1])[:, None]; lo_ = res.lo.values[None, :]; hi_ = res.hi.values[None, :]
print("CI spans a quantile cut:", int(((lo_ < cut) & (hi_ > cut)).any(axis=0).sum()), "of", len(res))
res.to_csv("figures/district_results.csv", index=False)
import shutil
from google.colab import files
shutil.make_archive("figures_A4", "zip", "figures")
files.download("figures_A4.zip")
