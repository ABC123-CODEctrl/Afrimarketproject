"""
Génère le notebook 01_Analyse_AfriMarket.ipynb à partir de cellules définies ici.
Ce script sert uniquement d'outil de construction : il n'est pas destiné à être
présenté comme un livrable. Le livrable est le fichier .ipynb produit.
"""
import json
from pathlib import Path

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}

def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": text.splitlines(keepends=True)}

cells = []

# ---------------------------------------------------------------------------
cells.append(md("""# Analyse Stratégique des Données — Africa Market

**Rôle :** Data Analyst
**Objectif :** produire une analyse permettant à la direction d'Africa Market de prendre des décisions business sur la base de 6 mois d'activité commerciale (juillet–décembre 2025).

**Plan du notebook :**
1. Audit & compréhension des données
2. Data cleaning
3. Feature engineering
4. Analyses (performance globale, catégories, géographie, marketing, clients)
5. Synthèse et recommandations
"""))

cells.append(code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

sns.set_theme(style="whitegrid")
pd.set_option("display.max_columns", 30)
pd.set_option("display.width", 140)

RAW_PATH = "../data/raw/afrimarket_dataset_senior.csv"
CLEAN_PATH = "../data/clean/df_clean.csv\""""))

# ---------------------------------------------------------------------------
cells.append(md("""## 1. Audit & compréhension des données

On charge le fichier brut tel quel (sans aucune correction) afin de documenter précisément
les problèmes de qualité avant toute intervention."""))

cells.append(code("""df_raw = pd.read_csv(RAW_PATH, encoding="utf-8")
print("Dimensions:", df_raw.shape)
df_raw.head()"""))

cells.append(code("""df_raw.info()"""))

cells.append(md("""### 1.1 Valeurs manquantes"""))
cells.append(code("""df_raw.isna().sum().to_frame("valeurs_manquantes")"""))

cells.append(md("""**Constat :** aucune valeur manquante (NaN) au sens strict. Les problèmes de qualité sont
ailleurs : incohérences de libellés, valeurs numériques aberrantes et doublons."""))

cells.append(md("""### 1.2 Doublons"""))
cells.append(code("""n_dupes = df_raw.duplicated().sum()
print(f"Lignes strictement dupliquées : {n_dupes} ({n_dupes/len(df_raw):.1%} du dataset)")"""))

cells.append(md("""### 1.3 Incohérences de libellés (villes, catégories, statuts)"""))
cells.append(code("""print("Villes :", sorted(df_raw['ville'].unique()))
print()
print("Catégories :", sorted(df_raw['categorie'].unique()))
print()
print("Statuts :", sorted(df_raw['statut_commande'].unique()))"""))

cells.append(md("""**Constats :**
- `Kinshassa` est une orthographe erronée de `Kinshasa` (605 lignes concernées).
- `electronique` (minuscule, sans accent) est la même catégorie que `Électronique` (606 lignes concernées).
- Les statuts de commande ne sont pas uniformisés en casse (`retournée` vs `Livrée`/`Annulée`)."""))

cells.append(md("""### 1.4 Valeurs numériques aberrantes"""))
cells.append(code("""num_cols = ["prix_unitaire", "quantite", "remise", "cout_livraison", "cout_marketing"]
df_raw[num_cols].describe()"""))

cells.append(code("""print("Prix unitaires négatifs :", (df_raw['prix_unitaire'] < 0).sum())
print("Remises négatives :", (df_raw['remise'] < 0).sum())
print("Quantités nulles :", (df_raw['quantite'] == 0).sum())"""))

cells.append(md("""**Constats :**
- **632 prix unitaires négatifs** : erreur de saisie de signe (le prix ne peut pas être négatif). On corrige en valeur absolue.
- **614 remises négatives** : la remise est une proportion (0 à ~0.3 dans les données saines) ; une remise négative n'a pas de sens métier. On corrige en valeur absolue.
- **608 quantités nulles** : commandes sans article — probable erreur de saisie panier ou rupture de stock non gérée. Elles ne génèrent aucun chiffre d'affaires mais on conserve la ligne (coûts marketing/livraison déjà engagés) en la marquant via un indicateur `quantite_nulle`, plutôt que de la supprimer et perdre l'information de coût engagé à perte.

### Résumé de l'audit

| Problème | Ampleur | Traitement retenu |
|---|---|---|
| Doublons stricts | 100 lignes (200 doublons) | Suppression |
| Ville mal orthographiée (`Kinshassa`) | 605 lignes | Correction -> `Kinshasa` |
| Catégorie non uniforme (`electronique`) | 606 lignes | Correction -> `Électronique` |
| Statuts non uniformes en casse | ~1 020 lignes | Uniformisation de la casse |
| Prix unitaire négatif | 632 lignes | Valeur absolue |
| Remise négative | 614 lignes | Valeur absolue |
| Quantité nulle | 608 lignes | Conservée + indicateur, CA forcé à 0 |
"""))

