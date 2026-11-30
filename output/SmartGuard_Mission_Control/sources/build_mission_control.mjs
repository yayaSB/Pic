import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { FileBlob, Presentation, PresentationFile } from "@oai/artifact-tool";

const workspaceDir = "C:\\Users\\DELL\\Documents\\PIC";
const skillDir = "C:\\Users\\DELL\\.codex\\plugins\\cache\\openai-primary-runtime\\presentations\\26.1026.10807\\skills\\presentations";
const runtimePython = "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1026-487-0_26.1026.487.0_x64__3k8sg7r9htsxt\\dependencies\\python\\python.exe";
const buildDir = path.join(workspaceDir, ".codex-build", "mission-control");
const deliveryDir = path.join(workspaceDir, "output", "SmartGuard_Mission_Control");
const resourceDir = path.join(deliveryDir, "resources");
const previewDir = path.join(buildDir, "simple-previews");
const finalPreviewDir = path.join(buildDir, "simple-final-previews");
const stagingDir = path.join(workspaceDir, ".codex-finalizer");
const finalPath = path.join(deliveryDir, "SmartGuard_AI_Seance_1_Cadrage.pptx");

const { finalizePresentation } = await import(
  pathToFileURL(path.join(skillDir, "container_tools", "artifact_tool_utils.mjs")).href
);

const TITLE = "Bahnschrift";
const BODY = "Segoe UI";
const MONO = "Consolas";
const TOTAL = 10;

const C = {
  graphite: "#101316",
  anthracite: "#1B2025",
  panel: "#242A30",
  offwhite: "#F2F0E8",
  orange: "#FF6B35",
  orangeDark: "#4B271C",
  cyan: "#57D7E8",
  cyanDark: "#15353B",
  gray: "#89939C",
  grayDark: "#3C444B",
  line: "#313941",
  green: "#5AC89A",
};

async function writeBlob(filePath, blob) {
  await fs.mkdir(path.dirname(filePath), { recursive: true });
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

async function readImage(filePath) {
  const bytes = await fs.readFile(filePath);
  return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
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
    typeface: options.typeface ?? BODY,
    fontSize: options.fontSize ?? 20,
    bold: options.bold ?? false,
    color: options.color ?? C.offwhite,
    alignment: options.align ?? "left",
    verticalAlignment: options.valign ?? "top",
    autoFit: options.autoFit ?? "shrink",
  };
  return shape;
}

function addRect(slide, left, top, width, height, fill, options = {}) {
  return slide.shapes.add({
    geometry: options.geometry ?? "rect",
    position: { left, top, width, height },
    fill,
    line: options.line ?? {
      style: options.lineStyle ?? "solid",
      fill: options.stroke ?? fill,
      width: options.lineWidth ?? 0,
    },
    borderRadius: options.borderRadius,
  });
}

function addLine(slide, left, top, width, height = 2, color = C.line) {
  return addRect(slide, left, top, width, height, color);
}

function addCircle(slide, left, top, diameter, fill, stroke = fill, lineWidth = 0) {
  return addRect(slide, left, top, diameter, diameter, fill, {
    geometry: "ellipse",
    stroke,
    lineWidth,
  });
}

function addImage(slide, blob, position, alt, fit = "cover") {
  return slide.images.add({ blob, contentType: "image/png", alt, fit, position });
}

function addGrid(slide, top = 150, bottom = 650) {
  for (let x = 70; x <= 1210; x += 190) addLine(slide, x, top, 1, bottom - top, "#171C20");
  for (let y = top; y <= bottom; y += 100) addLine(slide, 70, y, 1140, 1, "#171C20");
}

function addHeader(slide, title, number, subtitle = "") {
  slide.background.fill = C.graphite;
  addText(slide, `SÉANCE 1 / ${String(number).padStart(2, "0")}`, 72, 36, 280, 25, {
    fontSize: 12,
    bold: true,
    color: C.cyan,
    typeface: MONO,
  });
  addText(slide, title, 72, 82, 1130, 66, {
    fontSize: 34,
    bold: true,
    color: C.offwhite,
    typeface: TITLE,
  });
  if (subtitle) {
    addText(slide, subtitle, 74, 148, 1090, 38, { fontSize: 18, color: C.gray });
  }
  addText(slide, String(number).padStart(2, "0"), 1154, 38, 56, 24, {
    fontSize: 14,
    bold: true,
    color: C.gray,
    typeface: MONO,
    align: "right",
  });
}

