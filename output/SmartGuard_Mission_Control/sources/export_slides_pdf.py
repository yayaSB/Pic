from pathlib import Path

from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas


ROOT = Path(__file__).resolve().parents[3]
PREVIEWS = ROOT / ".codex-build" / "mission-control" / "simple-final-previews"
OUTPUT = Path(__file__).resolve().parents[1] / "SmartGuard_AI_Seance_1_Cadrage.pdf"
PAGE = (960, 540)


def build() -> None:
    slides = sorted(PREVIEWS.glob("slide-*.png"))
    if len(slides) != 10:
        raise RuntimeError(f"10 aperçus attendus, {len(slides)} trouvés")

    canvas = Canvas(str(OUTPUT), pagesize=PAGE, pageCompression=1)
    canvas.setTitle("SmartGuard AI - Industrial Intelligence Mission Control")
    canvas.setAuthor("Équipe SmartGuard AI")
    for slide in slides:
        canvas.drawImage(ImageReader(str(slide)), 0, 0, width=PAGE[0], height=PAGE[1])
        canvas.showPage()
    canvas.save()
    print(OUTPUT)


if __name__ == "__main__":
    build()
