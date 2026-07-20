"""
Génère le rapport PDF pour la direction :
reports/AfriMarket_Rapport_Executif.pdf

Exécuter depuis la racine du projet : ./venv/Scripts/python.exe reports/build_pdf.py
"""
import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
    Image, NextPageTemplate, PageBreak, FrameBreak, KeepTogether, HRFlowable,
)
from reportlab.platypus.flowables import Flowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "assets"))
from branding import ORANGE, RED, YELLOW, GREEN, DARK, GREY, LIGHT_GREY, WHITE

FIG = ROOT / "reports" / "figures"
LOGO_PATH = ROOT / "assets" / "logo.png"
HAS_LOGO = LOGO_PATH.exists()

C_ORANGE = HexColor(ORANGE)
C_RED = HexColor(RED)
C_YELLOW = HexColor(YELLOW)
C_GREEN = HexColor(GREEN)
C_DARK = HexColor(DARK)
C_GREY = HexColor(GREY)
C_LIGHT = HexColor(LIGHT_GREY)
C_WHITE = HexColor(WHITE)

PAGE_W, PAGE_H = A4
MARGIN = 2.0 * cm

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
styles = getSampleStyleSheet()
styles.add(ParagraphStyle("H1Brand", fontName="Helvetica-Bold", fontSize=20, leading=24,
                           textColor=C_DARK, spaceAfter=14, spaceBefore=4))
styles.add(ParagraphStyle("H2Brand", fontName="Helvetica-Bold", fontSize=14, leading=18,
                           textColor=C_ORANGE, spaceAfter=8, spaceBefore=14))
styles.add(ParagraphStyle("BodyBrand", fontName="Helvetica", fontSize=10.3, leading=15,
                           textColor=C_DARK, spaceAfter=8, alignment=TA_LEFT))
styles.add(ParagraphStyle("BodyBold", parent=styles["BodyBrand"], fontName="Helvetica-Bold"))
styles.add(ParagraphStyle("Callout", fontName="Helvetica-Bold", fontSize=11, leading=15,
                           textColor=C_WHITE, spaceAfter=0))
styles.add(ParagraphStyle("KpiValue", fontName="Helvetica-Bold", fontSize=15.5, leading=18,
                           textColor=C_DARK, alignment=TA_CENTER))
styles.add(ParagraphStyle("KpiLabel", fontName="Helvetica", fontSize=8.6, leading=11,
                           textColor=C_GREY, alignment=TA_CENTER))
styles.add(ParagraphStyle("CoverTitle", fontName="Helvetica-Bold", fontSize=30, leading=35,
                           textColor=C_DARK))
styles.add(ParagraphStyle("CoverSubtitle", fontName="Helvetica", fontSize=13, leading=18,
                           textColor=C_GREY))
styles.add(ParagraphStyle("TableHead", fontName="Helvetica-Bold", fontSize=9.5, textColor=C_WHITE,
                           alignment=TA_LEFT))
styles.add(ParagraphStyle("TableCell", fontName="Helvetica", fontSize=9.3, textColor=C_DARK,
                           alignment=TA_LEFT, leading=12))


def P(text, style="BodyBrand"):
    return Paragraph(text, styles[style])


def callout(text, color=C_ORANGE, pad=10):
    t = Table([[P(text, "Callout")]], colWidths=[PAGE_W - 2 * MARGIN])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("LEFTPADDING", (0, 0), (-1, -1), pad),
        ("RIGHTPADDING", (0, 0), (-1, -1), pad),
        ("TOPPADDING", (0, 0), (-1, -1), pad),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
    ]))
    return t


def brand_table(rows, col_widths, header=True):
    data = [[Paragraph(str(c), styles["TableHead"] if (header and r == 0) else styles["TableCell"])
             for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=col_widths, repeatRows=1 if header else 0)
    style = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, C_LIGHT),
    ]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), C_ORANGE))
        for r in range(1, len(rows)):
            if r % 2 == 0:
                style.append(("BACKGROUND", (0, r), (-1, r), C_LIGHT))
    t.setStyle(TableStyle(style))
    return t


