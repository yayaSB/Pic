from __future__ import annotations

import hashlib
from pathlib import Path

from PIL import Image as PILImage
from pypdf import PdfReader
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    LongTable,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

import build_enriched_report as diagrams


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "SmartGuard_Rapport_Final_Academique_Detaille.pdf"
SCREENSHOTS = ROOT / "assets" / "screenshots"
GRAY_DIR = SCREENSHOTS / "grayscale"

BLACK = colors.black
DARK = colors.HexColor("#222222")
MID = colors.HexColor("#666666")
LIGHT = colors.HexColor("#EEEEEE")
VERY_LIGHT = colors.HexColor("#F7F7F7")
LINE = colors.HexColor("#A0A0A0")


def styles():
    base = getSampleStyleSheet()
    return {
        "front": ParagraphStyle(
            "FrontTitle",
            parent=base["Heading1"],
            fontName="Times-Bold",
            fontSize=18,
            leading=22,
            textColor=BLACK,
            alignment=TA_LEFT,
            spaceAfter=14,
            keepWithNext=True,
        ),
        "chapter": ParagraphStyle(
            "ChapterTitle",
            parent=base["Heading1"],
            fontName="Times-Bold",
            fontSize=18,
            leading=23,
            textColor=BLACK,
            spaceAfter=14,
            keepWithNext=True,
        ),
        "section": ParagraphStyle(
            "SectionTitle",
            parent=base["Heading2"],
            fontName="Times-Bold",
            fontSize=13,
            leading=17,
            textColor=BLACK,
            spaceBefore=11,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "subsection": ParagraphStyle(
            "SubsectionTitle",
            parent=base["Heading3"],
            fontName="Times-BoldItalic",
            fontSize=11.5,
            leading=15,
            textColor=DARK,
            spaceBefore=8,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "AcademicBody",
            parent=base["BodyText"],
            fontName="Times-Roman",
            fontSize=10.5,
            leading=15.5,
            textColor=BLACK,
            alignment=TA_JUSTIFY,
            firstLineIndent=0.65 * cm,
            spaceAfter=7,
        ),
        "body_no_indent": ParagraphStyle(
            "AcademicBodyNoIndent",
            parent=base["BodyText"],
            fontName="Times-Roman",
            fontSize=10.5,
            leading=15.5,
            textColor=BLACK,
            alignment=TA_JUSTIFY,
            spaceAfter=7,
        ),
        "bullet": ParagraphStyle(
            "AcademicBullet",
            parent=base["BodyText"],
            fontName="Times-Roman",
            fontSize=10.2,
            leading=14.5,
            textColor=BLACK,
            leftIndent=16,
            firstLineIndent=-10,
            spaceAfter=3,
        ),
        "small": ParagraphStyle(
            "AcademicSmall",
            parent=base["BodyText"],
            fontName="Times-Roman",
            fontSize=8.2,
            leading=10.5,
            textColor=BLACK,
        ),
        "caption": ParagraphStyle(
            "FigureCaption",
            parent=base["Normal"],
            fontName="Times-Italic",
            fontSize=9,
            leading=11,
            textColor=BLACK,
            alignment=TA_CENTER,
            spaceBefore=4,
            spaceAfter=10,
        ),
        "toc0": ParagraphStyle(
            "TOCLevel0",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=10.5,
            leading=17,
            leftIndent=0,
            firstLineIndent=0,
            spaceBefore=5,
        ),
        "toc1": ParagraphStyle(
            "TOCLevel1",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=9.5,
            leading=14,
            leftIndent=18,
            firstLineIndent=0,
        ),
    }


STY = styles()


def P(text: str, style: str = "body") -> Paragraph:
    return Paragraph(text, STY[style])


def chapter(title: str):
    return [P(title, "chapter")]


def section(title: str):
    return [P(title, "section")]


def subsection(title: str):
    return [P(title, "subsection")]


def bullets(items: list[str]):
    return [P(f"- {item}", "bullet") for item in items]


def table(data, widths, repeat_rows=1):
    parsed = [[P(str(cell), "small") for cell in row] for row in data]
    item = LongTable(parsed, colWidths=widths, repeatRows=repeat_rows, hAlign="LEFT")
    item.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9D9D9")),
                ("TEXTCOLOR", (0, 0), (-1, -1), BLACK),
                ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.45, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, VERY_LIGHT]),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return item


def justification(text: str):
    box = Table([[P(f"<b>Justification :</b> {text}", "body_no_indent")]], colWidths=[15.8 * cm])
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), VERY_LIGHT),
                ("BOX", (0, 0), (-1, -1), 0.6, MID),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return [box, Spacer(1, 7)]


