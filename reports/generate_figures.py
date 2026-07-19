"""
Génère les figures brandées (PNG) utilisées dans le PDF et le PowerPoint,
à partir de data/clean/df_clean.csv. À exécuter depuis la racine du projet.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "assets"))
from branding import (
    ORANGE, RED, YELLOW, GREEN, DARK, GREY, LIGHT_GREY,
    CATEGORICAL, SEQUENTIAL_ORANGE, SEQUENTIAL_RED, apply_style,
)

apply_style()

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "reports" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(ROOT / "data" / "clean" / "df_clean.csv", encoding="utf-8")
df["date_commande"] = pd.to_datetime(df["date_commande"])

DPI = 200

# Mapping fixe catégorie -> couleur, pour rester cohérent d'un graphique à l'autre
CATEGORY_COLORS = {
    "Électronique": ORANGE,
    "Mode": RED,
    "Maison": YELLOW,
    "Beauté": GREEN,
}


def savefig(name):
    plt.tight_layout()
    plt.savefig(FIG_DIR / name, dpi=DPI, bbox_inches="tight", transparent=False)
    plt.close()


def plain_number_axis(ax, axis="x"):
    formatter = plt.FuncFormatter(lambda v, pos: f"{v:,.0f}")
    (ax.xaxis if axis == "x" else ax.yaxis).set_major_formatter(formatter)


# ---------------------------------------------------------------------------
# 1. CA par catégorie
# ---------------------------------------------------------------------------
cat_g = df.groupby("categorie").agg(
    CA=("chiffre_affaires", "sum"),
    Marge=("marge_brute", "sum"),
    Taux_retour=("indicateur_retour", "mean"),
).sort_values("CA", ascending=True)

fig, ax = plt.subplots(figsize=(7, 3.6))
bars = ax.barh(cat_g.index, cat_g["CA"], color=[CATEGORY_COLORS[c] for c in cat_g.index])
ax.set_title("Chiffre d'affaires par catégorie")
ax.set_xlabel("CA")
plain_number_axis(ax, "x")
for b, v in zip(bars, cat_g["CA"]):
    ax.text(v, b.get_y() + b.get_height() / 2, f" {v:,.0f}", va="center", fontsize=9, color=DARK)
savefig("cat_ca.png")

# ---------------------------------------------------------------------------
# 2. Taux de retour par catégorie
# ---------------------------------------------------------------------------
cat_ret = cat_g.sort_values("Taux_retour", ascending=True)
fig, ax = plt.subplots(figsize=(7, 3.6))
colors = [RED if v == cat_ret["Taux_retour"].max() else "#F0B39E" for v in cat_ret["Taux_retour"]]
bars = ax.barh(cat_ret.index, cat_ret["Taux_retour"] * 100, color=colors)
ax.set_title("Taux de retour par catégorie (%)")
ax.set_xlabel("%")
for b, v in zip(bars, cat_ret["Taux_retour"]):
    ax.text(v * 100, b.get_y() + b.get_height() / 2, f" {v:.1%}", va="center", fontsize=9, color=DARK)
savefig("cat_retour.png")

# ---------------------------------------------------------------------------
# 3. Évolution mensuelle CA par catégorie
# ---------------------------------------------------------------------------
evo_cat = df.groupby(["mois", "categorie"])["chiffre_affaires"].sum().unstack()
fig, ax = plt.subplots(figsize=(9, 4))
for col in evo_cat.columns:
    ax.plot(evo_cat.index, evo_cat[col], marker="o", label=col, color=CATEGORY_COLORS[col], linewidth=2.2)
ax.set_title("Évolution mensuelle du CA par catégorie")
ax.set_ylabel("CA")
plain_number_axis(ax, "y")
ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.18))
savefig("cat_evolution.png")

# ---------------------------------------------------------------------------
# 4. CA par ville
# ---------------------------------------------------------------------------
ville_g = df.groupby("ville").agg(
    CA=("chiffre_affaires", "sum"),
    Taux_annulation=("indicateur_annulation", "mean"),
).sort_values("CA", ascending=True)

fig, ax = plt.subplots(figsize=(7, 4.2))
bars = ax.barh(ville_g.index, ville_g["CA"], color=SEQUENTIAL_ORANGE[3])
ax.set_title("Chiffre d'affaires par ville")
ax.set_xlabel("CA")
plain_number_axis(ax, "x")
for b, v in zip(bars, ville_g["CA"]):
    ax.text(v, b.get_y() + b.get_height() / 2, f" {v:,.0f}", va="center", fontsize=9, color=DARK)
savefig("ville_ca.png")

# ---------------------------------------------------------------------------
# 5. Taux d'annulation par ville (met Douala en évidence)
# ---------------------------------------------------------------------------
ville_ann = ville_g.sort_values("Taux_annulation", ascending=True)
colors = [RED if idx == "Douala" else "#E9C9BC" for idx in ville_ann.index]
fig, ax = plt.subplots(figsize=(7, 4.2))
bars = ax.barh(ville_ann.index, ville_ann["Taux_annulation"] * 100, color=colors)
ax.set_title("Taux d'annulation par ville (%)")
ax.set_xlabel("%")
for b, v in zip(bars, ville_ann["Taux_annulation"]):
    ax.text(v * 100, b.get_y() + b.get_height() / 2, f" {v:.1%}", va="center", fontsize=9, color=DARK)
savefig("ville_annulation.png")

# ---------------------------------------------------------------------------
# 6. ROI par canal marketing
# ---------------------------------------------------------------------------
mkt = df.groupby("canal_marketing").agg(
    CA=("chiffre_affaires", "sum"),
    Cout=("cout_marketing", "sum"),
).assign(ROI=lambda d: (d["CA"] - d["Cout"]) / d["Cout"]).sort_values("ROI", ascending=True)

fig, ax = plt.subplots(figsize=(7, 3.6))
colors = [GREEN if v == mkt["ROI"].max() else (RED if v == mkt["ROI"].min() else ORANGE) for v in mkt["ROI"]]
bars = ax.barh(mkt.index, mkt["ROI"], color=colors)
ax.set_title("ROI par canal marketing")
ax.set_xlabel("ROI  =  (CA - Coût) / Coût")
for b, v in zip(bars, mkt["ROI"]):
    ax.text(v, b.get_y() + b.get_height() / 2, f" {v:.1f}", va="center", fontsize=9, color=DARK)
savefig("mkt_roi.png")

# ---------------------------------------------------------------------------
# 7. Pareto clients
# ---------------------------------------------------------------------------
ca_client = df.groupby("id_client")["chiffre_affaires"].sum().sort_values(ascending=False)
cum_pct = ca_client.cumsum() / ca_client.sum()
n_clients_80pct = (cum_pct <= 0.8).sum() + 1
x = np.arange(1, len(cum_pct) + 1) / len(cum_pct) * 100

fig, ax = plt.subplots(figsize=(7, 4.2))
ax.plot(x, cum_pct.values * 100, color=ORANGE, linewidth=2.5)
ax.fill_between(x, cum_pct.values * 100, color=ORANGE, alpha=0.15)
ax.axhline(80, color=RED, linestyle="--", linewidth=1.2)
ax.axvline(n_clients_80pct / len(ca_client) * 100, color=RED, linestyle="--", linewidth=1.2)
ax.set_xlabel("% des clients (triés par CA décroissant)")
ax.set_ylabel("% du CA cumulé")
ax.set_title("Courbe de Pareto — concentration du CA")
savefig("client_pareto.png")

# ---------------------------------------------------------------------------
# 8. Répartition CA par segment client
# ---------------------------------------------------------------------------
seg = df.groupby("id_client").agg(nb_commandes=("id_commande", "count"), ca=("chiffre_affaires", "sum"))
q90 = ca_client.quantile(0.9)


def segment(row):
    if row["ca"] > q90:
        return "VIP"
    elif row["nb_commandes"] > 1:
        return "Fidèle"
    return "Occasionnel"


seg["segment"] = seg.apply(segment, axis=1)
resume_seg = seg.groupby("segment")["ca"].sum().reindex(["VIP", "Fidèle", "Occasionnel"])

fig, ax = plt.subplots(figsize=(5.5, 5.5))
wedges, texts, autotexts = ax.pie(
    resume_seg.values,
    labels=resume_seg.index,
    autopct="%1.0f%%",
    colors=[RED, ORANGE, YELLOW],
    startangle=90,
    wedgeprops={"width": 0.42, "edgecolor": "white", "linewidth": 2},
    pctdistance=0.8,
    textprops={"color": DARK, "fontsize": 11},
)
for at in autotexts:
    at.set_color("white")
    at.set_fontweight("bold")
ax.set_title("Répartition du CA par segment client")
savefig("client_segments.png")

print("Figures générées dans", FIG_DIR)
for f in sorted(FIG_DIR.glob("*.png")):
    print(" -", f.name)
