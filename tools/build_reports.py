from __future__ import annotations

import json
from pathlib import Path

from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    LongTable,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf"
TMP = ROOT / "tmp" / "pdfs"

NAVY = colors.HexColor("#12304A")
TEAL = colors.HexColor("#0E7C86")
CYAN = colors.HexColor("#39B7C4")
ORANGE = colors.HexColor("#F08A4B")
LIGHT = colors.HexColor("#F3F7F8")
MUTED = colors.HexColor("#5E7180")


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("Title", parent=base["Title"], fontName="Helvetica-Bold", fontSize=26, leading=31, textColor=colors.white, alignment=TA_LEFT, spaceAfter=12),
        "cover_sub": ParagraphStyle("CoverSub", parent=base["Normal"], fontName="Helvetica", fontSize=14, leading=20, textColor=colors.white),
        "h1": ParagraphStyle("H1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=NAVY, spaceBefore=12, spaceAfter=8, keepWithNext=True),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=TEAL, spaceBefore=9, spaceAfter=5, keepWithNext=True),
        "body": ParagraphStyle("Body", parent=base["BodyText"], fontName="Helvetica", fontSize=9.4, leading=13.2, textColor=colors.HexColor("#21323D"), alignment=TA_JUSTIFY, spaceAfter=6),
        "bullet": ParagraphStyle("Bullet", parent=base["BodyText"], fontName="Helvetica", fontSize=9.2, leading=12.7, leftIndent=14, firstLineIndent=-8, bulletIndent=3, spaceAfter=3),
        "small": ParagraphStyle("Small", parent=base["BodyText"], fontName="Helvetica", fontSize=7.6, leading=10, textColor=MUTED),
        "box": ParagraphStyle("Box", parent=base["BodyText"], fontName="Helvetica-Bold", fontSize=10.2, leading=14, textColor=NAVY, leftIndent=8, rightIndent=8, spaceBefore=6, spaceAfter=6),
        "toc": ParagraphStyle("TOC", parent=base["BodyText"], fontName="Helvetica", fontSize=10, leading=17, textColor=NAVY, leftIndent=10),
    }


STY = styles()


def P(text: str, style: str = "body") -> Paragraph:
    return Paragraph(text, STY[style])


def bullets(items: list[str]):
    return [P(f"- {item}", "bullet") for item in items]


def section(title: str):
    return [P(title, "h1")]


def subsection(title: str):
    return [P(title, "h2")]


def callout(text: str):
    table = Table([[P(text, "box")]], colWidths=[16.2 * cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.8, CYAN),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return [table, Spacer(1, 8)]


def styled_table(data, widths=None, repeat_rows=1, font_size=7.6):
    parsed = [[P(str(cell), "small") for cell in row] for row in data]
    table = LongTable(parsed, colWidths=widths, repeatRows=repeat_rows, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), font_size),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C6D3D8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table


def architecture_drawing():
    drawing = Drawing(480, 205)
    blocks = [
        (8, 125, 74, 42, "Simulateur\ncapteurs"),
        (102, 125, 74, 42, "Kafka /\nRedpanda"),
        (196, 125, 82, 42, "Fenêtres\n30 secondes"),
        (300, 125, 82, 42, "PCA\ntemporelle"),
        (398, 125, 74, 42, "Score et\nexplication"),
        (300, 38, 82, 42, "Historique\nSQL"),
        (196, 38, 82, 42, "API\nFastAPI"),
        (102, 38, 74, 42, "Dashboard\nStreamlit"),
    ]
    for x, y, w, h, label in blocks:
        drawing.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=LIGHT, strokeColor=TEAL, strokeWidth=1.2))
        lines = label.split("\n")
        for index, line in enumerate(lines):
            drawing.add(String(x + w / 2, y + h / 2 + 4 - index * 11, line, fontName="Helvetica-Bold", fontSize=7.5, fillColor=NAVY, textAnchor="middle"))
    for x1, y1, x2, y2 in [(82,146,102,146),(176,146,196,146),(278,146,300,146),(382,146,398,146),(435,125,341,80),(300,59,278,59),(196,59,176,59)]:
        drawing.add(Line(x1, y1, x2, y2, strokeColor=MUTED, strokeWidth=1.4))
    drawing.add(String(240, 188, "Architecture logique et chemin de la donnée", fontName="Helvetica-Bold", fontSize=11, fillColor=NAVY, textAnchor="middle"))
    return drawing


