import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const sourcePath = process.argv[2];
const finalPath = process.argv[3];

if (!sourcePath || !finalPath) {
  throw new Error("Usage: node add_soutenance_speaker_notes.mjs <source.pptx> <final.pptx>");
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

const notes = [
  `DURÉE CONSEILLÉE : 45 à 60 secondes.

DISCOURS PROPOSÉ
Bonjour à toutes et à tous. Nous allons vous présenter SmartGuard AI, notre projet PIC en Big Data et intelligence artificielle. Le projet porte sur la surveillance d'un moteur de ligne d'embouteillage simulée, appelé M-01. L'objectif est de transformer un flux de mesures industrielles en alertes compréhensibles pour l'opérateur.

SmartGuard AI ne commande pas directement la machine. Il joue le rôle d'un système d'aide à la décision. Il détecte un comportement inhabituel, évalue sa gravité et indique les capteurs qui ont le plus contribué au score.

OÙ EN SOMMES-NOUS ?
Nous avons dépassé la phase de cadrage. Une V1 fonctionnelle existe : simulateur, préparation temporelle des données, comparaison de deux méthodes d'IA, stockage, API, tableau de bord et exécution conteneurisée. La prochaine étape consiste à qualifier cette solution sur des données industrielles réelles.

TRANSITION
Avant de montrer les résultats, nous allons partir du problème industriel, puis expliquer les données, l'architecture et les choix techniques.`,

  `DURÉE CONSEILLÉE : 25 à 35 secondes.

DISCOURS PROPOSÉ
La présentation suit la logique du projet. Nous commençons par le besoin industriel. Nous présentons ensuite le moteur M-01 et le jeu de données. Puis nous montrons la conception UML et l'architecture. La quatrième partie explique les méthodes d'intelligence artificielle et leur évaluation. Enfin, nous présentons le système livré, ses limites et les améliorations nécessaires.

CONSEIL DE PRÉSENTATION
Ne lisez pas les six lignes une par une. Montrez plutôt le fil conducteur : problème, données, conception, évaluation, réalisation et limites.

TRANSITION
Commençons donc par la difficulté principale : détecter assez tôt sans multiplier les fausses alertes.`,

  `DURÉE CONSEILLÉE : 1 minute 15 à 1 minute 40.

DISCOURS PROPOSÉ
Dans une usine, une alerte inutile coûte du temps et finit par être ignorée. Un simple seuil fixe peut déclencher pendant une hausse normale de charge. À l'inverse, une dérive lente peut rester sous le seuil alors qu'elle annonce une dégradation.

Nous avons donc défini quatre exigences. Premièrement, traiter une mesure par seconde en respectant l'ordre temporel. Deuxièmement, ne jamais utiliser une donnée future pour expliquer une donnée passée. Troisièmement, fournir au maximum trois variables contributives pour que l'alerte reste lisible. Quatrièmement, conserver une validation humaine : le système conseille, l'opérateur décide.

CE QUI EST RÉALISÉ
Le pipeline calcule des variables glissantes uniquement à partir du présent et du passé. Il produit un score, une criticité et une explication. La commande automatique d'un automate industriel reste volontairement hors périmètre.

NOTION À EXPLIQUER
Une fausse alerte correspond à un fonctionnement normal classé comme anomalie. Notre choix de modèle cherche donc un compromis entre détection et confiance de l'opérateur.

TRANSITION
Pour évaluer ce principe sans dépendre d'une usine réelle, nous avons construit un cas d'étude contrôlé.`,

  `DURÉE CONSEILLÉE : 1 minute 15 à 1 minute 40.

DISCOURS PROPOSÉ
M-01 n'est pas la référence commerciale d'un moteur réel. C'est l'identifiant de l'équipement virtuel étudié. Il représente le moteur d'entraînement d'une ligne d'embouteillage. Nous l'avons choisi parce qu'un moteur est un équipement central et que plusieurs défauts se manifestent dans des grandeurs complémentaires.

La température renseigne sur l'échauffement. La vibration traduit l'état mécanique, notamment les roulements. La pression décrit le circuit pneumatique de la ligne. La puissance mesure la charge électrique. La vitesse représente le régime de rotation. Le temps de cycle indique l'effet sur la cadence de production.

Le jeu de référence contient 86 400 observations, soit 24 heures à raison d'une mesure par seconde. Cette fréquence permet d'étudier un flux continu tout en gardant une démonstration compréhensible.

POINT IMPORTANT
Ne dites pas que nous avons instrumenté une vraie usine. Les données sont simulées. L'intérêt est de connaître exactement les périodes anormales afin d'évaluer objectivement les modèles.

TRANSITION
À partir de ces six mesures, nous avons simulé cinq familles d'anomalies industrielles.`,

  `DURÉE CONSEILLÉE : 1 minute 30 à 2 minutes.

DISCOURS PROPOSÉ
Chaque anomalie possède une signature multicapteur. Une usure de roulement augmente surtout la vibration et progressivement la température. Un défaut de refroidissement se traduit par une hausse thermique. Une fuite provoque une baisse de pression et allonge le temps de cycle. Une surcharge augmente la puissance alors que la vitesse peut diminuer. Enfin, une perte de capteur crée une valeur absente ou incohérente.

Nous injectons ces scénarios dans le simulateur pour disposer d'une vérité de référence. Les étiquettes servent à l'évaluation, mais le modèle principal apprend le fonctionnement normal sans recevoir directement le type de panne.

VARIABLES CAUSALES
La version présentée utilise six mesures brutes et dix-huit transformations temporelles, soit 24 variables. Les moyennes, dispersions et évolutions sont calculées sur des fenêtres passées. Aucune donnée future n'entre dans le calcul.

POINT DE COHÉRENCE AVEC LE DÉPÔT
Le pipeline local enrichi ajoute aussi des indicateurs de valeur manquante et deux tailles de fenêtre. Il produit alors 42 variables. Si le jury remarque cette différence, expliquez que 24 correspond au protocole de référence de la présentation et 42 à l'enrichissement reproductible du dépôt actuel.

TRANSITION
Voyons maintenant comment ces données circulent dans le système.`,

  `DURÉE CONSEILLÉE : 2 à 3 minutes, car cette diapositive explique les outils.

DISCOURS PROPOSÉ
Nous lisons l'architecture de gauche à droite. Le simulateur produit la télémétrie. En mode local, les événements sont rejoués depuis un fichier CSV. En mode distribué, ils sont publiés dans Redpanda avec le protocole Kafka. Le prétraitement calcule les variables temporelles. Le détecteur charge le modèle, produit un score et sélectionne les trois contributions principales. Les résultats sont ensuite historisés et exposés par l'API et le tableau de bord.

KAFKA ET REDPANDA
Kafka est un système de transport d'événements. Il conserve les messages dans un journal ordonné appelé topic. Le producteur peut envoyer les mesures sans attendre le détecteur. Le consommateur peut reprendre plus tard, relire le flux ou être multiplié. Cela découple les capteurs, l'IA et le stockage. Redpanda est un broker compatible avec le protocole Kafka. Nous l'avons choisi pour une démonstration Docker plus légère tout en conservant les clients Kafka standards.

SPARK
Spark Structured Streaming sert à calculer des fenêtres et à maintenir un état lorsque le volume augmente. Dans le dépôt actuel, un job Spark optionnel montre cette voie de montée en charge. Le pipeline Docker principal fait toutefois la détection avec un consommateur Python directement connecté à Redpanda. Présentez donc Spark comme une extension d'industrialisation, pas comme l'élément indispensable de la démonstration principale.

DOCKER COMPOSE
Docker Compose lance les services avec une configuration reproductible : broker, base, API, dashboard et traitements. Il évite les différences de configuration entre les machines.

TRANSITION
Cette séparation technique correspond aussi à une séparation claire des responsabilités métier.`,

  `DURÉE CONSEILLÉE : 1 minute à 1 minute 20.

DISCOURS PROPOSÉ
Ce diagramme montre qui utilise le système. L'opérateur consulte l'état du moteur et reçoit une alerte. Il peut confirmer son traitement. L'équipe de maintenance analyse l'historique et clôt l'intervention. L'ingénieur data rejoue la télémétrie, compare les modèles et gère leurs versions. Le responsable consulte l'historique et les indicateurs.

L'idée centrale est la validation humaine. Le modèle ne remplace ni l'opérateur ni la maintenance. Il réduit la quantité de données à examiner et fournit un point de départ explicable.

CE QUI EST RÉALISÉ OU CONÇU
La consultation des mesures, des alertes et du résumé est disponible par API et dashboard. Le cycle d'acquittement figure dans la conception et dans la version de référence. Si la démonstration utilisée n'affiche que les routes GET, ne promettez pas une modification de statut en direct. Présentez-la comme le workflow prévu et montrez uniquement les fonctions réellement visibles.

TRANSITION
Le diagramme suivant traduit ces responsabilités en objets logiciels.`,

  `DURÉE CONSEILLÉE : 1 minute 15 à 1 minute 40.

DISCOURS PROPOSÉ
Le diagramme de classes décrit les objets principaux. MotorSimulator génère les mesures et injecte les scénarios. TelemetryEvent représente une mesure horodatée du moteur. AnomalyDetector charge le modèle, calcule le score et génère une explication. Alert contient le score, le seuil, la criticité et le statut. HistoryStore persiste les résultats et permet de retrouver l'historique.

Le lien entre ces classes suit le cycle de la donnée : produire, valider, détecter, créer une alerte et historiser. Cette structure facilite les tests et permet de remplacer un composant sans réécrire toute l'application.

POINT À PRÉCISER
Un diagramme UML représente la conception logique. Le code Python peut regrouper certaines responsabilités dans des fonctions ou des modules. Il n'est donc pas obligatoire que chaque boîte corresponde exactement à une classe portant le même nom.

TRANSITION
Après la vue statique des objets, le diagramme de séquence montre le traitement d'une mesure dans le temps.`,

  `DURÉE CONSEILLÉE : 1 minute 30 à 2 minutes.

DISCOURS PROPOSÉ
Une mesure JSON part du capteur ou du simulateur. Redpanda la reçoit dans le topic factory.telemetry. Le traitement temporel construit les variables nécessaires. Le détecteur applique le modèle et renvoie un score ainsi qu'une explication. Si le score dépasse le seuil, le système enregistre une alerte dans la base SQL. L'interface consulte cette alerte et l'opérateur peut ensuite la qualifier.

Le caractère asynchrone est important : le producteur et le consommateur ne doivent pas fonctionner exactement au même rythme. Le broker absorbe cette différence et permet de reprendre le traitement après une interruption.

ÉTAT RÉEL DE LA V1
Le flux Redpanda vers le consommateur Python et PostgreSQL est configuré dans Docker Compose. Le job Spark existe pour les agrégations par fenêtre, mais il n'est pas relié au détecteur dans le chemin Docker principal. Pendant la soutenance, dites que le schéma avec Spark représente l'architecture de montée en charge. Pour la démonstration reproductible, le consommateur Python assure directement la détection.

TRANSITION
Cette séquence s'appuie sur plusieurs outils, chacun choisi pour un rôle précis.`,

  `DURÉE CONSEILLÉE : 2 minutes 30 à 3 minutes 30.

DISCOURS PROPOSÉ
Python orchestre la chaîne et permet d'utiliser le même langage pour les données, le modèle, l'API et les tests. Pandas manipule les tableaux de télémétrie et les fenêtres temporelles. NumPy assure les calculs numériques. scikit-learn fournit Isolation Forest, la PCA et les métriques d'évaluation.

Kafka définit le modèle de journal d'événements et les clients de streaming. Redpanda fournit un broker compatible Kafka, plus simple à exécuter dans notre environnement Docker. Il reçoit les mesures, les ordonne dans un topic et permet aux consommateurs de les relire.

Spark Structured Streaming est adapté aux fenêtres, à l'état et à une montée en charge distribuée. Dans notre V1, il constitue une extension technique. Le chemin principal peut fonctionner sans Spark grâce au consommateur Python.

FastAPI expose les données sous forme de services REST et génère automatiquement la documentation Swagger. Streamlit construit rapidement une interface de supervision en Python. SQLite simplifie le mode local sans serveur. PostgreSQL convient au mode distribué et à plusieurs services. Docker Compose lance l'ensemble de façon reproductible. Pytest vérifie le simulateur, les variables et le pipeline de bout en bout.

POURQUOI DEUX MODÈLES ?
Isolation Forest constitue une référence non supervisée pour les points rares. La PCA temporelle mesure la rupture des relations normales entre capteurs. Leur comparaison justifie le modèle retenu.

PÉRIMÈTRE
La V1 couvre simulation, préparation causale, comparaison IA, explication et supervision. Elle n'inclut ni commande d'automate, ni calcul de durée de vie restante, ni déploiement réel en usine.

TRANSITION
Après les choix d'outils, le point essentiel est la méthode d'évaluation.`,

  `DURÉE CONSEILLÉE : 1 minute 30 à 2 minutes.

DISCOURS PROPOSÉ
Nous découpons les données dans l'ordre du temps. Les premières observations servent à apprendre le fonctionnement normal. La période suivante sert à choisir le seuil. La dernière période reste intacte jusqu'à l'évaluation finale.

Nous évitons un mélange aléatoire, car deux mesures voisines se ressemblent beaucoup. Si une mesure future se retrouvait dans l'apprentissage, le résultat serait artificiellement optimiste. Cette séparation chronologique constitue donc une protection contre la fuite de données.

Le seuil est choisi sur la validation pour maximiser le score F1, qui équilibre la précision et le rappel. La précision répond à la question : parmi les alertes émises, combien sont correctes ? Le rappel répond à la question : parmi les anomalies réelles, combien sont détectées ?

POINT DE COHÉRENCE
Cette diapositive présente l'expérience de référence sur 86 400 observations avec un découpage 35 %, 20 %, 45 %. Le script reproductible actuel, plus rapide, utilise 6 000 observations et un découpage 60 %, 20 %, 20 %. Les deux protocoles restent chronologiques. Ne mélangez pas les métriques des deux expériences.

TRANSITION
Sur le test de référence, la différence entre les deux méthodes est nette.`,

  `DURÉE CONSEILLÉE : 2 à 2 minutes 30.

DISCOURS PROPOSÉ
La PCA temporelle obtient une précision de 96,91 %. Cela signifie que presque toutes les alertes qu'elle émet correspondent à une anomalie simulée. Son rappel de 78,33 % indique qu'elle détecte environ quatre anomalies sur cinq. Son score F1 atteint 86,64 % et son AUC-PR 80,29 %.

Isolation Forest obtient un F1 de 33,54 % et génère beaucoup plus de fausses alertes. La PCA ne produit que 15 fausses alertes sur 38 280 observations normales du test, contre 909 pour Isolation Forest.

INTERPRÉTATION
Isolation Forest considère comme suspects des points rares, y compris certains régimes normaux peu fréquents. La PCA apprend les relations habituelles entre les capteurs. Elle détecte mieux une rupture de cohérence, par exemple une puissance élevée associée à une baisse de vitesse.

LIMITE À DIRE À VOIX HAUTE
Ces résultats viennent de données simulées et d'une graine précise. Ils valident le fonctionnement du prototype, pas sa performance dans une usine réelle. La perte de capteur reste partiellement détectée.

AUTRE JEU DE RÉSULTATS
Le test reproductible de 6 000 lignes dans le dépôt donne un F1 PCA de 78,48 % et 5 % de fausses alertes. Si le jury consulte artifacts/metrics.json, expliquez qu'il s'agit d'une exécution rapide différente du protocole de 86 400 lignes présenté ici.

TRANSITION
Le modèle retenu a ensuite été intégré dans une application complète.`,

  `DURÉE CONSEILLÉE : 2 à 3 minutes, puis démonstration.

DISCOURS PROPOSÉ
La V1 ne se limite pas à un notebook. Nous avons une chaîne exécutable : génération des données, entraînement, détection, historisation, API FastAPI et dashboard Streamlit. Le rejeu de référence contient 86 400 mesures et produit 833 alertes. Chaque alerte contient le score, le seuil, la criticité et jusqu'à trois variables contributives.

FastAPI sert de couche d'accès aux données. La route health vérifie le service. Summary retourne les indicateurs. Measurements fournit les mesures récentes. Alerts fournit les alertes. Swagger permet de tester ces routes dans le navigateur. Streamlit consomme l'API et présente les indicateurs, les courbes et l'historique.

DEUX MODES
Le mode local utilise un CSV et SQLite. Il est stable et facile à démontrer. Le mode distribué utilise Redpanda pour le flux et PostgreSQL pour le stockage. Docker Compose décrit ces services. Le chemin Spark reste une option de montée en charge.

ORDRE DE DÉMONSTRATION CONSEILLÉ
Montrez d'abord /health, puis /summary et /alerts dans Swagger. Ouvrez ensuite le dashboard pour relier les indicateurs aux courbes. Terminez par une alerte et son explication.

POINT DE COHÉRENCE
Les chiffres 86 400 et 833 appartiennent au rejeu complet de référence. Le jeu local actuellement présent dans le dépôt contient 6 000 lignes et 601 prédictions positives. Présentez toujours la source du chiffre affiché.

TRANSITION
La V1 répond donc au besoin de preuve de concept, mais elle possède encore des limites importantes.`,

  `DURÉE CONSEILLÉE : 1 minute 30 à 2 minutes.

DISCOURS PROPOSÉ
Pour conclure, SmartGuard AI démontre qu'il est possible de passer d'un flux de capteurs à une alerte explicable et consultable. Sur le protocole de référence, la PCA temporelle offre le meilleur compromis et réduit fortement les fausses alertes par rapport à Isolation Forest.

Nous restons toutefois au stade de preuve de concept. Les données sont simulées, le cas d'étude porte sur un seul moteur et l'explication indique une contribution statistique, pas une causalité physique prouvée. La perte de capteur nécessite aussi une règle dédiée.

Les prochaines étapes sont de tester plusieurs graines, d'utiliser des données industrielles réelles, de renforcer les tests du streaming et d'organiser un pilote en lecture seule. Une étude de sûreté et de cybersécurité serait obligatoire avant toute connexion à une usine.

FORMULE DE FIN
Notre contribution est donc une chaîne complète, reproductible et explicable, prête pour une phase de qualification, mais pas encore pour une commande autonome en production. Merci pour votre attention. Nous pouvons maintenant répondre à vos questions et présenter la démonstration.

QUESTIONS PROBABLES
Pourquoi Kafka ? Pour découpler, mémoriser et rejouer les événements.
Pourquoi Redpanda ? Pour conserver la compatibilité Kafka avec un déploiement Docker léger.
Pourquoi la PCA ? Parce qu'elle produit le meilleur F1 et le moins de fausses alertes sur le test de référence.
M-01 existe-t-il ? Non, c'est l'identifiant du moteur virtuel du cas d'étude.
Peut-on déployer en usine ? Pas encore. Il faut des données réelles, des tests de sûreté et un pilote sans commande automatique.`,
];

const presentation = await PresentationFile.importPptx(await FileBlob.load(sourcePath));
if (presentation.slides.items.length !== notes.length) {
  throw new Error(`Le deck contient ${presentation.slides.items.length} diapositives, mais ${notes.length} notes sont prévues.`);
}

for (const [index, slide] of presentation.slides.items.entries()) {
  slide.speakerNotes.text = notes[index];
  slide.speakerNotes.setVisible(true);
}

const buildDir = path.join(workspaceDir, "tmp", "soutenance_notes_build");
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
    "--expected-slide-size-emu",
    "12192000,6858000",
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
