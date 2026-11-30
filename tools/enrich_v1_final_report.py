from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

from build_enriched_report import (
    CYAN,
    LIGHT,
    MUTED,
    NAVY,
    TEAL,
    class_drawing,
    deployment_drawing,
    mcd_drawing,
    sequence_drawing,
    use_case_drawing,
)


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "source" / "SmartGuard_Rapport_V1.pdf"
SCREENSHOTS = ROOT / "assets" / "screenshots"
TEMP_DIR = ROOT / "tmp" / "pdfs"
TEMP_APPENDICES = TEMP_DIR / "SmartGuard_Rapport_V1_Annexes.pdf"
OUTPUT = ROOT / "output" / "pdf" / "SmartGuard_Rapport_Final_V1_Enrichi_UML_Captures.pdf"


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="AppendixKicker",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=TEAL,
        spaceAfter=7,
    )
)
styles.add(
    ParagraphStyle(
        name="AppendixTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=NAVY,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="AppendixSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=MUTED,
        spaceAfter=12,
    )
)
styles.add(
    ParagraphStyle(
        name="AppendixBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#20323D"),
        spaceAfter=9,
    )
)
styles.add(
    ParagraphStyle(
        name="AppendixSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=TEAL,
        spaceBefore=4,
        spaceAfter=7,
    )
)
styles.add(
    ParagraphStyle(
        name="FigureCaption",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=NAVY,
        alignment=TA_CENTER,
        spaceBefore=4,
        spaceAfter=10,
    )
)


def p(text: str, style: str = "AppendixBody") -> Paragraph:
    return Paragraph(text, styles[style])


def page_title(title: str, subtitle: str):
    return [
        p("RAPPORT DE PROJET - COMPLÉMENT V1", "AppendixKicker"),
        p(title, "AppendixTitle"),
        p(subtitle, "AppendixSubtitle"),
    ]


def screenshot(filename: str, caption: str, max_width: float, max_height: float):
    path = SCREENSHOTS / filename
    if not path.exists():
        raise FileNotFoundError(path)
    image = Image(str(path))
    scale = min(max_width / image.imageWidth, max_height / image.imageHeight)
    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale
    return KeepTogether([image, p(caption, "FigureCaption")])


