import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const WORKSPACE = "C:\\Users\\DELL\\Documents\\PIC";
const SKILL = "C:\\Users\\DELL\\.codex\\plugins\\cache\\openai-primary-runtime\\presentations\\26.1123.11515\\skills\\presentations";
const SOURCE = path.join(WORKSPACE, "output", "pptx", "SmartGuard_Seance_4_Soutenance_Final.pptx");
const BUILD = path.join(WORKSPACE, ".codex-build", "v1-enrichie");
const DRAFT = path.join(BUILD, "SmartGuard_Soutenance_V1_Enrichie_Draft.pptx");
const MONTAGE = path.join(BUILD, "montage-v1-enrichie.webp");
const DASHBOARD = path.join(WORKSPACE, "assets", "screenshots", "smartguard_dashboard.png");
const SWAGGER = path.join(WORKSPACE, "assets", "screenshots", "smartguard_api_swagger.png");

const { importRuntimeModule } = await import(pathToFileURL(path.join(SKILL, "container_tools", "runtime_helpers.mjs")).href);
const { FileBlob, PresentationFile } = await importRuntimeModule("@oai/artifact-tool");
const { applyPresentationChartFont } = await import(pathToFileURL(path.join(SKILL, "container_tools", "artifact_tool_utils.mjs")).href);
const dashboardBytes = new Uint8Array(await fs.readFile(DASHBOARD));
const swaggerBytes = new Uint8Array(await fs.readFile(SWAGGER));

const C = {
  navy: "#12304A",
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
};
const FONT = "Arial";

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
    fontSize: options.fontSize ?? 18,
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

function addHeader(slide, title, number, section = "ANNEXE TECHNIQUE") {
  slide.background.fill = C.light;
  addRect(slide, 0, 0, 1280, 12, C.cyan);
  addText(slide, section, 72, 40, 350, 26, { fontSize: 13, bold: true, color: C.teal });
  addText(slide, title, 72, 78, 1060, 62, { fontSize: 32, bold: true, color: C.navy });
  addText(slide, String(number).padStart(2, "0"), 1130, 42, 78, 42, { fontSize: 24, bold: true, color: C.pale, align: "right" });
}

function addFooter(slide, number, source = "SmartGuard AI - prototype local") {
  addRect(slide, 72, 676, 1136, 1, C.line);
  addText(slide, source, 72, 684, 820, 20, { fontSize: 10, color: C.muted });
  addText(slide, `HESTIM 2026-2027  |  ${String(number).padStart(2, "0")}`, 970, 684, 238, 20, { fontSize: 10, color: C.muted, align: "right" });
}

function addNote(slide, oral, source) {
  slide.speakerNotes.text = `À dire : ${oral}\n\nSource : ${source}`;
}

function addLabel(slide, text, left, top, width, fill, color = C.white) {
  const box = addRect(slide, left, top, width, 34, fill, { stroke: fill, lineWidth: 0 });
  addText(slide, text, left + 8, top + 7, width - 16, 21, { fontSize: 13, bold: true, color, align: "center", valign: "middle" });
  return box;
}

function connect(slide, source, target, options = {}) {
  return slide.shapes.connect(source, target, {
    kind: options.kind ?? "straight",
    fromSide: options.fromSide ?? "right",
    toSide: options.toSide ?? "left",
    line: { style: "solid", fill: options.color ?? C.teal, width: options.width ?? 2 },
    tail: options.arrow === false ? undefined : { type: "triangle", width: "sm", length: "sm" },
  });
}

function entity(slide, name, fields, left, top, width = 188) {
  const height = 44 + fields.length * 25;
  const body = addRect(slide, left, top, width, height, C.white, { stroke: C.line, lineWidth: 1 });
  addRect(slide, left, top, width, 38, C.navy, { stroke: C.navy });
  addText(slide, name, left + 10, top + 9, width - 20, 22, { fontSize: 15, bold: true, color: C.white, align: "center" });
  fields.forEach((field, i) => {
    addText(slide, field, left + 12, top + 48 + i * 25, width - 24, 20, {
      fontSize: 12,
      bold: field.startsWith("#"),
      color: field.startsWith("#") ? C.teal : C.ink,
    });
  });
  return body;
}

