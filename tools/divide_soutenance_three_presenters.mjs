import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const sourcePath = process.argv[2];
const finalPath = process.argv[3];

if (!sourcePath || !finalPath) {
  throw new Error("Usage: node divide_soutenance_three_presenters.mjs <source.pptx> <final.pptx>");
}

const workspaceDir = path.resolve(process.cwd());
const skillDir = process.env.PRESENTATIONS_SKILL_DIR;
const runtimeNodeModules = process.env.RUNTIME_NODE_MODULES;
const runtimePython = process.env.RUNTIME_PYTHON;

if (!skillDir || !runtimeNodeModules || !runtimePython) {
  throw new Error("PRESENTATIONS_SKILL_DIR, RUNTIME_NODE_MODULES et RUNTIME_PYTHON sont requis.");
}

const artifactToolUrl = pathToFileURL(
  path.join(runtimeNodeModules, "@oai", "artifact-tool", "dist", "artifact_tool.mjs"),
).href;
const { FileBlob, PresentationFile } = await import(artifactToolUrl);

const presenters = [
  "HIBA", "AYA", "AYA", "HIBA", "NAJOUA", "NAJOUA", "HIBA",
  "AYA", "NAJOUA", "HIBA", "HIBA", "AYA", "AYA", "NAJOUA",
];