def kpi_row(items):
    cell_w = (PAGE_W - 2 * MARGIN) / len(items)
    cells = []
    for val, label in items:
        inner = Table([[P(val, "KpiValue")], [P(label, "KpiLabel")]], colWidths=[cell_w - 6])
        inner.setStyle(TableStyle([
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 1),
            ("RIGHTPADDING", (0, 0), (-1, -1), 1),
            ("LINEABOVE", (0, 0), (-1, 0), 2.2, C_ORANGE),
        ]))
        cells.append(inner)
    t = Table([cells], colWidths=[cell_w] * len(items))
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_LIGHT),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return t


def fig(name, width):
    from PIL import Image as PILImage
    path = FIG / name
    with PILImage.open(path) as im:
        iw, ih = im.size
    h = width * ih / iw
    return Image(str(path), width=width, height=h)


# ---------------------------------------------------------------------------
# Page templates (couverture + pages de contenu avec en-tête/pied de page)
# ---------------------------------------------------------------------------

def draw_cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(C_ORANGE)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setFillColor(C_RED)
    canvas.rect(0, PAGE_H - 0.35 * cm, PAGE_W, 0.35 * cm, fill=1, stroke=0)
    if HAS_LOGO:
        from PIL import Image as PILImage
        with PILImage.open(LOGO_PATH) as im:
            iw, ih = im.size
        lw = 3.2 * cm
        lh = lw * ih / iw
        canvas.drawImage(str(LOGO_PATH), MARGIN, PAGE_H - 3.4 * cm, width=lw, height=lh, mask="auto")
    else:
        canvas.setFillColor(C_WHITE)
        canvas.setFont("Helvetica-Bold", 22)
        canvas.drawString(MARGIN, PAGE_H - 2.6 * cm, "Africa Market")
    canvas.setFillColor(C_WHITE)
    canvas.setFont("Helvetica", 10)
    canvas.drawString(MARGIN, 1.3 * cm, "Rapport confidentiel — usage interne Africa Market")
    canvas.restoreState()


def draw_content(canvas, doc):
    canvas.saveState()
    # bandeau supérieur
    canvas.setFillColor(C_ORANGE)
    canvas.rect(0, PAGE_H - 1.6 * cm, PAGE_W, 1.6 * cm, fill=1, stroke=0)
    canvas.setFillColor(C_RED)
    canvas.rect(0, PAGE_H - 1.7 * cm, PAGE_W, 0.1 * cm, fill=1, stroke=0)
    canvas.setFillColor(C_WHITE)
    canvas.setFont("Helvetica-Bold", 11)
    canvas.drawString(MARGIN, PAGE_H - 1.1 * cm, "AFRICA MARKET — Analyse Stratégique des Données")
    if HAS_LOGO:
        from PIL import Image as PILImage
        with PILImage.open(LOGO_PATH) as im:
            iw, ih = im.size
        lh = 1.1 * cm
        lw = lh * iw / ih
        canvas.drawImage(str(LOGO_PATH), PAGE_W - MARGIN - lw, PAGE_H - 1.45 * cm, width=lw, height=lh,
                          mask="auto")
    # pied de page
    canvas.setFillColor(C_GREY)
    canvas.setFont("Helvetica", 8.5)
    canvas.drawString(MARGIN, 1.0 * cm, "Résumé exécutif — Juillet à Décembre 2025")
    canvas.drawRightString(PAGE_W - MARGIN, 1.0 * cm, f"Page {doc.page}")
    canvas.restoreState()


doc = BaseDocTemplate(
    str(ROOT / "reports" / "AfriMarket_Rapport_Executif.pdf"),
    pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN, topMargin=2.1 * cm, bottomMargin=1.5 * cm,
    title="Africa Market — Rapport Exécutif", author="Data Analyst — Africa Market",
)

frame_cover = Frame(0, 0, PAGE_W, PAGE_H, id="cover", leftPadding=0, rightPadding=0,
                     topPadding=0, bottomPadding=0)
frame_content = Frame(MARGIN, 1.5 * cm, PAGE_W - 2 * MARGIN, PAGE_H - 3.6 * cm, id="content")

doc.addPageTemplates([
    PageTemplate(id="Cover", frames=[frame_cover], onPage=draw_cover),
    PageTemplate(id="Content", frames=[frame_content], onPage=draw_content),
])

story = []

