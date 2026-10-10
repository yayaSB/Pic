import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { FileBlob, Presentation, PresentationFile } from "@oai/artifact-tool";

const workspaceDir = "C:\\Users\\DELL\\Documents\\PIC";
const skillDir = "C:\\Users\\DELL\\.codex\\plugins\\cache\\openai-primary-runtime\\presentations\\26.1007.11041\\skills\\presentations";
const runtimePython = "C:\\Users\\DELL\\.cache\\codex-runtimes\\codex-primary-runtime\\dependencies\\python\\python.exe";
const buildDir = path.join(workspaceDir, ".codex-build", "presentations");
const outputDir = path.join(workspaceDir, "output", "pptx");
const stagingDir = path.join(workspaceDir, ".codex-finalizer");
const FONT = "Arial";

const { finalizePresentation, applyPresentationChartFont, makeNativeBulletParagraphs } = await import(
  pathToFileURL(path.join(skillDir, "container_tools", "artifact_tool_utils.mjs")).href
);

const C = {
  navy: "#12304A",
  navy2: "#0B2236",
  teal: "#0E7C86",
  cyan: "#39B7C4",
  orange: "#F08A4B",
  light: "#F3F7F8",
  ink: "#20323D",
  muted: "#5E7180",
  line: "#C9D8DE",
  white: "#FFFFFF",
  pale: "#DCE9EC",
  green: "#2C8F68",
  red: "#B84B4B",
};

async function writeBlob(filePath, blob) {
  await fs.mkdir(path.dirname(filePath), { recursive: true });
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

function addText(slide, text, left, top, width, height, options = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position: { left, top, width, height },
    fill: options.fill ?? "none",
    line: options.line ?? { style: "solid", fill: "none", width: 0 },
  });
  shape.text = text;
  shape.text.style = {
    typeface: FONT,
    fontSize: options.fontSize ?? 22,
    bold: options.bold ?? false,
    color: options.color ?? C.ink,
    alignment: options.align ?? "left",
    verticalAlignment: options.valign ?? "top",
    autoFit: "shrink",
  };
  return shape;
}

function addRect(slide, left, top, width, height, fill, options = {}) {
  return slide.shapes.add({
    geometry: options.geometry ?? "rect",
    position: { left, top, width, height },
    fill,
    line: options.line ?? { style: "solid", fill: options.stroke ?? fill, width: options.lineWidth ?? 0 },
    borderRadius: options.borderRadius,
  });
}

function addHeader(slide, session, title, number) {
  slide.background.fill = C.light;
  addRect(slide, 0, 0, 1280, 12, C.cyan);
  addText(slide, session.toUpperCase(), 72, 40, 350, 26, { fontSize: 13, bold: true, color: C.teal });
  addText(slide, title, 72, 78, 1050, 66, { fontSize: 32, bold: true, color: C.navy });
  addText(slide, String(number).padStart(2, "0"), 1130, 42, 78, 42, { fontSize: 24, bold: true, color: C.pale, align: "right" });
}

function addFooter(slide, source = "SmartGuard AI - simulation v1, graine 42") {
  addRect(slide, 72, 676, 1136, 1, C.line);
  addText(slide, source, 72, 684, 850, 20, { fontSize: 10, color: C.muted });
  addText(slide, "HESTIM 2026-2027", 1000, 684, 208, 20, { fontSize: 10, color: C.muted, align: "right" });
}

function addBullets(slide, items, left, top, width, height, options = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position: { left, top, width, height },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = makeNativeBulletParagraphs(items, {
    marginLeftPoints: options.marginLeftPoints ?? 20,
    hangingPoints: options.hangingPoints ?? 9,
    spaceAfterPoints: options.spaceAfterPoints ?? 10,
  });
  shape.text.style = {
    typeface: FONT,
    fontSize: options.fontSize ?? 21,
    color: options.color ?? C.ink,
    autoFit: "shrink",
  };
  return shape;
}

