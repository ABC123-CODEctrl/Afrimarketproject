# Africa Market — Analyse Stratégique des Ventes

Analyse de données e-commerce et dashboard interactif pour **Africa Market**, réalisée en Python.
Le projet couvre l'audit et le nettoyage d'un jeu de données brut de 10 100 commandes, le feature
engineering métier (chiffre d'affaires, marge, profit, indicateurs de retour/annulation), et la
restitution des résultats via un notebook, un dashboard Streamlit et des livrables (rapport exécutif,
présentation).

**Période analysée :** juillet – décembre 2025 (6 mois)
**Périmètre :** 10 000 commandes après nettoyage (100 doublons supprimés d'un total brut de 10 100)

## Résultats clés

| Indicateur | Valeur |
|---|---|
| Chiffre d'affaires total | 2 084 293 |
| Profit net estimé | 673 852 |
| Panier moyen (commandes livrées) | 231.82 |
| Taux d'annulation | 1.93% |
| Taux de retour | 8.16% |

Le rapport exécutif complet ([reports/Resume_Executif_AfriMarket.md](reports/Resume_Executif_AfriMarket.md))
détaille les constats par catégorie, ville, canal marketing et segment client, ainsi que cinq
recommandations stratégiques (arbitrage marketing, audit opérationnel à Douala, programme de
fidélisation VIP, etc.).

## Structure du projet

```
.
├── assets/                      Logo et charte graphique (couleurs, style Matplotlib)
│   ├── branding.py
│   └── logo.png
├── data/
│   ├── raw/                      Dataset brut (non nettoyé)
│   └── clean/                    Dataset nettoyé + colonnes métier (df_clean.csv)
├── notebooks/
│   ├── 01_Analyse_AfriMarket.ipynb  Notebook principal : audit, nettoyage, analyse, visualisations
│   ├── clean_utils.py             Fonctions de nettoyage et de feature engineering
│   └── build_notebook.py          Script de génération du notebook
├── dashboard/
│   └── app.py                    Dashboard interactif Streamlit
├── reports/
│   ├── Resume_Executif_AfriMarket.md/.docx   Résumé exécutif
│   ├── AfriMarket_Rapport_Executif.pdf       Rapport exécutif (PDF)
│   ├── AfriMarket_Presentation_Direction.pptx Présentation pour la direction
│   ├── figures/                   Graphiques exportés (PNG)
│   ├── generate_figures.py        Génère les figures à partir du dataset nettoyé
│   ├── build_docx.py              Génère le résumé exécutif au format Word
│   └── build_pdf.py               Génère le rapport exécutif au format PDF
├── .streamlit/config.toml         Configuration du thème Streamlit
└── requirements.txt
```

## Jeu de données

- **Brut** : `data/raw/afrimarket_dataset_senior.csv` — 10 100 commandes, colonnes brutes
  (id_commande, date_commande, id_client, ville, categorie, nom_produit, prix_unitaire, quantite,
  remise, cout_livraison, methode_paiement, canal_marketing, cout_marketing, statut_commande).
- **Nettoyé** : `data/clean/df_clean.csv` — après nettoyage et ajout des colonnes calculées
  (chiffre_affaires, marge_brute, profit_net, indicateur_retour, indicateur_annulation,
  nombre_commandes_par_client, valeur_vie_client, etc.).

### Règles de nettoyage appliquées

- Doublons stricts supprimés (100 lignes).
- Villes mal orthographiées corrigées (`Kinshassa` → `Kinshasa`).
- Catégories uniformisées (`electronique` → `Électronique`).
- Statuts de commande uniformisés en casse (`livrée` → `Livrée`, etc.).
- Prix unitaires et remises négatifs corrigés (erreurs de saisie) ; remises bornées entre 0 et 1.
- Commandes à quantité nulle isolées via un indicateur dédié plutôt que supprimées.

### Hypothèses de modélisation

Le coût d'achat des produits n'étant pas fourni dans le dataset, la marge brute est **estimée**
sur une hypothèse de 55% de coût d'achat par rapport au prix unitaire (soit ~45% de marge brute
cible). Le chiffre d'affaires ne comptabilise que les commandes **Livrées** ; les commandes
annulées/retournées ne génèrent pas de profit mais conservent leur coût marketing engagé (perte
sèche). Voir le détail dans [notebooks/clean_utils.py](notebooks/clean_utils.py).

## Installation

Prérequis : Python 3.11+.

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

Dépendances principales : `streamlit`, `pandas`, `numpy`, `plotly`.

## Utilisation

### Lancer le dashboard interactif

```bash
streamlit run dashboard/app.py
```

Le dashboard propose des filtres (ville, catégorie, canal marketing, période) et quatre onglets :
**Catégories**, **Géographie**, **Marketing**, **Clients**, avec KPIs globaux et visualisations
Plotly.

### Explorer le notebook d'analyse

Ouvrir [notebooks/01_Analyse_AfriMarket.ipynb](notebooks/01_Analyse_AfriMarket.ipynb) dans Jupyter
ou VS Code pour suivre la démarche complète : audit des données brutes, nettoyage, feature
engineering, analyses par catégorie/ville/canal/client, et visualisations.

### Régénérer les figures et rapports

```bash
python reports/generate_figures.py   # régénère les graphiques dans reports/figures/
python reports/build_docx.py         # régénère le résumé exécutif Word
python reports/build_pdf.py          # régénère le rapport exécutif PDF
python reports/build_pptx.py         # régénère la présentation PowerPoint
```

## Charte graphique

Les couleurs et le style des visualisations (notebook, dashboard, rapports) sont centralisés dans
[assets/branding.py](assets/branding.py), déduits du logo Africa Market (orange, rouge corail,
jaune soleil, vert feuilles).

## Livrables

- [Résumé exécutif](reports/Resume_Executif_AfriMarket.md) — synthèse des constats et recommandations.
- [Rapport exécutif PDF](reports/AfriMarket_Rapport_Executif.pdf)
- [Présentation direction (PPTX)](reports/AfriMarket_Presentation_Direction.pptx)