def metrics_table():
    return styled_table(
        [
            ["Modèle", "Précision", "Rappel", "F1", "AUC-PR", "Fausses alertes"],
            ["Isolation Forest", "0,6308", "0,6833", "0,6560", "0,6120", "10,00 %"],
            ["PCA temporelle", "0,7949", "0,7750", "0,7848", "0,7145", "5,00 %"],
            ["Modèle retenu", "0,7949", "0,7750", "0,7848", "0,7121", "5,00 %"],
        ],
        widths=[4.0*cm, 2.1*cm, 2.0*cm, 1.7*cm, 2.0*cm, 2.8*cm],
    )


def metrics_chart():
    d = Drawing(470, 230)
    chart = VerticalBarChart()
    chart.x = 45
    chart.y = 35
    chart.height = 150
    chart.width = 380
    chart.data = [(0.6308, 0.6833, 0.6560, 0.6120), (0.7949, 0.7750, 0.7848, 0.7145)]
    chart.categoryAxis.categoryNames = ["Précision", "Rappel", "F1", "AUC-PR"]
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = 1
    chart.valueAxis.valueStep = 0.2
    chart.bars[0].fillColor = ORANGE
    chart.bars[1].fillColor = TEAL
    chart.barSpacing = 2
    chart.groupSpacing = 10
    d.add(chart)
    d.add(Rect(95, 5, 10, 10, fillColor=ORANGE, strokeColor=ORANGE))
    d.add(String(110, 6, "Isolation Forest", fontName="Helvetica", fontSize=8, fillColor=MUTED))
    d.add(Rect(245, 5, 10, 10, fillColor=TEAL, strokeColor=TEAL))
    d.add(String(260, 6, "PCA temporelle", fontName="Helvetica", fontSize=8, fillColor=MUTED))
    return d


VALIDATION_ROWS = [
    ["Objectif", "Version", "Résultat observé", "Écart", "Correction / décision"],
    ["Génération déterministe", "data-v1", "6 000 lignes, cinq types d'anomalies", "Aucun", "Graine 42 conservée"],
    ["Prétraitement causal", "feat-v1", "42 variables, aucune valeur manquante", "Aucun", "Fenêtre de 30 s"],
    ["Comparaison", "model-v1", "PCA : F1 test 0,7848", "IF : F1 0,6560", "PCA retenue"],
    ["Bout en bout", "app-v1", "3 tests automatisés réussis", "Aucun", "Test conservé en CI"],
    ["Capteur absent", "app-v1", "Imputation et indicateur actifs", "Alertes groupées", "Temporisation à ajouter"],
]