# ===========================================================================
# Couverture
# ===========================================================================
story.append(Spacer(1, 7.6 * cm))
story.append(P("Résumé Exécutif", "CoverTitle"))
story.append(Spacer(1, 0.3 * cm))
story.append(P("Analyse Stratégique des Données Commerciales", "CoverSubtitle"))
story.append(Spacer(1, 0.15 * cm))
story.append(P("Période analysée : juillet – décembre 2025 (6 mois)", "CoverSubtitle"))
story.append(NextPageTemplate("Content"))
story.append(PageBreak())

# ===========================================================================
# 1. Contexte et méthode
# ===========================================================================
story.append(P("1. Contexte et méthode", "H1Brand"))
story.append(P(
    "La direction d'Africa Market a constaté des variations de chiffre d'affaires, un taux de retour "
    "préoccupant sur certains produits, des dépenses marketing élevées et des écarts de performance "
    "entre villes. Cette analyse s'appuie sur 10&nbsp;100 commandes brutes, après un audit et un "
    "nettoyage documentés (doublons, orthographe des villes, uniformisation des catégories et statuts, "
    "correction des prix/remises négatifs). Le périmètre final est de <b>10&nbsp;000 commandes propres</b>.",
))
story.append(P(
    "Le coût d'achat des produits n'étant pas fourni, la marge brute est <b>estimée</b> sur une "
    "hypothèse de 55% de coût d'achat (45% de marge brute cible), à affiner si des données de coûts "
    "réels deviennent disponibles.",
))

# ===========================================================================
# 2. Performance globale
# ===========================================================================
story.append(P("2. Performance globale", "H1Brand"))
story.append(kpi_row([
    ("2,08 M", "Chiffre d'affaires total"),
    ("673,9 k", "Profit net estimé"),
    ("231.82", "Panier moyen"),
    ("1.93%", "Taux d'annulation"),
    ("8.16%", "Taux de retour"),
]))
story.append(Spacer(1, 10))
story.append(P(
    "La rentabilité globale est saine (profit net ≈ 32% du CA), mais portée de manière très inégale "
    "par catégorie, ville et canal marketing — c'est là que se trouvent les leviers d'action détaillés "
    "ci-dessous."
))

# ===========================================================================
# 3. Constats clés
# ===========================================================================
story.append(P("3. Constats clés", "H1Brand"))

story.append(P("3.1 Catégories — Électronique porte l'activité, avec un risque qualité", "H2Brand"))
story.append(fig("cat_ca.png", PAGE_W - 2 * MARGIN - 0.2 * cm))
story.append(Spacer(1, 6))
story.append(P(
    "<b>Électronique</b> génère 71% du CA total (1 489 646) et la meilleure marge relative (~39%), "
    "mais affiche un <b>taux de retour de 13.9%</b>, près du double des autres catégories (2.9% à 7.5%). "
    "<b>Mode</b> a la marge la plus faible en proportion (33.5%). <b>Beauté</b> est la catégorie la plus "
    "marginale (CA le plus faible, 78 728)."
))

story.append(P("3.2 Géographie — une croissance solide, une anomalie à Douala", "H2Brand"))
story.append(fig("ville_annulation.png", PAGE_W - 2 * MARGIN - 0.2 * cm))
story.append(Spacer(1, 6))
story.append(P(
    "<b>Kinshasa</b> (627 083 de CA) et <b>Abidjan</b> (413 759) sont les deux moteurs de l'activité, "
    "avec une croissance positive et un taux d'annulation quasi nul. <b>Douala concentre 184 "
    "annulations sur 1 432 commandes (12.8%)</b>, contre 0% à 0.3% partout ailleurs — un écart trop "
    "marqué pour être expliqué par le hasard : probable problème opérationnel localisé (paiement à la "
    "livraison, logistique, fournisseur local). <b>Libreville</b> est la seule ville en décroissance "
    "nette (-36.4% entre juillet et décembre)."
))

story.append(PageBreak())

