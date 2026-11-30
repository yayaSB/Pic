from __future__ import annotations

from pathlib import Path

from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Circle, Drawing, Ellipse, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import Image as RLImage, KeepTogether, PageBreak, Spacer

from build_reports import (
    CYAN,
    LIGHT,
    MUTED,
    NAVY,
    ORANGE,
    OUTPUT,
    P,
    ReportDoc,
    TEAL,
    bullets,
    callout,
    cover_spacer,
    section,
    styled_table,
    subsection,
    toc,
)


ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS = ROOT / "assets" / "screenshots"


class AcademicReportDoc(ReportDoc):
    """Report cover aligned with the metadata of the supplied V1 report."""

    def draw_cover(self, canvas, doc):
        width, height = A4
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0, 0, width, height, fill=1, stroke=0)
        canvas.setFillColor(CYAN)
        canvas.rect(0, height - 22, width, 22, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica", 11)
        canvas.drawString(2.2 * cm, height - 2.0 * cm, "HESTIM - Big Data et Intelligence Artificielle")
        canvas.setFont("Helvetica-Bold", 30)
        canvas.drawString(2.2 * cm, height - 7.6 * cm, "SMARTGUARD AI")
        canvas.setFont("Helvetica", 12.5)
        canvas.drawString(2.2 * cm, height - 8.6 * cm, "Surveillance industrielle et détection d'anomalies par IA")
        canvas.setFillColor(CYAN)
        canvas.rect(2.2 * cm, height - 9.7 * cm, 5.0 * cm, 0.12 * cm, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 19)
        canvas.drawString(2.2 * cm, height - 12.5 * cm, self.cover_title)
        canvas.setFont("Helvetica", 11.5)
        canvas.drawString(2.2 * cm, height - 13.3 * cm, self.cover_subtitle)
        canvas.setFont("Helvetica", 9)
        metadata = [
            "Rapport académique - Projet PIC",
            "Séance : Deuxième séance de suivi du projet",
            "Encadrant : M. Gilchris",
            "Réalisé par : Aya Fadel - Hiba Zbari - Najoua Mouaddab",
            "Année universitaire : 2026-2027",
        ]
        for index, line in enumerate(metadata):
            canvas.drawString(2.2 * cm, 4.4 * cm - index * 0.52 * cm, line)
        canvas.restoreState()


def report_screenshot(filename: str, caption: str):
    path = SCREENSHOTS / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing report screenshot: {path}")
    image = RLImage(str(path))
    scale = min((16.2 * cm) / image.imageWidth, (10.4 * cm) / image.imageHeight, 1.0)
    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale
    return KeepTogether([
        image,
        Spacer(1, 5),
        P(f"<b>{caption}</b>", "small"),
    ])


def arrow(drawing: Drawing, x1: float, y1: float, x2: float, y2: float, color=MUTED):
    drawing.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=1.2))
    angle = 5
    if abs(x2 - x1) >= abs(y2 - y1):
        direction = 1 if x2 >= x1 else -1
        drawing.add(Polygon([x2, y2, x2 - direction * 7, y2 + angle, x2 - direction * 7, y2 - angle], fillColor=color, strokeColor=color))
    else:
        direction = 1 if y2 >= y1 else -1
        drawing.add(Polygon([x2, y2, x2 - angle, y2 - direction * 7, x2 + angle, y2 - direction * 7], fillColor=color, strokeColor=color))


def title(drawing: Drawing, text: str):
    drawing.add(String(drawing.width / 2, drawing.height - 15, text, fontName="Helvetica-Bold", fontSize=11, fillColor=NAVY, textAnchor="middle"))


def block(drawing: Drawing, x: float, y: float, w: float, h: float, label: str, fill=LIGHT, stroke=TEAL, font=7.5):
    drawing.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=fill, strokeColor=stroke, strokeWidth=1.1))
    lines = label.split("\n")
    baseline = y + h / 2 + (len(lines) - 1) * 5
    for index, line in enumerate(lines):
        drawing.add(String(x + w / 2, baseline - index * 10, line, fontName="Helvetica-Bold", fontSize=font, fillColor=NAVY, textAnchor="middle"))


def actor(drawing: Drawing, x: float, y: float, label: str):
    drawing.add(Circle(x, y + 30, 7, strokeColor=NAVY, fillColor=colors.white))
    drawing.add(Line(x, y + 23, x, y + 3, strokeColor=NAVY, strokeWidth=1.2))
    drawing.add(Line(x - 10, y + 16, x + 10, y + 16, strokeColor=NAVY, strokeWidth=1.2))
    drawing.add(Line(x, y + 3, x - 9, y - 10, strokeColor=NAVY, strokeWidth=1.2))
    drawing.add(Line(x, y + 3, x + 9, y - 10, strokeColor=NAVY, strokeWidth=1.2))
    drawing.add(String(x, y - 23, label, fontName="Helvetica-Bold", fontSize=7, fillColor=NAVY, textAnchor="middle"))


