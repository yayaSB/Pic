from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph

from build_enriched_report import AcademicReportDoc, report_story
from build_reports import CYAN, MUTED, NAVY, OUTPUT, P, callout, section, subsection


ROOT = Path(__file__).resolve().parents[1]
TARGET = OUTPUT / "SmartGuard_Rapport_Final_Detaille_Integre_UML_Captures.pdf"


class DetailedFinalDoc(AcademicReportDoc):
    """Final cover aligned with the V1 metadata and the integrated report scope."""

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
        canvas.drawString(2.2 * cm, height - 7.2 * cm, "SMARTGUARD AI")
        canvas.setFont("Helvetica", 12.5)
        canvas.drawString(2.2 * cm, height - 8.2 * cm, "Surveillance industrielle et détection d'anomalies par IA")
        canvas.setFillColor(CYAN)
        canvas.rect(2.2 * cm, height - 9.25 * cm, 5.0 * cm, 0.12 * cm, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 19)
        canvas.drawString(2.2 * cm, height - 11.7 * cm, "Rapport final détaillé intégré")
        canvas.setFont("Helvetica", 11.3)
        canvas.drawString(2.2 * cm, height - 12.55 * cm, "Contenu V1 complété par UML, MCD, résultats et captures réelles")
        canvas.setFont("Helvetica", 9)
        metadata = [
            "Rapport académique - Projet PIC",
            "Document : Rapport final global",
            "Encadrant : M. Gilchris",
            "Réalisé par : Aya Fadel - Hiba Zbari - Najoua Mouaddab",
            "Année universitaire : 2026-2027",
        ]
        for index, line in enumerate(metadata):
            canvas.drawString(2.2 * cm, 4.4 * cm - index * 0.52 * cm, line)
        canvas.restoreState()


def is_h1(flowable) -> bool:
    return isinstance(flowable, Paragraph) and flowable.style.name == "H1"


def introduction_story():
    story = section("Introduction générale")
    story += [
        P(
            "La transformation numérique de l'industrie manufacturière modifie en profondeur la manière dont "
            "les équipements sont surveillés et maintenus. Les machines modernes produisent en continu des "
            "mesures de température, vibration, pression, puissance, vitesse et cadence. Ces données permettent "
            "d'anticiper certaines dérives, mais elles restent bruitées et dépendent du régime de production."
        ),
        P(
            "SmartGuard AI est une preuve de concept de surveillance intelligente du moteur simulé M-01 d'une "
            "ligne d'embouteillage. Le système transforme les mesures en scores d'anomalie, en alertes explicables "
            "et en informations utilisables par la maintenance. Il ne commande pas automatiquement la machine et "
            "ne remplace ni l'inspection terrain ni le diagnostic d'un technicien."
        ),
        P(
            "Le rapport conserve le contenu fonctionnel et expérimental de la V1 et l'enrichit directement dans "
            "les chapitres concernés. Les cas d'utilisation figurent avec l'expression du besoin ; les diagrammes "
            "de classes et de séquence figurent dans la conception ; le MCD est placé avec le modèle de données ; "
            "le déploiement accompagne l'architecture ; les captures réelles apparaissent avec l'API et le dashboard."
        ),
        P(
            "La démarche couvre la chaîne complète : simulation de 86 400 observations, validation des données, "
            "construction de 24 variables d'entrée causales, comparaison d'Isolation Forest et de la PCA "
            "temporelle, sélection du seuil sur validation, évaluation chronologique, historisation, API FastAPI, "
            "dashboard Streamlit et modes d'exécution local et distribué."
        ),
    ]
    story += callout(
        "Principe de prudence - Les métriques obtenues décrivent le simulateur et la séparation chronologique "
        "retenue. Elles démontrent la cohérence du prototype, mais ne constituent pas une garantie sur une usine réelle."
    )
    story += subsection("Organisation du rapport")
    story += [
        P(
            "Les premiers chapitres précisent le besoin, le périmètre et les données. Les chapitres de conception "
            "décrivent l'architecture, les vues UML et le MCD. Les parties suivantes présentent les modèles, le "
            "protocole d'évaluation et les résultats. Le système livré est ensuite illustré par ses captures réelles. "
            "Les derniers chapitres traitent la qualité, la sécurité, la gestion du projet et l'industrialisation."
        )
    ]
    return story


def detailed_story():
    base = report_story()

    # Insert the V1 general introduction before the executive summary.
    with_intro = []
    inserted = False
    toc_inserted = False
    for flowable in base:
        if (
            not toc_inserted
            and isinstance(flowable, Paragraph)
            and flowable.style.name == "TOC"
            and flowable.getPlainText().strip() == "1. Résumé exécutif"
        ):
            with_intro.append(P("Introduction générale", "toc"))
            toc_inserted = True
        if (
            not inserted
            and is_h1(flowable)
            and flowable.getPlainText().strip() == "1. Résumé exécutif"
        ):
            with_intro.extend(introduction_story())
            inserted = True
        with_intro.append(flowable)

    # Each major chapter starts on a new page. This keeps the report detailed,
    # readable and longer than the supplied 18-page V1 without moving UML or
    # screenshots into annexes.
    final = []
    h1_seen = 0
    for flowable in with_intro:
        if is_h1(flowable):
            if h1_seen > 0 and final and not isinstance(final[-1], PageBreak):
                final.append(PageBreak())
            h1_seen += 1
        final.append(flowable)
    return final


def build():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    doc = DetailedFinalDoc(
        TARGET,
        "Rapport final détaillé intégré",
        "Contenu V1 complété dans les chapitres par UML, MCD et captures réelles",
    )
    doc.build(detailed_story())
    reader = PdfReader(str(TARGET))
    if len(reader.pages) < 19:
        raise ValueError(f"The detailed final report must not be shorter than V1: {len(reader.pages)} pages")
    print(f"Created {TARGET} ({len(reader.pages)} pages)")


if __name__ == "__main__":
    build()