function addCover(slide, session, subtitle) {
  slide.background.fill = C.navy;
  addRect(slide, 0, 0, 1280, 14, C.cyan);
  addText(slide, "HESTIM  |  PIC 5A BIG DATA & IA", 72, 52, 560, 28, { fontSize: 14, bold: true, color: C.cyan });
  addText(slide, "SMARTGUARD AI", 72, 204, 870, 80, { fontSize: 50, bold: true, color: C.white });
  addText(slide, "Détection intelligente et explicable\ndes anomalies de production", 72, 292, 780, 100, { fontSize: 26, color: C.white });
  addRect(slide, 72, 420, 210, 8, C.cyan);
  addText(slide, session, 72, 470, 900, 54, { fontSize: 30, bold: true, color: C.white });
  addText(slide, subtitle, 72, 532, 900, 36, { fontSize: 18, color: C.pale });
  addText(slide, "Équipe et encadrant à compléter", 72, 650, 450, 22, { fontSize: 12, color: C.pale });
}

function addDecisionBand(slide, label, detail, color = C.teal, top = 176) {
  addRect(slide, 72, top, 1136, 102, C.white, { geometry: "roundRect", stroke: color, lineWidth: 2, borderRadius: "rounded-xl" });
  addRect(slide, 72, top, 16, 102, color);
  addText(slide, label, 112, top + 20, 280, 44, { fontSize: 26, bold: true, color });
  addText(slide, detail, 400, top + 18, 770, 56, { fontSize: 19, color: C.ink });
}

function addArchitecture(slide, top = 205) {
  const labels = ["Capteurs", "Kafka", "Fenêtres\n30 s", "PCA", "Score et\nexplication", "Historique"];
  const widths = [140, 130, 155, 130, 180, 150];
  let x = 72;
  labels.forEach((label, index) => {
    addRect(slide, x, top, widths[index], 96, index === 3 ? C.teal : C.white, {
      geometry: "roundRect",
      stroke: index === 3 ? C.teal : C.line,
      lineWidth: 1.5,
      borderRadius: "rounded-lg",
    });
    addText(slide, label, x + 10, top + 22, widths[index] - 20, 54, {
      fontSize: 18,
      bold: true,
      color: index === 3 ? C.white : C.navy,
      align: "center",
      valign: "middle",
    });
    if (index < labels.length - 1) {
      addRect(slide, x + widths[index] + 10, top + 34, 34, 26, C.cyan, { geometry: "rightArrow", stroke: C.cyan });
    }
    x += widths[index] + 54;
  });
  addRect(slide, 340, top + 166, 220, 76, C.white, { geometry: "roundRect", stroke: C.line, lineWidth: 1.3, borderRadius: "rounded-lg" });
  addText(slide, "API FastAPI", 355, top + 188, 190, 28, { fontSize: 20, bold: true, color: C.navy, align: "center" });
  addRect(slide, 710, top + 166, 240, 76, C.white, { geometry: "roundRect", stroke: C.line, lineWidth: 1.3, borderRadius: "rounded-lg" });
  addText(slide, "Dashboard Streamlit", 725, top + 188, 210, 28, { fontSize: 20, bold: true, color: C.navy, align: "center" });
  addRect(slide, 578, top + 190, 90, 26, C.cyan, { geometry: "rightArrow", stroke: C.cyan });
}

function addMetricChart(slide, left = 540, top = 190, width = 650, height = 370) {
  const chart = slide.charts.add("bar", {
    position: { left, top, width, height },
    categories: ["Précision", "Rappel", "F1", "AUC-PR"],
    series: [
      { name: "Isolation Forest", values: [0.6308, 0.6833, 0.6560, 0.6120], fill: C.orange },
      { name: "PCA temporelle", values: [0.7949, 0.7750, 0.7848, 0.7145], fill: C.teal },
    ],
    barOptions: { direction: "column", grouping: "clustered", gapWidth: 70 },
    hasLegend: true,
    legend: { position: "bottom", overlay: false, textStyle: { fill: C.muted, fontSize: 12 } },
    yAxis: { min: 0, max: 1, majorUnit: 0.2, numberFormatCode: "0.0", textStyle: { fill: C.muted, fontSize: 11 }, majorGridlines: { style: "solid", fill: C.line, width: 1 } },
    xAxis: { textStyle: { fill: C.ink, fontSize: 12 }, line: { style: "solid", fill: C.line, width: 1 } },
    dataLabels: { showValue: true, position: "outEnd", numberFormatCode: "0.00", textStyle: { fill: C.ink, fontSize: 10 } },
    chartFill: C.light,
    plotAreaFill: C.light,
    chartLine: { style: "solid", fill: C.light, width: 0 },
  });
  applyPresentationChartFont(chart, { fontFamily: FONT });
  return chart;
}