function addFooter(slide, number, label = "SMARTGUARD AI") {
  addLine(slide, 72, 674, 1138, 1, C.line);
  addText(slide, label, 72, 684, 560, 20, { fontSize: 9, color: C.gray, typeface: MONO });
  addText(slide, `${String(number).padStart(2, "0")} / ${String(TOTAL).padStart(2, "0")}`, 1080, 684, 130, 20, {
    fontSize: 9,
    color: C.gray,
    typeface: MONO,
    align: "right",
  });
}

function addLabel(slide, text, left, top, width, color = C.gray, align = "left") {
  addText(slide, text.toUpperCase(), left, top, width, 24, {
    fontSize: 11,
    bold: true,
    color,
    typeface: MONO,
    align,
  });
}

function addCard(slide, left, top, width, height, number, title, body, accent = C.cyan) {
  addRect(slide, left, top, width, height, C.anthracite, { stroke: C.line, lineWidth: 1 });
  addLine(slide, left, top, 5, height, accent);
  addText(slide, number, left + 22, top + 14, 48, 26, { fontSize: 15, bold: true, color: accent, typeface: MONO });
  addText(slide, title, left + 22, top + 46, width - 44, 34, { fontSize: 19, bold: true, color: C.offwhite, typeface: TITLE });
  addText(slide, body, left + 22, top + 84, width - 44, height - 96, { fontSize: 14, color: C.gray });
}

function addPill(slide, text, left, top, width, color = C.cyan) {
  addRect(slide, left, top, width, 32, C.anthracite, { stroke: color, lineWidth: 1 });
  addText(slide, text, left + 8, top + 7, width - 16, 20, { fontSize: 12, bold: true, color, typeface: MONO, align: "center" });
}

function addNote(slide, lines) {
  slide.speakerNotes.text = lines;
  slide.speakerNotes.setVisible(true);
}

const coverBytes = await readImage(path.join(resourceDir, "cover-motor-m01.png"));
const motorBytes = await readImage(path.join(resourceDir, "motor-m01-isole.png"));
const p = Presentation.create({ slideSize: { width: 1280, height: 720 } });
let s;

// 01 — PAGE DE GARDE
s = p.slides.add();
s.background.fill = C.graphite;
addImage(s, coverBytes, { left: 0, top: 0, width: 1280, height: 720 }, "Moteur industriel SmartGuard AI");
addRect(s, 0, 0, 14, 720, C.orange);
addText(s, "SMARTGUARD", 72, 154, 660, 82, { fontSize: 56, bold: true, color: C.offwhite, typeface: TITLE });
addText(s, "AI", 72, 232, 190, 86, { fontSize: 66, bold: true, color: C.orange, typeface: TITLE });
addText(s, "Détection intelligente des anomalies\nde production dans une usine intelligente", 76, 354, 600, 96, {
  fontSize: 23,
  color: C.offwhite,
});
addLine(s, 76, 484, 210, 4, C.cyan);
addText(s, "SÉANCE 1 · CADRAGE INITIAL · PROPOSITIONS À VALIDER", 76, 510, 600, 28, { fontSize: 12, bold: true, color: C.gray, typeface: MONO });
addText(s, "HESTIM · CYCLE INGÉNIEUR 5A BIG DATA & IA · 2026-2027", 76, 650, 660, 22, { fontSize: 10, color: C.gray, typeface: MONO });
addText(s, "01 / 10", 1110, 650, 100, 22, { fontSize: 10, color: C.offwhite, typeface: MONO, align: "right" });
addNote(s, [
  "À dire : cette première séance sert uniquement à présenter l'idée du projet et les choix envisagés.",
  "Préciser immédiatement qu'aucun développement, aucun entraînement et aucun résultat ne sont encore disponibles.",
  "Expliquer le sujet en une phrase : nous voulons surveiller les signaux d'une machine afin de repérer un comportement inhabituel avant une panne.",
  "Transition : commencer par le sommaire, puis montrer clairement l'état actuel du projet.",
]);

