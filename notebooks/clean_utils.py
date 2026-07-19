"""
Fonctions de nettoyage et de feature engineering pour le projet AfriMarket.
Ce module est importé par le notebook principal afin de garder les cellules
du notebook lisibles et concentrées sur l'analyse plutôt que sur la mécanique
de nettoyage.
"""

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Référentiels de correction (déduits de l'audit des données)
# ---------------------------------------------------------------------------

VILLE_CORRECTIONS = {
    "Kinshassa": "Kinshasa",
}

CATEGORIE_CORRECTIONS = {
    "electronique": "Électronique",
}

STATUT_CORRECTIONS = {
    "livrée": "Livrée",
    "annulée": "Annulée",
    "retournée": "Retournée",
}


def load_raw(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8")
    df["date_commande"] = pd.to_datetime(df["date_commande"], format="%Y-%m-%d", errors="coerce")
    return df


def clean_data(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Applique toutes les règles de nettoyage et retourne df_clean.

    Règles appliquées (issues de l'audit) :
      - villes mal orthographiées corrigées (Kinshassa -> Kinshasa)
      - catégories uniformisées (electronique -> Électronique)
      - statuts de commande uniformisés en casse (retournée -> Retournée, etc.)
      - prix unitaires négatifs -> valeur absolue (erreur de saisie de signe)
      - remises négatives -> valeur absolue ; remises > 1 ramenées à leur borne (0-1)
      - quantités nulles -> commande sans impact réel sur le CA, exclues de l'analyse
        de vente mais conservées pour l'analyse des annulations
      - doublons stricts (toutes colonnes identiques) supprimés
    """
    df = df_raw.copy()

    # --- doublons stricts ---
    df = df.drop_duplicates()

    # --- villes ---
    df["ville"] = df["ville"].str.strip().replace(VILLE_CORRECTIONS)

    # --- catégories ---
    df["categorie"] = df["categorie"].str.strip().replace(CATEGORIE_CORRECTIONS)

    # --- statuts ---
    df["statut_commande"] = df["statut_commande"].str.strip()
    df["statut_commande"] = df["statut_commande"].apply(
        lambda s: STATUT_CORRECTIONS.get(s.lower(), s)
    )

    # --- prix unitaire : erreurs de signe ---
    df["prix_unitaire"] = df["prix_unitaire"].abs()

    # --- remise : doit être une proportion entre 0 et 1 ---
    df["remise"] = df["remise"].abs().clip(upper=1)

    # --- quantité : les commandes à quantité 0 ne génèrent aucun CA ---
    # On les garde en mémoire (indicateur) mais on les retire du calcul du CA
    # car elles fausseraient panier moyen / marges si conservées telles quelles.
    df["quantite_nulle"] = df["quantite"] == 0

    # --- méthode de paiement / canal marketing : normalisation des espaces ---
    df["methode_paiement"] = df["methode_paiement"].str.strip()
    df["canal_marketing"] = df["canal_marketing"].str.strip()

    # --- types ---
    df["quantite"] = df["quantite"].astype(int)

    df = df.reset_index(drop=True)
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les colonnes métier demandées dans le brief.

    Hypothèses de modélisation (documentées car le dataset ne fournit pas
    de coût d'achat réel) :
      - coût d'achat estimé = 55% du prix unitaire (marge brute cible ~45%,
        cohérence e-commerce généraliste multi-catégories)
      - profit_net = marge_brute - cout_livraison - cout_marketing
      - une commande "Retournée" ou "Annulée" ne génère pas de profit net
        (remboursement / non livraison) mais conserve son coût marketing engagé
    """
    df = df.copy()

    COUT_ACHAT_RATIO = 0.55

    df["mois"] = df["date_commande"].dt.to_period("M").astype(str)

    df["montant_brut"] = df["prix_unitaire"] * df["quantite"]
    df["montant_remise"] = df["montant_brut"] * df["remise"]

    # Chiffre d'affaires : uniquement les commandes livrées, hors annulées/retournées
    est_livree = df["statut_commande"] == "Livrée"
    df["chiffre_affaires"] = np.where(
        est_livree, df["montant_brut"] - df["montant_remise"], 0.0
    )

    df["cout_achat_estime"] = np.where(
        est_livree, df["montant_brut"] * COUT_ACHAT_RATIO, 0.0
    )
    df["marge_brute"] = df["chiffre_affaires"] - df["cout_achat_estime"]
    df["profit_net"] = df["marge_brute"] - df["cout_livraison"] - df["cout_marketing"]
    # Pour les commandes non livrées, le coût marketing est déjà engagé -> perte sèche
    df.loc[~est_livree, "profit_net"] = -df.loc[~est_livree, "cout_marketing"]

    df["indicateur_retour"] = (df["statut_commande"] == "Retournée").astype(int)
    df["indicateur_annulation"] = (df["statut_commande"] == "Annulée").astype(int)

    # --- agrégats client ---
    commandes_par_client = df.groupby("id_client")["id_commande"].transform("count")
    df["nombre_commandes_par_client"] = commandes_par_client

    ca_par_client = df.groupby("id_client")["chiffre_affaires"].transform("sum")
    df["valeur_vie_client"] = ca_par_client

    return df