function addKpi(slide, value, label, left, top, color = C.teal) {
  addText(slide, value, left, top, 220, 70, { fontSize: 42, bold: true, color });
  addText(slide, label, left, top + 68, 220, 48, { fontSize: 16, color: C.muted });
}

function addStatusRows(slide, rows, left, top, width) {
  rows.forEach((row, index) => {
    const y = top + index * 74;
    addText(slide, row[0], left, y, 250, 48, { fontSize: 20, bold: true, color: C.navy });
    addText(slide, row[1], left + 270, y, width - 420, 48, { fontSize: 17, color: C.ink });
    addText(slide, row[2], left + width - 135, y, 135, 40, { fontSize: 16, bold: true, color: row[2] === "VALIDÉ" ? C.green : C.orange, align: "right" });
    addRect(slide, left, y + 58, width, 1, C.line);
  });
}

function notes(slide, points) {
  slide.speakerNotes.text = points;
  slide.speakerNotes.setVisible(true);
}

function newPresentation() {
  return Presentation.create({ slideSize: { width: 1280, height: 720 } });
}

function deckSession1() {
  const p = newPresentation();
  let s = p.slides.add();
  addCover(s, "Séance 1 - Lancement et cadrage", "Planification, responsabilités et architecture cible");
  notes(s, ["Présenter le cas industriel et la décision de cadrage.", "Source : fiche PIC HESTIM fournie et rapport de séance 1."]);

  s = p.slides.add(); addHeader(s, "Séance 1", "Mission et résultat attendu", 2);
  addDecisionBand(s, "MISSION", "Détecter une dérive avant l'arrêt et fournir une alerte compréhensible à l'opérateur.");
  addKpi(s, "1 s", "fréquence de télémétrie", 92, 340);
  addKpi(s, "6", "capteurs supervisés", 370, 340);
  addKpi(s, "5", "familles d'anomalies", 650, 340);
  addKpi(s, "1", "commande de démonstration", 930, 340);
  addFooter(s); notes(s, ["Relier les objectifs techniques à un besoin opérateur concret."]);

  s = p.slides.add(); addHeader(s, "Séance 1", "Processus et anomalies cibles", 3);
  addText(s, "Moteur M-01", 72, 180, 300, 44, { fontSize: 26, bold: true, color: C.teal });
  addBullets(s, ["Température et vibration", "Pression et puissance", "Vitesse et temps de cycle"], 72, 240, 420, 230, { fontSize: 22 });
  addText(s, "Anomalies simulées", 560, 180, 400, 44, { fontSize: 26, bold: true, color: C.teal });
  addBullets(s, ["Usure de roulement", "Défaillance du refroidissement", "Fuite de pression", "Surcharge moteur", "Perte capteur"], 560, 240, 560, 300, { fontSize: 21 });
  addText(s, "Aucune donnée confidentielle. Les étiquettes servent uniquement à l'évaluation.", 72, 590, 1040, 40, { fontSize: 18, color: C.muted });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 1", "Critères d'acceptation", 4);
  addBullets(s, [
    "Ingestion ou rejeu d'une mesure par seconde",
    "Historique des mesures, scores, alertes et versions",
    "Deux modèles comparés avec métriques adaptées",
    "Trois contributions de capteurs par alerte",
    "Mode local, Docker Compose et tests automatisés",
  ], 110, 185, 1020, 350, { fontSize: 25, spaceAfterPoints: 15 });
  addDecisionBand(s, "SORTIE", "Flux normal, anomalie injectée, score, explication, alerte et visualisation.", C.orange, 560);
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 1", "Architecture cible", 5); addArchitecture(s, 205);
  addText(s, "Le mode local sécurise la démonstration. Le chemin Kafka, Spark et PostgreSQL prépare la montée en charge.", 110, 560, 1010, 64, { fontSize: 21, color: C.ink, align: "center" });
  addFooter(s, "Architecture SmartGuard v1");

  s = p.slides.add(); addHeader(s, "Séance 1", "Plan de travail et responsabilités", 6);
  const milestones = [["S1", "Cadrage"], ["S2", "Pipeline + modèle"], ["S3", "Intégration"], ["S4", "Produit final"]];
  milestones.forEach((m, i) => {
    const x = 90 + i * 290;
    addText(s, m[0], x, 200, 80, 54, { fontSize: 30, bold: true, color: C.cyan });
    addText(s, m[1], x, 260, 220, 50, { fontSize: 20, bold: true, color: C.navy });
    if (i < 3) addRect(s, x + 210, 214, 58, 24, C.pale, { geometry: "rightArrow", stroke: C.pale });
  });
  addText(s, "Chef de projet", 90, 400, 250, 34, { fontSize: 20, bold: true, color: C.teal });
  addText(s, "Data engineering", 375, 400, 250, 34, { fontSize: 20, bold: true, color: C.teal });
  addText(s, "Data science", 660, 400, 250, 34, { fontSize: 20, bold: true, color: C.teal });
  addText(s, "App et MLOps", 945, 400, 250, 34, { fontSize: 20, bold: true, color: C.teal });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 1", "Risques et décision attendue", 7);
  addStatusRows(s, [
    ["Fausses alertes", "Seuil sur validation et deux niveaux de criticité", "PRIORITÉ"],
    ["Démonstration instable", "Mode local validé comme repli", "MAÎTRISÉ"],
    ["Explication abusive", "Contributions observées, validation humaine", "MAÎTRISÉ"],
    ["Traçabilité", "Commits, versions et journal de validation", "À SUIVRE"],
  ], 90, 190, 1080);
  addDecisionBand(s, "GO/NOGO", "Valider le contrat de données, le pipeline et un premier modèle démontrable.", C.orange, 548);
  addFooter(s);
  return { presentation: p, charts: [] };
}