const presentation = await PresentationFile.importPptx(await FileBlob.load(SOURCE));

// Répare uniquement le classeur interne manquant du graphique d'origine.
// L'emplacement, les séries, les valeurs et l'apparence restent identiques à la V1.
presentation.delete("ch/lwn61wvy");
{
  const chart = presentation.slides.items[5].charts.add("bar", {
    position: { left: 500, top: 185, width: 700, height: 380 },
    title: "Comparaison des performances sur le jeu de test",
    titlePlacement: "none",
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
}

// 11. Section annexe. Les dix diapositives originales restent intactes.
{
  const s = presentation.slides.add();
  s.background.fill = C.navy;
  addRect(s, 0, 0, 1280, 12, C.cyan);
  addText(s, "COMPLÉMENTS AJOUTÉS À LA V1", 72, 65, 520, 28, { fontSize: 14, bold: true, color: C.cyan });
  addText(s, "Annexes techniques", 72, 150, 750, 70, { fontSize: 40, bold: true, color: C.white });
  addText(s, "UML, MCD et captures réelles de la plateforme", 72, 235, 820, 55, { fontSize: 23, color: C.pale });
  const y = 390;
  const items = [
    ["01", "UML", "Cas d'utilisation et séquence"],
    ["02", "MCD", "Structure des données"],
    ["03", "CAPTURES", "Dashboard et API FastAPI"],
  ];
  items.forEach(([n, title, subtitle], i) => {
    const x = 72 + i * 380;
    addText(s, n, x, y, 50, 38, { fontSize: 22, bold: true, color: C.cyan });
    addText(s, title, x + 58, y, 250, 32, { fontSize: 20, bold: true, color: C.white });
    addText(s, subtitle, x + 58, y + 42, 265, 54, { fontSize: 14, color: C.pale });
  });
  addText(s, "Le contenu initial de la soutenance est conservé sans suppression.", 72, 628, 850, 25, { fontSize: 13, color: C.pale });
  addText(s, "11", 1134, 635, 74, 30, { fontSize: 18, bold: true, color: C.cyan, align: "right" });
  addNote(s, "Cette section complète la V1. Elle apporte les vues de conception et les preuves visuelles demandées, sans modifier les dix diapositives initiales.", "Rapport V2 enrichi et prototype SmartGuard AI.");
}

// 12. UML cas d'utilisation + séquence
{
  const s = presentation.slides.add();
  addHeader(s, "UML : acteurs et séquence de détection", 12);

  addLabel(s, "CAS D'UTILISATION", 72, 160, 300, C.teal);
  const system = addRect(s, 225, 215, 355, 360, "none", { stroke: C.line, lineWidth: 1 });
  addText(s, "Système SmartGuard AI", 270, 230, 265, 30, { fontSize: 16, bold: true, color: C.navy, align: "center" });
  const operator = addRect(s, 76, 275, 120, 74, C.pale, { geometry: "ellipse", stroke: C.teal, lineWidth: 2 });
  addText(s, "Opérateur", 86, 301, 100, 22, { fontSize: 12, bold: true, color: C.navy, align: "center" });
  const maint = addRect(s, 76, 430, 120, 74, "#FFF3EA", { geometry: "ellipse", stroke: C.orange, lineWidth: 2 });
  addText(s, "Maintenance", 86, 456, 100, 22, { fontSize: 11, bold: true, color: C.navy, align: "center" });

  const useCases = [
    ["Surveiller les capteurs", 285, 285],
    ["Consulter les alertes", 285, 365],
    ["Voir l'explication", 285, 445],
    ["Acquitter une alerte", 285, 525],
  ];
  const caseShapes = useCases.map(([label, x, y]) => {
    const sh = addRect(s, x, y, 235, 48, C.light, { geometry: "ellipse", stroke: C.cyan, lineWidth: 1 });
    addText(s, label, x + 14, y + 14, 207, 20, { fontSize: 13, bold: true, color: C.ink, align: "center" });
    return sh;
  });
  caseShapes.slice(0, 3).forEach((uc) => connect(s, operator, uc, { arrow: false, color: C.teal }));
  connect(s, maint, caseShapes[3], { arrow: false, color: C.orange });

  addLabel(s, "SÉQUENCE PRINCIPALE", 660, 160, 300, C.orange);
  const lifelines = [
    ["Capteurs", 680],
    ["API", 820],
    ["Modèle", 960],
    ["Base", 1100],
  ];
  const heads = lifelines.map(([label, x]) => {
    const h = addRect(s, x, 220, 98, 44, C.white, { stroke: C.line, lineWidth: 1 });
    addText(s, label, x + 8, 234, 82, 20, { fontSize: 13, bold: true, color: C.navy, align: "center" });
    addRect(s, x + 48, 264, 2, 315, C.line);
    return h;
  });
  const msgs = [
    ["1. mesure", 729, 295, 140, C.teal, "right"],
    ["2. prétraiter", 869, 355, 140, C.teal, "right"],
    ["3. score + explication", 869, 420, 140, C.orange, "left"],
    ["4. enregistrer", 869, 485, 280, C.teal, "right"],
  ];
  msgs.forEach(([label, x, y, width, color, direction]) => {
    addRect(s, x, y, width, 8, color, { geometry: direction === "left" ? "leftArrow" : "rightArrow", stroke: color, lineWidth: 0 });
    addText(s, label, x, y - 25, width, 19, { fontSize: 11, bold: true, color, align: "center" });
  });
  addText(s, "L'alerte n'est créée que si le score dépasse le seuil du modèle actif.", 680, 600, 500, 42, { fontSize: 14, color: C.muted, align: "center" });
  addFooter(s, 12, "UML simplifié - cas d'utilisation et séquence");
  addNote(s, "À gauche, l'opérateur consulte les mesures, les alertes et leur explication. L'équipe maintenance acquitte l'alerte après vérification. À droite, chaque mesure passe par l'API, le modèle calcule un score, puis le résultat est conservé dans la base.", "docs/uml/01_cas_utilisation.puml et docs/uml/03_sequence_detection.puml.");
}

// 13. MCD
{
  const s = presentation.slides.add();
  addHeader(s, "MCD : organisation des données", 13);
  addText(s, "Le modèle conceptuel relie la machine, les mesures, les scores, les alertes et les versions de modèle.", 72, 145, 1030, 40, { fontSize: 16, color: C.muted });

  const motor = entity(s, "MOTEUR", ["# id_moteur", "nom", "ligne", "statut"], 72, 245, 180);
  const measure = entity(s, "MESURE", ["# id_mesure", "horodatage", "température", "vibration", "pression", "puissance", "vitesse", "temps_cycle"], 330, 210, 205);
  const score = entity(s, "SCORE_ANOMALIE", ["# id_score", "valeur", "seuil", "est_anomalie"], 615, 245, 205);
  const alert = entity(s, "ALERTE", ["# id_alerte", "niveau", "statut", "explication", "créée_le"], 920, 210, 205);
  const model = entity(s, "MODELE", ["# id_modele", "version", "algorithme", "seuil", "actif"], 615, 470, 205);

  connect(s, motor, measure, { color: C.teal });
  connect(s, measure, score, { color: C.teal });
  connect(s, score, alert, { color: C.orange });
  connect(s, model, score, { color: C.teal, fromSide: "top", toSide: "bottom" });

  addText(s, "1,N", 270, 313, 50, 20, { fontSize: 12, bold: true, color: C.teal, align: "center" });
  addText(s, "1,1", 548, 313, 50, 20, { fontSize: 12, bold: true, color: C.teal, align: "center" });
  addText(s, "0,1", 842, 313, 50, 20, { fontSize: 12, bold: true, color: C.orange, align: "center" });
  addText(s, "1,N", 700, 440, 50, 20, { fontSize: 12, bold: true, color: C.teal, align: "center" });
  addRect(s, 90, 555, 415, 74, "#E9F4F5", { stroke: C.cyan, lineWidth: 1 });
  addText(s, "Traçabilité", 110, 570, 120, 22, { fontSize: 15, bold: true, color: C.teal });
  addText(s, "Chaque score conserve la mesure et la version du modèle qui l'ont produit.", 110, 598, 365, 24, { fontSize: 13, color: C.ink });
  addFooter(s, 13, "MCD SmartGuard AI - structure logique simplifiée");
  addNote(s, "La machine M-01 produit plusieurs mesures. Chaque mesure reçoit un score calculé par une version précise du modèle. Si le seuil est dépassé, une alerte peut être créée. Cette structure garantit la traçabilité des décisions.", "docs/merise/05_mcd_smartguard.puml et schéma de données du prototype.");
}

// 14. Capture du dashboard
{
  const s = presentation.slides.add();
  addHeader(s, "Capture réelle : dashboard de supervision", 14);
  addText(s, "Interface Streamlit utilisée pour suivre les mesures et les scores d'anomalie.", 72, 145, 1030, 36, { fontSize: 16, color: C.muted });
  addRect(s, 68, 190, 1144, 420, C.white, { stroke: C.line, lineWidth: 1 });
  s.images.add({ blob: dashboardBytes, contentType: "image/png", alt: "Capture du dashboard SmartGuard AI", fit: "contain", position: { left: 78, top: 200, width: 1124, height: 400 } });
  addRect(s, 86, 618, 1100, 42, "#E9F4F5", { stroke: C.cyan, lineWidth: 1 });
  addText(s, "Lecture principale : volumes traités, alertes ouvertes, mesures récentes et score par rapport au seuil.", 105, 630, 1062, 20, { fontSize: 14, bold: true, color: C.teal, align: "center" });
  addFooter(s, 14, "Capture locale du prototype - dashboard Streamlit");
  addNote(s, "Cette capture montre l'interface réellement exécutée. Les indicateurs donnent le nombre de mesures, les alertes ouvertes et les scores stockés. Les deux graphiques permettent de suivre les capteurs et de comparer le score au seuil.", "assets/screenshots/smartguard_dashboard.png.");
}

// 15. Capture de l'API
{
  const s = presentation.slides.add();
  addHeader(s, "Capture réelle : API FastAPI / Swagger", 15);
  addText(s, "Documentation interactive des services exposés par le backend SmartGuard AI.", 72, 145, 1030, 36, { fontSize: 16, color: C.muted });
  addRect(s, 68, 188, 1144, 428, C.white, { stroke: C.line, lineWidth: 1 });
  s.images.add({ blob: swaggerBytes, contentType: "image/png", alt: "Capture de l'API FastAPI SmartGuard AI", fit: "contain", position: { left: 78, top: 198, width: 1124, height: 408 } });
  const endpoints = ["/health", "/summary", "/alerts", "/measurements", "/models"];
  endpoints.forEach((ep, i) => {
    const x = 96 + i * 215;
    addRect(s, x, 625, 185, 34, i === 2 ? "#FFF3EA" : "#E9F4F5", { stroke: i === 2 ? C.orange : C.cyan, lineWidth: 1 });
    addText(s, ep, x + 8, 634, 169, 18, { fontSize: 12, bold: true, color: i === 2 ? C.orange : C.teal, align: "center" });
  });
  addFooter(s, 15, "Capture locale du prototype - documentation Swagger");
  addNote(s, "La documentation Swagger confirme que le backend fonctionne. Les routes permettent de vérifier la santé du service, obtenir un résumé, consulter les alertes et mesures, puis suivre les versions du modèle.", "assets/screenshots/smartguard_api_swagger.png et application FastAPI locale.");
}

await fs.mkdir(BUILD, { recursive: true });
for (const [index, slide] of presentation.slides.items.entries()) {
  const png = await presentation.export({ slide, format: "png", scale: 1 });
  await writeBlob(path.join(BUILD, `slide-${String(index + 1).padStart(2, "0")}.png`), png);
  const layout = await slide.export({ format: "layout", detail: "full" });
  await fs.writeFile(path.join(BUILD, `slide-${String(index + 1).padStart(2, "0")}.layout.json`), await layout.text());
}
const montage = await presentation.export({ format: "webp", montage: true });
await writeBlob(MONTAGE, montage);
await (await PresentationFile.exportPptx(presentation)).save(DRAFT);

console.log(JSON.stringify({ source: SOURCE, draft: DRAFT, montage: MONTAGE, slides: presentation.slides.items.length }, null, 2));