def _gray_color(value):
    if value is None or not isinstance(value, colors.Color):
        return value
    lum = max(0.0, min(1.0, 0.299 * value.red + 0.587 * value.green + 0.114 * value.blue))
    return colors.Color(lum, lum, lum, alpha=getattr(value, "alpha", 1.0))


def monochrome_drawing(drawing: Drawing) -> Drawing:
    def walk(node):
        for attribute in ("fillColor", "strokeColor"):
            if hasattr(node, attribute):
                current = getattr(node, attribute)
                if isinstance(current, colors.Color):
                    setattr(node, attribute, _gray_color(current))
        contents = getattr(node, "contents", None)
        if contents:
            for child in contents:
                walk(child)

    walk(drawing)
    return drawing


def figure(drawing: Drawing, caption: str):
    return [monochrome_drawing(drawing), P(caption, "caption")]


def monochrome_metrics_chart() -> Drawing:
    drawing = diagrams.metrics_chart()
    for item in drawing.contents:
        if isinstance(item, VerticalBarChart):
            item.bars[0].fillColor = colors.HexColor("#B5B5B5")
            item.bars[0].strokeColor = BLACK
            item.bars[1].fillColor = colors.HexColor("#555555")
            item.bars[1].strokeColor = BLACK
    return monochrome_drawing(drawing)


def prepare_grayscale_images() -> tuple[Path, Path]:
    GRAY_DIR.mkdir(parents=True, exist_ok=True)
    dashboard = GRAY_DIR / "smartguard_dashboard_gray.png"
    swagger = GRAY_DIR / "smartguard_api_swagger_gray.png"
    for source, target in [
        (SCREENSHOTS / "smartguard_dashboard.png", dashboard),
        (SCREENSHOTS / "smartguard_api_swagger.png", swagger),
    ]:
        if not source.exists():
            raise FileNotFoundError(source)
        with PILImage.open(source) as image:
            image.convert("L").save(target)
    return dashboard, swagger


def report_image(path: Path, caption: str, max_width=15.8 * cm, max_height=10.5 * cm):
    item = Image(str(path))
    scale = min(max_width / item.imageWidth, max_height / item.imageHeight)
    item.drawWidth = item.imageWidth * scale
    item.drawHeight = item.imageHeight * scale
    return [item, P(caption, "caption")]


class AcademicReportDoc(BaseDocTemplate):
    def __init__(self, filename: Path):
        super().__init__(
            str(filename),
            pagesize=A4,
            leftMargin=2.5 * cm,
            rightMargin=2.5 * cm,
            topMargin=2.2 * cm,
            bottomMargin=2.0 * cm,
            title="SmartGuard AI - Rapport final académique détaillé",
            author="Aya Fadel, Hiba Zbari, Najoua Mouaddab",
        )
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates(
            [
                PageTemplate(id="cover", frames=[frame], onPage=self.draw_cover, autoNextPageTemplate="body"),
                PageTemplate(id="body", frames=[frame], onPage=self.draw_body),
            ]
        )

    def draw_cover(self, canvas, doc):
        width, height = A4
        canvas.saveState()
        canvas.setFillColor(colors.white)
        canvas.rect(0, 0, width, height, fill=1, stroke=0)
        canvas.setFillColor(BLACK)
        canvas.setFont("Times-Bold", 12)
        canvas.drawCentredString(width / 2, height - 2.3 * cm, "HESTIM")
        canvas.setFont("Times-Roman", 11)
        canvas.drawCentredString(width / 2, height - 3.0 * cm, "Cycle Ingénieur - Big Data et Intelligence Artificielle")
        canvas.setStrokeColor(BLACK)
        canvas.setLineWidth(1)
        canvas.line(3.0 * cm, height - 4.0 * cm, width - 3.0 * cm, height - 4.0 * cm)
        canvas.setFont("Times-Bold", 24)
        canvas.drawCentredString(width / 2, height - 8.0 * cm, "SMARTGUARD AI")
        canvas.setFont("Times-Bold", 16)
        canvas.drawCentredString(width / 2, height - 9.4 * cm, "Rapport final académique détaillé")
        canvas.setFont("Times-Roman", 12)
        canvas.drawCentredString(width / 2, height - 10.5 * cm, "Détection intelligente des anomalies de production")
        canvas.drawCentredString(width / 2, height - 11.2 * cm, "dans une usine intelligente")
        canvas.setFont("Times-Roman", 11)
        details = [
            "Projet PIC",
            "Réalisé par : Aya Fadel - Hiba Zbari - Najoua Mouaddab",
            "Encadré par : M. Gilchris",
            "Année universitaire : 2026-2027",
        ]
        for index, value in enumerate(details):
            canvas.drawCentredString(width / 2, 6.2 * cm - index * 0.7 * cm, value)
        canvas.line(3.0 * cm, 3.0 * cm, width - 3.0 * cm, 3.0 * cm)
        canvas.restoreState()

    def draw_body(self, canvas, doc):
        width, height = A4
        canvas.saveState()
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.4)
        canvas.line(2.5 * cm, height - 1.55 * cm, width - 2.5 * cm, height - 1.55 * cm)
        canvas.setFillColor(DARK)
        canvas.setFont("Times-Roman", 8)
        canvas.drawString(2.5 * cm, height - 1.25 * cm, "SmartGuard AI")
        canvas.drawRightString(width - 2.5 * cm, height - 1.25 * cm, "Rapport final académique")
        canvas.drawCentredString(width / 2, 1.05 * cm, str(doc.page - 1))
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if not isinstance(flowable, Paragraph):
            return
        style = flowable.style.name
        if style not in {"FrontTitle", "ChapterTitle", "SectionTitle"}:
            return
        text = flowable.getPlainText()
        if text == "Table des matières":
            return
        level = 0 if style in {"FrontTitle", "ChapterTitle"} else 1
        digest = hashlib.sha1(f"{level}:{text}".encode("utf-8")).hexdigest()[:12]
        key = f"heading-{level}-{digest}"
        self.canv.bookmarkPage(key)
        self.canv.addOutlineEntry(text, key, level=level, closed=False)
        self.notify("TOCEntry", (level, text, self.page - 1, key))