function deckSession2() {
  const p = newPresentation();
  let s = p.slides.add(); addCover(s, "Séance 2 - Go/noGo", "État d'avancement et preuves techniques");
  notes(s, ["Annoncer l'avis GO avec actions ciblées.", "Source : exécution locale SmartGuard v1."]);

  s = p.slides.add(); addHeader(s, "Séance 2", "Avis proposé", 2);
  addDecisionBand(s, "GO", "La chaîne locale génère, entraîne, détecte, explique et historise en une commande.", C.green);
  addStatusRows(s, [
    ["Données", "6 000 mesures, cinq anomalies", "VALIDÉ"],
    ["Prétraitement", "42 variables temporelles causales", "VALIDÉ"],
    ["Modèles", "Isolation Forest et PCA comparés", "VALIDÉ"],
    ["Restitution", "API et dashboard en intégration", "EN COURS"],
  ], 92, 330, 1080); addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 2", "Preuve de bout en bout", 3);
  addArchitecture(s, 195);
  addKpi(s, "6 000", "mesures simulées", 110, 520);
  addKpi(s, "42", "variables construites", 400, 520);
  addKpi(s, "3/3", "tests automatisés", 690, 520, C.green);
  addKpi(s, "1", "commande complète", 980, 520);
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 2", "Données et préparation", 4);
  addText(s, "Découpage temporel", 72, 185, 390, 40, { fontSize: 25, bold: true, color: C.teal });
  addText(s, "60 %", 72, 245, 210, 64, { fontSize: 42, bold: true, color: C.navy });
  addText(s, "apprentissage normal", 72, 310, 270, 34, { fontSize: 18, color: C.muted });
  addText(s, "20 %", 360, 245, 210, 64, { fontSize: 42, bold: true, color: C.navy });
  addText(s, "validation des seuils", 360, 310, 270, 34, { fontSize: 18, color: C.muted });
  addText(s, "20 %", 650, 245, 210, 64, { fontSize: 42, bold: true, color: C.navy });
  addText(s, "test figé", 650, 310, 220, 34, { fontSize: 18, color: C.muted });
  addBullets(s, ["Imputation causale", "Indicateur de valeur manquante", "Moyenne et écart type sur 5 s et 30 s", "Variation instantanée", "Mise à l'échelle robuste"], 72, 405, 980, 220, { fontSize: 20 });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 2", "La PCA temporelle offre le meilleur compromis", 5);
  addMetricChart(s, 500, 185, 700, 380);
  addKpi(s, "0,7848", "F1 sur le test", 78, 210, C.teal);
  addKpi(s, "0,7750", "rappel", 78, 350, C.teal);
  addKpi(s, "5,00 %", "fausses alertes", 78, 490, C.green);
  addText(s, "Isolation Forest : F1 0,6560 et 10,00 % de fausses alertes.", 500, 590, 700, 36, { fontSize: 18, color: C.muted });
  addFooter(s, "Source : artifacts/metrics.json, test chronologique 1 200 mesures");
  notes(s, ["Les seuils utilisent seulement la validation.", "Les données restent simulées ; éviter toute conclusion sur une usine réelle."]);

  s = p.slides.add(); addHeader(s, "Séance 2", "Traçabilité et limites", 6);
  addBullets(s, ["Graine 42 et configuration centralisée", "Modèle Joblib et métriques JSON", "Résultats CSV, JSONL et SQLite", "Dockerfile et Docker Compose", "Journal objectif, version, résultat, écart, correction"], 80, 190, 560, 360, { fontSize: 22 });
  addText(s, "Limites au jalon", 720, 190, 380, 44, { fontSize: 26, bold: true, color: C.orange });
  addBullets(s, ["Streaming à exécuter", "Latence à mesurer", "Dashboard à finaliser", "Panne base à tester"], 720, 250, 420, 280, { fontSize: 22 });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 2", "Actions avant la mi-parcours", 7);
  addBullets(s, ["Exécuter le rejeu avec Redpanda", "Mesurer la latence événement-alerte", "Finaliser API et tableau de bord", "Tester flux interrompu et dérive lente", "Préparer le scénario final et le repli local"], 120, 190, 990, 360, { fontSize: 26, spaceAfterPoints: 14 });
  addDecisionBand(s, "PROCHAIN JALON", "Chaîne quasi complète, explicabilité lisible et cas limites documentés.", C.orange, 552);
  addFooter(s);
  return { presentation: p, charts: [5] };
}