# ---------------------------------------------------------------------------
cells.append(md("""## 2. Data Cleaning

Les règles ci-dessus sont implémentées dans `clean_utils.py` pour garder ce notebook lisible.
On obtient `df_clean`, le dataset propre utilisé pour toute la suite de l'analyse."""))

cells.append(code("""import sys
sys.path.insert(0, ".")
from clean_utils import load_raw, clean_data, engineer_features

df_raw = load_raw(RAW_PATH)
df_clean = clean_data(df_raw)

print("Avant nettoyage :", df_raw.shape)
print("Après nettoyage :", df_clean.shape, f"({len(df_raw) - len(df_clean)} lignes supprimées)")"""))

cells.append(code("""print("Villes :", sorted(df_clean['ville'].unique()))
print("Catégories :", sorted(df_clean['categorie'].unique()))
print("Statuts :", sorted(df_clean['statut_commande'].unique()))
print("Prix unitaire : min={:.2f}, max={:.2f}".format(df_clean['prix_unitaire'].min(), df_clean['prix_unitaire'].max()))
print("Remise : min={:.2f}, max={:.2f}".format(df_clean['remise'].min(), df_clean['remise'].max()))"""))

# ---------------------------------------------------------------------------
cells.append(md("""## 3. Feature Engineering

**Hypothèse de modélisation documentée :** le dataset ne fournit pas de coût d'achat réel.
On estime le coût d'achat à **55% du prix de vente** (soit une marge brute cible ~45%, cohérente
avec un e-commerce généraliste multi-catégories). Cette hypothèse est appliquée uniformément
à toutes les catégories ; elle doit être affinée avec de vraies données de coûts si disponibles.

Variables créées :
- `chiffre_affaires`, `marge_brute`, `profit_net` (commandes livrées uniquement pour le CA)
- `mois` (période mensuelle)
- `indicateur_retour`, `indicateur_annulation`
- `nombre_commandes_par_client`, `valeur_vie_client` (CLV simplifiée = somme du CA généré par le client)
"""))

cells.append(code("""df = engineer_features(df_clean)
df.to_csv(CLEAN_PATH, index=False)
df[['chiffre_affaires','marge_brute','profit_net','mois','indicateur_retour',
    'nombre_commandes_par_client','valeur_vie_client']].head()"""))

# ---------------------------------------------------------------------------
cells.append(md("""## 4. Analyses

### 4.1 Performance globale"""))

cells.append(code("""ca_total = df['chiffre_affaires'].sum()
profit_total = df['profit_net'].sum()
panier_moyen = df.loc[df['statut_commande']=='Livrée', 'chiffre_affaires'].mean()
taux_annulation = (df['statut_commande']=='Annulée').mean()
taux_retour = (df['statut_commande']=='Retournée').mean()

kpi = pd.Series({
    "CA total (FCFA équiv.)": f"{ca_total:,.0f}",
    "Profit net estimé": f"{profit_total:,.0f}",
    "Panier moyen (commandes livrées)": f"{panier_moyen:,.2f}",
    "Taux d'annulation": f"{taux_annulation:.2%}",
    "Taux de retour": f"{taux_retour:.2%}",
})
kpi.to_frame("Valeur")"""))

cells.append(md("""### 4.2 Analyse par catégorie"""))

cells.append(code("""cat_g = df.groupby('categorie').agg(
    CA=('chiffre_affaires','sum'),
    Marge=('marge_brute','sum'),
    Profit=('profit_net','sum'),
    Taux_retour=('indicateur_retour','mean'),
    Taux_annulation=('indicateur_annulation','mean'),
    Nb_commandes=('id_commande','count'),
).sort_values('CA', ascending=False)
cat_g['Marge_pct'] = cat_g['Marge'] / cat_g['CA']
cat_g"""))

cells.append(code("""fig, axes = plt.subplots(1, 2, figsize=(14,5))
cat_g['CA'].sort_values().plot.barh(ax=axes[0], color=sns.color_palette("Blues_r", len(cat_g)))
axes[0].set_title("Chiffre d'affaires par catégorie")
axes[0].set_xlabel("CA")

cat_g['Taux_retour'].sort_values().plot.barh(ax=axes[1], color=sns.color_palette("Reds_r", len(cat_g)))
axes[1].set_title("Taux de retour par catégorie")
axes[1].set_xlabel("Taux de retour")
plt.tight_layout()
plt.show()"""))

cells.append(code("""evo_cat = df.groupby(['mois','categorie'])['chiffre_affaires'].sum().unstack()
evo_cat.plot(figsize=(10,5), marker='o')
plt.title("Évolution mensuelle du CA par catégorie")
plt.ylabel("CA")
plt.xlabel("Mois")
plt.tight_layout()
plt.show()"""))