// 02 — SOMMAIRE
s = p.slides.add();
addHeader(s, "Sommaire", 2, "Le cadrage proposé pour lancer le projet après cette première séance.");
const summary = [
  ["01", "ÉTAT ACTUEL", "Ce qui existe aujourd'hui"],
  ["02", "LE SUJET", "Problématique et besoin"],
  ["03", "LE PROJET", "Objectifs et périmètre prévus"],
  ["04", "LES CHOIX", "Méthodes et outils envisagés"],
  ["05", "LA SUITE", "Travail à réaliser après la séance"],
];
addLine(s, 130, 332, 1020, 4, C.grayDark);
summary.forEach((item, i) => {
  const x = 96 + i * 224;
  const accent = i === 3 ? C.orange : C.cyan;
  addCircle(s, x, 302, 60, C.graphite, accent, 3);
  addText(s, item[0], x, 320, 60, 24, { fontSize: 15, bold: true, color: accent, typeface: MONO, align: "center" });
  addText(s, item[1], x - 60, 394, 180, 34, { fontSize: 17, bold: true, color: C.offwhite, typeface: TITLE, align: "center" });
  addText(s, item[2], x - 72, 438, 204, 70, { fontSize: 14, color: C.gray, align: "center" });
});
addRect(s, 72, 568, 1138, 62, C.anthracite, { stroke: C.line, lineWidth: 1 });
addLabel(s, "FIL CONDUCTEUR", 92, 588, 180, C.orange);
addText(s, "Présenter l'idée, valider les choix, puis commencer la réalisation", 282, 584, 870, 34, {
  fontSize: 20,
  bold: true,
  color: C.offwhite,
});
addFooter(s, 2, "SOMMAIRE");
addNote(s, [
  "À dire : le projet se trouve encore au stade du cadrage.",
  "Présenter les cinq parties sans entrer dans les détails techniques.",
  "Expliquer que la séance doit surtout valider le sujet, le périmètre et les outils avant de commencer le développement.",
  "Transition : montrer ensuite ce qui existe réellement aujourd'hui et ce qui reste à faire.",
]);

// 03 — ÉTAT DU PROJET À LA PREMIÈRE SÉANCE
s = p.slides.add();
addHeader(s, "État du projet à la première séance", 3, "Le projet est au stade de l'idée et du cadrage. La réalisation commencera après validation.");
addRect(s, 72, 214, 1138, 74, C.orangeDark, { stroke: C.orange, lineWidth: 1 });
addText(s, "AUCUN RÉSULTAT À PRÉSENTER AUJOURD'HUI", 96, 233, 1090, 34, {
  fontSize: 23,
  bold: true,
  color: C.orange,
  typeface: TITLE,
  align: "center",
});
addLine(s, 640, 326, 1, 270, C.line);
addLabel(s, "CE QUI EXISTE AUJOURD'HUI", 92, 326, 440, C.cyan);
addText(s, "Une idée de projet\nUn problème industriel à étudier\nUn cas d'usage proposé\nDes choix techniques préliminaires", 92, 374, 450, 176, {
  fontSize: 20,
  color: C.offwhite,
});
addLabel(s, "CE QUI N'EST PAS ENCORE FAIT", 700, 326, 440, C.orange);
addText(s, "Aucun code développé\nAucune donnée préparée\nAucun modèle entraîné\nAucun test ni résultat\nAucune interface réalisée", 700, 374, 450, 196, {
  fontSize: 20,
  color: C.offwhite,
});
addText(s, "OBJECTIF DE LA SÉANCE", 92, 596, 230, 26, { fontSize: 12, bold: true, color: C.green, typeface: MONO });
addText(s, "Valider le sujet, les objectifs, les choix et le premier plan de travail.", 322, 590, 820, 34, {
  fontSize: 19,
  bold: true,
  color: C.green,
});
addFooter(s, 3, "SÉANCE 1 · ÉTAT INITIAL");
addNote(s, [
  "À dire clairement : nous n'avons pas encore réalisé le projet. Cette présentation ne montre donc aucun résultat.",
  "Expliquer que les éléments présentés sont des propositions de travail, pas des fonctionnalités déjà développées.",
  "Insister sur le rôle de l'encadrement : confirmer le sujet, corriger le périmètre et valider les choix avant le démarrage.",
  "Ne pas utiliser les mots 'obtenu', 'validé' ou 'réalisé' pour parler du projet.",
  "Transition : une fois ce statut clarifié, présenter le sujet que nous proposons de traiter.",
]);