function deckSession3() {
  const p = newPresentation();
  let s = p.slides.add(); addCover(s, "Séance 3 - Mi-parcours", "Intégration, robustesse et préparation finale");

  s = p.slides.add(); addHeader(s, "Séance 3", "État de la chaîne intégrée", 2);
  addDecisionBand(s, "QUASI COMPLÈTE", "Le mode local est stable. Le streaming, l'API, l'interface et Docker sont implémentés.", C.green);
  addStatusRows(s, [
    ["Pipeline local", "Génération jusqu'au stockage", "VALIDÉ"],
    ["Streaming", "Producteur et consommateur Kafka", "VALIDÉ"],
    ["Restitution", "API et historique des alertes", "VALIDÉ"],
    ["Exploitation", "Latence et reprise base", "EN COURS"],
  ], 92, 330, 1080); addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 3", "Traitement temps réel et montée en charge", 3); addArchitecture(s, 190);
  addBullets(s, ["Partition par machine", "Fenêtre causale de 30 secondes", "Watermark et checkpoint Spark", "PostgreSQL pour les écritures concurrentes"], 150, 500, 980, 150, { fontSize: 20 });
  addFooter(s, "Architecture SmartGuard v1");

  s = p.slides.add(); addHeader(s, "Séance 3", "Résultats du modèle retenu", 4); addMetricChart(s, 500, 185, 700, 380);
  addKpi(s, "0,7949", "précision", 76, 205);
  addKpi(s, "0,7750", "rappel", 76, 345);
  addKpi(s, "0,7848", "F1", 76, 485);
  addFooter(s, "Source : artifacts/metrics.json, test chronologique");

  s = p.slides.add(); addHeader(s, "Séance 3", "Une alerte reste une preuve statistique", 5);
  addText(s, "ALERTE CRITIQUE", 80, 190, 400, 50, { fontSize: 28, bold: true, color: C.red });
  addText(s, "Score 2,41", 80, 252, 300, 58, { fontSize: 40, bold: true, color: C.navy });
  addText(s, "Contributions principales", 560, 190, 460, 44, { fontSize: 26, bold: true, color: C.teal });
  [["vibration_mm_s", "4,8"], ["temperature_c", "3,1"], ["power_kw", "1,7"]].forEach((r, i) => {
    const y = 270 + i * 92;
    addText(s, r[0], 560, y, 330, 42, { fontSize: 22, bold: true, color: C.navy });
    addText(s, r[1], 980, y, 110, 42, { fontSize: 22, bold: true, color: C.teal, align: "right" });
    addRect(s, 560, y + 50, 530 * (parseFloat(r[1].replace(",", ".")) / 5), 12, i === 0 ? C.orange : C.cyan);
  });
  addText(s, "Le système indique les signaux les plus éloignés du régime normal. Le technicien confirme la cause.", 80, 570, 1040, 52, { fontSize: 20, color: C.muted });
  addFooter(s, "Exemple illustratif issu de la logique d'explication");

  s = p.slides.add(); addHeader(s, "Séance 3", "Supervision et criticité", 6);
  addKpi(s, "4", "indicateurs opérateur", 90, 190);
  addKpi(s, "2", "niveaux d'alerte", 390, 190);
  addKpi(s, "3", "contributions affichées", 690, 190);
  addText(s, "Normal", 90, 390, 240, 44, { fontSize: 24, bold: true, color: C.green });
  addText(s, "score < 1,00", 90, 442, 240, 36, { fontSize: 18, color: C.muted });
  addText(s, "Warning", 430, 390, 240, 44, { fontSize: 24, bold: true, color: C.orange });
  addText(s, "1,00 à 1,35", 430, 442, 240, 36, { fontSize: 18, color: C.muted });
  addText(s, "Critical", 770, 390, 240, 44, { fontSize: 24, bold: true, color: C.red });
  addText(s, "score >= 1,35", 770, 442, 240, 36, { fontSize: 18, color: C.muted });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 3", "Robustesse et tests", 7);
  addStatusRows(s, [
    ["Valeur manquante", "Imputation et indicateur dédié", "VALIDÉ"],
    ["Valeur aberrante", "Score et contribution visibles", "VALIDÉ"],
    ["Dérive lente", "Erreur de reconstruction progressive", "VALIDÉ"],
    ["Base indisponible", "Retry et reprise à éprouver", "EN COURS"],
    ["Tests automatisés", "Générateur, variables, bout en bout", "3/3"],
  ], 90, 180, 1080); addFooter(s);

  s = p.slides.add(); addHeader(s, "Séance 3", "Plan de stabilisation", 8);
  addBullets(s, ["Répétition chronométrée du scénario", "Mesure p50 et p95 de la latence", "Test d'indisponibilité PostgreSQL", "Déploiement sur une machine vierge", "Gel de la version, du rapport et des supports"], 120, 190, 1000, 370, { fontSize: 26, spaceAfterPoints: 15 });
  addDecisionBand(s, "SORTIE S3", "Version candidate prête à démontrer et limites clairement annoncées.", C.orange, 552);
  addFooter(s);
  return { presentation: p, charts: [4] };
}

