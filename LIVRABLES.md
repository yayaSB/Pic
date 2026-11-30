# Livrables SmartGuard AI

## À personnaliser avant remise

Modifier `docs/latex/project-meta.tex` : noms des membres, nom d'équipe, encadrant et URL GitHub. Les couvertures PDF déjà générées affichent volontairement « à compléter » ; relancer ensuite `docs/latex/build_all.ps1` sur une machine équipée de LaTeX.

## Rapports

| Document | Source LaTeX | PDF prêt à remettre |
|---|---|---|
| Chapitre 1 - Présentation du projet | `docs/latex/chapitre_1_presentation_projet.tex` | `output/pdf/SmartGuard_Chapitre_1_Presentation_Projet.pdf` |

| Séance | Source LaTeX | PDF prêt à remettre |
|---|---|---|
| 1 - Cadrage | `docs/latex/seance_1_cadrage.tex` | `output/pdf/SmartGuard_Seance_1_Cadrage.pdf` |
| 2 - Go/noGo | `docs/latex/seance_2_gonogo.tex` | `output/pdf/SmartGuard_Seance_2_GoNoGo.pdf` |
| 3 - Mi-parcours | `docs/latex/seance_3_miparcours.tex` | `output/pdf/SmartGuard_Seance_3_MiParcours.pdf` |
| 4 - Soutenance | `docs/latex/seance_4_rapport_final.tex` | `output/pdf/SmartGuard_Seance_4_Rapport_Final.pdf` |

### Rapport final global enrichi

- source LaTeX : `docs/latex/rapport_final_global_enrichi.tex` ;
- PDF contrôlé : `output/pdf/SmartGuard_Rapport_Final_Global_Enrichi.pdf` ;
- V2 avec captures réelles : `output/pdf/SmartGuard_Rapport_V2_Enrichi_Avec_Captures.pdf` ;
- générateur PDF de secours : `tools/build_enriched_report.py` ;
- diagrammes éditables : `docs/uml/` et `docs/merise/`.

Les captures locales utilisées dans la V2 sont conservées dans `assets/screenshots/` : dashboard Streamlit, documentation Swagger et preuve de l'URL locale.

Cette version s'appuie sur le dépôt source `https://github.com/flamekk/pic` au commit `5bcad54`. Elle ajoute les cas d'utilisation, le diagramme de classes, le diagramme de séquence, le déploiement, le MCD, le dictionnaire de données, la traçabilité des exigences, la sécurité et le plan d'industrialisation. Les métriques reprises sont celles du rapport d'évaluation du dépôt source : 86 400 observations et F1 de 0,8664 pour la PCA temporelle.

## Présentations

Présentation de la séance 1 avec notes orales : `output/SmartGuard_Mission_Control/SmartGuard_AI_Seance_1_Cadrage.pptx`.
Export PDF : `output/SmartGuard_Mission_Control/SmartGuard_AI_Seance_1_Cadrage.pdf`

| Séance | PowerPoint final |
|---|---|
| 1 - Initiation et cadrage | `output/pptx/SmartGuard_Seance_1_Initiation_Final.pptx` |
| 1 - Cadrage détaillé | `output/pptx/SmartGuard_Seance_1_Cadrage_Final.pptx` |
| 2 - Go/noGo | `output/pptx/SmartGuard_Seance_2_GoNoGo_Final.pptx` |
| 3 - Mi-parcours | `output/pptx/SmartGuard_Seance_3_MiParcours_Final.pptx` |
| 4 - Soutenance | `output/pptx/SmartGuard_Seance_4_Soutenance_Final.pptx` |

## Preuves techniques

- scénario complet : `scripts/run_local_demo.py` ;
- métriques : `artifacts/metrics.json` ;
- modèle : `artifacts/model_bundle.joblib` ;
- prédictions : `data/processed/predictions.csv` ;
- alertes : `data/processed/alerts.jsonl` ;
- base locale : `data/processed/smartguard.db` ;
- journal de validation : `docs/journal_validation.csv` ;
- tests : `tests/` ;
- déploiement : `Dockerfile` et `docker-compose.yml`.

## Résultats figés

Test chronologique de 1 200 mesures, graine 42 :

- PCA temporelle : précision 0,7949 ; rappel 0,7750 ; F1 0,7848 ; AUC-PR 0,7145 ; fausses alertes 5,00 % ;
- Isolation Forest : précision 0,6308 ; rappel 0,6833 ; F1 0,6560 ; AUC-PR 0,6120 ; fausses alertes 10,00 %.

Ces résultats portent sur des données simulées. Le rapport final recommande une qualification sur données industrielles avant tout déploiement opérationnel.