// 04 — SUJET ET PROBLÉMATIQUE
s = p.slides.add();
addHeader(s, "Sujet proposé : détection des anomalies de production", 4, "L'idée consiste à analyser les mesures d'une machine pour repérer un comportement inhabituel.");
addGrid(s, 206, 476);
addLabel(s, "COMPORTEMENT DE LA MACHINE", 88, 205, 320, C.gray);
addLine(s, 108, 388, 1020, 2, C.grayDark);
const trace = [
  [110, 380], [180, 376], [250, 382], [320, 372], [390, 378], [460, 368], [530, 360],
  [600, 348], [670, 330], [740, 305], [810, 278], [880, 245], [950, 218], [1020, 198], [1090, 188],
];
for (let i = 0; i < trace.length - 1; i++) {
  const [x1, y1] = trace[i];
  const [x2, y2] = trace[i + 1];
  const width = x2 - x1;
  const color = i < 7 ? C.cyan : C.orange;
  addLine(s, x1, y1, width, 3, color);
  addLine(s, x2 - 2, Math.min(y1, y2), 3, Math.max(3, Math.abs(y2 - y1)), color);
}
addLine(s, 650, 222, 3, 210, C.orange);
addLabel(s, "DÉRIVE PROGRESSIVE", 676, 218, 260, C.orange);
addText(s, "Régime normal", 110, 422, 220, 28, { fontSize: 15, bold: true, color: C.cyan, typeface: MONO });
addText(s, "Risque d'anomalie", 920, 422, 210, 28, { fontSize: 15, bold: true, color: C.orange, typeface: MONO, align: "right" });
addCard(s, 72, 510, 354, 132, "01", "Détection tardive", "Une panne peut commencer par une variation faible et progressive.");
addCard(s, 463, 510, 354, 132, "02", "Signaux corrélés", "Température, vibration et pression doivent être analysées ensemble.");
addCard(s, 854, 510, 354, 132, "03", "Fausses alertes", "Des seuils simples peuvent devenir trop sensibles ou incomplets.", C.orange);
addFooter(s, 4, "SUJET PROPOSÉ · PROBLÉMATIQUE INDUSTRIELLE");
addNote(s, [
  "À dire : le sujet proposé concerne une usine équipée de capteurs qui mesurent l'état des machines.",
  "Expliquer simplement la courbe : au début, la machine fonctionne normalement. Ensuite, plusieurs mesures peuvent dériver progressivement.",
  "Le futur système devra signaler cette dérive avant qu'elle ne provoque une panne ou une baisse de qualité.",
  "Préciser que nous ne promettons pas de prévoir la date exacte d'une panne. Nous voulons détecter un comportement anormal.",
  "Transition : présenter ensuite ce que le prototype devra produire s'il est validé.",
]);

