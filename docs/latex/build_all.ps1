$ErrorActionPreference = 'Stop'
$documents = @(
  'seance_1_cadrage.tex',
  'seance_2_gonogo.tex',
  'seance_3_miparcours.tex',
  'seance_4_rapport_final.tex'
)

foreach ($document in $documents) {
  latexmk -pdf -interaction=nonstopmode -halt-on-error $document
}

New-Item -ItemType Directory -Force '..\..\output\pdf' | Out-Null
Copy-Item 'seance_1_cadrage.pdf' '..\..\output\pdf\SmartGuard_Seance_1_Cadrage.pdf' -Force
Copy-Item 'seance_2_gonogo.pdf' '..\..\output\pdf\SmartGuard_Seance_2_GoNoGo.pdf' -Force
Copy-Item 'seance_3_miparcours.pdf' '..\..\output\pdf\SmartGuard_Seance_3_MiParcours.pdf' -Force
Copy-Item 'seance_4_rapport_final.pdf' '..\..\output\pdf\SmartGuard_Seance_4_Rapport_Final.pdf' -Force