def use_case_drawing():
    d = Drawing(480, 285)
    title(d, "Diagramme UML de cas d'utilisation")
    d.add(Rect(105, 25, 270, 225, rx=10, ry=10, fillColor=colors.white, strokeColor=CYAN, strokeWidth=1.4))
    d.add(String(240, 235, "SmartGuard AI", fontName="Helvetica-Bold", fontSize=9, fillColor=TEAL, textAnchor="middle"))
    actor(d, 45, 170, "Opérateur")
    actor(d, 45, 65, "Maintenance")
    actor(d, 435, 170, "Ingénieur data")
    actor(d, 435, 65, "Responsable")
    cases = [
        (165, 185, 110, 28, "Consulter l'état machine"),
        (165, 135, 110, 28, "Recevoir une alerte"),
        (165, 85, 110, 28, "Acquitter / résoudre"),
        (305, 185, 110, 28, "Rejouer la télémétrie"),
        (305, 135, 110, 28, "Évaluer les modèles"),
        (305, 85, 110, 28, "Gérer les versions"),
        (240, 42, 130, 26, "Consulter l'historique"),
    ]
    for x, y, w, h, label in cases:
        d.add(Ellipse(x, y, w / 2, h / 2, fillColor=LIGHT, strokeColor=TEAL, strokeWidth=1))
        d.add(String(x, y - 2, label, fontName="Helvetica", fontSize=6.8, fillColor=NAVY, textAnchor="middle"))
    for x1, y1, x2, y2 in [(55,185,110,185),(55,173,110,138),(55,80,110,85),(425,185,360,185),(425,170,360,138),(425,80,360,85),(55,63,180,47),(425,63,305,47)]:
        d.add(Line(x1, y1, x2, y2, strokeColor=MUTED, strokeWidth=0.9))
    return d


def architecture_drawing():
    d = Drawing(480, 255)
    title(d, "Architecture logique et flux de la donnée")
    blocks = [
        (8, 160, 68, 42, "Simulateur\nM-01"),
        (93, 160, 70, 42, "Redpanda\nKafka"),
        (180, 160, 78, 42, "Spark\nstreaming"),
        (275, 160, 78, 42, "Variables\ncausales"),
        (370, 160, 92, 42, "PCA temporelle\nscore + causes"),
        (370, 73, 92, 42, "PostgreSQL\nSQLite"),
        (252, 73, 82, 42, "FastAPI\nREST"),
        (135, 73, 82, 42, "Streamlit\nsupervision"),
        (20, 73, 82, 42, "Technicien\ndécision"),
    ]
    for item in blocks:
        block(d, *item)
    for x1, y1, x2, y2 in [(76,181,93,181),(163,181,180,181),(258,181,275,181),(353,181,370,181),(416,160,416,115),(370,94,334,94),(252,94,217,94),(135,94,102,94)]:
        arrow(d, x1, y1, x2, y2)
    d.add(String(240, 31, "Mode local : CSV -> modèle -> SQLite | Mode distribué : Redpanda -> Spark -> PostgreSQL", fontName="Helvetica", fontSize=7.5, fillColor=MUTED, textAnchor="middle"))
    return d


def sequence_drawing():
    d = Drawing(480, 300)
    title(d, "Diagramme UML de séquence - détection et traitement d'une alerte")
    participants = [(35, "Capteur"), (110, "Redpanda"), (190, "Spark"), (270, "Détecteur"), (350, "Base SQL"), (440, "Interface")]
    for x, label in participants:
        block(d, x - 28, 245, 56, 26, label, font=6.5)
        d.add(Line(x, 245, x, 35, strokeColor=colors.HexColor("#B8C7CD"), strokeWidth=0.8, strokeDashArray=[3, 3]))
    messages = [
        (225, 35, 110, "1. télémétrie JSON"),
        (195, 110, 190, "2. événement"),
        (165, 190, 270, "3. 24 variables"),
        (135, 270, 350, "4. score + explication"),
        (105, 350, 440, "5. alerte consultable"),
        (75, 440, 350, "6. acquittement"),
    ]
    for y, x1, x2, label in messages:
        arrow(d, x1, y, x2, y)
        d.add(String((x1 + x2) / 2, y + 5, label, fontName="Helvetica", fontSize=6.3, fillColor=NAVY, textAnchor="middle"))
    d.add(String(240, 18, "La décision de maintenance reste humaine ; le système fournit un indice statistique traçable.", fontName="Helvetica-Oblique", fontSize=7.2, fillColor=MUTED, textAnchor="middle"))
    return d


def class_drawing():
    d = Drawing(480, 315)
    title(d, "Diagramme UML de classes simplifié")
    classes = [
        (12, 188, 140, 86, "MotorSimulator", ["seed", "SENSOR_COLUMNS"], ["generate()", "_inject_anomalies()"]),
        (170, 188, 140, 86, "AnomalyDetector", ["kind", "threshold", "feature_list"], ["fit()", "score_samples()", "explain_top()"]),
        (328, 188, 140, 86, "HistoryStore", ["database", "is_postgres"], ["save_predictions()", "alerts()", "update_status()"]),
        (92, 58, 140, 86, "TelemetryEvent", ["timestamp", "machine_id", "six sensors"], ["validate()"]),
        (250, 58, 140, 86, "Alert", ["score", "threshold", "criticality"], ["acknowledge()", "resolve()"]),
    ]
    for x, y, w, h, name, attrs, methods in classes:
        d.add(Rect(x, y, w, h, fillColor=colors.white, strokeColor=TEAL, strokeWidth=1.1))
        d.add(Rect(x, y + h - 22, w, 22, fillColor=LIGHT, strokeColor=TEAL, strokeWidth=1.1))
        d.add(String(x + w / 2, y + h - 15, name, fontName="Helvetica-Bold", fontSize=7.5, fillColor=NAVY, textAnchor="middle"))
        split_y = y + h - 22 - len(attrs) * 11 - 3
        d.add(Line(x, split_y, x + w, split_y, strokeColor=colors.HexColor("#C6D3D8"), strokeWidth=0.6))
        for i, value in enumerate(attrs):
            d.add(String(x + 6, y + h - 34 - i * 11, f"- {value}", fontName="Helvetica", fontSize=6.4, fillColor=NAVY))
        for i, value in enumerate(methods):
            d.add(String(x + 6, split_y - 12 - i * 11, f"+ {value}", fontName="Helvetica", fontSize=6.4, fillColor=NAVY))
    arrow(d, 80, 188, 150, 144)
    arrow(d, 162, 101, 250, 101)
    arrow(d, 310, 230, 328, 230)
    arrow(d, 320, 188, 320, 144)
    d.add(String(117, 162, "produit", fontName="Helvetica", fontSize=6, fillColor=MUTED))
    d.add(String(205, 108, "est évalué", fontName="Helvetica", fontSize=6, fillColor=MUTED))
    d.add(String(319, 238, "persiste", fontName="Helvetica", fontSize=6, fillColor=MUTED, textAnchor="middle"))
    return d


