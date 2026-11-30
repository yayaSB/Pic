$ErrorActionPreference = 'Stop'
$documents = @(
  'chapitre_1_presentation_projet.tex',
  'seance_1_cadrage.tex',
  'seance_2_gonogo.tex',
  'seance_3_miparcours.tex',
  'seance_4_rapport_final.tex',
  'rapport_final_global_enrichi.tex'
)

foreach ($document in $documents) {
  latexmk -pdf -interaction=nonstopmode -halt-on-error $document
}

New-Item -ItemType Directory -Force '..\..\output\pdf' | Out-Null
Copy-Item 'chapitre_1_presentation_projet.pdf' '..\..\output\pdf\SmartGuard_Chapitre_1_Presentation_Projet.pdf' -Force
Copy-Item 'seance_1_cadrage.pdf' '..\..\output\pdf\SmartGuard_Seance_1_Cadrage.pdf' -Force
Copy-Item 'seance_2_gonogo.pdf' '..\..\output\pdf\SmartGuard_Seance_2_GoNoGo.pdf' -Force
Copy-Item 'seance_3_miparcours.pdf' '..\..\output\pdf\SmartGuard_Seance_3_MiParcours.pdf' -Force
Copy-Item 'seance_4_rapport_final.pdf' '..\..\output\pdf\SmartGuard_Seance_4_Rapport_Final.pdf' -Force
Copy-Item 'rapport_final_global_enrichi.pdf' '..\..\output\pdf\SmartGuard_Rapport_Final_Global_Enrichi_LaTeX.pdf' -Force