// 05 — OBJECTIFS ET PÉRIMÈTRE PRÉVUS
s = p.slides.add();
addHeader(s, "Objectifs prévus pour le prototype", 5, "Si le sujet est validé, le prototype devra transformer les mesures en une alerte compréhensible.");
const objectives = [
  ["01", "SURVEILLANCE", "Le prototype devra recevoir les mesures d'un équipement."],
  ["02", "DÉTECTION", "Il devra comparer le comportement courant au régime normal."],
  ["03", "EXPLICATION", "Il devra indiquer les signaux qui contribuent à l'alerte."],
  ["04", "RESTITUTION", "Il devra afficher le score, la criticité et l'historique."],
];
objectives.forEach((item, i) => addCard(s, 72 + (i % 2) * 575, 218 + Math.floor(i / 2) * 184, 540, 152, item[0], item[1], item[2], i === 2 ? C.orange : C.cyan));
addRect(s, 72, 600, 1115, 48, C.cyanDark, { stroke: C.cyan, lineWidth: 1 });
addText(s, "PÉRIMÈTRE PROPOSÉ : preuve de concept · données simulées · un moteur · décision finale humaine", 90, 613, 1080, 26, {
  fontSize: 16,
  bold: true,
  color: C.cyan,
  typeface: MONO,
  align: "center",
});
addFooter(s, 5, "OBJECTIFS PRÉVUS · PÉRIMÈTRE À VALIDER");
addNote(s, [
  "À dire : ces quatre blocs représentent les fonctions que nous souhaitons développer, et non des fonctions déjà disponibles.",
  "Surveillance : le futur prototype recevra les mesures de la machine.",
  "Détection et explication : il calculera un score et montrera les variables qui ont changé.",
  "Restitution : une interface simple présentera les alertes au technicien.",
  "Préciser que le technicien gardera la décision finale. Le prototype ne commandera pas directement la machine.",
  "Transition : expliquer maintenant le cas d'étude prévu pour construire ce premier prototype.",
]);

// 06 — CAS D'ÉTUDE ET DONNÉES ENVISAGÉS
s = p.slides.add();
addHeader(s, "Cas d'étude envisagé : le moteur M-01", 6, "Nous prévoyons de simuler six signaux afin de représenter l'état de la machine.");
addImage(s, motorBytes, { left: 360, top: 188, width: 560, height: 370 }, "Moteur industriel M-01", "contain");
addText(s, "M-01", 555, 306, 180, 66, { fontSize: 50, bold: true, color: C.offwhite, typeface: TITLE, align: "center" });
const leftSignals = [["TEMPÉRATURE", "°C"], ["VIBRATION", "mm/s"], ["PRESSION", "bar"]];
const rightSignals = [["PUISSANCE", "kW"], ["VITESSE", "tr/min"], ["TEMPS DE CYCLE", "s"]];
leftSignals.forEach((item, i) => {
  const y = 224 + i * 110;
  addLabel(s, item[0], 76, y, 220, C.cyan);
  addText(s, item[1], 76, y + 28, 220, 26, { fontSize: 16, color: C.gray, typeface: MONO });
  addLine(s, 250, y + 20, 138, 2, C.cyan);
});
rightSignals.forEach((item, i) => {
  const y = 224 + i * 110;
  addLabel(s, item[0], 980, y, 220, i === 2 ? C.orange : C.offwhite, "right");
  addText(s, item[1], 980, y + 28, 220, 26, { fontSize: 16, color: C.gray, typeface: MONO, align: "right" });
  addLine(s, 892, y + 20, 138, 2, i === 2 ? C.orange : C.cyan);
});
addLabel(s, "SCÉNARIOS QUE NOUS SOUHAITONS SIMULER", 76, 570, 430, C.orange);
const anomalies = ["Usure", "Refroidissement", "Fuite de pression", "Surcharge", "Capteur défaillant"];
anomalies.forEach((name, i) => addPill(s, name, 76 + i * 224, 608, 196, i === 2 ? C.orange : C.cyan));
addFooter(s, 6, "CAS D'ÉTUDE PROPOSÉ · DONNÉES À GÉNÉRER");
addNote(s, [
  "À dire : nous proposons de commencer avec un seul moteur fictif nommé M-01 pour garder un périmètre simple.",
  "Les six signaux présentés sont les variables que nous souhaitons générer ou récupérer plus tard.",
  "Expliquer que les scénarios d'anomalie servent à vérifier le futur système dans un environnement contrôlé.",
  "Préciser qu'aucun jeu de données n'est encore préparé à cette première séance.",
  "Transition : présenter les méthodes que nous envisageons d'essayer sur ces futures données.",
]);