function deckSession4() {
  const p = newPresentation();
  let s = p.slides.add(); addCover(s, "Séance 4 - Soutenance", "Démonstration de bout en bout et résultats finaux");

  s = p.slides.add(); addHeader(s, "Soutenance", "Un besoin opérateur précis", 2);
  addDecisionBand(s, "PROBLÈME", "Une dérive faible peut devenir un arrêt, mais une alerte opaque est ignorée.", C.orange);
  addText(s, "Question", 80, 350, 250, 42, { fontSize: 25, bold: true, color: C.teal });
  addText(s, "Comment détecter tôt, expliquer simplement et conserver une preuve exploitable ?", 80, 405, 1030, 90, { fontSize: 34, bold: true, color: C.navy });
  addText(s, "Cas démontré : moteur M-01 d'une ligne d'embouteillage simulée.", 80, 555, 900, 40, { fontSize: 20, color: C.muted });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Soutenance", "Architecture de la solution", 3); addArchitecture(s, 195);
  addText(s, "Un mode local reproductible et un chemin distribué partagent le même modèle.", 150, 565, 980, 48, { fontSize: 22, bold: true, color: C.navy, align: "center" });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Soutenance", "Données et anomalies", 4);
  addKpi(s, "6 000", "mesures", 90, 190);
  addKpi(s, "6", "capteurs", 360, 190);
  addKpi(s, "5", "types d'anomalie", 630, 190);
  addKpi(s, "42", "variables temporelles", 900, 190);
  addBullets(s, ["Usure de roulement", "Défaillance du refroidissement", "Fuite de pression", "Surcharge moteur", "Perte capteur"], 140, 390, 920, 220, { fontSize: 23 });
  addFooter(s, "Jeu simulé, sans données confidentielles");

  s = p.slides.add(); addHeader(s, "Soutenance", "Protocole sans fuite temporelle", 5);
  const splits = [["60 %", "Apprentissage\nnormal", C.teal], ["20 %", "Validation\ndes seuils", C.cyan], ["20 %", "Test\nfigé", C.orange]];
  splits.forEach((r, i) => {
    const x = 105 + i * 380;
    addRect(s, x, 205, 300, 200, C.white, { geometry: "roundRect", stroke: r[2], lineWidth: 3, borderRadius: "rounded-xl" });
    addText(s, r[0], x + 30, 245, 240, 64, { fontSize: 44, bold: true, color: r[2], align: "center" });
    addText(s, r[1], x + 30, 320, 240, 70, { fontSize: 22, bold: true, color: C.navy, align: "center" });
  });
  addText(s, "Le test n'intervient ni dans l'entraînement ni dans le choix du seuil.", 160, 500, 960, 54, { fontSize: 24, bold: true, color: C.navy, align: "center" });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Soutenance", "La PCA temporelle domine sur le test", 6); addMetricChart(s, 500, 185, 700, 380);
  addKpi(s, "0,7848", "F1", 80, 205);
  addKpi(s, "0,7145", "AUC-PR", 80, 345);
  addKpi(s, "5,00 %", "fausses alertes", 80, 485, C.green);
  addFooter(s, "Source : artifacts/metrics.json, test de 1 200 mesures");
  notes(s, ["La PCA est meilleure, mais 5 % de fausses alertes restent élevés en production.", "Les résultats proviennent du même générateur et ne prouvent pas la généralisation."]);

  s = p.slides.add(); addHeader(s, "Soutenance", "Explication d'une alerte", 7);
  addText(s, "Score 2,41", 80, 200, 380, 80, { fontSize: 46, bold: true, color: C.red });
  addText(s, "CRITICAL", 80, 292, 300, 40, { fontSize: 22, bold: true, color: C.red });
  [["Vibration", 0.96], ["Température", 0.63], ["Puissance", 0.35]].forEach((r, i) => {
    const y = 205 + i * 110;
    addText(s, r[0], 560, y, 260, 42, { fontSize: 23, bold: true, color: C.navy });
    addRect(s, 560, y + 52, 520 * r[1], 18, i === 0 ? C.orange : C.cyan);
  });
  addDecisionBand(s, "PRINCIPE", "Le modèle montre les signaux contributifs. La maintenance valide la cause.", C.teal, 548);
  addFooter(s, "Exemple illustratif de restitution");

  s = p.slides.add(); addHeader(s, "Soutenance", "Démonstration de bout en bout", 8);
  const steps = [["01", "Flux normal"], ["02", "Anomalie rejouée"], ["03", "Score"], ["04", "Explication"], ["05", "Alerte et historique"]];
  steps.forEach((r, i) => {
    const x = 62 + i * 244;
    addText(s, r[0], x, 215, 80, 50, { fontSize: 28, bold: true, color: C.cyan });
    addText(s, r[1], x, 282, 190, 72, { fontSize: 21, bold: true, color: C.navy });
    if (i < 4) addRect(s, x + 175, 226, 48, 24, C.pale, { geometry: "rightArrow", stroke: C.pale });
  });
  addText(s, "Plan B", 80, 470, 180, 42, { fontSize: 24, bold: true, color: C.orange });
  addText(s, "Le scénario local reconstruit les données, le modèle, les alertes et SQLite en une commande.", 260, 467, 900, 60, { fontSize: 22, color: C.ink });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Soutenance", "Qualité, reproductibilité et limites", 9);
  addText(s, "Preuves", 80, 185, 300, 44, { fontSize: 28, bold: true, color: C.teal });
  addBullets(s, ["3 tests automatisés réussis", "Dockerfile et Docker Compose", "Artefact et métriques versionnés", "Journal de validation"], 80, 245, 500, 300, { fontSize: 22 });
  addText(s, "Limites", 700, 185, 300, 44, { fontSize: 28, bold: true, color: C.orange });
  addBullets(s, ["Données simulées", "5 % de fausses alertes", "Latence distribuée à qualifier", "Diagnostic humain obligatoire"], 700, 245, 500, 300, { fontSize: 22 });
  addFooter(s);

  s = p.slides.add(); addHeader(s, "Soutenance", "Conclusion et recommandation", 10);
  addDecisionBand(s, "RÉSULTAT", "Une preuve de concept complète, reproductible et explicable.", C.green);
  addText(s, "Prochaine décision", 90, 350, 360, 50, { fontSize: 28, bold: true, color: C.teal });
  addText(s, "Qualifier la PCA sur un jeu public industriel, puis sur une machine pilote avec un seuil défini par le coût métier.", 90, 415, 1030, 110, { fontSize: 32, bold: true, color: C.navy });
  addText(s, "La performance simulée valide le prototype. Elle ne constitue pas une garantie industrielle.", 90, 575, 1000, 42, { fontSize: 19, color: C.muted });
  addFooter(s);
  return { presentation: p, charts: [6] };
}