const notes = [
  `PRÉSENTATRICE : HIBA
DURÉE : environ 1 minute

OBJECTIF DE LA DIAPOSITIVE
Présenter l'équipe, expliquer le projet avec des mots simples et préciser l'état réel du travail.

CE QUE NOUS AVONS RÉALISÉ
Nous avons construit une preuve de concept complète : génération de données industrielles simulées, préparation temporelle, comparaison de deux modèles, production d'alertes explicables, stockage, API, tableau de bord et exécution Docker.

CE QUE HIBA DOIT DIRE
Bonjour à toutes et à tous. Nous sommes Hiba Zbari, Aya Fadel et Najoua Mouaddab. Notre projet s'appelle SmartGuard AI. Il concerne la surveillance intelligente d'un moteur de ligne d'embouteillage simulée, identifié par M-01.

Le système reçoit les mesures de plusieurs capteurs, détecte un comportement inhabituel et explique l'alerte en indiquant les variables les plus contributives. Il s'agit d'une aide à la décision. SmartGuard AI ne commande pas automatiquement la machine.

Nous avons aujourd'hui une V1 fonctionnelle sur données simulées. Le passage à une usine réelle nécessiterait encore une phase de qualification, des données terrain et une étude de sûreté.

TRANSITION VERS AYA
Aya va maintenant présenter le plan de la soutenance puis le problème industriel auquel nous répondons.`,

  `PRÉSENTATRICE : AYA
DURÉE : environ 40 secondes

OBJECTIF DE LA DIAPOSITIVE
Donner le fil conducteur sans lire chaque ligne.

RÉPARTITION ORALE
Hiba : diapositives 1, 4, 7, 10 et 11.
Aya : diapositives 2, 3, 8, 12 et 13.
Najoua : diapositives 5, 6, 9 et 14.
Le temps prévu est proche de huit minutes par personne.

CE QUE AYA DOIT DIRE
Nous allons d'abord expliquer le besoin industriel et notre cas d'étude. Ensuite, nous présenterons les données et l'architecture. Chacune de nous expliquera un diagramme UML. Enfin, nous montrerons les méthodes d'intelligence artificielle, les résultats, le système livré et ses limites.

Cette répartition correspond à la présentation orale. Le développement reste un travail collectif.

TRANSITION
Commençons par le problème principal : comment détecter assez tôt sans saturer l'opérateur de fausses alertes.`,

  `PRÉSENTATRICE : AYA
DURÉE : environ 1 minute 30

OBJECTIF DE LA DIAPOSITIVE
Expliquer pourquoi le projet est utile et définir les quatre exigences principales.

CE QUE NOUS AVONS RÉALISÉ
Le pipeline traite les observations dans l'ordre temporel, construit des variables uniquement avec le présent et le passé, calcule un score et fournit jusqu'à trois contributions par alerte.

CE QUE AYA DOIT DIRE
Dans une usine, un simple seuil fixe ne suffit pas toujours. Une hausse normale de charge peut déclencher une fausse alerte. À l'inverse, une dérive progressive peut rester longtemps sous le seuil.

Notre objectif est donc de détecter une rupture du comportement normal tout en limitant les fausses alertes. Nous avons retenu quatre exigences. Le traitement respecte un flux d'une mesure par seconde. Les variables temporelles n'utilisent aucune donnée future. L'explication reste courte avec trois capteurs contributifs au maximum. Enfin, l'opérateur garde la décision finale.

Une fausse alerte correspond à une observation normale déclarée anormale. Si elles deviennent trop nombreuses, l'opérateur perd confiance dans le système. C'est pour cette raison que nous évaluons à la fois la détection et le taux de fausses alertes.

TRANSITION VERS HIBA
Hiba va présenter le moteur virtuel M-01 et les six mesures retenues.`,

  `PRÉSENTATRICE : HIBA
DURÉE : environ 1 minute 30

OBJECTIF DE LA DIAPOSITIVE
Expliquer ce qu'est M-01, pourquoi nous l'avons choisi et ce que contient le jeu de données.

CE QUE NOUS AVONS RÉALISÉ
Nous avons simulé 24 heures de fonctionnement à une observation par seconde, soit 86 400 observations dans l'expérience de référence.

CE QUE HIBA DOIT DIRE
M-01 n'est pas le nom commercial d'un moteur réel. C'est l'identifiant de l'équipement virtuel de notre cas d'étude. Il représente le moteur d'entraînement d'une ligne d'embouteillage.

Nous avons choisi un moteur parce qu'il s'agit d'un équipement central et que ses défauts se manifestent dans plusieurs grandeurs. La température indique l'échauffement. La vibration renseigne sur les roulements. La pression décrit le circuit pneumatique. La puissance mesure la charge électrique. La vitesse représente le régime de rotation. Le temps de cycle montre l'impact sur la cadence.

Les données sont simulées. Nous ne devons donc pas dire que nous avons installé des capteurs dans une usine réelle. L'avantage de la simulation est de connaître exactement les périodes anormales afin d'évaluer les modèles.

TRANSITION VERS NAJOUA
Najoua va maintenant expliquer les cinq anomalies injectées et la préparation des données.`,

  `PRÉSENTATRICE : NAJOUA
DURÉE : environ 1 minute 45

OBJECTIF DE LA DIAPOSITIVE
Relier chaque défaut à sa signature capteur et expliquer les variables causales.

CE QUE NOUS AVONS RÉALISÉ
Le simulateur injecte cinq scénarios : usure de roulement, défaut de refroidissement, fuite de pression, surcharge moteur et perte de capteur.

CE QUE NAJOUA DOIT DIRE
Chaque anomalie possède une signature multicapteur. Une usure de roulement augmente surtout la vibration et la température. Un défaut de refroidissement provoque une hausse thermique. Une fuite réduit la pression et allonge le cycle. Une surcharge augmente la puissance et peut réduire la vitesse. Une perte de capteur produit une valeur absente ou incohérente.

Ces scénarios nous donnent une vérité de référence pour mesurer la précision des modèles. Le modèle apprend principalement le fonctionnement normal. Les étiquettes servent ensuite à l'évaluation.

La version présentée utilise six mesures brutes et dix-huit transformations glissantes, soit 24 variables. Les calculs utilisent uniquement le passé et la valeur courante. Le dépôt enrichi ajoute également des indicateurs de valeur manquante et une seconde taille de fenêtre, ce qui peut produire 42 variables. Il faut préciser le protocole utilisé lorsqu'on donne un chiffre.

TRANSITION
Après la préparation des données, voyons comment tous les composants communiquent.`,

  `PRÉSENTATRICE : NAJOUA
DURÉE : environ 2 minutes 30

OBJECTIF DE LA DIAPOSITIVE
Expliquer le trajet complet d'une mesure et le rôle de Kafka, Redpanda et Docker.

CE QUE NOUS AVONS RÉALISÉ
Le projet possède un mode local fondé sur CSV et SQLite, ainsi qu'un chemin distribué avec Redpanda, un consommateur de flux et PostgreSQL. Un job Spark optionnel prépare la montée en charge.

CE QUE NAJOUA DOIT DIRE
L'architecture se lit de gauche à droite. Le simulateur produit la télémétrie. En local, nous rejouons un fichier CSV. En mode distribué, le producteur publie les mesures dans Redpanda avec le protocole Kafka. Le prétraitement calcule les variables. Le détecteur applique le modèle, produit le score et l'explication. La base conserve l'historique. FastAPI et Streamlit restituent les résultats.

Kafka est un système de transport d'événements. Il conserve les messages dans un journal ordonné appelé topic. Le producteur et le détecteur peuvent ainsi fonctionner à des vitesses différentes. Un consommateur peut reprendre le traitement et relire le flux après une interruption.

Redpanda est un broker compatible avec Kafka. Nous l'avons choisi car il est plus léger pour une démonstration Docker tout en utilisant les clients Kafka standards.

Spark Structured Streaming sert aux fenêtres et à la montée en charge. Dans notre dépôt, le chemin Docker principal utilise directement un consommateur Python connecté à Redpanda. Spark reste une extension optionnelle. Docker Compose lance les services de façon reproductible.

TRANSITION VERS HIBA
Hiba va maintenant expliquer le premier diagramme UML, celui des cas d'utilisation.`,

  `PRÉSENTATRICE : HIBA
DURÉE : environ 1 minute 20

DIAGRAMME UML DE HIBA : CAS D'UTILISATION

OBJECTIF DE LA DIAPOSITIVE
Expliquer qui utilise SmartGuard AI et pourquoi l'humain reste dans la boucle.

CE QUE HIBA DOIT DIRE
Ce diagramme montre les utilisateurs et les fonctions attendues. L'opérateur consulte l'état de la machine et reçoit les alertes. La maintenance analyse l'alerte et suit sa résolution. L'ingénieur data rejoue la télémétrie, compare les modèles et gère les versions. Le responsable consulte l'historique et les indicateurs.

Le système reste une aide à la décision. Il ne déclenche pas automatiquement une action sur l'automate. L'opérateur et la maintenance conservent la responsabilité de confirmer le problème.

Dans la V1, la consultation des mesures, du résumé et des alertes est disponible par API et dashboard. Le cycle complet d'acquittement appartient au workflow de conception. Pendant la démonstration, nous montrons uniquement les routes réellement disponibles.

TRANSITION VERS AYA
Aya va présenter le diagramme de classes qui décrit la structure logicielle.`,

  `PRÉSENTATRICE : AYA
DURÉE : environ 1 minute 30

DIAGRAMME UML DE AYA : CLASSES

OBJECTIF DE LA DIAPOSITIVE
Expliquer les objets principaux et leurs responsabilités sans lire tous les attributs.

CE QUE AYA DOIT DIRE
Le diagramme de classes représente la structure logique de l'application. MotorSimulator génère les mesures et injecte les anomalies. TelemetryEvent représente une mesure horodatée du moteur. AnomalyDetector charge le modèle, calcule le score et prépare l'explication. Alert contient le score, le seuil, la criticité et le statut. HistoryStore enregistre les résultats et permet de consulter l'historique.

Le cycle est donc le suivant : produire une mesure, la valider, la transmettre au détecteur, créer éventuellement une alerte puis la persister.

Cette séparation facilite les tests. Elle permet aussi de changer une base de données ou un modèle sans réécrire tout le système.

Le diagramme représente une conception logique. Dans le code Python, certaines responsabilités peuvent être regroupées dans des fonctions ou des modules. Chaque boîte ne correspond donc pas obligatoirement à une classe portant exactement le même nom.

TRANSITION VERS NAJOUA
Najoua va compléter la conception avec le diagramme de séquence.`,

  `PRÉSENTATRICE : NAJOUA
DURÉE : environ 1 minute 45

DIAGRAMME UML DE NAJOUA : SÉQUENCE

OBJECTIF DE LA DIAPOSITIVE
Expliquer le traitement d'un événement dans l'ordre chronologique.

CE QUE NAJOUA DOIT DIRE
Le diagramme de séquence montre le trajet d'une mesure. Le capteur ou le simulateur produit une télémétrie JSON. Redpanda la place dans le topic. Le traitement temporel construit les variables. Le détecteur calcule le score et l'explication. Si le seuil est dépassé, la base SQL conserve l'alerte. L'interface peut ensuite la présenter à l'opérateur.

Le broker rend le flux asynchrone. Le producteur ne doit pas attendre que le détecteur termine. Cette séparation évite de perdre les événements lorsque les composants ne fonctionnent pas à la même vitesse.

Le schéma montre Spark comme composant de traitement distribué. Dans la démonstration reproductible, le consommateur Python réalise directement la préparation et la détection. Le job Spark représente la voie de montée en charge.

TRANSITION VERS HIBA
Hiba va maintenant expliquer les outils choisis et le périmètre exact de notre V1.`,

  `PRÉSENTATRICE : HIBA
DURÉE : environ 2 minutes 45

OBJECTIF DE LA DIAPOSITIVE
Expliquer à quoi sert chaque outil et pourquoi nous l'avons choisi.

CE QUE HIBA DOIT DIRE
Python permet d'utiliser le même langage pour les données, l'intelligence artificielle, l'API et les tests. Pandas manipule les tableaux de télémétrie. NumPy réalise les calculs numériques. scikit-learn fournit Isolation Forest, la PCA et les métriques.

Kafka définit le transport et le journal des événements. Redpanda fournit un broker compatible Kafka, plus léger à exécuter dans Docker. Spark Structured Streaming gère les fenêtres et l'état lorsque le volume devient important. Dans notre V1, Spark est une extension et le consommateur Python suffit au flux principal.

FastAPI expose les résultats sous forme de routes REST et génère Swagger. Streamlit construit rapidement le dashboard. SQLite simplifie le mode local. PostgreSQL convient mieux à plusieurs services. Docker Compose lance l'environnement. Pytest vérifie le simulateur, les variables et le pipeline.

Isolation Forest sert de modèle de référence pour identifier des points rares. La PCA apprend les relations normales entre les capteurs et utilise l'erreur de reconstruction comme score.

La V1 couvre simulation, préparation causale, comparaison des modèles, explication et supervision. Elle n'inclut ni commande automatique d'un automate, ni estimation de durée de vie restante, ni déploiement réel en usine.

TRANSITION
Après les choix techniques, nous devons expliquer comment les modèles ont été évalués sans fuite temporelle.`,

  `PRÉSENTATRICE : HIBA
DURÉE : environ 1 minute 45

OBJECTIF DE LA DIAPOSITIVE
Justifier le découpage chronologique et expliquer précision, rappel et F1.

CE QUE NOUS AVONS RÉALISÉ
Nous avons séparé la période en apprentissage, validation et test dans l'ordre du temps. Le test reste inutilisé jusqu'à l'évaluation finale.

CE QUE HIBA DOIT DIRE
Nous n'avons pas mélangé les lignes au hasard. Deux mesures voisines sont très proches. Un mélange aléatoire pourrait placer une information future dans l'apprentissage et produire un résultat trop optimiste.

L'apprentissage sert à modéliser le fonctionnement normal. La validation sert à choisir le seuil. Le test mesure la performance finale. Le seuil maximise le score F1 sur la validation uniquement.

La précision mesure la proportion d'alertes correctes. Le rappel mesure la proportion d'anomalies réellement détectées. Le F1 équilibre ces deux critères.

Cette diapositive montre le protocole de référence sur 86 400 observations avec un découpage 35 %, 20 %, 45 %. Le script rapide du dépôt utilise 6 000 observations avec 60 %, 20 %, 20 %. Les deux restent chronologiques. Il ne faut pas mélanger leurs métriques.

TRANSITION VERS AYA
Aya va maintenant commenter les résultats du test et le choix final du modèle.`,

  `PRÉSENTATRICE : AYA
DURÉE : environ 2 minutes 15

OBJECTIF DE LA DIAPOSITIVE
Interpréter les résultats et justifier le choix de la PCA temporelle.

CE QUE AYA DOIT DIRE
Sur l'expérience de référence, la PCA atteint une précision de 96,91 %. Parmi les alertes émises, presque toutes correspondent donc à une anomalie simulée. Son rappel de 78,33 % signifie qu'elle détecte environ quatre anomalies sur cinq. Son F1 atteint 86,64 % et son AUC-PR 80,29 %.

Isolation Forest produit un F1 de 33,54 % et beaucoup plus de fausses alertes. La PCA génère 15 fausses alertes sur les observations normales du test, contre 909 pour Isolation Forest.

La PCA fonctionne mieux ici parce qu'elle apprend les relations habituelles entre les capteurs. Elle peut repérer une incohérence comme une puissance élevée associée à une vitesse faible. Isolation Forest considère surtout la rareté d'un point et peut confondre un régime normal peu fréquent avec une anomalie.

Ces résultats proviennent de données simulées et d'un protocole précis. Ils valident la cohérence du prototype, mais ne garantissent pas la même performance dans une usine réelle. L'exécution rapide de 6 000 lignes disponible dans le dépôt produit des métriques différentes. Il faut toujours indiquer quel jeu de résultats est présenté.

TRANSITION
Après le choix du modèle, voici l'application que nous avons livrée.`,

  `PRÉSENTATRICE : AYA
DURÉE : environ 2 minutes 30, puis courte démonstration

OBJECTIF DE LA DIAPOSITIVE
Montrer que le projet ne se limite pas à l'entraînement d'un modèle.

CE QUE NOUS AVONS RÉALISÉ
La chaîne contient le simulateur, l'entraînement, la détection, les fichiers de résultats, une base SQL, FastAPI, Swagger, Streamlit, Docker Compose et des tests automatisés.

CE QUE AYA DOIT DIRE
La V1 exécute une chaîne complète. Le rejeu de référence contient 86 400 mesures et produit 833 alertes. Chaque prédiction contient un score, une criticité et jusqu'à trois contributions.

FastAPI fournit les routes de consultation. La route health vérifie que le service répond. Summary retourne les indicateurs. Measurements fournit les mesures. Alerts fournit les anomalies. Swagger permet de tester ces routes directement dans le navigateur.

Streamlit consomme l'API et affiche les indicateurs, les courbes et l'historique. Le mode local utilise CSV et SQLite. Le chemin distribué utilise Redpanda et PostgreSQL dans Docker. Spark reste une extension optionnelle.

Pour la démonstration, nous montrons d'abord health, puis summary et alerts dans Swagger. Ensuite, nous ouvrons le dashboard et nous relions une alerte à son score et à son explication.

Les chiffres 86 400 et 833 appartiennent au rejeu de référence. Le fichier local actuel de 6 000 lignes peut afficher un autre nombre d'alertes.

TRANSITION VERS NAJOUA
Najoua va terminer par les limites, les perspectives et la conclusion.`,

  `PRÉSENTATRICE : NAJOUA
DURÉE : environ 1 minute 45

OBJECTIF DE LA DIAPOSITIVE
Conclure honnêtement, rappeler la contribution et ouvrir sur les prochaines étapes.

CE QUE NAJOUA DOIT DIRE
Pour conclure, SmartGuard AI démontre une chaîne complète depuis la télémétrie jusqu'à une alerte explicable et consultable. Sur le protocole de référence, la PCA temporelle offre le meilleur compromis et produit beaucoup moins de fausses alertes qu'Isolation Forest.

Le projet reste une preuve de concept. Les données sont simulées et le cas d'étude concerne un seul moteur. Les trois variables affichées représentent des contributions statistiques. Elles ne prouvent pas une cause physique. La perte de capteur reste aussi partiellement détectée.

Les prochaines étapes sont de tester plusieurs graines, de travailler sur des données industrielles réelles, d'ajouter des règles dédiées aux capteurs absents et de renforcer les tests du streaming. Avant toute connexion à une usine, il faudrait organiser un pilote en lecture seule et réaliser une étude de sûreté et de cybersécurité.

Notre contribution est donc une V1 fonctionnelle et reproductible, prête pour une phase de qualification, mais pas encore pour une commande autonome en production.

FORMULE DE FIN
Merci pour votre attention. Nous sommes maintenant disponibles pour vos questions et pour la démonstration.

RÉPONSES COURTES AUX QUESTIONS PROBABLES
M-01 existe-t-il réellement ? Non, c'est l'identifiant de notre moteur virtuel.
Pourquoi Kafka ? Pour découpler, conserver et rejouer les événements.
Pourquoi Redpanda ? Pour la compatibilité Kafka avec un déploiement Docker léger.
Pourquoi la PCA ? Parce qu'elle donne le meilleur F1 et le moins de fausses alertes sur le test de référence.
Peut-on déjà déployer en usine ? Non. Il faut des données réelles, un pilote et une étude de sûreté.`,
];