def mcd_drawing():
    d = Drawing(480, 320)
    title(d, "MCD Merise - historique de surveillance")
    entities = [
        (15, 190, 115, 80, "MACHINE", ["# machine_id", "nom", "type", "statut"]),
        (180, 190, 125, 95, "MESURE", ["# mesure_id", "timestamp", "6 capteurs", "vérité terrain"]),
        (350, 190, 115, 80, "MODELE", ["# type", "# version", "seuil", "métadonnées"]),
        (180, 45, 125, 90, "SCORE", ["# score_id", "valeur", "seuil", "explication"]),
        (350, 45, 115, 80, "ALERTE", ["# alerte_id", "criticité", "statut", "dates"]),
    ]
    for x, y, w, h, name, attrs in entities:
        d.add(Rect(x, y, w, h, fillColor=colors.white, strokeColor=TEAL, strokeWidth=1.1))
        d.add(Rect(x, y + h - 22, w, 22, fillColor=LIGHT, strokeColor=TEAL, strokeWidth=1.1))
        d.add(String(x + w / 2, y + h - 15, name, fontName="Helvetica-Bold", fontSize=7.5, fillColor=NAVY, textAnchor="middle"))
        for i, attr in enumerate(attrs):
            d.add(String(x + 7, y + h - 35 - i * 11, attr, fontName="Helvetica", fontSize=6.2, fillColor=NAVY))
    d.add(Ellipse(155, 230, 20, 12, fillColor=colors.white, strokeColor=ORANGE))
    d.add(String(155, 228, "produit", fontName="Helvetica", fontSize=5.7, fillColor=NAVY, textAnchor="middle"))
    d.add(Line(130, 230, 135, 230, strokeColor=MUTED)); d.add(Line(175, 230, 180, 230, strokeColor=MUTED))
    d.add(String(132, 238, "0,N", fontName="Helvetica", fontSize=5.8, fillColor=MUTED)); d.add(String(176, 238, "1,1", fontName="Helvetica", fontSize=5.8, fillColor=MUTED))
    d.add(Ellipse(242, 162, 27, 12, fillColor=colors.white, strokeColor=ORANGE))
    d.add(String(242, 160, "reçoit", fontName="Helvetica", fontSize=5.7, fillColor=NAVY, textAnchor="middle"))
    d.add(Line(242, 190, 242, 174, strokeColor=MUTED)); d.add(Line(242, 150, 242, 135, strokeColor=MUTED))
    d.add(String(249, 180, "1,N", fontName="Helvetica", fontSize=5.8, fillColor=MUTED)); d.add(String(249, 138, "1,1", fontName="Helvetica", fontSize=5.8, fillColor=MUTED))
    d.add(Ellipse(330, 230, 20, 12, fillColor=colors.white, strokeColor=ORANGE))
    d.add(String(330, 228, "calcule", fontName="Helvetica", fontSize=5.7, fillColor=NAVY, textAnchor="middle"))
    d.add(Line(305, 230, 310, 230, strokeColor=MUTED)); d.add(Line(350, 230, 350, 230, strokeColor=MUTED))
    d.add(Line(330, 218, 286, 135, strokeColor=MUTED))
    d.add(String(305, 238, "1,1", fontName="Helvetica", fontSize=5.8, fillColor=MUTED)); d.add(String(340, 238, "0,N", fontName="Helvetica", fontSize=5.8, fillColor=MUTED))
    d.add(Ellipse(330, 88, 20, 12, fillColor=colors.white, strokeColor=ORANGE))
    d.add(String(330, 86, "déclenche", fontName="Helvetica", fontSize=5.5, fillColor=NAVY, textAnchor="middle"))
    d.add(Line(305, 88, 310, 88, strokeColor=MUTED)); d.add(Line(350, 88, 350, 88, strokeColor=MUTED))
    d.add(String(306, 96, "0,1", fontName="Helvetica", fontSize=5.8, fillColor=MUTED)); d.add(String(341, 96, "1,1", fontName="Helvetica", fontSize=5.8, fillColor=MUTED))
    d.add(String(240, 18, "Le MCD normalise la machine comme entité métier ; l'implémentation actuelle conserve machine_id dans MESURE.", fontName="Helvetica-Oblique", fontSize=6.6, fillColor=MUTED, textAnchor="middle"))
    return d