// 07 — MÉTHODES ENVISAGÉES
s = p.slides.add();
addHeader(s, "Méthodes de détection envisagées", 7, "Nous proposons de comparer deux méthodes non supervisées après la préparation des données.");
addRect(s, 72, 212, 535, 376, C.anthracite, { stroke: C.line, lineWidth: 1 });
addRect(s, 635, 212, 575, 376, C.anthracite, { stroke: C.line, lineWidth: 1 });
addLabel(s, "PROPOSITION 01", 100, 238, 200, C.orange);
addText(s, "Isolation Forest", 100, 278, 390, 46, { fontSize: 30, bold: true, color: C.offwhite, typeface: TITLE });
addText(s, "Cette méthode permettrait d'isoler les observations rares dans un ensemble de mesures.", 100, 340, 430, 72, { fontSize: 18, color: C.gray });
addText(s, "Pourquoi l'essayer ?", 100, 438, 220, 28, { fontSize: 17, bold: true, color: C.orange });
addText(s, "• Simple à entraîner\n• Adapté aux anomalies globales\n• Produit un score d'isolement", 100, 474, 420, 92, { fontSize: 16, color: C.offwhite });
addLabel(s, "PROPOSITION 02", 665, 238, 200, C.cyan);
addText(s, "PCA temporelle", 665, 278, 390, 46, { fontSize: 30, bold: true, color: C.offwhite, typeface: TITLE });
addText(s, "Cette méthode permettrait d'apprendre les relations normales entre les variables et de mesurer l'écart.", 665, 340, 450, 72, { fontSize: 18, color: C.gray });
addText(s, "Pourquoi l'essayer ?", 665, 438, 220, 28, { fontSize: 17, bold: true, color: C.cyan });
addText(s, "• Exploite les corrélations\n• Tient compte du contexte temporel\n• Produit une erreur de reconstruction", 665, 474, 470, 92, { fontSize: 16, color: C.offwhite });
addRect(s, 72, 612, 1138, 38, C.panel);
addText(s, "RAISON DU CHOIX : commencer sans exiger un grand historique d'anomalies déjà étiquetées", 90, 620, 1100, 24, {
  fontSize: 14,
  bold: true,
  color: C.green,
  typeface: MONO,
  align: "center",
});
addFooter(s, 7, "MÉTHODES PROPOSÉES · COMPARAISON À RÉALISER");
addNote(s, [
  "À dire : nous n'avons encore entraîné aucun modèle. Nous proposons seulement deux méthodes à comparer.",
  "Isolation Forest cherche les observations rares. Elle constitue un premier modèle simple pour démarrer.",
  "La PCA temporelle cherche les relations normales entre les variables et mesure l'écart par rapport à ce fonctionnement.",
  "Expliquer le choix du non supervisé : au démarrage, nous ne disposerons probablement pas de beaucoup d'anomalies correctement étiquetées.",
  "Préciser que la comparaison future déterminera la méthode à conserver. Aucun résultat ne permet encore de choisir un gagnant.",
  "Transition : montrer les outils envisagés pour construire et tester ces méthodes.",
]);