story.append(P("3.3 Marketing — un canal sous-investi, un canal à réduire", "H2Brand"))
story.append(brand_table([
    ["Canal", "CA", "Coût marketing", "ROI", "Rétention"],
    ["Email", "451 158", "2 511", "178.7", "47.7%"],
    ["Google Ads", "553 077", "13 891", "38.8", "50.1%"],
    ["Instagram Ads", "789 805", "40 050", "18.7", "55.8%"],
    ["Influenceur", "290 254", "17 435", "15.6", "43.1%"],
], col_widths=[4.2 * cm, 3.0 * cm, 3.3 * cm, 2.3 * cm, 3.2 * cm]))
story.append(Spacer(1, 8))
story.append(P(
    "<b>Email</b> a un retour sur investissement hors norme pour un budget très faible : canal "
    "structurellement sous-financé. <b>Influenceur</b> cumule le ROI le plus faible et le taux de "
    "rétention client le plus bas : candidat naturel à une réduction de budget."
))

story.append(P("3.4 Clients — une base fidèle mais une valeur concentrée", "H2Brand"))
story.append(fig("client_pareto.png", 9.2 * cm))
story.append(P(
    "Africa Market compte <b>1 772 clients</b>, dont <b>75.5% sont récurrents</b> — un signal de "
    "satisfaction encourageant. Mais la valeur reste concentrée : <b>30% des clients génèrent 80% du "
    "chiffre d'affaires</b>, et le segment VIP (top 10% par CA, 178 clients) porte à lui seul <b>~42% "
    "du CA total</b>, sans dispositif de fidélisation identifié dans les données."
))

story.append(PageBreak())

# ===========================================================================
# 4. Recommandations
# ===========================================================================
story.append(P("4. Cinq recommandations stratégiques", "H1Brand"))
recos = [
    ("1", "Prioriser l'investissement sur Électronique", "CA, marge, tout en lançant un plan de "
     "réduction du taux de retour (fiches produit enrichies, guides de spécifications, politique de "
     "retour plus stricte sur les motifs évitables)."),
    ("2", "Investiguer et corriger l'anomalie opérationnelle de Douala", "avant d'y augmenter les "
     "budgets marketing, malgré sa forte croissance (+79.6%) — un audit logistique/paiement ciblé "
     "est prioritaire."),
    ("3", "Réallouer le budget marketing", "augmenter significativement Email (ROI ~179, sous-financé), "
     "maintenir Google Ads, réduire ou requalifier le budget Influenceur (ROI et rétention les plus "
     "faibles)."),
    ("4", "Lancer un programme de fidélisation VIP", "pour sécuriser les ~42% de CA portés par les 10% "
     "meilleurs clients, complété par une campagne de relance ciblée (canal Email) pour convertir les "
     "434 clients « occasionnels » en clients récurrents."),
    ("5", "Revoir le mix catégoriel de Beauté", "CA et marge en valeur absolue les plus faibles : "
     "arbitrer entre repositionnement (catalogue, pricing) et réduction de l'exposition marketing sur "
     "cette catégorie."),
]
for num, title, desc in recos:
    row = Table([[P(f"<b>{num}</b>", "KpiValue"), P(f"<b>{title}</b> — {desc}", "BodyBrand")]],
                colWidths=[1.1 * cm, PAGE_W - 2 * MARGIN - 1.1 * cm])
    row.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (0, 0), C_LIGHT),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (1, 0), (1, 0), 10),
    ]))
    story.append(row)
    story.append(Spacer(1, 4))

# ===========================================================================
# 5. Conclusion
# ===========================================================================
story.append(Spacer(1, 8))
story.append(P("5. Conclusion business orientée action", "H1Brand"))
story.append(callout(
    "Africa Market dispose d'un moteur de croissance clair — Électronique, Kinshasa/Abidjan, une base "
    "client majoritairement fidèle — mais laisse de la valeur sur la table sur trois fronts "
    "immédiatement actionnables : un canal marketing sous-exploité (Email), une anomalie "
    "opérationnelle localisée et mesurable (Douala), et une concentration de valeur client non "
    "sécurisée par un dispositif de fidélisation (VIP). Aucune de ces actions ne nécessite de refonte "
    "stratégique lourde : ce sont des arbitrages de budget marketing et un audit opérationnel ciblé, "
    "exécutables dès le prochain trimestre, avec un impact attendu direct sur le profit net.",
    color=C_ORANGE, pad=12,
))

doc.build(story)
print("PDF généré :", ROOT / "reports" / "AfriMarket_Rapport_Executif.pdf")