const decks = [
  { slug: "SmartGuard_Seance_1_Cadrage", title: "Séance 1 - Cadrage", build: deckSession1, count: 7 },
  { slug: "SmartGuard_Seance_2_GoNoGo", title: "Séance 2 - Go/noGo", build: deckSession2, count: 7 },
  { slug: "SmartGuard_Seance_3_MiParcours", title: "Séance 3 - Mi-parcours", build: deckSession3, count: 8 },
  { slug: "SmartGuard_Seance_4_Soutenance", title: "Séance 4 - Soutenance", build: deckSession4, count: 10 },
];

await fs.mkdir(buildDir, { recursive: true });
await fs.mkdir(outputDir, { recursive: true });
await fs.mkdir(stagingDir, { recursive: true });

for (const spec of decks) {
  const { presentation, charts } = spec.build();
  const deckBuildDir = path.join(buildDir, spec.slug);
  const previewDir = path.join(deckBuildDir, "previews");
  await fs.mkdir(previewDir, { recursive: true });

  for (const [index, slide] of presentation.slides.items.entries()) {
    const png = await presentation.export({ slide, format: "png", scale: 1 });
    await writeBlob(path.join(previewDir, `draft-${String(index + 1).padStart(2, "0")}.png`), png);
  }

  const candidatePath = path.join(stagingDir, `${spec.slug}-candidate.pptx`);
  const finalPath = path.join(outputDir, `${spec.slug}_Final.pptx`);
  await (await PresentationFile.exportPptx(presentation)).save(candidatePath);

  await finalizePresentation({
    workspaceDir,
    candidatePath,
    finalPath,
    pythonExecutable: runtimePython,
    integrityValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_package_integrity.py"),
    layoutValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_layout_geometry.py"),
    layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-bullet-geometry", "--validate-heading-fit"],
    explicitTotalSlideCount: spec.count,
    requiredNativeTableOwnerSlides: [],
    requiredNativeChartOwnerSlides: charts,
    materializeLiteralChartWorkbooks: true,
    fontPolicy: { basis: "design", families: [FONT] },
    verifyArtifactToolImport: true,
    receiptPath: path.join(stagingDir, `${spec.slug}_Final.validation.json`),
  });

  const finalDeck = await PresentationFile.importPptx(await FileBlob.load(finalPath));
  const finalPreviewDir = path.join(deckBuildDir, "final-previews");
  await fs.mkdir(finalPreviewDir, { recursive: true });
  for (const [index, slide] of finalDeck.slides.items.entries()) {
    const png = await finalDeck.export({ slide, format: "png", scale: 1 });
    await writeBlob(path.join(finalPreviewDir, `slide-${String(index + 1).padStart(2, "0")}.png`), png);
  }
  const montage = await finalDeck.export({ format: "webp", montage: true });
  await writeBlob(path.join(deckBuildDir, `${spec.slug}-montage.webp`), montage);
  console.log(finalPath);
}