def report_story():
    dashboard_gray, swagger_gray = prepare_grayscale_images()
    story = [Spacer(1, 22.5 * cm), PageBreak()]

    story += [P("Résumé", "front")]
    story += [
        P(
            "SmartGuard AI est une preuve de concept destinée à la surveillance intelligente d'un moteur "
            "industriel simulé, identifié par M-01. La solution traite six mesures capteurs, construit des "
            "variables temporelles causales, compare deux méthodes non supervisées et restitue des alertes "
            "accompagnées d'éléments d'explication."
        ),
        P(
            "Le jeu de données contient 86 400 observations à une seconde. La séparation est chronologique : "
            "30 240 lignes pour l'apprentissage, 17 280 pour la validation et 38 880 pour le test. Sur le test, "
            "la PCA temporelle atteint une précision de 96,91 %, un rappel de 78,33 %, un F1 de 86,64 % et un "
            "taux de fausses alertes de 0,0392 %. Elle est retenue pour la démonstration."
        ),
        P(
            "Le prototype comprend un simulateur, un pipeline de préparation, un modèle versionné, un historique "
            "SQLite ou PostgreSQL, une API FastAPI, un tableau de bord Streamlit et un chemin distribué fondé sur "
            "Redpanda et Spark Structured Streaming. Les résultats reposent sur des données simulées et doivent "
            "être confirmés sur des données industrielles réelles."
        ),
    ]
    story.append(PageBreak())

    toc = TableOfContents()
    toc.levelStyles = [STY["toc0"], STY["toc1"]]
    story += [P("Table des matières", "front"), toc, PageBreak()]

    story += [P("Contexte général", "front")]
    story += [
        P(
            "L'industrie 4.0 repose sur la collecte et l'exploitation de données issues des équipements de "
            "production. La surveillance continue permet de suivre les dérives, mais la quantité de mesures et "
            "la corrélation entre les signaux rendent l'analyse manuelle difficile. Une température élevée peut "
            "être normale lors d'une forte charge, tandis qu'une dégradation progressive peut rester sous un seuil fixe."
        ),
        P(
            "La maintenance doit donc disposer d'une information synthétique, traçable et suffisamment précise. "
            "Le système proposé ne remplace pas le diagnostic métier. Il signale un comportement inhabituel, "
            "présente les variables ayant le plus contribué au score et conserve l'historique nécessaire à la vérification."
        ),
        P(
            "Le choix d'un moteur de ligne d'embouteillage permet de représenter un cas industriel cohérent sans "
            "revendiquer une marque ou un modèle constructeur particulier. M-01 est un identifiant logique. Les "
            "signaux choisis décrivent à la fois l'état mécanique, la charge électrique et la cadence du procédé."
        ),
    ]
    story += justification(
        "La simulation permet de disposer d'événements anormaux connus, de répéter les essais et de construire "
        "une démonstration autonome. Elle est adaptée à une preuve de concept académique, mais ne suffit pas pour "
        "conclure à une performance industrielle."
    )
    story.append(PageBreak())

    story += chapter("Chapitre 1 - Présentation générale du projet")
    story += section("1.1 Problématique")
    story += [
        P(
            "La problématique centrale est la suivante : comment détecter rapidement des anomalies de production "
            "à partir de flux de capteurs, expliquer les signaux qui influencent l'alerte et fournir une information "
            "utile à la maintenance sans automatiser le diagnostic ?"
        )
    ]
    story += bullets(
        [
            "conserver l'ordre temporel et ne pas utiliser d'information future ;",
            "distinguer une variation normale d'une dérive anormale ;",
            "limiter les fausses alertes pour préserver la confiance ;",
            "expliquer l'alerte avec un nombre réduit de variables contributives ;",
            "historiser la mesure, le score, le seuil, le modèle et le statut de l'alerte ;",
            "assurer une démonstration reproductible en mode local et distribué.",
        ]
    )
    story += section("1.2 Objectifs")
    story += [
        table(
            [
                ["Objectif", "Description", "Critère de réussite"],
                ["Données", "Générer une télémétrie industrielle simulée", "86 400 observations reproductibles"],
                ["Prétraitement", "Construire des variables temporelles causales", "Aucune donnée future utilisée"],
                ["IA", "Comparer Isolation Forest et PCA", "Métriques calculées sur le test"],
                ["Explication", "Présenter trois contributions maximum", "Contributions associées à l'alerte"],
                ["Application", "Exposer l'historique et les alertes", "API et dashboard fonctionnels"],
                ["Déploiement", "Prévoir un mode local et distribué", "Rejeu complet et reproductible"],
            ],
            [3.0 * cm, 7.6 * cm, 5.2 * cm],
        )
    ]
    story += section("1.3 Périmètre")
    story += [
        P(
            "Le projet couvre la simulation, la préparation des données, la détection, l'explication, le stockage, "
            "l'API, le tableau de bord, les tests et la conteneurisation. Il exclut la commande automatique d'un "
            "automate, le diagnostic certain d'une pièce, la maintenance prescriptive et la validation sur une usine réelle."
        )
    ]
    story += justification(
        "La limitation du périmètre évite de transformer une preuve de concept académique en système de sûreté. "
        "Toute commande de machine nécessiterait une étude de risques, des données terrain et une validation métier."
    )
    story.append(PageBreak())

    story += chapter("Chapitre 2 - Analyse des besoins et des données")
    story += section("2.1 Acteurs et besoins")
    story += figure(diagrams.use_case_drawing(), "Figure 2.1 - Diagramme UML de cas d'utilisation.")
    story += [
        table(
            [
                ["Acteur", "Responsabilité", "Besoin principal"],
                ["Opérateur", "Surveiller la ligne", "Voir rapidement l'état et les alertes"],
                ["Technicien maintenance", "Analyser et intervenir", "Identifier les signaux contributifs"],
                ["Responsable maintenance", "Prioriser et clôturer", "Consulter criticité, statut et historique"],
                ["Ingénieur data", "Maintenir le pipeline", "Garantir qualité, version et reproductibilité"],
            ],
            [3.8 * cm, 5.2 * cm, 6.8 * cm],
        )
    ]
    story += section("2.2 Exigences fonctionnelles et non fonctionnelles")
    story += [
        table(
            [
                ["ID", "Exigence", "Vérification"],
                ["F01", "Ingérer ou rejouer une mesure par seconde", "86 400 événements traités"],
                ["F02", "Calculer score, seuil et criticité", "Champs persistés"],
                ["F03", "Expliquer avec trois variables maximum", "Liste de contributions"],
                ["F04", "Gérer le cycle de vie de l'alerte", "open, acknowledged, resolved"],
                ["F05", "Consulter les résultats", "API et dashboard"],
                ["NF01", "Reproductibilité", "Graine, versions et commandes"],
                ["NF02", "Traçabilité", "Relations mesure-modèle-score"],
                ["NF03", "Mode de repli", "Exécution locale indépendante"],
                ["NF04", "Sécurité", "TLS, secrets et rôles avant production"],
            ],
            [1.4 * cm, 8.0 * cm, 6.4 * cm],
        )
    ]
    story += section("2.3 Cas d'étude M-01")
    story += [
        table(
            [
                ["Variable", "Unité", "Rôle dans la surveillance"],
                ["Température", "°C", "Suivi de l'échauffement"],
                ["Vibration", "mm/s", "Indication de l'état mécanique"],
                ["Pression", "bar", "Suivi du procédé pneumatique"],
                ["Puissance", "kW", "Mesure de la charge électrique"],
                ["Vitesse", "tr/min", "Contrôle du régime de rotation"],
                ["Temps de cycle", "s", "Mesure de la cadence"],
            ],
            [4.2 * cm, 3.0 * cm, 8.6 * cm],
        )
    ]
    story += justification(
        "Les six mesures sont complémentaires. La vibration et la température décrivent l'état mécanique, la "
        "puissance et la vitesse décrivent la charge, tandis que la pression et le temps de cycle relient le moteur "
        "au procédé de production."
    )
    story += section("2.4 Anomalies simulées")
    story += [
        table(
            [
                ["Anomalie", "Signature attendue", "Risque"],
                ["Usure de roulement", "Vibration et température progressent", "Arrêt mécanique"],
                ["Défaut de refroidissement", "Température et pression augmentent", "Surchauffe"],
                ["Fuite de pression", "Pression diminue, cycle s'allonge", "Perte de cadence"],
                ["Surcharge moteur", "Puissance et vibration montent, vitesse baisse", "Déclenchement"],
                ["Perte capteur", "Mesure absente ou incohérente", "Décision non fiable"],
            ],
            [4.0 * cm, 7.7 * cm, 4.1 * cm],
        )
    ]
    story.append(PageBreak())

    story += chapter("Chapitre 3 - Conception de la solution")
    story += section("3.1 Architecture générale")
    story += figure(diagrams.architecture_drawing(), "Figure 3.1 - Architecture logique et flux de la donnée.")
    story += [
        P(
            "Le mode local relit un fichier CSV, calcule les variables, charge l'artefact du modèle et écrit dans "
            "SQLite. Le mode distribué publie les événements dans Redpanda, les traite avec Spark Structured "
            "Streaming et stocke les résultats dans PostgreSQL. FastAPI et Streamlit offrent la même interface logique."
        )
    ]
    story += justification(
        "Le double chemin répond à deux contraintes. Le mode local sécurise la soutenance et facilite les tests. "
        "Le mode distribué démontre la capacité à traiter un flux et prépare une montée en charge progressive."
    )
    story += section("3.2 Choix technologiques")
    story += [
        table(
            [
                ["Technologie", "Rôle", "Justification"],
                ["Python / Pandas", "Simulation et préparation", "Lisibilité, bibliothèques data et rapidité de développement"],
                ["scikit-learn", "Isolation Forest, PCA", "Modèles éprouvés et sérialisables"],
                ["Redpanda", "Bus d'événements", "Compatibilité Kafka et déploiement simple"],
                ["Spark", "Traitement streaming", "Fenêtres temporelles et gestion d'état"],
                ["SQLite / PostgreSQL", "Historisation", "Mode local léger et stockage multi-service"],
                ["FastAPI", "API REST", "Validation de schémas et documentation OpenAPI"],
                ["Streamlit", "Supervision", "Interface rapide pour une preuve de concept"],
                ["Docker Compose", "Déploiement", "Reproductibilité des services"],
            ],
            [3.5 * cm, 4.3 * cm, 8.0 * cm],
        )
    ]
    story += section("3.3 Diagramme de classes")
    story += figure(diagrams.class_drawing(), "Figure 3.2 - Diagramme UML de classes simplifié.")
    story += [
        P(
            "La séparation entre simulation, événement, détection, stockage et alerte limite le couplage. Le "
            "détecteur ne dépend pas de l'interface et le stockage peut être remplacé sans modifier le modèle."
        )
    ]
    story += section("3.4 Diagramme de séquence")
    story += figure(diagrams.sequence_drawing(), "Figure 3.3 - Séquence de détection et de traitement d'une alerte.")
    story += [
        P(
            "La séquence conserve l'ordre causal : la mesure est reçue, les variables sont construites, le modèle "
            "calcule le score, le résultat est persisté puis présenté. L'acquittement est une action humaine enregistrée."
        )
    ]
    story += section("3.5 Modèle conceptuel de données")
    story += figure(diagrams.mcd_drawing(), "Figure 3.4 - MCD de l'historique de surveillance.")
    story += justification(
        "Le MCD relie chaque score à une mesure et à une version du modèle. Cette relation est essentielle pour "
        "reproduire une décision et comprendre pourquoi une alerte a été générée."
    )
    story.append(PageBreak())

    story += chapter("Chapitre 4 - Réalisation")
    story += section("4.1 Génération et validation des données")
    story += [
        P(
            "Le simulateur génère 86 400 observations, soit une journée à une mesure par seconde. Une graine fixe "
            "assure la reproductibilité. Le régime normal combine bruit, variations de charge et changements de "
            "cadence. Les cinq anomalies sont injectées sur des intervalles identifiés."
        ),
        P(
            "La validation vérifie les types, les unités, les valeurs manquantes, l'ordre des horodatages et la "
            "présence des scénarios attendus. Les étiquettes de simulation sont conservées pour l'évaluation mais "
            "sont exclues des entrées des modèles."
        ),
    ]
    story += section("4.2 Prétraitement et variables")
    story += [
        P(
            "Pour chaque capteur, trois transformations sont calculées : moyenne glissante, écart type glissant "
            "et différence avec la mesure précédente. Les six valeurs brutes et les dix-huit transformations "
            "forment 24 variables d'entrée. Les calculs sont causaux et n'utilisent que le présent et le passé."
        )
    ]
    story += justification(
        "Les variables temporelles permettent de distinguer une valeur ponctuellement élevée d'une dérive. La "
        "fenêtre de 30 secondes reste assez courte pour détecter rapidement un changement tout en réduisant le bruit."
    )
    story += section("4.3 Réalisation des modèles")
    story += subsection("4.3.1 Isolation Forest")
    story += [
        P(
            "Isolation Forest construit des arbres de partitionnement aléatoire. Les observations rares sont "
            "isolées en peu de divisions et obtiennent un score plus anormal. Cette méthode constitue une référence "
            "non supervisée simple et adaptée aux données multidimensionnelles."
        )
    ]
    story += subsection("4.3.2 PCA temporelle")
    story += [
        P(
            "La PCA apprend un sous-espace représentant les corrélations du fonctionnement normal. Le score est "
            "fondé sur l'erreur de reconstruction. Une combinaison inhabituelle de température, vibration, "
            "puissance et vitesse produit une erreur élevée même si chaque valeur reste proche de sa plage habituelle."
        )
    ]
    story += justification(
        "Deux familles différentes sont comparées afin d'éviter un choix arbitraire. Isolation Forest recherche "
        "des points rares, tandis que la PCA mesure une rupture des relations apprises entre les capteurs."
    )
    story += section("4.4 Historisation et API")
    story += [
        P(
            "Les mesures, versions de modèle, scores et alertes sont stockés avec des contraintes d'unicité. L'API "
            "expose l'état du service, les résumés, les mesures, les alertes et les versions du modèle. Une route "
            "PATCH permet d'acquitter ou de résoudre une alerte."
        )
    ]
    story += section("4.5 Tableau de bord")
    story += report_image(
        dashboard_gray,
        "Figure 4.1 - Dashboard Streamlit exécuté localement.",
        max_height=9.3 * cm,
    )
    story += [
        P(
            "La capture montre 86 400 mesures, 86 400 scores, 833 alertes ouvertes et une version de modèle. Les "
            "courbes donnent une vue récente des capteurs et comparent le score au seuil."
        )
    ]
    story.append(PageBreak())
    story += section("4.6 Documentation de l'API")
    story += report_image(
        swagger_gray,
        "Figure 4.2 - Documentation Swagger/OpenAPI de SmartGuard AI.",
        max_height=11.0 * cm,
    )
    story += [
        table(
            [
                ["Méthode", "Route", "Rôle"],
                ["GET", "/health", "Santé du service"],
                ["GET", "/summary", "Compteurs globaux"],
                ["GET", "/measurements", "Mesures et scores"],
                ["GET", "/alerts", "Consultation des alertes"],
                ["GET", "/models", "Versions du modèle"],
                ["PATCH", "/alerts/{id}", "Mise à jour du statut"],
            ],
            [2.2 * cm, 5.5 * cm, 8.1 * cm],
        )
    ]
    story.append(PageBreak())

    story += chapter("Chapitre 5 - Évaluation et résultats")
    story += section("5.1 Protocole chronologique")
    story += [
        table(
            [
                ["Période", "Lignes", "Usage", "Scénarios"],
                ["Apprentissage", "30 240", "Apprentissage des modèles", "Usure, refroidissement"],
                ["Validation", "17 280", "Choix du seuil", "Fuite de pression"],
                ["Test", "38 880", "Métriques finales", "Surcharge, perte capteur"],
            ],
            [3.2 * cm, 2.4 * cm, 5.0 * cm, 5.2 * cm],
        )
    ]
    story += justification(
        "Un découpage aléatoire aurait permis au modèle de voir des observations futures ou proches des événements "
        "de test. Le découpage chronologique reproduit mieux l'utilisation réelle : apprendre sur le passé et "
        "évaluer sur une période ultérieure."
    )
    story += section("5.2 Résultats comparatifs")
    story += [
        table(
            [
                ["Modèle", "Précision", "Rappel", "F1", "AUC-PR", "Fausses alertes"],
                ["Isolation Forest", "25,06 %", "50,67 %", "33,54 %", "46,09 %", "2,3746 %"],
                ["PCA temporelle", "96,91 %", "78,33 %", "86,64 %", "80,29 %", "0,0392 %"],
            ],
            [3.7 * cm, 2.4 * cm, 2.1 * cm, 1.8 * cm, 2.1 * cm, 3.7 * cm],
        )
    ]
    story += figure(monochrome_metrics_chart(), "Figure 5.1 - Comparaison des performances sur le test.")
    story += [
        P(
            "La PCA détecte 296 des 300 observations de surcharge moteur et 174 des 300 observations de perte de "
            "capteur. Elle produit 15 fausses alertes sur 38 280 observations normales. Isolation Forest détecte "
            "les 300 observations de surcharge mais seulement 4 pertes de capteur et produit 909 fausses alertes."
        )
    ]
    story += section("5.3 Analyse et choix du modèle")
    story += [
        P(
            "La PCA temporelle est retenue car elle offre le meilleur compromis entre précision, rappel et volume "
            "de fausses alertes. Son erreur de reconstruction exploite les corrélations entre les capteurs, ce qui "
            "correspond au fonctionnement simulé de M-01."
        ),
        P(
            "Le rappel de 78,33 % signifie néanmoins que 130 anomalies sur 600 restent non détectées. La perte de "
            "capteur constitue le principal point faible. Une règle explicite de qualité des données doit compléter "
            "le modèle, car une valeur absente n'est pas uniquement une anomalie comportementale."
        ),
    ]
    story += justification(
        "Le modèle n'est pas choisi sur une seule métrique. La précision protège contre la fatigue d'alerte, le "
        "rappel mesure les anomalies détectées, le F1 équilibre les deux et l'AUC-PR tient compte du déséquilibre des classes."
    )
    story.append(PageBreak())

    story += chapter("Chapitre 6 - Déploiement, qualité et sécurité")
    story += section("6.1 Déploiement")
    story += figure(diagrams.deployment_drawing(), "Figure 6.1 - Déploiement conteneurisé de la solution.")
    story += [
        P(
            "Docker Compose regroupe le publisher, Redpanda, Spark, PostgreSQL, FastAPI et Streamlit. Les volumes "
            "conservent les données PostgreSQL et les checkpoints. Le mode local reste disponible lorsque le "
            "chemin distribué n'est pas nécessaire."
        )
    ]
    story += section("6.2 Tests et reproductibilité")
    story += [
        table(
            [
                ["Zone", "Contrôle", "Extension recommandée"],
                ["Données", "Schéma, ordre et valeurs manquantes", "Tests avec plusieurs graines"],
                ["Modèles", "Exclusion des étiquettes et métriques", "Validation sur jeu industriel"],
                ["API", "Routes et statuts", "Authentification et concurrence"],
                ["Stockage", "Unicité et relations", "Panne et reprise PostgreSQL"],
                ["Streaming", "État causal", "Test Kafka en intégration continue"],
                ["Interface", "Affichage des réponses", "Tests visuels et accessibilité"],
            ],
            [3.0 * cm, 6.5 * cm, 6.3 * cm],
        )
    ]
    story += section("6.3 Sécurité")
    story += bullets(
        [
            "remplacer les identifiants de démonstration par un gestionnaire de secrets ;",
            "activer TLS entre les clients, l'API, le broker et la base ;",
            "ajouter une authentification et des rôles ;",
            "journaliser l'utilisateur associé aux changements de statut ;",
            "segmenter le réseau industriel et éviter tout accès direct à l'automate ;",
            "définir sauvegarde, restauration, rétention et supervision.",
        ]
    )
    story += section("6.4 Limites et risques")
    story += [
        table(
            [
                ["Risque", "Conséquence", "Réponse"],
                ["Données simulées", "Performance surévaluée", "Plusieurs graines, jeu public, pilote réel"],
                ["Perte capteur", "Anomalies non détectées", "Règle de qualité dédiée"],
                ["Fausses alertes", "Perte de confiance", "Calibration et suivi du taux"],
                ["Infrastructure", "Démonstration interrompue", "Mode local de repli"],
                ["Explication", "Surinterprétation", "Vocabulaire contributif et validation humaine"],
                ["Sécurité", "Accès non autorisé", "TLS, secrets et contrôle d'accès"],
            ],
            [4.0 * cm, 5.2 * cm, 6.6 * cm],
        )
    ]
    story.append(PageBreak())

    story += chapter("Conclusion générale et perspectives")
    story += [
        P(
            "SmartGuard AI démontre une chaîne complète, depuis la génération de télémétrie jusqu'à la consultation "
            "d'une alerte explicable. Le projet associe simulation, variables causales, comparaison de modèles, "
            "stockage relationnel, API, interface et déploiement reproductible."
        ),
        P(
            "La PCA temporelle est le modèle retenu pour le banc simulé, avec un F1 de 86,64 % et un taux de "
            "fausses alertes de 0,0392 %. Ce résultat valide la cohérence de la preuve de concept. Il ne garantit "
            "pas la performance sur une machine réelle et doit être interprété avec les limites du simulateur."
        ),
        P(
            "Les prochaines étapes sont la répétition des expériences sur plusieurs graines, l'utilisation d'un "
            "jeu public industriel, l'ajout d'une règle dédiée aux pertes de capteur, puis un pilote instrumenté "
            "sans commande automatique. L'industrialisation nécessitera également la sécurité, la supervision, "
            "la gestion de dérive et une gouvernance du réentraînement."
        ),
    ]
    story += justification(
        "La conclusion responsable consiste à conserver la PCA pour la démonstration tout en maintenant la "
        "validation humaine et en exigeant une qualification terrain avant tout usage opérationnel."
    )
    story.append(PageBreak())

    story += [P("Références", "front")]
    story += bullets(
        [
            "Liu, F. T., Ting, K. M. et Zhou, Z.-H. (2008). Isolation Forest. IEEE ICDM.",
            "Jolliffe, I. T. (2002). Principal Component Analysis. Springer.",
            "scikit-learn. Documentation officielle : Isolation Forest, PCA et métriques.",
            "Apache Spark. Structured Streaming Programming Guide.",
            "Redpanda. Documentation de la plateforme compatible Kafka.",
            "FastAPI et Streamlit. Documentations officielles.",
            "Docker. Documentation Docker Compose.",
        ]
    )
    story.append(PageBreak())

    story += [P("Annexes", "front")]
    story += section("Annexe A - Commandes de reproduction")
    story += [
        P("<font name='Courier'>python scripts/generate_data.py --duration 86400 --seed 42</font>", "body_no_indent"),
        P("<font name='Courier'>python scripts/validate_data.py</font>", "body_no_indent"),
        P("<font name='Courier'>python scripts/create_features.py</font>", "body_no_indent"),
        P("<font name='Courier'>python scripts/evaluate_models.py</font>", "body_no_indent"),
        P("<font name='Courier'>python scripts/replay_csv.py</font>", "body_no_indent"),
        P("<font name='Courier'>python -m uvicorn src.api.main:app --reload</font>", "body_no_indent"),
        P("<font name='Courier'>streamlit run app/dashboard.py</font>", "body_no_indent"),
        P("<font name='Courier'>docker compose --profile distributed up --build</font>", "body_no_indent"),
    ]
    story += section("Annexe B - Indicateurs clés")
    story += [
        table(
            [
                ["Indicateur", "Valeur"],
                ["Observations", "86 400"],
                ["Capteurs", "6"],
                ["Scénarios d'anomalie", "5"],
                ["Variables d'entrée", "24"],
                ["F1 PCA temporelle", "86,64 %"],
                ["Taux de fausses alertes", "0,0392 %"],
                ["Alertes du rejeu", "833"],
            ],
            [8.0 * cm, 7.8 * cm],
        )
    ]
    return story


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = AcademicReportDoc(OUTPUT)
    doc.multiBuild(report_story())
    reader = PdfReader(str(OUTPUT))
    if len(reader.pages) < 19:
        raise ValueError(f"Academic report must not be shorter than the 18-page V1: {len(reader.pages)}")
    print(f"Created {OUTPUT} ({len(reader.pages)} pages)")


if __name__ == "__main__":
    build()