const presentation = await PresentationFile.importPptx(await FileBlob.load(sourcePath));
if (presentation.slides.items.length !== notes.length) {
  throw new Error(`Le deck contient ${presentation.slides.items.length} diapositives, mais ${notes.length} notes sont prévues.`);
}

for (const [index, slide] of presentation.slides.items.entries()) {
  slide.speakerNotes.text = notes[index];
  slide.speakerNotes.setVisible(true);

  const presenter = presenters[index];
  const label = slide.shapes.add({
    geometry: "textbox",
    name: `presenter-${presenter.toLowerCase()}-${index + 1}`,
    position: { left: 1044, top: index === 0 ? 675 : 62, width: 112, height: 20 },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  label.text = presenter;
  label.text.style = {
    typeface: "DM Sans",
    fontSize: "9pt",
    bold: true,
    color: index === 0 || index === 13 ? "#FFFFFF" : "#008DD2",
    alignment: "right",
  };
}

const buildDir = path.join(workspaceDir, "tmp", "soutenance_three_presenters_build");
const stagingDir = path.join(buildDir, ".codex-finalizer");
await fs.mkdir(stagingDir, { recursive: true });
await fs.mkdir(path.dirname(finalPath), { recursive: true });

const candidatePath = path.join(stagingDir, "candidate.pptx");
await (await PresentationFile.exportPptx(presentation)).save(candidatePath);

const sourceSha256 = crypto
  .createHash("sha256")
  .update(await fs.readFile(sourcePath))
  .digest("hex");

const { finalizePresentation } = await import(
  pathToFileURL(path.join(skillDir, "container_tools", "artifact_tool_utils.mjs")).href
);

await finalizePresentation({
  workspaceDir,
  candidatePath,
  finalPath,
  explicitTotalSlideCount: 14,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  pythonExecutable: runtimePython,
  integrityValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(skillDir, "container_tools", "inspect_presentation_layout_geometry.py"),
  layoutArgs: [
    "--expected-slide-size-emu", "12192000,6858000",
    "--validate-bullet-geometry",
    "--validate-heading-fit",
  ],
  fontPolicy: {
    basis: "reference",
    families: ["DM Sans", "JetBrains Mono", "Space Grotesk"],
    referencePath: sourcePath,
    referenceSha256: sourceSha256,
  },
  verifyArtifactToolImport: true,
  receiptPath: path.join(stagingDir, `${path.basename(finalPath)}.validation.json`),
});

console.log(finalPath);
