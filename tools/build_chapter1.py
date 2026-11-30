from pathlib import Path

from build_reports import (
    OUTPUT,
    P,
    ReportDoc,
    architecture_drawing,
    bullets,
    callout,
    cover_spacer,
    section,
    styled_table,
    subsection,
    toc,
)


def chapter_one_story():
    story = cover_spacer()
    story += toc([
        "Introduction",
        "Contexte général",
        "Présentation du sujet",
        "Problématique",
        "Objectifs du projet",
        "Solution proposée",
        "Périmètre du projet",
        "Technologies utilisées",
        "Démarche de réalisation",
        "Contraintes et risques",
        "Conclusion du chapitre",
    ])

    story += section("1. Introduction")
    story += [P(
        "L'industrie manufacturière s'appuie de plus en plus sur des équipements connectés capables de produire des mesures en continu. Ces données peuvent aider les équipes de production et de maintenance à repérer une dérive avant qu'elle ne provoque un arrêt, une baisse de cadence ou un défaut de qualité. Leur exploitation reste cependant difficile lorsque les volumes augmentent, que les signaux sont bruités ou que les anomalies ne suivent pas une règle simple."
    )]
    story += [P(
        "SmartGuard AI étudie ce problème dans le cadre d'une ligne d'embouteillage simulée. Le projet se concentre sur le moteur M-01, dont l'état est décrit par la température, la vibration, la pression, la puissance électrique, la vitesse de rotation et le temps de cycle. La solution transforme ces mesures en alertes compréhensibles tout en conservant une validation humaine."
    )]
    story += callout(
        "Idée centrale - SmartGuard AI surveille un moteur industriel, apprend son fonctionnement normal, repère les comportements inhabituels et présente les signaux qui ont contribué à chaque alerte. Le technicien utilise cette information pour orienter son diagnostic."
    )

    story += section("2. Contexte général")
    story += subsection("2.1. Transformation numérique de l'industrie")
    story += [P(
        "Les machines modernes peuvent être équipées de capteurs qui mesurent leur fonctionnement à intervalles réguliers. Cette télémétrie rend possible une surveillance plus fine que les contrôles ponctuels. Elle permet de suivre une tendance, de comparer plusieurs variables et d'identifier un changement progressif."
    )]
    story += [P(
        "Une usine intelligente ne se limite pas à collecter des données. Elle doit également les transporter, les préparer, les analyser, conserver les résultats et les présenter aux utilisateurs. Le projet couvre donc toute la chaîne, depuis la génération ou l'ingestion des mesures jusqu'au tableau de bord de supervision."
    )]
    story += subsection("2.2. Maintenance et continuité de production")
    story += [P(
        "Une anomalie non détectée peut provoquer un arrêt mécanique, une surchauffe, une perte de cadence, une consommation électrique excessive ou une mesure non fiable. Une alerte trop tardive limite le temps disponible pour agir. À l'inverse, un système trop sensible produit des fausses alertes et risque de perdre la confiance des opérateurs."
    )]
    story += [P(
        "Le projet recherche un compromis entre détection précoce, précision et lisibilité. Il ne commande pas automatiquement la machine. Il fournit une aide à la décision destinée à l'opérateur et à la maintenance."
    )]

    story += section("3. Présentation du sujet")
    story += subsection("3.1. Cas d'étude retenu")
    story += [P(
        "Le cas d'étude porte sur le moteur M-01 d'une ligne d'embouteillage simulée. Une observation est produite chaque seconde. Six mesures décrivent l'état du moteur."
    )]
    story += [styled_table([
        ["Variable", "Unité", "Rôle dans la surveillance"],
        ["Température", "°C", "Suivi de l'échauffement du moteur"],
        ["Vibration", "mm/s", "Indication de l'état mécanique et du roulement"],
        ["Pression", "bar", "Suivi du fonctionnement pneumatique"],
        ["Puissance", "kW", "Mesure de la charge électrique"],
        ["Vitesse", "tr/min", "Contrôle du régime de rotation"],
        ["Temps de cycle", "s", "Mesure de la cadence de production"],
    ], widths=[4.0 * 28.346, 2.5 * 28.346, 9.7 * 28.346])]
    story += [P(
        "Le générateur reproduit un régime normal avec du bruit, des variations de charge et des changements d'équipe. Il injecte cinq familles d'anomalies afin d'évaluer les méthodes de détection."
    )]
    story += [styled_table([
        ["Anomalie", "Signature attendue", "Risque associé"],
        ["Usure de roulement", "Vibration et température en hausse", "Arrêt mécanique"],
        ["Refroidissement", "Température et pression en hausse", "Surchauffe"],
        ["Fuite de pression", "Pression en baisse, cycle plus long", "Perte de cadence"],
        ["Surcharge moteur", "Puissance élevée, vitesse réduite", "Déclenchement électrique"],
        ["Perte de capteur", "Mesure absente ou incohérente", "Décision non fiable"],
    ], widths=[4.2 * 28.346, 7.2 * 28.346, 4.8 * 28.346])]
    story += subsection("3.2. Utilisateurs concernés")
    story += bullets([
        "L'opérateur consulte l'état de la ligne et les alertes récentes.",
        "Le responsable maintenance vérifie les signaux contributifs et priorise les contrôles.",
        "L'ingénieur data maintient le flux, le modèle, l'historique et les versions.",
    ])

    story += section("4. Problématique")
    story += [P(
        "Les valeurs des capteurs varient avec le régime de la machine. Une valeur élevée n'indique pas toujours une panne, car elle peut résulter d'une augmentation normale de la charge. Une anomalie progressive peut aussi rester proche des seuils fixes pendant une longue période. Une analyse multivariée et temporelle devient donc nécessaire."
    )]
    story += callout(
        "Problématique générale - Comment détecter rapidement des anomalies de production à partir de flux de capteurs, expliquer les signaux qui ont influencé l'alerte et fournir une information suffisamment fiable pour aider la maintenance sans automatiser le diagnostic ?"
    )
    story += [P("Cette question regroupe plusieurs difficultés techniques et métier.")]
    story += bullets([
        "Traiter une mesure par seconde et conserver l'ordre temporel.",
        "Distinguer une variation normale d'une dérive anormale.",
        "Limiter les fausses alertes afin de préserver la confiance des utilisateurs.",
        "Comparer les méthodes selon un protocole sans fuite temporelle.",
        "Expliquer une alerte avec un nombre limité de variables contributives.",
        "Historiser les mesures, les scores, les alertes et la version du modèle.",
        "Maintenir une démonstration reproductible sans infrastructure réelle.",
    ])

    story += section("5. Objectifs du projet")
    story += subsection("5.1. Objectif général")
    story += [P(
        "L'objectif général consiste à réaliser une preuve de concept complète de surveillance intelligente d'un équipement industriel. La solution couvre la collecte, la préparation des données, la détection, l'explication, le stockage et la restitution."
    )]
    story += subsection("5.2. Objectifs spécifiques")
    story += bullets([
        "Générer un jeu industriel simulé et reproductible.",
        "Ingérer ou rejouer au moins une mesure par seconde.",
        "Construire des variables temporelles sans utiliser d'information future.",
        "Comparer Isolation Forest et une PCA temporelle.",
        "Mesurer précision, rappel, F1, AUC-PR et fausses alertes.",
        "Afficher au plus trois contributions de capteurs par alerte.",
        "Historiser les événements, les scores et les versions du modèle.",
        "Exposer les résultats avec une API et un tableau de bord.",
        "Fournir des tests et un déploiement Docker Compose.",
    ])
    story += subsection("5.3. Critères de réussite")
    story += [P(
        "La version 1 est démontrable lorsque le scénario complet s'exécute avec une commande, que les deux méthodes sont évaluées sur une séparation chronologique et que l'utilisateur peut consulter une alerte accompagnée de sa criticité et de ses principales contributions. Les résultats simulés valident le prototype, sans garantir une performance industrielle réelle."
    )]

    story += section("6. Solution proposée")
    story += [P(
        "SmartGuard AI produit ou reçoit la télémétrie, transporte les événements, prépare les fenêtres temporelles, calcule un score, construit une explication et conserve l'alerte. L'API et le tableau de bord rendent ensuite l'information accessible."
    ), architecture_drawing()]
    story += [P(
        "Le mode local utilise des fichiers CSV et SQLite pour sécuriser la démonstration. Le chemin distribué utilise Redpanda, Spark Structured Streaming et PostgreSQL. Les deux modes conservent le même contrat de données et le même artefact de modèle."
    )]

    story += section("7. Périmètre du projet")
    story += subsection("7.1. Fonctionnalités incluses")
    story += bullets([
        "Simulateur de télémétrie et d'anomalies.",
        "Rejeu local et flux Kafka ou Redpanda.",
        "Prétraitement causal et construction de variables.",
        "Comparaison des modèles et choix du seuil.",
        "Explication des alertes par variables contributives.",
        "Historisation dans SQLite ou PostgreSQL.",
        "API FastAPI, tableau de bord Streamlit et tests.",
        "Déploiement reproductible avec Docker Compose.",
    ])
    story += subsection("7.2. Éléments hors périmètre")
    story += [P(
        "La première version n'inclut pas la commande automatique d'un automate, la maintenance prescriptive, l'estimation de durée de vie résiduelle, la reconnaissance d'une cause certaine ni le déploiement dans une usine réelle. Ces éléments nécessitent des données industrielles, une étude de sûreté et une validation métier plus large."
    )]

    story += section("8. Technologies utilisées")
    story += [styled_table([
        ["Couche", "Technologies", "Utilisation"],
        ["Données", "Python, Pandas, NumPy", "Simulation et préparation"],
        ["Streaming", "Redpanda/Kafka, Spark", "Transport et traitement"],
        ["Intelligence artificielle", "scikit-learn, IF, PCA", "Entraînement et score"],
        ["Application", "FastAPI, Streamlit", "API et supervision"],
        ["Stockage", "SQLite, PostgreSQL", "Historique"],
        ["Qualité", "Pytest, Git, GitHub", "Tests et collaboration"],
        ["Déploiement", "Docker Compose", "Reproduction des services"],
        ["Documentation", "LaTeX, PDF, PowerPoint", "Rapports et soutenance"],
    ], widths=[4.0 * 28.346, 5.6 * 28.346, 6.6 * 28.346])]

    story += section("9. Démarche de réalisation")
    story += [P(
        "La réalisation suit quatre phases. La première cadre le besoin, les données et l'architecture. La deuxième construit le pipeline et produit un premier modèle mesurable. La troisième intègre le streaming, l'API, le tableau de bord et les tests de robustesse. La dernière stabilise la démonstration, documente les limites et prépare le rapport global."
    )]
    story += [P(
        "Chaque séance d'encadrement produit une preuve vérifiable : rapport LaTeX, PDF, présentation PowerPoint et état exécutable du dépôt. Cette démarche relie les décisions de conception aux résultats obtenus."
    )]

    story += section("10. Contraintes et risques initiaux")
    story += [styled_table([
        ["Risque", "Conséquence", "Réponse prévue"],
        ["Données trop simples", "Métriques artificielles", "Bruit, dérives et séparation temporelle"],
        ["Fausses alertes", "Perte de confiance", "Seuil sur validation et suivi du taux"],
        ["Infrastructure instable", "Démonstration interrompue", "Mode local à une commande"],
        ["Explication trop affirmative", "Mauvaise interprétation", "Contributions et validation humaine"],
        ["Manque de traçabilité", "Résultats non reproductibles", "Versionner code, modèle et métriques"],
    ], widths=[4.4 * 28.346, 5.0 * 28.346, 6.8 * 28.346])]

    story += section("11. Conclusion du chapitre")
    story += [P(
        "Ce chapitre a présenté le contexte et la finalité de SmartGuard AI. Le projet répond à un besoin de surveillance précoce et explicable d'un équipement industriel, tout en conservant une décision humaine. Le cas du moteur M-01 permet de construire une preuve de concept complète sans dépendre de données confidentielles."
    )]
    story += [P(
        "La suite du rapport détaillera la conception de la solution, la structure des données, les choix d'architecture et la méthode de détection. Elle précisera ensuite le protocole d'évaluation et les résultats obtenus sur le jeu simulé."
    )]
    return story


def build():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    target = OUTPUT / "SmartGuard_Chapitre_1_Presentation_Projet.pdf"
    doc = ReportDoc(
        target,
        "Chapitre 1 - Présentation générale du projet",
        "Contexte, problématique, objectifs et périmètre de SmartGuard AI",
    )
    doc.build(chapter_one_story())
    print(target)


if __name__ == "__main__":
    build()