def draw_page(canvas, doc):
    width, height = A4
    page_number = 18 + doc.page
    canvas.saveState()
    canvas.setFillColor(CYAN)
    canvas.rect(0, height - 10, width, 10, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#20323D"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(2.0 * cm, height - 1.3 * cm, "Rapport de projet")
    canvas.setFillColor(MUTED)
    canvas.drawRightString(width - 2.0 * cm, height - 1.3 * cm, "SmartGuard AI")
    canvas.setStrokeColor(colors.HexColor("#C9D8DE"))
    canvas.line(2.0 * cm, 1.45 * cm, width - 2.0 * cm, 1.45 * cm)
    canvas.setFont("Helvetica", 8)
    canvas.drawCentredString(width / 2, 0.9 * cm, str(page_number))
    canvas.restoreState()


def build_appendices() -> None:
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(TEMP_APPENDICES),
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="SmartGuard AI - Annexes UML, MCD et captures",
        author="Équipe SmartGuard AI",
    )

    story = []
    story += page_title(
        "Annexes techniques complémentaires",
        "Ajouts à la V1 : UML, MCD et preuves visuelles de la plateforme",
    )
    story.append(
        p(
            "Les dix-huit pages précédentes sont conservées à l'identique. "
            "Les annexes suivantes complètent uniquement la conception et la preuve d'exécution du prototype. "
            "Elles n'ajoutent aucune garantie industrielle et ne remplacent pas la validation humaine."
        )
    )
    story.append(p("Annexe C - Diagramme UML de cas d'utilisation", "AppendixSection"))
    story.append(use_case_drawing())
    story.append(p("Figure C.1 - Acteurs et fonctions principales de SmartGuard AI.", "FigureCaption"))
    story.append(
        p(
            "L'opérateur surveille M-01 et consulte les alertes. La maintenance vérifie les variables "
            "contributives avant d'acquitter ou de résoudre l'événement. L'ingénieur data maintient le rejeu, "
            "les modèles et leur traçabilité."
        )
    )

    story.append(PageBreak())
    story += page_title(
        "Annexe D - Diagramme UML de classes",
        "Objets principaux du prototype et responsabilités",
    )
    story.append(class_drawing())
    story.append(p("Figure D.1 - Diagramme de classes simplifié.", "FigureCaption"))
    story.append(
        p(
            "Le simulateur produit des événements de télémétrie. Le détecteur calcule le score, le seuil et les "
            "principales contributions. Le stockage conserve les prédictions, les versions du modèle et le cycle "
            "de vie des alertes."
        )
    )

    story.append(PageBreak())
    story += page_title(
        "Annexe E - Séquence et déploiement",
        "Chemin d'une mesure et composants d'exécution",
    )
    story.append(p("Séquence de détection", "AppendixSection"))
    story.append(sequence_drawing())
    story.append(p("Figure E.1 - Séquence de traitement d'une mesure.", "FigureCaption"))
    story.append(p("Déploiement", "AppendixSection"))
    dep = deployment_drawing()
    dep.scale(0.84, 0.84)
    dep.width *= 0.84
    dep.height *= 0.84
    story.append(dep)
    story.append(p("Figure E.2 - Déploiement distribué de démonstration.", "FigureCaption"))
    story.append(
        p(
            "Le mode local utilise CSV et SQLite. Le mode distribué ajoute Redpanda, Spark et PostgreSQL tout en "
            "conservant le même contrat de données et le même modèle."
        )
    )

    story.append(PageBreak())
    story += page_title(
        "Annexe F - Modèle conceptuel de données",
        "Traçabilité entre machine, mesures, modèle, scores et alertes",
    )
    story.append(mcd_drawing())
    story.append(p("Figure F.1 - MCD simplifié de SmartGuard AI.", "FigureCaption"))
    story.append(
        p(
            "Chaque score reste lié à sa mesure et à la version du modèle qui l'a produit. Une alerte est créée "
            "seulement lorsque le score dépasse le seuil. Cette structure permet d'expliquer et d'auditer les "
            "décisions du prototype."
        )
    )

    story.append(PageBreak())
    story += page_title(
        "Annexe G - Capture du dashboard",
        "Interface Streamlit exécutée localement",
    )
    story.append(
        screenshot(
            "smartguard_dashboard.png",
            "Figure G.1 - Dashboard SmartGuard AI : mesures, alertes, scores et version du modèle.",
            16.8 * cm,
            10.0 * cm,
        )
    )
    story.append(Spacer(1, 4))
    story.append(
        p(
            "La capture confirme le traitement de 86 400 mesures, la conservation de 86 400 scores, l'existence "
            "de 833 alertes ouvertes et l'utilisation d'une version du modèle. Les graphiques permettent de "
            "comparer les mesures récentes avec l'évolution du score et son seuil."
        )
    )

    story.append(PageBreak())
    story += page_title(
        "Annexe H - Capture de l'API",
        "Documentation FastAPI / Swagger exécutée localement",
    )
    story.append(
        screenshot(
            "smartguard_api_swagger.png",
            "Figure H.1 - Documentation interactive OpenAPI de SmartGuard AI.",
            16.0 * cm,
            11.5 * cm,
        )
    )
    story.append(Spacer(1, 4))
    story.append(
        p(
            "Les routes <font name='Courier'>/health</font>, <font name='Courier'>/summary</font>, "
            "<font name='Courier'>/alerts</font>, <font name='Courier'>/measurements</font> et "
            "<font name='Courier'>/models</font> donnent accès aux principales informations du prototype. "
            "La route <font name='Courier'>PATCH /alerts/{alertId}</font> permet de modifier le statut d'une "
            "alerte après validation humaine."
        )
    )

    doc.build(story, onFirstPage=draw_page, onLaterPages=draw_page)


def merge_report() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    build_appendices()

    source_reader = PdfReader(str(SOURCE))
    appendix_reader = PdfReader(str(TEMP_APPENDICES))
    if len(source_reader.pages) != 18:
        raise ValueError(f"Expected 18 V1 pages, found {len(source_reader.pages)}")
    if len(appendix_reader.pages) != 6:
        raise ValueError(f"Expected 6 appendix pages, found {len(appendix_reader.pages)}")

    writer = PdfWriter()
    for page in source_reader.pages:
        writer.add_page(page)
    for page in appendix_reader.pages:
        writer.add_page(page)
    writer.add_metadata(
        {
            "/Title": "SmartGuard AI - Rapport final V1 enrichi UML et captures",
            "/Author": "Aya Fadel, Hiba Zbari, Najoua Mouaddab",
            "/Subject": "Projet PIC - rapport final",
        }
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("wb") as stream:
        writer.write(stream)

    final_reader = PdfReader(str(OUTPUT))
    if len(final_reader.pages) != 24:
        raise ValueError(f"Expected 24 final pages, found {len(final_reader.pages)}")
    TEMP_APPENDICES.unlink(missing_ok=True)
    print(f"Created {OUTPUT} ({len(final_reader.pages)} pages)")


if __name__ == "__main__":
    merge_report()