// 08 — OUTILS ENVISAGÉS
s = p.slides.add();
addHeader(s, "Outils envisagés pour la réalisation", 8, "Cette pile constitue notre proposition initiale. Elle pourra évoluer après l'encadrement.");
const tools = [
  ["01", "DATA & IA", "Python\nPandas · NumPy\nscikit-learn · Joblib", C.cyan],
  ["02", "API & INTERFACE", "FastAPI\nStreamlit\nPlotly", C.orange],
  ["03", "STOCKAGE", "SQLite\nCSV · JSONL\nArtefacts modèles", C.cyan],
  ["04", "QUALITÉ & DEVOPS", "Git\npytest\nDocker Compose", C.green],
];
tools.forEach((item, i) => {
  const x = 72 + i * 286;
  addRect(s, x, 224, 258, 336, C.anthracite, { stroke: item[3], lineWidth: 2 });
  addText(s, item[0], x + 22, 246, 48, 28, { fontSize: 16, bold: true, color: item[3], typeface: MONO });
  addText(s, item[1], x + 22, 294, 214, 52, { fontSize: 21, bold: true, color: C.offwhite, typeface: TITLE });
  addLine(s, x + 22, 360, 90, 3, item[3]);
  addText(s, item[2], x + 22, 392, 214, 130, { fontSize: 18, color: C.gray, align: "left" });
});
addRect(s, 72, 588, 1138, 60, C.orangeDark, { stroke: C.orange, lineWidth: 1 });
addText(s, "ÉVOLUTION POSSIBLE : Redpanda/Kafka · Spark · PostgreSQL pour une architecture distribuée", 94, 604, 1094, 30, {
  fontSize: 15,
  bold: true,
  color: C.orange,
  typeface: MONO,
  align: "center",
});
addFooter(s, 8, "OUTILS PROPOSÉS · À CONFIRMER");
addNote(s, [
  "À dire : ces outils sont proposés pour réaliser le projet. Ils ne signifient pas que l'application existe déjà.",
  "Python servira au traitement des données et aux modèles. Pandas et scikit-learn constituent la base prévue.",
  "FastAPI pourra exposer les alertes et Streamlit pourra fournir une première interface simple.",
  "SQLite et les fichiers locaux suffisent pour un premier prototype reproductible.",
  "Git, pytest et Docker Compose sont envisagés pour organiser le code, tester la chaîne et faciliter l'exécution.",
  "Les outils distribués restent une possibilité future. Ils ne font pas partie du premier objectif.",
  "Transition : assembler ces choix dans l'architecture cible du prototype.",
]);

// 09 — ARCHITECTURE CIBLE
s = p.slides.add();
addHeader(s, "Architecture cible du premier prototype", 9, "Cette chaîne décrit ce que nous proposons de construire. Aucun bloc n'est encore implémenté.");
const flow = [
  ["01", "MESURES", "Simulateur / capteurs"],
  ["02", "PRÉPARATION", "Fenêtres et variables"],
  ["03", "MODÈLES", "Isolation Forest + PCA"],
  ["04", "STOCKAGE", "SQLite / fichiers"],
  ["05", "RESTITUTION", "API + dashboard"],
];
addLine(s, 142, 322, 954, 5, C.cyan);
flow.forEach((item, i) => {
  const x = 116 + i * 238;
  const accent = i === 2 ? C.orange : C.cyan;
  addCircle(s, x, 295, 58, C.graphite, accent, 3);
  addText(s, item[0], x, 312, 58, 24, { fontSize: 14, bold: true, color: accent, typeface: MONO, align: "center" });
  addText(s, item[1], x - 56, 382, 170, 32, { fontSize: 17, bold: true, color: C.offwhite, typeface: TITLE, align: "center" });
  addText(s, item[2], x - 72, 424, 202, 54, { fontSize: 14, color: C.gray, align: "center" });
});
addRect(s, 72, 520, 1138, 82, C.anthracite, { stroke: C.line, lineWidth: 1 });
addLabel(s, "PRINCIPE DE RÉALISATION", 92, 540, 220, C.orange);
addText(s, "Construire d'abord une chaîne locale simple, puis tester chaque bloc avant d'envisager une version distribuée.", 312, 536, 850, 48, {
  fontSize: 18,
  bold: true,
  color: C.offwhite,
});
addText(s, "Objectif à terme : une alerte compréhensible qui aide le technicien à décider.", 72, 626, 1138, 32, {
  fontSize: 22,
  bold: true,
  color: C.cyan,
  typeface: TITLE,
  align: "center",
});
addFooter(s, 9, "ARCHITECTURE CIBLE · NON ENCORE IMPLÉMENTÉE");
addNote(s, [
  "À dire : ce schéma représente l'architecture cible. Il ne décrit pas un système déjà réalisé.",
  "Présenter la chaîne de gauche à droite : mesures, préparation, modèles, stockage puis restitution.",
  "Expliquer que nous voulons commencer localement afin de réduire la complexité et de tester chaque étape séparément.",
  "La version distribuée ne sera envisagée qu'après le fonctionnement du prototype local.",
  "Transition : terminer par le plan de travail proposé après cette première séance.",
]);