cells.append(md("""**Question stratégique — quelle catégorie prioriser ?**

`Électronique` génère à elle seule ~71% du CA total et porte la meilleure marge (~39%), mais
affiche aussi le taux de retour le plus élevé (13.9% contre 2.9%–7.5% pour les autres catégories) —
c'est la catégorie à **prioriser en investissement** (marketing, stock) tout en **optimisant la
qualité produit / fiche produit** pour faire baisser son taux de retour. `Beauté` a la marge la plus
faible en valeur absolue et un CA marginal : catégorie à réévaluer (mix produit, pricing)."""))

cells.append(md("""### 4.3 Analyse géographique"""))

cells.append(code("""ville_g = df.groupby('ville').agg(
    CA=('chiffre_affaires','sum'),
    Profit=('profit_net','sum'),
    Taux_annulation=('indicateur_annulation','mean'),
    Nb_commandes=('id_commande','count'),
).sort_values('CA', ascending=False)
ville_g"""))

cells.append(code("""evo_ville = df.groupby(['mois','ville'])['chiffre_affaires'].sum().unstack()
croissance = (evo_ville.iloc[-1] - evo_ville.iloc[0]) / evo_ville.iloc[0]
croissance.sort_values(ascending=False).to_frame("Croissance CA (juil. -> déc.)")"""))

cells.append(code("""fig, ax = plt.subplots(figsize=(9,5))
ville_g['CA'].sort_values().plot.barh(ax=ax, color=sns.color_palette("Greens_r", len(ville_g)))
ax.set_title("Chiffre d'affaires par ville")
plt.tight_layout()
plt.show()"""))

cells.append(code("""plt.figure(figsize=(9,4))
sns.heatmap(df.groupby(['ville','statut_commande']).size().unstack(fill_value=0),
            annot=True, fmt='d', cmap='Reds')
plt.title("Nombre de commandes par statut et par ville")
plt.tight_layout()
plt.show()"""))

cells.append(md("""**Constat notable :** `Douala` concentre **184 annulations sur 1 432 commandes (12.8%)**, alors
que le taux d'annulation est proche de 0% dans toutes les autres villes (hors Kinshasa, 0.3%). Ce
n'est pas une simple variance statistique : cela pointe vers un problème opérationnel localisé
(logistique, paiement à la livraison, ou fournisseur local) qui mérite une investigation terrain
prioritaire.

**Question stratégique — où investir ?**

`Kinshasa` (CA le plus élevé, 627k) et `Abidjan` (414k) restent les moteurs de croissance avec une
croissance positive et un taux d'annulation nul ou quasi nul : cibles naturelles d'investissement
marketing additionnel. `Douala` a la deuxième plus forte croissance (+79.6%) mais son taux
d'annulation doit être corrigé **avant** d'y investir davantage, sous peine d'amplifier un problème
opérationnel. `Libreville` décroît (-36.4%) : à surveiller."""))

cells.append(md("""### 4.4 Analyse marketing"""))

cells.append(code("""mkt = df.groupby('canal_marketing').agg(
    CA=('chiffre_affaires','sum'),
    Cout_marketing=('cout_marketing','sum'),
    Nb_commandes=('id_commande','count'),
).sort_values('CA', ascending=False)
mkt['ROI'] = (mkt['CA'] - mkt['Cout_marketing']) / mkt['Cout_marketing']

retention = df.groupby(['canal_marketing','id_client']).size().reset_index(name='n')
retention['recurrent'] = retention['n'] > 1
mkt['Taux_retention'] = retention.groupby('canal_marketing')['recurrent'].mean()
mkt.sort_values('ROI', ascending=False)"""))

cells.append(code("""fig, axes = plt.subplots(1, 2, figsize=(14,5))
mkt['ROI'].sort_values().plot.barh(ax=axes[0], color=sns.color_palette("Purples_r", len(mkt)))
axes[0].set_title("ROI par canal marketing")
mkt['CA'].sort_values().plot.barh(ax=axes[1], color=sns.color_palette("Oranges_r", len(mkt)))
axes[1].set_title("CA par canal marketing")
plt.tight_layout()
plt.show()"""))

cells.append(md("""**Question stratégique — quel canal mérite plus (ou moins) de budget ?**

`Email` affiche un ROI hors norme (~179) pour un coût total très faible (2 511 sur la période) :
il est **structurellement sous-investi** au regard de son efficacité. `Instagram Ads` génère le plus
gros volume de CA mais avec le ROI le plus faible (18.7) des canaux "payants classiques" — à
optimiser (ciblage, créas) plutôt qu'à simplement augmenter en budget brut. `Influenceur` a le ROI
le plus bas (15.6) et le taux de rétention le plus faible (43.1%) : c'est le candidat naturel à une
**réduction de budget** au profit d'Email et Google Ads."""))