def deployment_drawing():
    d = Drawing(480, 250)
    title(d, "Diagramme UML de déploiement conteneurisé")
    d.add(Rect(10, 50, 300, 155, rx=8, ry=8, fillColor=colors.white, strokeColor=CYAN, strokeWidth=1.3))
    d.add(String(160, 190, "Hôte Docker", fontName="Helvetica-Bold", fontSize=8, fillColor=TEAL, textAnchor="middle"))
    nodes = [
        (25, 135, 75, 35, "Publisher"), (120, 135, 75, 35, "Redpanda"), (215, 135, 75, 35, "Spark"),
        (25, 75, 75, 35, "FastAPI"), (120, 75, 75, 35, "PostgreSQL"), (215, 75, 75, 35, "Streamlit"),
    ]
    for item in nodes:
        block(d, *item, font=6.8)
    for x1,y1,x2,y2 in [(100,152,120,152),(195,152,215,152),(252,135,158,110),(120,92,100,92),(195,92,215,92)]:
        arrow(d,x1,y1,x2,y2)
    d.add(Rect(340, 95, 125, 80, rx=8, ry=8, fillColor=LIGHT, strokeColor=TEAL, strokeWidth=1.2))
    d.add(String(402, 153, "Poste utilisateur", fontName="Helvetica-Bold", fontSize=8, fillColor=NAVY, textAnchor="middle"))
    d.add(String(402, 130, "Navigateur Web", fontName="Helvetica", fontSize=7, fillColor=NAVY, textAnchor="middle"))
    d.add(String(402, 112, ":8502 / :8001", fontName="Helvetica", fontSize=7, fillColor=MUTED, textAnchor="middle"))
    arrow(d, 340, 135, 290, 92)
    d.add(String(240, 25, "Volumes persistants : données PostgreSQL, état Spark et checkpoints.", fontName="Helvetica", fontSize=7.3, fillColor=MUTED, textAnchor="middle"))
    return d


def metrics_table():
    return styled_table([
        ["Modèle", "Précision", "Rappel", "F1", "AUC-PR", "Fausses alertes"],
        ["Isolation Forest", "0,2506", "0,5067", "0,3354", "0,4609", "2,3746 %"],
        ["PCA temporelle", "0,9691", "0,7833", "0,8664", "0,8029", "0,0392 %"],
    ], widths=[4.2*cm, 2.2*cm, 2.0*cm, 1.8*cm, 2.0*cm, 2.9*cm])


def metrics_chart():
    d = Drawing(470, 225)
    chart = VerticalBarChart()
    chart.x = 45; chart.y = 42; chart.height = 145; chart.width = 380
    chart.data = [(0.2506, 0.5067, 0.3354, 0.4609), (0.9691, 0.7833, 0.8664, 0.8029)]
    chart.categoryAxis.categoryNames = ["Précision", "Rappel", "F1", "AUC-PR"]
    chart.valueAxis.valueMin = 0; chart.valueAxis.valueMax = 1; chart.valueAxis.valueStep = 0.2
    chart.bars[0].fillColor = ORANGE; chart.bars[1].fillColor = TEAL
    chart.barSpacing = 2; chart.groupSpacing = 10
    d.add(chart)
    d.add(Rect(100, 8, 10, 10, fillColor=ORANGE, strokeColor=ORANGE)); d.add(String(115, 9, "Isolation Forest", fontName="Helvetica", fontSize=8, fillColor=MUTED))
    d.add(Rect(250, 8, 10, 10, fillColor=TEAL, strokeColor=TEAL)); d.add(String(265, 9, "PCA temporelle", fontName="Helvetica", fontSize=8, fillColor=MUTED))
    return d


