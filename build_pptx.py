"""
Génère la présentation PowerPoint pour la direction :
reports/AfriMarket_Presentation_Direction.pptx

Exécuter depuis la racine du projet : ./venv/Scripts/python.exe reports/build_pptx.py
"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "assets"))
from branding import ORANGE, RED, YELLOW, GREEN, DARK, GREY, LIGHT_GREY, WHITE

FIG = ROOT / "reports" / "figures"
LOGO_PATH = ROOT / "assets" / "logo.png"
HAS_LOGO = LOGO_PATH.exists()

def C(hexstr):
    return RGBColor.from_string(hexstr.lstrip("#"))

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MARGIN = Inches(0.55)

prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H
BLANK = prs.slide_layouts[6]


def add_slide():
    return prs.slides.add_slide(BLANK)


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = C(color)


def add_rect(slide, x, y, w, h, color, line=False):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = C(color)
    if line:
        shp.line.color.rgb = C(color)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_text(slide, x, y, w, h, text, size=18, color=DARK, bold=False, align=PP_ALIGN.LEFT,
             font="Segoe UI", anchor=MSO_ANCHOR.TOP, italic=False, line_spacing=None):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line_spacing:
            p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.name = font
        run.font.color.rgb = C(color)
    return tb


def add_bullets(slide, x, y, w, h, items, size=16, color=DARK, font="Segoe UI",
                 bullet_color=ORANGE, space_after=10, bold_lead=False):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r_bullet = p.add_run()
        r_bullet.text = "●  "
        r_bullet.font.size = Pt(size)
        r_bullet.font.color.rgb = C(bullet_color)
        r_bullet.font.bold = True
        r_bullet.font.name = font
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = lead
            r1.font.bold = True
            r1.font.size = Pt(size)
            r1.font.name = font
            r1.font.color.rgb = C(color)
            r2 = p.add_run()
            r2.text = rest
            r2.font.size = Pt(size)
            r2.font.name = font
            r2.font.color.rgb = C(color)
        else:
            r = p.add_run()
            r.text = item
            r.font.size = Pt(size)
            r.font.name = font
            r.font.color.rgb = C(color)
    return tb


def add_logo(slide, x, y, height):
    if HAS_LOGO:
        slide.shapes.add_picture(str(LOGO_PATH), x, y, height=height)
    else:
        # Repli textuel tant que le fichier logo n'est pas fourni
        add_text(slide, x, y, Inches(2.6), height, "Africa\nMarket", size=20, bold=True, color=ORANGE, font="Segoe UI")


def add_header(slide, title, kicker=None):
    add_rect(slide, 0, 0, SLIDE_W, Inches(1.15), ORANGE)
    add_rect(slide, 0, Inches(1.15), SLIDE_W, Pt(4), RED)
    add_text(slide, Inches(0.55), Inches(0.16), Inches(10.5), Inches(0.9), title,
              size=26, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    if kicker:
        add_text(slide, Inches(0.55), Inches(0.02), Inches(6), Inches(0.3), kicker,
                  size=11, bold=True, color=WHITE)
    add_logo(slide, SLIDE_W - Inches(1.9), Inches(0.18), Inches(0.8))


def add_footer(slide, page_no):
    add_text(slide, Inches(0.55), SLIDE_H - Inches(0.42), Inches(6), Inches(0.35),
              "Africa Market — Analyse Stratégique des Données", size=9, color=GREY)
    add_text(slide, SLIDE_W - Inches(1.5), SLIDE_H - Inches(0.42), Inches(1.0), Inches(0.35),
              str(page_no), size=9, color=GREY, align=PP_ALIGN.RIGHT)


def add_picture_fit(slide, path, x, y, max_w, max_h):
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w, h = int(iw * ratio), int(ih * ratio)
    px = x + int((max_w - w) / 2)
    py = y + int((max_h - h) / 2)
    slide.shapes.add_picture(str(path), px, py, width=w, height=h)


# ===========================================================================
# 1. Slide de titre
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_rect(s, 0, 0, Inches(4.6), SLIDE_H, ORANGE)
add_rect(s, Inches(4.5), 0, Inches(0.18), SLIDE_H, RED)
add_logo(s, Inches(0.7), Inches(0.7), Inches(1.3))
add_text(s, Inches(0.6), Inches(5.6), Inches(3.6), Inches(1.4),
          "Direction Générale\nAfrica Market", size=15, bold=True, color=WHITE)

add_text(s, Inches(5.2), Inches(2.5), Inches(7.5), Inches(1.7),
          "Analyse Stratégique\ndes Données Commerciales", size=38, bold=True, color=DARK)
add_text(s, Inches(5.2), Inches(4.05), Inches(7.5), Inches(0.6),
          "Performance juillet – décembre 2025  ·  Recommandations pour la direction", size=17, color=GREY)
add_rect(s, Inches(5.2), Inches(4.75), Inches(1.2), Pt(4), ORANGE)
add_text(s, Inches(5.2), Inches(6.6), Inches(6), Inches(0.4),
          "Préparé par le Data Analyst — Africa Market", size=11, italic=True, color=GREY)

# ===========================================================================
# 2. Agenda
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Sommaire")
items = [
    "Contexte & mission",
    "Qualité des données & méthodologie",
    "Performance globale",
    "Analyse par catégorie",
    "Analyse géographique",
    "Analyse marketing (ROI)",
    "Analyse clients",
    "5 recommandations stratégiques",
    "Conclusion & prochaines étapes",
]
tb = s.shapes.add_textbox(Inches(1.2), Inches(1.7), Inches(10.5), Inches(5.2))
tf = tb.text_frame
tf.word_wrap = True
for i, item in enumerate(items):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.space_after = Pt(14)
    rnum = p.add_run()
    rnum.text = f"{i+1:02d}   "
    rnum.font.size = Pt(20)
    rnum.font.bold = True
    rnum.font.color.rgb = C(ORANGE)
    rnum.font.name = "Segoe UI"
    rtxt = p.add_run()
    rtxt.text = item
    rtxt.font.size = Pt(20)
    rtxt.font.color.rgb = C(DARK)
    rtxt.font.name = "Segoe UI"
add_footer(s, 2)

# ===========================================================================
# 3. Contexte & mission
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Contexte & mission")
add_text(s, Inches(0.6), Inches(1.5), Inches(11.8), Inches(1.0),
          "Africa Market est une entreprise e-commerce panafricaine, opérant dans 8 grandes villes "
          "d'Afrique francophone, sur 4 catégories : Électronique, Mode, Beauté, Maison.",
          size=16, color=DARK)
add_text(s, Inches(0.6), Inches(2.7), Inches(11.8), Inches(0.5),
          "La direction a constaté :", size=16, bold=True, color=DARK)
add_bullets(s, Inches(0.9), Inches(3.25), Inches(11), Inches(2.2), [
    "Des variations importantes du chiffre d'affaires",
    "Un taux de retour préoccupant sur certains produits",
    "Des dépenses marketing élevées",
    "Des différences de performance selon les villes",
], size=16)
add_rect(s, Inches(0.6), Inches(5.6), Inches(11.8), Inches(1.15), LIGHT_GREY)
add_text(s, Inches(0.9), Inches(5.75), Inches(11.2), Inches(0.9),
          "Mission : produire une analyse stratégique complète, basée sur 6 mois de données "
          "commerciales (juil.–déc. 2025), pour éclairer les décisions business de la direction.",
          size=15, bold=True, color=ORANGE)
add_footer(s, 3)

# ===========================================================================
# 4. Qualité des données & méthodologie
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Qualité des données & méthodologie")
add_text(s, Inches(0.6), Inches(1.4), Inches(11.8), Inches(0.5),
          "10 100 commandes brutes auditées → 10 000 commandes propres après nettoyage.",
          size=16, bold=True, color=DARK)

rows = [
    ("Problème détecté", "Ampleur", "Traitement"),
    ("Doublons stricts", "100 lignes", "Suppression"),
    ("Ville mal orthographiée (Kinshassa)", "605 lignes", "Correction → Kinshasa"),
    ("Catégorie non uniforme (electronique)", "606 lignes", "Correction → Électronique"),
    ("Statuts non uniformes (casse)", "~1 020 lignes", "Uniformisation"),
    ("Prix unitaire négatif", "632 lignes", "Valeur absolue"),
    ("Remise négative", "614 lignes", "Valeur absolue"),
    ("Quantité nulle", "608 lignes", "Conservée + indicateur, CA forcé à 0"),
]
top = Inches(2.1)
tbl_shape = s.shapes.add_table(len(rows), 3, Inches(0.6), top, Inches(11.8), Inches(4.6))
table = tbl_shape.table
table.columns[0].width = Inches(6.4)
table.columns[1].width = Inches(2.2)
table.columns[2].width = Inches(3.2)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = table.cell(r, c)
        cell.text = val
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        para = cell.text_frame.paragraphs[0]
        para.font.size = Pt(13 if r else 14)
        para.font.name = "Segoe UI"
        para.font.bold = (r == 0)
        para.font.color.rgb = C(WHITE if r == 0 else DARK)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C(ORANGE if r == 0 else (LIGHT_GREY if r % 2 == 0 else WHITE))
add_footer(s, 4)

# ===========================================================================
# 5. KPIs globaux
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Performance globale")

kpis = [
    ("2 084 293", "Chiffre d'affaires total"),
    ("673 852", "Profit net estimé"),
    ("231.82", "Panier moyen (livrées)"),
    ("1.93 %", "Taux d'annulation"),
    ("8.16 %", "Taux de retour"),
]
card_w = Inches(2.2)
gap = Inches(0.22)
total_w = card_w * len(kpis) + gap * (len(kpis) - 1)
start_x = int((SLIDE_W - total_w) / 2)
y = Inches(2.4)
card_h = Inches(2.1)
for i, (val, label) in enumerate(kpis):
    x = start_x + i * (card_w + gap)
    add_rect(s, x, y, card_w, card_h, LIGHT_GREY)
    add_rect(s, x, y, card_w, Pt(5), ORANGE if i % 2 == 0 else RED)
    add_text(s, x, y + Inches(0.35), card_w, Inches(0.9), val, size=26, bold=True,
              color=DARK, align=PP_ALIGN.CENTER)
    add_text(s, x + Inches(0.1), y + Inches(1.25), card_w - Inches(0.2), Inches(0.7), label,
              size=12.5, color=GREY, align=PP_ALIGN.CENTER)

add_rect(s, Inches(0.6), Inches(5.1), Inches(11.8), Inches(1.5), LIGHT_GREY)
add_text(s, Inches(0.9), Inches(5.3), Inches(11.2), Inches(1.1),
          "Une rentabilité globale saine (profit net ≈ 32% du CA), mais très inégalement portée "
          "selon la catégorie, la ville et le canal marketing — c'est là que se trouvent les leviers.",
          size=15, italic=True, color=DARK)
add_footer(s, 5)

# ===========================================================================
# 6. Catégories — CA & retour
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Analyse par catégorie (1/2)")
add_picture_fit(s, FIG / "cat_ca.png", Inches(0.4), Inches(1.4), Inches(6.2), Inches(3.6))
add_picture_fit(s, FIG / "cat_retour.png", Inches(6.7), Inches(1.4), Inches(6.2), Inches(3.6))
add_rect(s, Inches(0.6), Inches(5.25), Inches(11.8), Inches(1.55), LIGHT_GREY)
add_bullets(s, Inches(0.85), Inches(5.4), Inches(11.3), Inches(1.3), [
    ("Électronique ", "génère 71% du CA total et porte la meilleure marge relative (~39%)."),
    ("Mais ", "son taux de retour (13.9%) est près du double des autres catégories (2.9%–7.5%)."),
], size=14.5)
add_footer(s, 6)

# ===========================================================================
# 7. Catégories — évolution + question stratégique
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Analyse par catégorie (2/2)")
add_picture_fit(s, FIG / "cat_evolution.png", Inches(0.8), Inches(1.35), Inches(11.5), Inches(3.9))
add_rect(s, Inches(0.6), Inches(5.5), Inches(11.8), Inches(1.35), ORANGE)
add_text(s, Inches(0.9), Inches(5.62), Inches(11.2), Inches(1.15),
          "Question stratégique : Électronique doit être priorisée en investissement (CA, marge), "
          "avec en parallèle un plan de réduction du taux de retour (fiches produit, spécifications).",
          size=15, bold=True, color=WHITE)
add_footer(s, 7)

# ===========================================================================
# 8. Géographie
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Analyse géographique")
add_picture_fit(s, FIG / "ville_ca.png", Inches(0.4), Inches(1.4), Inches(6.2), Inches(4.0))
add_picture_fit(s, FIG / "ville_annulation.png", Inches(6.7), Inches(1.4), Inches(6.2), Inches(4.0))
add_rect(s, Inches(0.6), Inches(5.55), Inches(11.8), Inches(1.3), LIGHT_GREY)
add_bullets(s, Inches(0.85), Inches(5.65), Inches(11.3), Inches(1.1), [
    ("Kinshasa et Abidjan ", "restent les moteurs de croissance (CA élevé, annulations quasi nulles)."),
    ("Douala ", "concentre 12.8% d'annulations (vs ~0% ailleurs) : anomalie opérationnelle à corriger avant d'investir davantage."),
], size=14)
add_footer(s, 8)

# ===========================================================================
# 9. Marketing
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Analyse marketing")
add_picture_fit(s, FIG / "mkt_roi.png", Inches(0.4), Inches(1.4), Inches(6.4), Inches(3.9))

rows = [
    ("Canal", "CA", "ROI", "Rétention"),
    ("Email", "451 158", "178.7", "47.7%"),
    ("Google Ads", "553 077", "38.8", "50.1%"),
    ("Instagram Ads", "789 805", "18.7", "55.8%"),
    ("Influenceur", "290 254", "15.6", "43.1%"),
]
tbl_shape = s.shapes.add_table(len(rows), 4, Inches(7.1), Inches(1.5), Inches(5.6), Inches(2.6))
table = tbl_shape.table
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = table.cell(r, c)
        cell.text = val
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        para = cell.text_frame.paragraphs[0]
        para.alignment = PP_ALIGN.CENTER
        para.font.size = Pt(13)
        para.font.name = "Segoe UI"
        para.font.bold = (r == 0)
        para.font.color.rgb = C(WHITE if r == 0 else DARK)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C(ORANGE if r == 0 else (LIGHT_GREY if r % 2 == 0 else WHITE))

add_rect(s, Inches(7.1), Inches(4.35), Inches(5.6), Inches(2.5), LIGHT_GREY)
add_bullets(s, Inches(7.3), Inches(4.48), Inches(5.2), Inches(2.3), [
    ("Email ", "a un ROI hors norme (~179) pour un budget très faible : canal sous-financé."),
    ("Influenceur ", "cumule le ROI et la rétention les plus faibles : candidat à une réduction de budget."),
], size=13)
add_footer(s, 9)

# ===========================================================================
# 10. Clients
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Analyse clients")
add_picture_fit(s, FIG / "client_pareto.png", Inches(0.4), Inches(1.4), Inches(6.4), Inches(4.0))
add_picture_fit(s, FIG / "client_segments.png", Inches(7.0), Inches(1.4), Inches(5.9), Inches(4.0))
add_rect(s, Inches(0.6), Inches(5.55), Inches(11.8), Inches(1.3), LIGHT_GREY)
add_bullets(s, Inches(0.85), Inches(5.65), Inches(11.3), Inches(1.1), [
    ("1 772 clients, 75.5% récurrents ", "— base globalement fidèle."),
    ("30% des clients génèrent 80% du CA ", "; le segment VIP (top 10%) porte ~42% du CA total, sans dispositif de fidélisation dédié."),
], size=14)
add_footer(s, 10)

# ===========================================================================
# 11. Recommandations
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "5 recommandations stratégiques")
recos = [
    ("1", "Prioriser Électronique", "en investissement (CA, marge) tout en réduisant son taux de retour (fiches produit, spécifications)."),
    ("2", "Corriger l'anomalie de Douala", "avant d'y augmenter les budgets marketing, malgré sa forte croissance (+79.6%)."),
    ("3", "Réallouer le budget marketing", "augmenter Email (ROI ~179, sous-financé), réduire/optimiser Influenceur."),
    ("4", "Lancer un programme de fidélisation VIP", "pour sécuriser les ~42% de CA portés par les 10% meilleurs clients."),
    ("5", "Revoir le mix catégoriel de Beauté", "CA et marge les plus faibles : repositionnement ou réduction de l'exposition marketing."),
]
y = Inches(1.45)
row_h = Inches(1.08)
for i, (num, title, desc) in enumerate(recos):
    ry = y + i * row_h
    add_rect(s, Inches(0.6), ry, Inches(0.75), Inches(0.85), [ORANGE, RED, YELLOW, GREEN, ORANGE][i])
    add_text(s, Inches(0.6), ry, Inches(0.75), Inches(0.85), num, size=26, bold=True, color=WHITE,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, Inches(1.55), ry - Inches(0.03), Inches(10.8), Inches(0.4), title, size=16, bold=True, color=DARK)
    add_text(s, Inches(1.55), ry + Inches(0.35), Inches(10.8), Inches(0.55), desc, size=12.5, color=GREY)
add_footer(s, 11)

# ===========================================================================
# 12. Conclusion
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_header(s, "Conclusion & prochaines étapes")
add_text(s, Inches(0.6), Inches(1.55), Inches(11.8), Inches(2.6),
          "Africa Market dispose d'un moteur de croissance clair — Électronique, Kinshasa/Abidjan, "
          "une base client majoritairement fidèle — mais laisse de la valeur sur la table sur "
          "trois fronts immédiatement actionnables : un canal marketing sous-exploité (Email), une "
          "anomalie opérationnelle localisée (Douala), et une concentration de valeur client non "
          "sécurisée (VIP).",
          size=17, color=DARK, line_spacing=1.25)
add_rect(s, Inches(0.6), Inches(4.4), Inches(11.8), Inches(1.85), ORANGE)
add_text(s, Inches(0.9), Inches(4.55), Inches(11.2), Inches(1.6),
          "Aucune de ces actions ne nécessite de refonte stratégique lourde : ce sont des arbitrages "
          "de budget marketing et un audit opérationnel ciblé, exécutables dès le prochain trimestre, "
          "avec un impact direct attendu sur le profit net.",
          size=16, bold=True, color=WHITE, line_spacing=1.2)
add_footer(s, 12)

# ===========================================================================
# 13. Merci
# ===========================================================================
s = add_slide()
set_bg(s, WHITE)
add_rect(s, 0, 0, SLIDE_W, SLIDE_H, ORANGE)
add_logo(s, Inches(5.85), Inches(2.1), Inches(1.5))
add_text(s, 0, Inches(4.0), SLIDE_W, Inches(1.0), "Merci de votre attention", size=32, bold=True,
          color=WHITE, align=PP_ALIGN.CENTER)
add_text(s, 0, Inches(4.8), SLIDE_W, Inches(0.6), "Questions & discussion", size=16,
          color=WHITE, align=PP_ALIGN.CENTER)

out_path = ROOT / "reports" / "AfriMarket_Presentation_Direction.pptx"
prs.save(out_path)
print("Présentation générée :", out_path)
print("Nombre de slides :", len(prs.slides))
