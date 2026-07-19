"""
Dashboard interactif Africa Market — Streamlit
Lancer avec : streamlit run dashboard/app.py
"""
import sys
from pathlib import Path

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.io as pio

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "assets"))
from branding import ORANGE, RED, YELLOW, GREEN, DARK, CATEGORICAL

LOGO_PATH = ROOT / "assets" / "logo.png"

st.set_page_config(page_title="Africa Market — Dashboard Stratégique", layout="wide",
                    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "🛒")

# Palette Plotly harmonisée avec la charte graphique Africa Market
pio.templates["afrimarket"] = pio.templates["plotly_white"]
pio.templates["afrimarket"].layout.colorway = CATEGORICAL
pio.templates.default = "afrimarket"

DATA_PATH = "data/clean/df_clean.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH, encoding="utf-8")
    df["date_commande"] = pd.to_datetime(df["date_commande"])
    return df


df = load_data()

# ---------------------------------------------------------------------------
# Sidebar — filtres
# ---------------------------------------------------------------------------
st.sidebar.title("Filtres")

villes = sorted(df["ville"].unique())
categories = sorted(df["categorie"].unique())
canaux = sorted(df["canal_marketing"].unique())

f_villes = st.sidebar.multiselect("Ville", villes, default=villes)
f_categories = st.sidebar.multiselect("Catégorie", categories, default=categories)
f_canaux = st.sidebar.multiselect("Canal marketing", canaux, default=canaux)

min_d, max_d = df["date_commande"].min(), df["date_commande"].max()
f_dates = st.sidebar.date_input("Période", value=(min_d, max_d), min_value=min_d, max_value=max_d)

mask = (
    df["ville"].isin(f_villes)
    & df["categorie"].isin(f_categories)
    & df["canal_marketing"].isin(f_canaux)
)
if isinstance(f_dates, tuple) and len(f_dates) == 2:
    start, end = pd.Timestamp(f_dates[0]), pd.Timestamp(f_dates[1])
    mask &= df["date_commande"].between(start, end)

dff = df[mask]

st.sidebar.markdown("---")
st.sidebar.caption(f"{len(dff):,} commandes sélectionnées sur {len(df):,}")

# ---------------------------------------------------------------------------
# Header + KPIs
# ---------------------------------------------------------------------------
if LOGO_PATH.exists():
    col_logo, col_title = st.columns([1, 8])
    col_logo.image(str(LOGO_PATH))
    with col_title:
        st.title("Dashboard Stratégique")
        st.caption("Analyse de 6 mois d'activité commerciale (juillet – décembre 2025)")
else:
    st.title("Africa Market — Dashboard Stratégique")
    st.caption("Analyse de 6 mois d'activité commerciale (juillet – décembre 2025)")

ca_total = dff["chiffre_affaires"].sum()
profit_total = dff["profit_net"].sum()
panier_moyen = dff.loc[dff["statut_commande"] == "Livrée", "chiffre_affaires"].mean()
taux_annulation = (dff["statut_commande"] == "Annulée").mean() if len(dff) else 0
taux_retour = (dff["statut_commande"] == "Retournée").mean() if len(dff) else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("CA total", f"{ca_total:,.0f}")
c2.metric("Profit net estimé", f"{profit_total:,.0f}")
c3.metric("Panier moyen", f"{panier_moyen:,.2f}" if pd.notna(panier_moyen) else "—")
c4.metric("Taux d'annulation", f"{taux_annulation:.1%}")
c5.metric("Taux de retour", f"{taux_retour:.1%}")

st.markdown("---")

tab_cat, tab_geo, tab_mkt, tab_client = st.tabs(
    ["📦 Catégories", "🌍 Géographie", "📣 Marketing", "👥 Clients"]
)

# ---------------------------------------------------------------------------
# Catégories
# ---------------------------------------------------------------------------
with tab_cat:
    col1, col2 = st.columns(2)

    cat_g = (
        dff.groupby("categorie")
        .agg(
            CA=("chiffre_affaires", "sum"),
            Marge=("marge_brute", "sum"),
            Profit=("profit_net", "sum"),
            Taux_retour=("indicateur_retour", "mean"),
            Nb_commandes=("id_commande", "count"),
        )
        .sort_values("CA", ascending=False)
        .reset_index()
    )

    fig1 = px.bar(cat_g, x="CA", y="categorie", orientation="h", title="Chiffre d'affaires par catégorie")
    col1.plotly_chart(fig1, use_container_width=True)

    fig2 = px.bar(
        cat_g, x="Taux_retour", y="categorie", orientation="h",
        title="Taux de retour par catégorie", color="Taux_retour", color_continuous_scale="Reds"
    )
    col2.plotly_chart(fig2, use_container_width=True)

    evo_cat = dff.groupby(["mois", "categorie"])["chiffre_affaires"].sum().reset_index()
    fig3 = px.line(evo_cat, x="mois", y="chiffre_affaires", color="categorie", markers=True,
                    title="Évolution mensuelle du CA par catégorie")
    st.plotly_chart(fig3, use_container_width=True)

    st.dataframe(cat_g.style.format({"CA": "{:,.0f}", "Marge": "{:,.0f}", "Profit": "{:,.0f}", "Taux_retour": "{:.1%}"}),
                 use_container_width=True)