class ReportDoc(BaseDocTemplate):
    def __init__(self, filename: Path, cover_title: str, cover_subtitle: str):
        super().__init__(str(filename), pagesize=A4, leftMargin=2.2*cm, rightMargin=2.2*cm, topMargin=2.0*cm, bottomMargin=1.8*cm, title=f"SmartGuard AI - {cover_title}", author="Equipe SmartGuard AI")
        self.cover_title = cover_title
        self.cover_subtitle = cover_subtitle
        body = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[body], onPage=self.draw_cover, autoNextPageTemplate="body"),
            PageTemplate(id="body", frames=[body], onPage=self.draw_body),
        ])

    def draw_cover(self, canvas, doc):
        width, height = A4
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0, 0, width, height, fill=1, stroke=0)
        canvas.setFillColor(CYAN)
        canvas.rect(0, height-22, width, 22, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica", 11)
        canvas.drawString(2.2*cm, height-2.0*cm, "HESTIM - Cycle Ingénieur 5A Big Data & IA")
        canvas.setFont("Helvetica-Bold", 30)
        canvas.drawString(2.2*cm, height-8.1*cm, "SMARTGUARD AI")
        canvas.setFont("Helvetica", 14)
        canvas.drawString(2.2*cm, height-9.1*cm, "Détection intelligente et explicable des anomalies de production")
        canvas.setFillColor(CYAN)
        canvas.rect(2.2*cm, height-10.2*cm, 5.0*cm, 0.12*cm, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 20)
        canvas.drawString(2.2*cm, height-13.2*cm, self.cover_title)
        canvas.setFont("Helvetica", 12)
        canvas.drawString(2.2*cm, height-14.0*cm, self.cover_subtitle)
        canvas.setFont("Helvetica", 9)
        for idx, line in enumerate(["Équipe : à compléter", "Membres : à compléter", "Encadrant : à compléter", "Année universitaire 2026-2027"]):
            canvas.drawString(2.2*cm, 3.5*cm-idx*0.5*cm, line)
        canvas.restoreState()

    def draw_body(self, canvas, doc):
        width, height = A4
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D7E2E6"))
        canvas.line(2.2*cm, height-1.45*cm, width-2.2*cm, height-1.45*cm)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(2.2*cm, height-1.15*cm, "SMARTGUARD AI")
        canvas.drawRightString(width-2.2*cm, height-1.15*cm, self.cover_title)
        canvas.drawCentredString(width/2, 0.95*cm, f"{doc.page - 1}")
        canvas.restoreState()


def cover_spacer():
    return [Spacer(1, 22.5*cm), PageBreak()]


def toc(items: list[str]):
    story = [P("Sommaire", "h1")]
    story.extend(P(f"{index}. {item}", "toc") for index, item in enumerate(items, 1))
    story.append(PageBreak())
    return story


def report_one():
    story = cover_spacer() + toc(["Mission", "Processus industriel", "Exigences", "Architecture", "Planning", "Responsabilités", "Risques", "Validation"])
    story += section("1. Synthèse de la mission")
    story += callout("Décision de cadrage - SmartGuard AI supervisera le moteur M-01 d'une ligne d'embouteillage simulée. Le produit détecte les dérives, explique les signaux contributifs et conserve l'historique des alertes.")
    story += [P("Le cas est autonome et reproductible. Aucun accès à une usine réelle ou à des données confidentielles n'est requis. Le générateur combine régime cyclique, bruit capteur, changement d'équipe et anomalies contrôlées."),]
    story += section("2. Processus industriel et utilisateurs")
    story += [P("Le moteur M-01 entraîne une partie de la ligne. Six capteurs décrivent son état. L'opérateur suit la ligne, le responsable maintenance priorise l'intervention, et l'ingénieur data garantit la traçabilité du score."), styled_table([
        ["Anomalie", "Signature simulée", "Risque"],
        ["Usure de roulement", "Vibration et température progressent", "Arrêt mécanique"],
        ["Refroidissement", "Température et pression augmentent", "Surchauffe"],
        ["Fuite de pression", "Pression baisse, cycle s'allonge", "Perte de cadence"],
        ["Surcharge moteur", "Puissance et vibration augmentent, vitesse baisse", "Déclenchement"],
        ["Perte capteur", "Valeurs absentes ou incohérentes", "Décision non fiable"],
    ], widths=[4.0*cm, 8.0*cm, 4.2*cm])]
    story += section("3. Objectifs et critères d'acceptation")
    story += bullets([
        "Ingérer ou rejouer au moins une mesure par seconde.",
        "Historiser mesures, scores, alertes, explications et version du modèle.",
        "Comparer deux modèles sur une séparation temporelle 60/20/20.",
        "Mesurer précision, rappel, F1, AUC-PR et taux de fausses alertes.",
        "Démarrer le scénario local avec une commande et fournir Docker Compose.",
        "Réussir les tests du générateur, des variables et de la chaîne complète.",
    ])
    story += section("4. Architecture cible") + [architecture_drawing(), P("Le mode local utilise CSV et SQLite. Le chemin distribué utilise Kafka/Redpanda, Spark et PostgreSQL. L'API et le tableau de bord restent identiques dans les deux modes.")]
    story += section("5. Planning par jalon")
    story += [styled_table([
        ["Période", "Objectif", "Preuve"],
        ["Séance 1", "Cadrage, architecture, backlog", "Rapport 1 et dépôt"],
        ["Avant S2", "Données, ingestion, premier modèle", "Pipeline et métriques initiales"],
        ["Avant S3", "Streaming, comparaison, interface", "Chaîne quasi complète"],
        ["Avant S4", "Stabilisation et répétition", "Version candidate"],
        ["Séance 4", "Démonstration et défense", "Rapport final et support"],
    ], widths=[3.0*cm, 7.0*cm, 6.2*cm])]
    story += section("6. Responsabilités")
    story += [styled_table([
        ["Activité", "Chef projet", "Data engineer", "Data scientist", "App/ML"],
        ["Cadrage et risques", "A/R", "C", "C", "C"],
        ["Ingestion et stockage", "C", "A/R", "C", "C"],
        ["Modèles et métriques", "C", "C", "A/R", "R"],
        ["API et interface", "C", "C", "C", "A/R"],
        ["Tests et documentation", "A", "R", "R", "R"],
    ], widths=[4.6*cm, 2.8*cm, 3.2*cm, 3.2*cm, 2.4*cm])]
    story += section("7. Risques")
    story += [styled_table([
        ["Risque", "Conséquence", "Réponse"],
        ["Données trop faciles", "Métriques artificielles", "Bruit, dérive et séparation temporelle"],
        ["Services lourds", "Démonstration instable", "Mode local de secours"],
        ["Fausses alertes", "Perte de confiance", "Seuil validé et niveaux de criticité"],
        ["Explication affirmative", "Mauvaise décision", "Parler de contributions observées"],
    ], widths=[4.2*cm, 5.0*cm, 7.0*cm])]
    story += section("8. Journal de validation") + [styled_table(VALIDATION_ROWS, widths=[3.2*cm, 2.2*cm, 4.2*cm, 3.0*cm, 3.6*cm])]
    story += section("9. Décision attendue au Go/noGo")
    story += [P("Le jalon doit confirmer le contrat de données, l'architecture, le pipeline de stockage et un premier modèle mesuré. Les actions prioritaires sont l'automatisation du scénario local, la matérialisation des métriques et le test d'une perte de capteur.")]
    return story


def report_two():
    story = cover_spacer() + toc(["Avis Go/noGo", "Avancement", "Données", "Architecture", "Modèles", "Reproductibilité", "Actions"])
    story += section("1. Avis proposé") + callout("GO avec actions ciblées - La chaîne locale génère, prépare, entraîne, détecte, explique et historise les données en une commande. Le streaming et l'interface restent à stabiliser.")
    story += section("2. Avancement par lot")
    story += [styled_table([
        ["Lot", "Preuve", "État", "Reste à faire"],
        ["Données", "6 000 mesures, cinq anomalies", "Terminé", "Dérive prolongée"],
        ["Prétraitement", "42 variables causales", "Terminé", "Latence en flux"],
        ["Modèles", "Isolation Forest et PCA", "Terminé", "Analyse par anomalie"],
        ["Stockage", "CSV, JSONL, SQLite", "Terminé", "PostgreSQL"],
        ["Streaming", "Producteur et consommateur", "En cours", "Test Redpanda"],
        ["Restitution", "Contrat API", "En cours", "Dashboard final"],
    ], widths=[3.1*cm, 5.6*cm, 2.4*cm, 5.1*cm])]
    story += section("3. Données et contrôle qualité")
    story += [P("Chaque seconde contient un horodatage UTC, la machine, six capteurs et l'étiquette réservée à l'évaluation. L'imputation causale et l'indicateur de manque précèdent les moyennes et écarts types sur 5 et 30 secondes."), P("La séparation chronologique affecte 3 600 mesures à l'apprentissage, 1 200 à la validation et 1 200 au test. Seules les observations normales entraînent les modèles.")]
    story += section("4. Architecture réalisée") + [architecture_drawing(), P("Le même artefact de modèle alimente le mode local et le consommateur streaming, ce qui réduit l'écart entre l'expérience et la démonstration.")]
    story += section("5. Premier modèle et comparaison")
    story += [P("Isolation Forest sert de référence. La PCA temporelle apprend les corrélations normales des 42 variables et utilise l'erreur de reconstruction. Les seuils maximisent le F1 sur la validation."), metrics_table(), metrics_chart(), P("La PCA gagne 0,1288 point de F1 et réduit de moitié le taux de fausses alertes sur le test. Les données restent simulées ; la généralisation industrielle n'est pas démontrée.")]
    story += section("6. Reproductibilité")
    story += bullets([
        "Commande unique : python scripts/run_local_demo.py --samples 6000.",
        "Graine aléatoire 42 et configuration centralisée.",
        "Artefact Joblib, métriques JSON et résultats CSV/JSONL/SQLite.",
        "Dockerfile, Docker Compose et trois tests automatisés.",
    ])
    story += section("7. Journal de validation") + [styled_table(VALIDATION_ROWS, widths=[3.2*cm, 2.2*cm, 4.2*cm, 3.0*cm, 3.6*cm])]
    story += section("8. Actions avant la mi-parcours")
    story += bullets([
        "Exécuter le producteur et le consommateur avec Redpanda.",
        "Instrumenter la latence entre événement et alerte.",
        "Finaliser l'API, le tableau de bord et l'historique.",
        "Tester flux interrompu, capteur absent et dérive lente.",
        "Préparer le scénario final et son repli local.",
    ])
    return story


def report_three():
    story = cover_spacer() + toc(["État intégré", "Temps réel", "Modèles", "Dashboard", "Robustesse", "Tests", "Stabilisation"])
    story += section("1. État de la chaîne intégrée") + callout("Chaîne quasi complète - Le mode local est stable et testé. Kafka/Redpanda, Spark, l'API, Streamlit et Docker Compose sont implémentés. La répétition et la mesure de latence restent prioritaires.")
    story += section("2. Traitement temps réel et montée en charge")
    story += [P("Le producteur rejoue les événements dans factory.telemetry. Le consommateur conserve trente secondes d'historique, calcule le score et écrit l'alerte. Le partitionnement par machine et les groupes de consommateurs autorisent la montée en charge."), architecture_drawing(), P("Spark Structured Streaming fournit un chemin optionnel avec fenêtres, watermark et checkpoints. Le mode local reste la référence de démonstration reproductible.")]
    story += section("3. Modèles et explicabilité")
    story += [metrics_table(), P("Le score retenu correspond à la PCA temporelle. L'explication classe les écarts robustes des capteurs et retourne au plus trois contributions. Elle décrit les signaux observés sans affirmer une cause physique.")]
    story += section("4. Tableau de bord et criticité")
    story += [P("L'interface montre le volume, le nombre d'alertes, les alertes critiques et le score maximal. Une courbe rapproche température, vibration et score. L'historique expose l'horodatage, la sévérité et l'explication."), styled_table([
        ["Score", "État", "Action opérateur"],
        ["< 1,00", "Normal", "Surveillance habituelle"],
        ["1,00 à 1,35", "Warning", "Vérifier le contexte et les capteurs"],
        [">= 1,35", "Critical", "Prioriser le contrôle maintenance"],
    ], widths=[3.5*cm, 4.0*cm, 8.7*cm])]
    story += section("5. Robustesse")
    story += [styled_table([
        ["Cas limite", "Comportement", "Preuve ou limite"],
        ["Valeur manquante", "Imputation et indicateur", "sensor_dropout"],
        ["Flux interrompu", "Reprise au prochain message", "Temporisation UI à ajouter"],
        ["Valeur aberrante", "Score et contribution élevés", "Injections multivariées"],
        ["Dérive lente", "Score croissant", "bearing_wear"],
        ["Base indisponible", "Erreur journalisée", "Retry à finaliser"],
    ], widths=[4.0*cm, 6.0*cm, 6.2*cm])]
    story += section("6. Tests et reproductibilité")
    story += [P("Trois tests automatisés couvrent la déterminisme des données, les variables sans valeur manquante et le parcours jusqu'à SQLite. La dernière exécution a réussi les trois tests."), styled_table(VALIDATION_ROWS, widths=[3.2*cm, 2.2*cm, 4.2*cm, 3.0*cm, 3.6*cm])]
    story += section("7. Plan de stabilisation")
    story += bullets([
        "Répéter le scénario de soutenance avec chronométrage.",
        "Capturer latences p50 et p95 du chemin streaming.",
        "Tester l'indisponibilité de la base et la reprise.",
        "Valider le déploiement sur une machine vierge.",
        "Figer la version candidate et les supports.",
    ])
    return story


def final_report():
    story = cover_spacer()
    story += [P("Résumé", "h1"), P("SmartGuard AI surveille un moteur de ligne d'embouteillage simulée. La solution génère ou rejoue la télémétrie, construit des variables temporelles, compare deux modèles, explique les alertes et conserve leur historique. La PCA temporelle atteint un F1 de 0,7848 avec 5,00 % de fausses alertes sur le test chronologique."), P("Les résultats valident une preuve de concept. Ils ne justifient pas un déploiement industriel sans calibration sur données réelles, définition du coût métier des erreurs et phase pilote."), PageBreak()]
    story += toc(["Contexte", "Données", "Architecture", "Modèles", "Évaluation", "Application", "Industrialisation", "Gestion", "Recommandations", "Conclusion", "Annexes"])
    chapters = [
        ("1. Contexte et besoin métier", [
            "L'arrêt non planifié perturbe la cadence et mobilise la maintenance. Le sujet demande une chaîne complète, depuis les capteurs jusqu'à une alerte explicable. Le cas retenu concerne le moteur M-01 d'une ligne d'embouteillage.",
            "L'opérateur surveille la ligne, le responsable maintenance priorise les interventions et l'ingénieur data maintient la chaîne. Le produit ne pilote aucun automate et conserve la validation humaine.",
        ]),
        ("2. Objectifs et critères de succès", [
            "Traiter une mesure par seconde, conserver l'historique et comparer au moins deux méthodes sur un découpage temporel.",
            "Mesurer précision, rappel, F1, AUC-PR et fausses alertes. Chaque alerte doit comporter une criticité et au plus trois contributions de capteurs.",
            "Fournir un mode local à une commande, un chemin distribué, une API, une interface, des tests et la documentation de reproduction.",
        ]),
    ]
    for title, paragraphs in chapters:
        story += section(title) + [P(text) for text in paragraphs]

    story += section("3. Données et simulation")
    story += [styled_table([
        ["Champ", "Unité", "Rôle"],
        ["temperature_c", "°C", "Échauffement"],
        ["vibration_mm_s", "mm/s", "État mécanique"],
        ["pressure_bar", "bar", "État pneumatique"],
        ["power_kw", "kW", "Charge électrique"],
        ["rpm", "tr/min", "Vitesse"],
        ["cycle_time_s", "s", "Cadence"],
    ], widths=[5.0*cm, 3.0*cm, 8.2*cm]), P("Le générateur combine charge périodique, bruit, variation d'équipe et treize épisodes couvrant cinq anomalies. La graine 42 rend le corpus de 6 000 mesures reproductible."), P("Le découpage chronologique compte 3 600 mesures d'apprentissage, 1 200 de validation et 1 200 de test. L'apprentissage utilise seulement le régime normal.")]
    story += subsection("Catalogue des anomalies")
    story += [styled_table([
        ["Anomalie", "Signaux", "Interprétation"],
        ["Usure de roulement", "Vibration, température, puissance", "Dégradation progressive"],
        ["Refroidissement", "Température et pression", "Évacuation thermique insuffisante"],
        ["Fuite", "Pression, cycle, puissance", "Perte d'efficacité"],
        ["Surcharge", "Puissance, vibration, vitesse", "Charge anormale"],
        ["Perte capteur", "Valeurs absentes", "Mesure non fiable"],
    ], widths=[4.0*cm, 6.0*cm, 6.2*cm])]
    story += section("4. Architecture") + [architecture_drawing(), P("Le mode local s'appuie sur CSV et SQLite. Le chemin distribué utilise Redpanda, un consommateur Python ou Spark, PostgreSQL, FastAPI et Streamlit. Les deux chemins utilisent le même modèle et le même contrat de données.")]
    story += subsection("Montée en charge")
    story += [P("La clé machine_id permet de partitionner le sujet Kafka et de répartir les consommateurs. Spark agrège les fenêtres avec watermark et checkpoint. Le stockage PostgreSQL remplace SQLite lorsque plusieurs services écrivent simultanément.")]
    story += subsection("Sécurité")
    story += [P("Le prototype externalise les paramètres et n'inclut pas de secret. Un déploiement réel doit ajouter TLS, authentification, contrôle d'accès, rotation des secrets, sauvegardes et supervision des composants.")]
    story += section("5. Prétraitement")
    story += [P("Le pipeline crée 42 variables à partir de six capteurs : valeurs imputées, indicateurs de manque, moyennes et écarts types sur 5 et 30 secondes, puis variations instantanées. Les fenêtres sont causales. RobustScaler réduit l'effet des valeurs extrêmes."), P("L'étiquette d'anomalie ne participe jamais aux variables. Les seuils utilisent la validation et restent figés avant le test.")]
    story += section("6. Modèles")
    story += subsection("Isolation Forest") + [P("Isolation Forest constitue une référence non supervisée. Les observations rares demandent moins de divisions aléatoires pour être isolées. La méthode reste simple mais exploite imparfaitement les corrélations temporelles.")]
    story += subsection("PCA temporelle") + [P("La PCA apprend le sous-espace normal des 42 variables. L'erreur de reconstruction mesure l'écart à ce fonctionnement. Le modèle conserve jusqu'à douze composantes et choisit son seuil sur le F1 de validation.")]
    story += subsection("Explicabilité") + [P("Le service classe les écarts robustes des capteurs par rapport à leurs médianes d'apprentissage. Il retourne trois contributions maximum. Ces contributions orientent l'inspection ; elles ne constituent pas un diagnostic causal.")]
    story += section("7. Évaluation") + [metrics_table(), metrics_chart(), P("La PCA temporelle dépasse Isolation Forest sur l'ensemble des indicateurs. Le F1 gagne 0,1288 et le taux de fausses alertes baisse de 10 % à 5 %. Le modèle retenu correspond donc au score PCA normalisé."), P("Le test couvre les cinq anomalies mais provient du même générateur. Les métriques peuvent surestimer la généralisation à une machine réelle. Une qualification externe est obligatoire.")]
    story += subsection("Erreurs et seuil")
    story += [P("Le seuil maximise le F1 sur validation. Ce choix suppose un coût équilibré entre faux positifs et faux négatifs. En usine, la maintenance doit expliciter ces coûts. Une règle de persistance sur plusieurs fenêtres peut réduire les alertes ponctuelles.")]
    story += section("8. Application opérateur")
    story += [P("FastAPI expose la santé du service, le résumé, les mesures et les alertes. Streamlit affiche quatre indicateurs, les courbes récentes et l'historique explicable."), styled_table([
        ["Score", "Criticité", "Réponse"],
        ["< 1,00", "Normal", "Surveillance habituelle"],
        ["1,00 à 1,35", "Warning", "Vérifier contexte et capteurs"],
        [">= 1,35", "Critical", "Prioriser le contrôle maintenance"],
    ], widths=[3.5*cm, 4.0*cm, 8.7*cm])]
    story += subsection("Scénario de démonstration")
    story += bullets([
        "Lancer le scénario local ou Docker Compose.",
        "Montrer le flux normal et l'historisation.",
        "Rejouer une usure puis une perte capteur.",
        "Lire le score, la criticité et les contributions.",
        "Comparer avec l'étiquette simulée et présenter les métriques.",
    ])
    story += section("9. Industrialisation et qualité")
    story += [P("Le dépôt fournit les dépendances, une configuration centralisée, un script complet, un Dockerfile et Docker Compose. Les artefacts enregistrent le modèle et les métriques. MLflow est prévu pour rattacher données, paramètres, code, métriques et approbation."), P("Trois tests automatisés vérifient le générateur, les variables et la chaîne jusqu'à SQLite. Les prochains tests doivent couvrir Kafka, le redémarrage, la panne PostgreSQL et la charge multi-machines.")]
    story += section("10. Gestion du projet")
    story += [styled_table([
        ["Jalon", "Décision", "Preuve"],
        ["Séance 1", "Périmètre et architecture figés", "Plan, risques, contrats"],
        ["Séance 2", "GO avec actions", "Pipeline et premier modèle"],
        ["Séance 3", "Chaîne quasi complète", "Streaming, API, interface"],
        ["Séance 4", "Version 1 démontrable", "Tests, rapport et support"],
    ], widths=[3.2*cm, 6.2*cm, 6.8*cm]), styled_table(VALIDATION_ROWS, widths=[3.2*cm, 2.2*cm, 4.2*cm, 3.0*cm, 3.6*cm])]
    story += section("11. Risques résiduels")
    story += [styled_table([
        ["Risque", "Impact", "Traitement proposé"],
        ["Fausses alertes", "Fatigue opérateur", "Calibration et persistance"],
        ["Dérive", "Baisse progressive", "Moniteur et réentraînement approuvé"],
        ["Service indisponible", "Perte de visibilité", "Retry, supervision, mode dégradé"],
        ["Interprétation abusive", "Mauvaise maintenance", "Validation humaine et vocabulaire prudent"],
        ["Données simulées", "Généralisation inconnue", "Jeu public puis pilote réel"],
    ], widths=[3.7*cm, 5.0*cm, 7.5*cm])]
    story += section("12. Recommandations")
    story += bullets([
        "Qualifier le modèle sur un jeu industriel public puis sur une machine pilote.",
        "Définir le coût métier des faux positifs et faux négatifs.",
        "Ajouter acquittement, statut et règle de persistance des alertes.",
        "Mesurer les latences p50, p95 et p99 sous charge multi-machines.",
        "Surveiller la dérive et formaliser le réentraînement approuvé.",
        "Renforcer sécurité, sauvegardes et observabilité.",
    ])
    story += section("13. Conclusion")
    story += [P("SmartGuard AI satisfait le périmètre d'une preuve de concept intégrée : génération, ingestion, traitement, modèles comparés, explicabilité, stockage, API, tableau de bord, tests et conteneurisation. La PCA temporelle offre le meilleur compromis sur le banc simulé. La suite responsable consiste à qualifier la solution sur des données réelles avant toute automatisation opérationnelle.")]
    story.append(PageBreak())
    story += section("Annexe A - Commandes de reproduction")
    for command in [
        "python -m pip install -r requirements.txt",
        "python scripts/run_local_demo.py --samples 6000",
        "python -m pytest -q -p no:cacheprovider",
        "uvicorn smartguard.api:app --host 0.0.0.0 --port 8000",
        "streamlit run src/smartguard/dashboard.py",
        "docker compose up --build",
    ]:
        story += callout(command)
    story += section("Annexe B - Structure du dépôt")
    story += [styled_table([
        ["Chemin", "Contenu"],
        ["config/", "Configuration fonctionnelle"],
        ["src/smartguard/", "Simulateur, modèles, flux, API, interface"],
        ["scripts/", "Scénario local"],
        ["tests/", "Tests automatisés"],
        ["data/", "Données et résultats"],
        ["artifacts/", "Modèle et métriques"],
        ["docs/latex/", "Sources des rapports"],
        ["output/", "PDF et présentations"],
    ], widths=[5.0*cm, 11.2*cm])]
    story += section("Annexe C - Références")
    story += bullets([
        "Fiche PIC 5A Big Data & IA fournie par HESTIM.",
        "Documentations officielles Apache Kafka et Spark Structured Streaming.",
        "Documentation scikit-learn : Isolation Forest, PCA, RobustScaler et métriques.",
        "Documentations FastAPI, Streamlit, PostgreSQL et Docker Compose.",
    ])
    return story


def build():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    specs = [
        ("SmartGuard_Seance_1_Cadrage.pdf", "Séance 1 - Lancement et cadrage", "Document de planification et architecture cible", report_one()),
        ("SmartGuard_Seance_2_GoNoGo.pdf", "Séance 2 - Go/noGo", "Rapport d'avancement et preuves techniques", report_two()),
        ("SmartGuard_Seance_3_MiParcours.pdf", "Séance 3 - Mi-parcours", "Rapport d'intégration, robustesse et préparation finale", report_three()),
        ("SmartGuard_Seance_4_Rapport_Final.pdf", "Séance 4 - Soutenance", "Rapport final global", final_report()),
    ]
    for filename, title, subtitle, story in specs:
        doc = ReportDoc(OUTPUT / filename, title, subtitle)
        doc.build(story)
        print(OUTPUT / filename)


if __name__ == "__main__":
    build()
