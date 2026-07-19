"""
Charte graphique Africa Market — constantes de couleurs et helpers matplotlib.
Palette déduite du logo (dégradé orange -> rouge, soleil jaune/orange, panier
orange, feuilles vertes).
"""

ORANGE = "#F4901E"      # orange principal (panier, "Africa") — extrait du logo
RED = "#E63950"         # rouge corail (fin du dégradé, "Market") — extrait du logo
YELLOW = "#FFC93C"      # jaune soleil — extrait du logo
GREEN = "#3F7D33"       # vert feuilles — extrait du logo
DARK = "#2B2118"        # texte foncé / quasi-noir chaud
GREY = "#6B6B6B"
LIGHT_GREY = "#F4F1EC"  # fond doux, chaleureux
WHITE = "#FFFFFF"

# Palette catégorielle (4 catégories du dataset -> 4 couleurs de marque)
CATEGORICAL = [ORANGE, RED, YELLOW, GREEN]

# Rampe séquentielle (classements, intensité) du clair au foncé
SEQUENTIAL_ORANGE = ["#FDE4C8", "#FBC98F", "#F7A94E", "#F2801D", "#C55E0F"]
SEQUENTIAL_RED = ["#FBD8D2", "#F3A99C", "#EC7A66", "#E7402A", "#B32A18"]

FONT_FAMILY = "Segoe UI"


def apply_style():
    import matplotlib.pyplot as plt
    import seaborn as sns

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [FONT_FAMILY, "DejaVu Sans", "Arial"],
        "axes.edgecolor": GREY,
        "axes.labelcolor": DARK,
        "text.color": DARK,
        "xtick.color": DARK,
        "ytick.color": DARK,
        "axes.titleweight": "bold",
        "axes.titlecolor": DARK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": WHITE,
        "axes.facecolor": WHITE,
        "savefig.facecolor": WHITE,
        "axes.grid": True,
        "grid.color": "#E5E1D8",
        "grid.linewidth": 0.6,
        "font.size": 11,
    })
    sns.set_palette(CATEGORICAL)