# ---------------------------------------------------------------------------
# Géographie
# ---------------------------------------------------------------------------
with tab_geo:
    ville_g = (
        dff.groupby("ville")
        .agg(
            CA=("chiffre_affaires", "sum"),
            Profit=("profit_net", "sum"),
            Taux_annulation=("indicateur_annulation", "mean"),
            Nb_commandes=("id_commande", "count"),
        )
        .sort_values("CA", ascending=False)
        .reset_index()
    )

    col1, col2 = st.columns(2)
    fig4 = px.bar(ville_g, x="CA", y="ville", orientation="h", title="Chiffre d'affaires par ville")
    col1.plotly_chart(fig4, use_container_width=True)

    fig5 = px.bar(
        ville_g, x="Taux_annulation", y="ville", orientation="h",
        title="Taux d'annulation par ville", color="Taux_annulation", color_continuous_scale="Reds"
    )
    col2.plotly_chart(fig5, use_container_width=True)

    evo_ville = dff.groupby(["mois", "ville"])["chiffre_affaires"].sum().reset_index()
    fig6 = px.line(evo_ville, x="mois", y="chiffre_affaires", color="ville", markers=True,
                    title="Évolution mensuelle du CA par ville")
    st.plotly_chart(fig6, use_container_width=True)

    if "Douala" in ville_g["ville"].values:
        taux_douala = ville_g.loc[ville_g["ville"] == "Douala", "Taux_annulation"].iloc[0]
        if taux_douala > 0.05:
            st.warning(
                f"⚠️ Douala affiche un taux d'annulation de {taux_douala:.1%}, nettement supérieur "
                "aux autres villes — probable problème opérationnel local à investiguer en priorité."
            )

    st.dataframe(ville_g.style.format({"CA": "{:,.0f}", "Profit": "{:,.0f}", "Taux_annulation": "{:.1%}"}),
                 use_container_width=True)

# ---------------------------------------------------------------------------
# Marketing
# ---------------------------------------------------------------------------
with tab_mkt:
    mkt = dff.groupby("canal_marketing").agg(
        CA=("chiffre_affaires", "sum"),
        Cout_marketing=("cout_marketing", "sum"),
        Nb_commandes=("id_commande", "count"),
    )
    mkt["ROI"] = (mkt["CA"] - mkt["Cout_marketing"]) / mkt["Cout_marketing"]

    retention = dff.groupby(["canal_marketing", "id_client"]).size().reset_index(name="n")
    retention["recurrent"] = retention["n"] > 1
    mkt["Taux_retention"] = retention.groupby("canal_marketing")["recurrent"].mean()
    mkt = mkt.sort_values("ROI", ascending=False).reset_index()

    col1, col2 = st.columns(2)
    fig7 = px.bar(mkt, x="ROI", y="canal_marketing", orientation="h", title="ROI par canal marketing",
                  color="ROI", color_continuous_scale="Purples")
    col1.plotly_chart(fig7, use_container_width=True)

    fig8 = px.bar(mkt, x="CA", y="canal_marketing", orientation="h", title="CA par canal marketing")
    col2.plotly_chart(fig8, use_container_width=True)

    st.dataframe(
        mkt.style.format({"CA": "{:,.0f}", "Cout_marketing": "{:,.0f}", "ROI": "{:.1f}", "Taux_retention": "{:.1%}"}),
        use_container_width=True,
    )

# ---------------------------------------------------------------------------
# Clients
# ---------------------------------------------------------------------------
with tab_client:
    nb_clients = dff["id_client"].nunique()
    cmd_par_client = dff.groupby("id_client").size()
    pct_recurrents = (cmd_par_client > 1).mean() if nb_clients else 0

    ca_client = dff.groupby("id_client")["chiffre_affaires"].sum().sort_values(ascending=False)
    cum_pct = ca_client.cumsum() / ca_client.sum() if ca_client.sum() else ca_client.cumsum()
    n_clients_80pct = (cum_pct <= 0.8).sum() + 1 if len(ca_client) else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Nombre de clients", f"{nb_clients:,}")
    c2.metric("% clients récurrents", f"{pct_recurrents:.1%}")
    c3.metric("Clients générant 80% du CA", f"{n_clients_80pct} ({n_clients_80pct/nb_clients:.1%})" if nb_clients else "—")

    if len(ca_client):
        pareto_df = pd.DataFrame({
            "pct_clients": np.arange(1, len(cum_pct) + 1) / len(cum_pct) * 100,
            "pct_ca_cumule": cum_pct.values * 100,
        })
        fig9 = px.line(pareto_df, x="pct_clients", y="pct_ca_cumule", title="Courbe de Pareto — concentration du CA")
        fig9.add_hline(y=80, line_dash="dash", line_color="red")
        st.plotly_chart(fig9, use_container_width=True)

    st.subheader("Top 10 clients par CA")
    st.dataframe(ca_client.head(10).to_frame("CA").style.format({"CA": "{:,.0f}"}), use_container_width=True)

    if len(ca_client):
        seg = dff.groupby("id_client").agg(nb_commandes=("id_commande", "count"), ca=("chiffre_affaires", "sum"))
        q90 = ca_client.quantile(0.9)

        def segment(row):
            if row["ca"] > q90:
                return "VIP"
            elif row["nb_commandes"] > 1:
                return "Fidèle"
            return "Occasionnel"

        seg["segment"] = seg.apply(segment, axis=1)
        resume_seg = seg.groupby("segment").agg(nb_clients=("ca", "count"), ca_total=("ca", "sum")).reset_index()
        fig10 = px.pie(resume_seg, names="segment", values="ca_total", title="Répartition du CA par segment client")
        st.plotly_chart(fig10, use_container_width=True)

st.markdown("---")
st.caption("Dashboard généré dans le cadre du projet d'analyse de données Africa Market.")