cells.append(md("""### 4.5 Analyse clients"""))

cells.append(code("""nb_clients = df['id_client'].nunique()
cmd_par_client = df.groupby('id_client').size()
pct_recurrents = (cmd_par_client > 1).mean()

ca_client = df.groupby('id_client')['chiffre_affaires'].sum().sort_values(ascending=False)
cum_pct = ca_client.cumsum() / ca_client.sum()
n_clients_80pct = (cum_pct <= 0.8).sum() + 1

print(f"Nombre total de clients : {nb_clients}")
print(f"% clients récurrents (>1 commande) : {pct_recurrents:.1%}")
print(f"Nb de clients générant 80% du CA : {n_clients_80pct} ({n_clients_80pct/nb_clients:.1%} de la base)")"""))

cells.append(code("""plt.figure(figsize=(8,5))
plt.plot(np.arange(1, len(cum_pct)+1) / len(cum_pct) * 100, cum_pct.values * 100)
plt.axhline(80, color='red', linestyle='--', label='80% du CA')
plt.axvline(n_clients_80pct/nb_clients*100, color='red', linestyle='--')
plt.xlabel("% des clients (triés par CA décroissant)")
plt.ylabel("% du CA cumulé")
plt.title("Courbe de Pareto — concentration du CA sur la base clients")
plt.legend()
plt.tight_layout()
plt.show()"""))

cells.append(code("""print("Top 10 clients par CA généré :")
ca_client.head(10).to_frame("CA")"""))

cells.append(code("""seg = df.groupby('id_client').agg(nb_commandes=('id_commande','count'), ca=('chiffre_affaires','sum'))
q90 = ca_client.quantile(0.9)

def segment(row):
    if row['ca'] > q90:
        return 'VIP'
    elif row['nb_commandes'] > 1:
        return 'Fidèle'
    else:
        return 'Occasionnel'

seg['segment'] = seg.apply(segment, axis=1)
resume_seg = seg.groupby('segment').agg(nb_clients=('ca','count'), ca_total=('ca','sum'))
resume_seg['ca_moyen'] = resume_seg['ca_total'] / resume_seg['nb_clients']
resume_seg.sort_values('ca_total', ascending=False)"""))

cells.append(md("""**Question stratégique — comment améliorer la rétention ?**

Avec 75.5% de clients récurrents, la base est globalement fidèle, mais la concentration de la
valeur reste forte : **30% des clients portent 80% du CA**, et le segment VIP (top 10% par CA,
178 clients) génère à lui seul ~42% du chiffre d'affaires total. La priorité rétention doit donc
porter sur (1) la sécurisation du segment VIP (programme de fidélité dédié, service prioritaire)
et (2) la conversion du segment "Occasionnel" (434 clients, une seule commande) vers la récurrence,
via une relance ciblée (email, canal au meilleur ROI)."""))

# ---------------------------------------------------------------------------
cells.append(md("""## 5. Synthèse et recommandations

Voir le résumé exécutif (`reports/Resume_Executif_AfriMarket.md` / `.docx`) pour la version
destinée à la direction. Synthèse des 5 recommandations :

1. **Prioriser Électronique** en investissement (CA, marge) tout en lançant un plan de réduction
   du taux de retour (fiches produit, photos, guide de tailles/spécifications).
2. **Corriger l'anomalie opérationnelle de Douala** (12.8% d'annulations) avant d'y augmenter les
   budgets marketing malgré sa forte croissance.
3. **Réallouer le budget marketing** : augmenter Email (ROI ~179, sous-investi), maintenir Google
   Ads, réduire/optimiser Influenceur (ROI le plus faible, rétention la plus faible).
4. **Mettre en place un programme de fidélisation VIP** pour sécuriser les ~42% de CA portés par
   les 10% de meilleurs clients, et une campagne de relance pour les clients occasionnels.
5. **Revoir le mix catégoriel de Beauté** (CA et marge en valeur absolue les plus faibles) —
   arbitrer entre repositionnement (pricing, catalogue) ou réduction d'exposition marketing.

### Conclusion business

Africa Market dispose d'un moteur de croissance clair (Électronique, Kinshasa/Abidjan, base client
majoritairement fidèle) mais laisse de la valeur sur la table sur trois fronts actionnables
immédiatement : un canal marketing sous-exploité (Email), une anomalie opérationnelle localisée
(Douala) et une concentration de valeur client non sécurisée (VIP). Les actions proposées ne
demandent pas de refonte stratégique mais des arbitrages de budget et un audit opérationnel ciblé —
exécutables sur le trimestre à venir.
"""))

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3 (venv)", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.14"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

out_path = Path(__file__).parent / "01_Analyse_AfriMarket.ipynb"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

print("Notebook écrit:", out_path)
