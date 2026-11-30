# SmartGuard AI - Industrial Intelligence Mission Control

Ce dossier contient la présentation finale destinée à un jury d'ingénieurs, son export PDF, les sources modifiables et les ressources locales utilisées.

## Livrables

- `SmartGuard_AI_Seance_1_Cadrage.pptx` : présentation PowerPoint de première séance, avec 10 diapositives et des notes orales détaillées.
- `SmartGuard_AI_Seance_1_Cadrage.pdf` : export PDF pour lecture et impression.
- `sources/build_mission_control.mjs` : source JavaScript de la présentation.
- `sources/export_slides_pdf.py` : export PDF à partir des rendus vérifiés.
- `resources/cover-motor-m01.png` : illustration conceptuelle de couverture.
- `resources/motor-m01-isole.png` : illustration technique du moteur M-01.
- `resources/dashboard-smartguard-reel.png` : capture réelle du dashboard Streamlit exécuté localement.
- `resources/data-snapshot.json` : métriques et extraits de données utilisés dans les graphiques.

## Technologie

Le PowerPoint est produit avec `@oai/artifact-tool`. Les schémas d'architecture, les annotations, la pagination et les repères techniques utilisent des objets PowerPoint natifs éditables.

Le PDF reprend les rendus contrôlés des 10 diapositives afin de conserver exactement la direction artistique sombre « Industrial Intelligence - Mission Control ».

## Structure des 10 diapositives

1. Couverture de la séance 1.
2. Sommaire.
3. État initial : aucun développement ni résultat disponible.
4. Sujet proposé et problématique industrielle.
5. Objectifs et périmètre prévus.
6. Cas d'étude et données envisagés.
7. Méthodes de détection proposées.
8. Outils envisagés pour la réalisation.
9. Architecture cible, non encore implémentée.
10. Plan de travail après la première séance.

Chaque diapositive contient des notes du présentateur indiquant quoi dire, comment expliquer les éléments et quelle transition utiliser.

## Positionnement de la séance 1

La présentation ne montre aucun résultat expérimental. Elle décrit uniquement le sujet proposé, les objectifs prévus, le cas d'étude envisagé, les méthodes à comparer, les outils possibles et le plan de travail après validation par l'encadrant.

## Éléments à confirmer

- Nom de l'étudiante ou des membres de l'équipe.
- Nom de l'encadrant.
- Périmètre fonctionnel du premier prototype.
- Signaux et scénarios à simuler.
- Méthodes de détection à comparer.
- Livrables attendus pour la prochaine séance.

## Ressources visuelles générées

Les deux illustrations de moteur ont été créées avec l'outil ImageGen intégré puis sauvegardées dans `resources/`.

Prompt de couverture : représentation technique haut de gamme d'un moteur industriel M-01 dans une ligne d'embouteillage, composition asymétrique 16:9, espace négatif à gauche, graphite dominant, traces cyan et accent d'alerte orange, sans texte ni logo.

Prompt du moteur isolé : moteur électrique industriel en vue trois quarts, rendu d'ingénierie précis, fond réellement transparent, capteurs cyan et repère orange, sans texte, sans logo et sans usine en arrière-plan.

Ces images sont des illustrations conceptuelles. La capture du dashboard est une capture réelle de l'application du dépôt.

## Utilisation

Ouvrir directement `SmartGuard_AI_Seance_1_Cadrage.pptx` dans PowerPoint. Le fichier ne dépend d'aucun service externe pendant l'oral.

Pour régénérer la présentation dans l'environnement Codex, placer le fichier source dans `.codex-build/mission-control/`, relier ce dossier aux modules Node fournis par le runtime, puis exécuter le script avec le Node.js du runtime. Le script lit les ressources de ce dossier de livraison et écrit une nouvelle version validée du PowerPoint.