def report_story():
    story = cover_spacer()
    story += toc([
        "Résumé exécutif", "Contexte, problématique et objectifs", "Expression du besoin", "Données et simulation",
        "Architecture et déploiement", "Conception UML et Merise", "Prétraitement et modèles", "Évaluation expérimentale",
        "Application et exploitation", "Qualité, sécurité et limites", "Gestion du projet", "Industrialisation", "Conclusion", "Annexes",
    ])

    story += section("1. Résumé exécutif")
    story += [P("SmartGuard AI est une preuve de concept de surveillance intelligente d'un moteur industriel simulé M-01. La solution collecte six signaux, construit des variables temporelles causales, compare deux méthodes non supervisées, historise les scores et fournit une alerte accompagnée de variables contributives."),]
    story += callout("Résultat principal - Sur le test chronologique de 38 880 observations, la PCA temporelle atteint 0,9691 de précision, 0,7833 de rappel, 0,8664 de F1 et 0,8029 d'AUC-PR, avec 0,0392 % de fausses alertes. Ces chiffres concernent uniquement le simulateur et ne constituent pas une garantie industrielle.")
    story += [P("Le dépôt met en oeuvre deux chemins : un mode local CSV, modèle et SQLite pour une démonstration reproductible, et un mode distribué Redpanda, Spark Structured Streaming et PostgreSQL. FastAPI et Streamlit exposent l'historique et le traitement des alertes.")]
    story += [styled_table([
        ["Élément", "Valeur vérifiée dans le dépôt source"],
        ["Jeu de données", "86 400 observations à une seconde, machine M-01"],
        ["Capteurs", "Température, vibration, pression, puissance, vitesse, temps de cycle"],
        ["Scénarios", "Usure de roulement, refroidissement, fuite, surcharge, perte capteur"],
        ["Variables modèle", "24 : 6 brutes + moyenne, écart type et différence sur 30 points"],
        ["Modèle retenu", "PCA temporelle, seuil choisi sur validation"],
        ["Architecture", "Local SQLite et distribuée Redpanda/Spark/PostgreSQL"],
        ["État", "Prototype intégré ; validation terrain encore nécessaire"],
    ], widths=[4.2*cm, 12.0*cm])]

    story += section("2. Contexte, problématique et objectifs")
    story += subsection("2.1. Contexte industriel")
    story += [P("Une dérive de température, vibration, pression ou charge peut précéder un arrêt ou une perte de cadence. Les seuils fixes restent faciles à expliquer mais ne capturent pas toujours les relations entre plusieurs signaux ni leur évolution temporelle. Une surveillance multivariée permet de détecter une combinaison inhabituelle avant qu'un seuil unitaire ne soit dépassé.")]
    story += subsection("2.2. Problématique")
    story += callout("Comment détecter automatiquement et assez tôt un comportement anormal du moteur M-01, limiter les fausses alertes, expliquer les signaux contributifs et conserver une trace exploitable par la maintenance ?")
    story += subsection("2.3. Objectifs")
    story += bullets([
        "Produire et rejouer une télémétrie industrielle reproductible à une seconde.",
        "Construire les variables sans utiliser d'information future.",
        "Comparer Isolation Forest et PCA temporelle avec une séparation chronologique.",
        "Associer au plus trois variables contributives à chaque alerte.",
        "Historiser mesures, scores, modèle, alertes et changements de statut.",
        "Exposer les résultats par API et tableau de bord.",
        "Conserver un mode local de repli et un chemin distribué démontrable.",
    ])
    story += subsection("2.4. Périmètre")
    story += [styled_table([
        ["Inclus", "Hors périmètre de la version actuelle"],
        ["Simulation, variables temporelles, modèles, score, explication", "Commande automatique d'un automate ou arrêt de sécurité"],
        ["SQLite/PostgreSQL, API, dashboard, conteneurs", "Diagnostic certain d'une pièce défaillante"],
        ["Comparaison mesurée sur données synthétiques", "Garantie de performance sur une usine réelle"],
        ["Gestion open/acknowledged/resolved", "GMAO complète et ordonnancement des interventions"],
    ], widths=[8.1*cm, 8.1*cm])]

    story += section("3. Expression du besoin")
    story += [use_case_drawing()]
    story += subsection("3.1. Acteurs")
    story += [styled_table([
        ["Acteur", "Responsabilité", "Attente principale"],
        ["Opérateur", "Surveille la ligne", "Voir rapidement l'état et les alertes"],
        ["Technicien maintenance", "Analyse et intervient", "Comprendre les signaux contributifs"],
        ["Responsable maintenance", "Priorise et clôture", "Historique, criticité et statut"],
        ["Ingénieur data", "Maintient le pipeline", "Version, qualité, métriques et reproductibilité"],
    ], widths=[4.0*cm, 5.5*cm, 6.7*cm])]
    story += subsection("3.2. Exigences fonctionnelles et non fonctionnelles")
    story += [styled_table([
        ["ID", "Exigence", "Critère de vérification"],
        ["F01", "Ingestion d'une mesure par seconde", "86 400 événements rejouables"],
        ["F02", "Calcul d'un score et d'une criticité", "Score, seuil et bande présents"],
        ["F03", "Explication limitée à trois variables", "Liste contribution dans l'alerte"],
        ["F04", "Cycle de vie d'une alerte", "open, acknowledged, resolved"],
        ["F05", "Consultation via API et dashboard", "Endpoints et vues accessibles"],
        ["NF01", "Reproductibilité", "Graine, versions et commandes documentées"],
        ["NF02", "Traçabilité", "Mesure, modèle et score reliés"],
        ["NF03", "Tolérance de démonstration", "Mode local indépendant du cluster"],
        ["NF04", "Sécurité à préparer", "Secrets, TLS et rôles avant production"],
    ], widths=[1.5*cm, 7.3*cm, 7.4*cm])]

    story += section("4. Données et simulation")
    story += subsection("4.1. Moteur M-01")
    story += [P("M-01 est l'identifiant logique d'un moteur industriel simulé, et non une marque commerciale. Le simulateur représente un moteur entraînant une fonction de production. Ce choix permet de corréler charge électrique, vitesse, vibration, température, pression du procédé et temps de cycle sans prétendre reproduire une référence constructeur précise.")]
    story += subsection("4.2. Dictionnaire des données")
    story += [styled_table([
        ["Champ", "Type / unité", "Signification", "Utilisation modèle"],
        ["timestamp", "datetime", "Temps de l'événement", "Ordre seulement"],
        ["machine_id", "texte", "Identifiant M-01", "Partition seulement"],
        ["temperature_c", "réel / °C", "Échauffement", "Oui"],
        ["vibration_mm_s", "réel / mm/s", "État mécanique", "Oui"],
        ["pressure_bar", "réel / bar", "État du procédé", "Oui"],
        ["power_kw", "réel / kW", "Charge électrique", "Oui"],
        ["speed_rpm", "réel / tr/min", "Régime de rotation", "Oui"],
        ["cycle_time_s", "réel / s", "Cadence", "Oui"],
        ["is_anomaly", "entier", "Vérité terrain simulée", "Non"],
        ["anomaly_type", "texte", "Scénario injecté", "Non"],
        ["scenario_id", "texte", "Identifiant d'épisode", "Non"],
    ], widths=[3.6*cm, 3.0*cm, 6.2*cm, 3.4*cm])]
    story += subsection("4.3. Scénarios d'anomalie")
    story += [styled_table([
        ["Scénario", "Signature simulée", "Risque métier"],
        ["Usure de roulement", "Vibration et température progressent", "Dégradation mécanique"],
        ["Défaillance refroidissement", "Température forte, pression en hausse", "Surchauffe"],
        ["Fuite de pression", "Pression baisse, cycle s'allonge", "Perte de cadence"],
        ["Surcharge moteur", "Puissance et vibration montent, vitesse baisse", "Déclenchement / arrêt"],
        ["Perte capteur", "Valeurs manquantes sur un signal", "Décision non fiable"],
    ], widths=[4.3*cm, 7.5*cm, 4.4*cm])]
    story += subsection("4.4. Limites des données")
    story += bullets([
        "Une seule machine et un seul bloc par scénario dans chaque période concernée.",
        "Même générateur pour apprentissage et test : risque de surévaluation.",
        "Pas de vieillissement réel, de maintenance ni de changement de capteur.",
        "Les étiquettes servent au réglage du seuil et à l'évaluation, jamais comme variables d'entrée.",
    ])

    story += section("5. Architecture et déploiement")
    story += [architecture_drawing()]
    story += subsection("5.1. Mode local")
    story += [P("Le rejeu lit le CSV, produit les mêmes variables causales que le pipeline distribué, charge l'artefact PCA et écrit mesures, scores et alertes dans SQLite. Ce mode est idempotent grâce aux clés timestamp et machine_id.")]
    story += subsection("5.2. Mode distribué")
    story += [P("Le publisher envoie les événements à Redpanda. Spark Structured Streaming conserve les 29 points précédents par machine, calcule les fenêtres de 30 points, applique le même artefact de modèle et stocke les résultats dans PostgreSQL. Les checkpoints et l'état sont persistés dans des volumes Docker.")]
    story += [deployment_drawing()]
    story += subsection("5.3. Choix technologiques")
    story += [styled_table([
        ["Technologie", "Rôle", "Justification"],
        ["Python / Pandas", "Simulation et préparation", "Écosystème data et lisibilité"],
        ["scikit-learn", "IF, PCA, scaling", "Modèles éprouvés et sérialisables"],
        ["Redpanda / Kafka", "Bus d'événements", "Interface Kafka simple à conteneuriser"],
        ["Spark", "Variables en streaming", "Fenêtres, état et montée en charge"],
        ["SQLite / PostgreSQL", "Historique", "Repli local et cible multi-service"],
        ["FastAPI", "API REST", "Validation de schéma et OpenAPI"],
        ["Streamlit", "Supervision", "Prototype visuel rapide"],
        ["Docker Compose", "Déploiement", "Reproductibilité des services"],
    ], widths=[4.2*cm, 4.2*cm, 7.8*cm])]

    story += section("6. Conception UML et Merise")
    story += [class_drawing(), P("Le diagramme de classes isole la simulation, l'événement, le détecteur, la persistance et le cycle de vie de l'alerte. Il s'agit d'une vue de conception : certaines structures Python sont des fonctions ou des dictionnaires plutôt que des classes formelles.")]
    story += [sequence_drawing()]
    story += [mcd_drawing()]
    story += subsection("6.1. Passage du MCD au schéma logique")
    story += [styled_table([
        ["Table", "Clé", "Relations principales"],
        ["model_versions", "(model_kind, artifact_version)", "1,N avec scores"],
        ["measurements", "id ; unique(timestamp, machine_id)", "1,N avec scores"],
        ["scores", "id ; unique(mesure, modèle, version)", "N,1 mesure ; N,1 modèle ; 0,1 alerte"],
        ["alerts", "id ; unique(score_id)", "1,1 score ; statut et dates"],
    ], widths=[3.6*cm, 5.5*cm, 7.1*cm])]

    story += section("7. Prétraitement et modèles")
    story += subsection("7.1. Variables temporelles")
    story += [P("Pour chacun des six capteurs, le modèle reçoit la valeur brute, la moyenne glissante sur 30 points, l'écart type glissant et la différence au point précédent. Le total est de 24 variables. Les valeurs manquantes sont imputées par la médiane et accompagnées d'indicateurs de manque internes au pipeline.")]
    story += subsection("7.2. Isolation Forest")
    story += [P("Isolation Forest isole les observations rares à l'aide d'arbres aléatoires. Il constitue une référence non supervisée robuste et peu coûteuse, mais son score exploite moins directement la structure corrélée des capteurs.")]
    story += subsection("7.3. PCA temporelle")
    story += [P("La PCA apprend un sous-espace du fonctionnement observé. L'erreur quadratique entre le point transformé et sa reconstruction devient le score d'anomalie. Une combinaison inhabituelle de température, vibration, puissance et vitesse produit alors une erreur élevée même si chaque signal reste proche de sa plage habituelle.")]
    story += subsection("7.4. Choix du seuil et explicabilité")
    story += [P("Le seuil est sélectionné sur la période de validation en maximisant le F1. Pour la PCA, les résidus de reconstruction sont agrégés par capteur puis les trois contributions les plus élevées sont attachées à l'alerte. Elles orientent l'inspection mais ne prouvent pas une causalité physique.")]

    story += section("8. Évaluation expérimentale")
    story += subsection("8.1. Séparation chronologique")
    story += [styled_table([
        ["Période", "Lignes", "Anomalies", "Scénarios"],
        ["Apprentissage", "30 240", "600", "Usure roulement, refroidissement"],
        ["Validation", "17 280", "300", "Fuite de pression"],
        ["Test", "38 880", "600", "Surcharge moteur, perte capteur"],
    ], widths=[3.4*cm, 2.8*cm, 2.8*cm, 7.2*cm])]
    story += [P("La séparation conserve l'ordre temporel. Les métriques finales utilisent uniquement le test. L'AUC-PR est privilégiée avec le F1 car les anomalies sont minoritaires.")]
    story += subsection("8.2. Résultats")
    story += [metrics_table(), metrics_chart()]
    story += [P("La PCA temporelle détecte 296 des 300 lignes de surcharge et 174 des 300 lignes de perte capteur, avec 15 fausses alertes parmi 38 280 lignes normales. Isolation Forest détecte les 300 lignes de surcharge mais seulement 4 lignes de perte capteur et produit 909 fausses alertes.")]
    story += subsection("8.3. Interprétation")
    story += bullets([
        "La PCA gagne 0,5310 point de F1 par rapport à Isolation Forest.",
        "Le rappel de 0,7833 signifie que 130 anomalies sur 600 restent non détectées.",
        "La perte capteur est le principal point faible et nécessite une règle dédiée de qualité de données.",
        "Le faible taux de fausses alertes est encourageant mais spécifique à ce simulateur.",
        "La validation doit être répétée sur plusieurs graines, positions d'événements et machines.",
    ])

    story += section("9. Application et exploitation")
    story += subsection("9.1. Tableau de bord de supervision")
    story += [P("La capture suivante provient de l'exécution locale réelle du dépôt source après génération, entraînement et rejeu des 86 400 observations. Elle confirme la cohérence entre le rapport et la plateforme : 86 400 mesures, 86 400 scores, 833 alertes ouvertes et une version du modèle PCA temporelle."), report_screenshot(
        "smartguard_dashboard.png",
        "Figure 9.1 - Dashboard Streamlit exécuté localement : indicateurs, mesures récentes et scores d'anomalie.",
    )]
    story += [P("Les courbes affichées correspondent aux dernières mesures du rejeu. La ligne de seuil reste constante tandis que le score d'anomalie varie. Cette vue permet à l'opérateur de vérifier rapidement la disponibilité des données et l'état récent de M-01.")]
    story.append(PageBreak())
    story += subsection("9.2. Documentation interactive de l'API")
    story += [P("FastAPI produit automatiquement une documentation OpenAPI. La capture présente les routes de santé, synthèse, mesures, alertes, modèles et mise à jour du statut d'une alerte."), report_screenshot(
        "smartguard_api_swagger.png",
        "Figure 9.2 - Documentation Swagger/OpenAPI de SmartGuard AI.",
    )]
    story += [styled_table([
        ["Méthode", "Route", "Rôle"],
        ["GET", "/health", "Santé du service"],
        ["GET", "/summary", "Compteurs globaux"],
        ["GET", "/measurements", "Historique des mesures et scores"],
        ["GET", "/alerts", "Boîte d'alertes"],
        ["GET", "/models", "Versions de modèle"],
        ["PATCH", "/alerts/{id}", "Acquitter ou résoudre"],
    ], widths=[2.2*cm, 5.4*cm, 8.6*cm])]
    story += subsection("9.3. Criticité")
    story += [styled_table([
        ["Rapport score / seuil", "Niveau", "Action recommandée"],
        ["< 1,5", "low", "Vérifier le contexte"],
        [">= 1,5", "medium", "Inspection planifiée"],
        [">= 2,0", "high", "Prioriser la maintenance"],
        [">= 3,0", "critical", "Contrôle immédiat selon procédure"],
    ], widths=[4.5*cm, 3.2*cm, 8.5*cm])]
    story += [P("Ces niveaux sont des règles de démonstration. En exploitation, ils doivent être validés avec la maintenance et liés aux procédures de sécurité existantes.")]

    story += section("10. Qualité, sécurité et limites")
    story += subsection("10.1. Tests et qualité")
    story += [styled_table([
        ["Zone", "Contrôle présent", "Extension recommandée"],
        ["Modèles", "Exclusion des labels, ordre chronologique, valeurs manquantes", "Tests multi-graines"],
        ["API", "Endpoints et mise à jour de statut", "Authentification et concurrence"],
        ["Historique", "Idempotence et relations", "Panne/reprise PostgreSQL"],
        ["Streaming", "État causal entre micro-lots", "Test d'intégration Kafka en CI"],
        ["Dashboard", "Réponses API corrigées", "Tests visuels et accessibilité"],
    ], widths=[3.0*cm, 7.1*cm, 6.1*cm])]
    story += subsection("10.2. Sécurité")
    story += bullets([
        "Remplacer les identifiants Docker de démonstration par un gestionnaire de secrets.",
        "Activer TLS entre clients, API, broker et base.",
        "Ajouter authentification et contrôle d'accès par rôle.",
        "Journaliser les changements de statut avec identité de l'utilisateur.",
        "Segmenter le réseau industriel et ne jamais connecter directement le prototype à un automate.",
        "Définir sauvegarde, rétention, restauration et supervision des services.",
    ])
    story += subsection("10.3. Risques")
    story += [styled_table([
        ["Risque", "Impact", "Probabilité", "Traitement"],
        ["Données synthétiques trop simples", "Élevé", "Élevée", "Jeu public puis pilote réel"],
        ["Perte capteur mal détectée", "Élevé", "Moyenne", "Règle qualité dédiée"],
        ["Fausse alerte", "Moyen", "Faible sur le test", "Persistance et calibration"],
        ["Cluster indisponible", "Moyen", "Moyenne", "Mode local de repli"],
        ["Explication surinterprétée", "Élevé", "Moyenne", "Vocabulaire contributif"],
        ["Secrets de démonstration", "Élevé", "Élevée", "Vault, rotation, TLS"],
    ], widths=[4.7*cm, 2.4*cm, 3.2*cm, 5.9*cm])]

    story += section("11. Gestion du projet")
    story += subsection("11.1. Lots et livrables")
    story += [styled_table([
        ["Lot", "Livrable", "Critère de clôture"],
        ["Cadrage", "Besoin, périmètre, architecture", "Validation des acteurs et exigences"],
        ["Données", "Simulateur et dictionnaire", "86 400 lignes reproductibles"],
        ["IA", "Comparaison IF/PCA", "Métriques et seuil traçables"],
        ["Plateforme", "Streaming, stockage, API", "Rejeu complet sans doublons"],
        ["Interface", "Dashboard et cycle alerte", "Consultation et mise à jour"],
        ["Qualité", "Tests, conteneurs, rapport", "Procédure reproductible"],
    ], widths=[3.0*cm, 6.0*cm, 7.2*cm])]
    story += subsection("11.2. Traçabilité")
    story += [styled_table([
        ["Exigence", "Composant", "Preuve"],
        ["F01", "Simulator / publisher", "Dataset et publication 86 400 lignes"],
        ["F02", "AnomalyDetector / alerting", "Score, seuil, criticité"],
        ["F03", "explain_top", "Trois contributions maximum"],
        ["F04", "HistoryStore / API", "PATCH et dates de statut"],
        ["F05", "FastAPI / Streamlit", "Routes et interface"],
        ["NF01-03", "scripts / Docker Compose", "Modes local et distribué"],
    ], widths=[2.5*cm, 5.5*cm, 8.2*cm])]

    story += section("12. Plan d'industrialisation")
    story += [styled_table([
        ["Étape", "Objectif", "Décision de passage"],
        ["1. Robustesse simulation", "10+ graines et positions", "Intervalle de confiance stable"],
        ["2. Données publiques", "Tester un benchmark industriel", "Performance comparable"],
        ["3. Pilote instrumenté", "Une machine sans commande", "Alertes validées par techniciens"],
        ["4. Sécurité et SRE", "TLS, rôles, sauvegarde, supervision", "Revue sécurité réussie"],
        ["5. Multi-machines", "Partitionnement, charge, latence", "SLA p95 respecté"],
        ["6. Exploitation", "GMAO, dérive, réentraînement", "Gouvernance approuvée"],
    ], widths=[3.8*cm, 7.0*cm, 5.4*cm])]
    story += bullets([
        "Définir avec la maintenance le coût d'un faux négatif et d'un faux positif.",
        "Séparer l'alerte de qualité capteur de l'alerte de comportement machine.",
        "Mesurer les latences p50, p95 et p99 ainsi que la disponibilité.",
        "Versionner données, code, paramètres, modèle, seuil et décision d'approbation.",
        "Surveiller la dérive des signaux et du taux d'alertes par machine.",
    ])

    story += section("13. Conclusion")
    story += [P("SmartGuard AI démontre une chaîne cohérente depuis la télémétrie jusqu'à l'alerte exploitable. Le dépôt fourni apporte des preuves concrètes : simulateur, variables causales, deux modèles comparés, stockage relationnel, API, interface, deux modes de déploiement et résultats chiffrés."), P("La PCA temporelle est le meilleur choix pour ce banc, avec un F1 de 0,8664 et seulement 15 fausses alertes sur la période de test. Le principal point faible reste la perte capteur, dont 126 lignes sur 300 ne sont pas détectées. La conclusion responsable est donc de retenir la PCA pour la démonstration, d'ajouter une règle de qualité dédiée et de poursuivre par une validation sur données réelles.")]

    story.append(PageBreak())
    story += section("Annexe A - Commandes de reproduction")
    for command in [
        "python scripts/generate_data.py --duration 86400 --seed 42",
        "python scripts/validate_data.py",
        "python scripts/create_features.py",
        "python scripts/evaluate_models.py",
        "python scripts/replay_csv.py",
        "python -m uvicorn src.api.main:app --reload",
        "python -m streamlit run app/dashboard.py",
        "docker compose --profile distributed up --build",
        "python -m pytest -q",
    ]:
        story += callout(command)
    story += section("Annexe B - Structure du dépôt source")
    story += [styled_table([
        ["Chemin", "Contenu"],
        ["src/simulator/", "Génération des signaux et scénarios"],
        ["src/features/", "Variables temporelles"],
        ["src/models/", "Détection et criticité"],
        ["src/storage/", "SQLite/PostgreSQL et cycle des alertes"],
        ["src/api/", "API FastAPI"],
        ["app/", "Dashboard Streamlit"],
        ["scripts/", "Données, évaluation, rejeu et streaming"],
        ["docs/ et reports/", "Architecture et métriques"],
        ["tests/", "Tests automatisés"],
    ], widths=[5.0*cm, 11.2*cm])]
    story += section("Annexe C - Glossaire")
    story += [styled_table([
        ["Terme", "Définition"],
        ["Anomalie", "Observation incompatible avec le comportement appris"],
        ["AUC-PR", "Aire sous la courbe précision-rappel"],
        ["F1", "Moyenne harmonique précision-rappel"],
        ["PCA", "Analyse en composantes principales"],
        ["Isolation Forest", "Méthode d'isolement des observations rares"],
        ["Variable causale", "Variable calculée sans information future"],
        ["MCD", "Modèle conceptuel de données Merise"],
        ["Idempotence", "Un rejeu ne crée pas de doublon"],
        ["Checkpoint", "État persistant d'un traitement streaming"],
    ], widths=[4.0*cm, 12.2*cm])]
    story += section("Annexe D - Références du projet")
    story += bullets([
        "Dépôt source analysé : https://github.com/flamekk/pic, branche main, commit 5bcad54.",
        "Documentation officielle scikit-learn : PCA, Isolation Forest et métriques.",
        "Documentation officielle Apache Spark Structured Streaming.",
        "Documentation officielle Redpanda/Kafka, FastAPI, Streamlit, PostgreSQL et Docker Compose.",
        "Fiche PIC 5A Big Data & IA fournie par HESTIM.",
    ])
    return story


def build():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    target = OUTPUT / "SmartGuard_Rapport_V2_Enrichi_Avec_Captures.pdf"
    doc = AcademicReportDoc(
        target,
        "Rapport final global enrichi",
        "Architecture, UML, MCD, intelligence artificielle et industrialisation",
    )
    doc.build(report_story())
    print(target)


if __name__ == "__main__":
    build()