// 10 — PLAN DE TRAVAIL APRÈS LA SÉANCE 1
s = p.slides.add();
addHeader(s, "Travail prévu après la séance 1", 10, "Le démarrage dépend de la validation du sujet, du périmètre et des choix présentés.");
const roadmap = [
  ["01", "CADRAGE", "Formaliser les besoins et définir les données attendues."],
  ["02", "DONNÉES", "Créer le simulateur et préparer les premières variables."],
  ["03", "MODÈLES", "Implémenter les deux méthodes et définir les critères de comparaison."],
  ["04", "APPLICATION", "Construire l'API, l'interface et les tests du prototype."],
];
addLine(s, 144, 328, 970, 4, C.grayDark);
roadmap.forEach((item, i) => {
  const x = 118 + i * 298;
  const accent = i === 0 ? C.green : (i === 2 ? C.orange : C.cyan);
  addCircle(s, x, 298, 60, C.graphite, accent, 3);
  addText(s, item[0], x, 316, 60, 24, { fontSize: 15, bold: true, color: accent, typeface: MONO, align: "center" });
  addText(s, item[1], x - 55, 390, 170, 32, { fontSize: 19, bold: true, color: C.offwhite, typeface: TITLE, align: "center" });
  addText(s, item[2], x - 75, 438, 210, 88, { fontSize: 14, color: C.gray, align: "center" });
});
addRect(s, 72, 568, 1138, 72, C.cyanDark, { stroke: C.cyan, lineWidth: 1 });
addLabel(s, "POUR LA PROCHAINE SÉANCE", 94, 589, 260, C.cyan);
addText(s, "Présenter un cahier des charges court, le schéma des données et la structure initiale du projet.", 354, 584, 820, 40, {
  fontSize: 18,
  bold: true,
  color: C.offwhite,
});
addFooter(s, 10, "PLAN DE TRAVAIL PROPOSÉ · SÉANCE 1");
addNote(s, [
  "À dire : si les choix sont validés, nous commencerons le travail dans cet ordre.",
  "La première étape consistera à écrire un cahier des charges simple et à définir exactement les données nécessaires.",
  "Ensuite, nous préparerons un simulateur et une première chaîne de traitement avant d'entraîner les modèles.",
  "L'API et l'interface viendront seulement après la validation de la détection.",
  "Pour la prochaine séance, nous proposons de montrer le schéma des données et la structure initiale du projet, sans promettre encore de résultats complets.",
  "Question à poser à l'encadrant : ce périmètre est-il adapté et quels choix faut-il modifier avant le démarrage ?",
]);

await fs.mkdir(previewDir, { recursive: true });
await fs.mkdir(finalPreviewDir, { recursive: true });
await fs.mkdir(stagingDir, { recursive: true });
await fs.mkdir(deliveryDir, { recursive: true });

for (const [index, slide] of p.slides.items.entries()) {
  const png = await p.export({ slide, format: "png", scale: 1 });
  await writeBlob(path.join(previewDir, `draft-${String(index + 1).padStart(2, "0")}.png`), png);
}

const candidatePath = path.join(stagingDir, "SmartGuard_AI_Mission_Control-candidate.pptx");
await (await PresentationFile.exportPptx(p)).save(candidatePath);

await finalizePresentation({
  workspaceDir,
  candidatePath,
  finalPath,
  pythonExecutable: runtimePython,
  integrityValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-heading-fit"],
  explicitTotalSlideCount: TOTAL,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  materializeLiteralChartWorkbooks: true,
  fontPolicy: { basis: "user_request", families: [TITLE, BODY, MONO] },
  verifyArtifactToolImport: true,
  receiptPath: path.join(stagingDir, "SmartGuard_AI_Seance_1_Cadrage.validation.json"),
});

const finalDeck = await PresentationFile.importPptx(await FileBlob.load(finalPath));
for (const [index, slide] of finalDeck.slides.items.entries()) {
  const png = await finalDeck.export({ slide, format: "png", scale: 1.5 });
  await writeBlob(path.join(finalPreviewDir, `slide-${String(index + 1).padStart(2, "0")}.png`), png);
}
